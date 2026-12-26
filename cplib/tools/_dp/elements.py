"""Learn a score for one distinguished position, then evaluate all positions in two passes."""

from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass, replace
from inspect import getsource
from itertools import chain, product
from operator import index
from typing import Any, Generic, TypeVar

from cplib.mathematics._alphabet import tree_layers
from cplib.mathematics._hankel import interpolate_transitions
from cplib.mathematics._row_span import RowSpan
from cplib.mathematics._tree_input import GraphCodec, TreeFormat, check_tree_format, indexed_graph_steps
from cplib.tools._dp.codegen import graph_input, word_input
from cplib.tools._dp.trials import Trial, WordSearchLimits
from cplib.tools._search import SearchStatus

_Word = tuple[Any, ...]
_Vector = tuple[int, ...]
_Matrix = list[tuple[int, int, tuple[int, ...]]]
_Tensor = list[tuple[int, int, int, int]]
_Leaves = dict[Any, tuple[list[int], list[int]]]
_Joins = dict[Any, tuple[_Tensor, _Tensor, _Tensor, _Tensor]]


class ElementShape:
    """Graph vertices are leaves in the internal postfix representation."""

    def __init__(self, mod: int, *, tree: bool = False, graph: bool = False):
        self.mod = mod
        self.tree = tree
        self.tokens: bool | None = False if graph else None

    def normalize(self, w: _Word, y: Iterable[int]) -> _Vector:
        try:
            row = tuple(index(x) % self.mod for x in y)
        except TypeError as exc:
            raise ValueError('per_element requires an iterable of integer scores') from exc
        if self.tree and self.tokens is None and len(w) > 1:
            self.tokens = len(row) == len(w)
        size = (len(w)+1)//2 if self.tree and not self.tokens else len(w)
        if len(row) != size:
            raise ValueError(f'per_element expected {size} scores, got {len(row)}')
        return row

    def graph_checks(self, codec: GraphCodec[Any], checks: Iterable[tuple[Any, Any]]) -> Iterator[tuple[_Word, _Vector]]:
        for tree, y in checks:
            steps = list(indexed_graph_steps(tree, codec.fmt, codec.vertices, codec.edges))
            word = tuple((codec.vertices if i >= 0 else codec.edges)[c] for i, c in steps)
            row = self.normalize(word, y)
            yield word, tuple(row[i] for i, _ in steps if i >= 0)


# These two functions are also the standalone solver bodies. They use only
# their arguments and builtins, including when the state dimension is zero.
def _line_scores(
    word: Iterable[Any], left: list[int], right: list[int],
    edges: dict[Any, tuple[_Matrix, _Matrix, _Matrix]], weighted: bool, mod: int,
) -> list[int]:
    def value(poly: tuple[int, ...], x: int) -> int:
        if len(poly) == 1:
            return poly[0]
        y = 0
        for a in reversed(poly):
            y = (y*x+a) % mod
        return y

    def step(state: list[int], matrix: _Matrix, x: int) -> list[int]:
        out = [0]*len(state)
        for i, j, poly in matrix:
            out[j] += state[i]*value(poly, x)
        return [v % mod for v in out]

    letters = list(word)
    prefixes: list[list[int]] = []
    for c in letters:
        prefixes.append(left)
        left = step(left, edges[None if weighted else c][0], c if weighted else 0)
    answer = [0]*len(letters)
    for k in reversed(range(len(letters))):
        c = letters[k]
        x = c if weighted else 0
        _, back, middle = edges[None if weighted else c]
        answer[k] = sum(prefixes[k][i]*right[j]*value(poly, x) for i, j, poly in middle) % mod
        right = step(right, back, x)
    return answer


def _tree_scores(
    steps: Iterable[tuple[int, Any]], leaves: _Leaves, edges: _Joins, final: list[int],
    tokens: bool, mod: int,
) -> list[int]:
    # A state below a join has no mark. The outside vector contracts
    # everything above it, assuming the unique mark is below this join.
    stack: list[int] = []
    states: list[list[int]] = []
    nodes: list[tuple[int, Any, int, int]] = []
    size = 0
    for v, c in steps:
        k = len(states)
        if v >= 0:
            size += 1
            states.append(leaves[c][0])
            nodes.append((v, c, -1, -1))
        elif c in edges and len(stack) >= 2:
            b, a = stack.pop(), stack.pop()
            out = [0]*len(states[a])
            for i, j, h, x in edges[c][0]:
                out[h] += states[a][i]*states[b][j]*x
            states.append([y % mod for y in out])
            nodes.append((v, c, a, b))
        else:
            raise ValueError('invalid postfix tree')
        stack.append(k)
    if len(stack) != 1:
        raise ValueError('invalid postfix tree')
    answer = [0]*(len(nodes) if tokens else size)
    todo = [(stack[0], final)]
    while todo:
        k, outside = todo.pop()
        v, c, a, b = nodes[k]
        if v >= 0:
            answer[k if tokens else v] = sum(x*y for x, y in zip(outside, leaves[c][1])) % mod
            continue
        _, first, second, here = edges[c]
        left, right = [0]*len(final), [0]*len(final)
        for i, j, h, x in first:
            left[i] += x*states[b][j]*outside[h]
        for i, j, h, x in second:
            right[j] += x*states[a][i]*outside[h]
        if tokens:
            answer[k] = sum(x*states[a][i]*states[b][j]*outside[h] for i, j, h, x in here) % mod
        todo.append((a, [y % mod for y in left]))
        todo.append((b, [y % mod for y in right]))
    return answer


@dataclass(frozen=True)
class _Line:
    left: list[int]
    right: list[int]
    edges: dict[Any, tuple[_Matrix, _Matrix, _Matrix]]
    weighted: bool

    @property
    def ranks(self) -> tuple[int, int]:
        return len(self.left), len(self.right)


@dataclass(frozen=True)
class _Tree:
    leaves: _Leaves
    edges: _Joins
    final: list[int]
    tokens: bool
    fmt: TreeFormat = 'postfix'

    @property
    def ranks(self) -> tuple[int, int]:
        return len(next(iter(self.leaves.values()))[0]), len(self.final)


@dataclass(frozen=True)
class ElementFit:
    model: _Line | _Tree
    mod: int
    text: bool
    status: SearchStatus = 'CONJECTURED'
    external_checks: int = 0
    reason: str = 'finite samples agree'

    def graph(self, codec: GraphCodec[Any]) -> 'ElementFit':
        m = self.model
        assert isinstance(m, _Tree)
        tree = _Tree(codec.restore(m.leaves), codec.restore(m.edges), m.final, False, codec.fmt)
        return replace(self, model=tree)

    def evaluate(self, word: Iterable[Any], *, tree_format: TreeFormat | None = None,
                 root: int | None = None, labels: Iterable[Any] | None = None) -> list[int]:
        m = self.model
        if isinstance(m, _Line):
            if tree_format is not None or root is not None or labels is not None:
                raise ValueError('tree options require a tree automaton')
            return _line_scores(word, m.left, m.right, m.edges, m.weighted, self.mod)
        fmt = m.fmt if tree_format is None else tree_format
        check_tree_format(fmt)
        if fmt == 'postfix':
            if root is not None or labels is not None or not m.leaves.keys().isdisjoint(m.edges):
                raise ValueError('postfix requires disjoint symbols and no root or labels')
            steps = _postfix(word, m.leaves)
        else:
            steps = indexed_graph_steps(word, fmt, m.leaves, m.edges, root, labels)
        return _tree_scores(steps, m.leaves, m.edges, m.final, fmt == 'postfix' and m.tokens, self.mod)

    def validate(self, checks: Iterable[tuple[Any, Iterable[int]]]) -> bool:
        return all(self.evaluate(w) == [index(x) % self.mod for x in y] for w, y in checks)

    def checked(self, bound: int | None, external: int, length: int) -> 'ElementFit':
        # With full rank in both spaces, the observed rows and columns
        # are bases, and the queried extensions determine every transition.
        a, b = self.model.ranks
        status: SearchStatus = 'VALIDATED' if external else 'CONJECTURED'
        reason = self.reason
        if bound is not None:
            if max(a, b) > bound:
                status, reason = 'FAILED', 'per-element rank exceeds dimension_bound'
            elif a == b == bound:
                status, reason = 'PROVEN', 'both ranks reach the trusted dimension bound'
            elif isinstance(self.model, _Line):
                # Fix the distinguished letter. On each side the difference
                # has dimension at most the sum of the two dimensions. If a
                # rank reaches the bound, that side's transitions are already
                # determined and shared, so only its basis needs checking.
                left = a if a == bound else bound+a
                right = b if b == bound else bound+b
                if length >= left+right-1:
                    status, reason = 'PROVEN', 'exhausted both sides under the trusted bounds'
        return replace(self, status=status, reason=reason, external_checks=external)

    @property
    def cost(self) -> int:
        return max(sum(map(len, edge)) for edge in self.model.edges.values())

    def report(self) -> str:
        first, second = self.model.ranks
        ranks = f'inside={first} marked={second}' if isinstance(self.model, _Tree) else f'left={first} right={second}'
        return f'per_element {ranks} external checks={self.external_checks}\n{self.reason}'

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        # Both variants are already self-contained. Emit exactly the same
        # two-pass evaluation as the in-memory model, without the learner.
        m = self.model
        source = 'from collections.abc import Iterable\nfrom typing import Any\n'
        if isinstance(m, _Line):
            if m.weighted:
                prelude, word = '', 'map(int, input().split())'
            else:
                prelude, word = word_input(m.edges, self.text)
            return (source + prelude + '_Matrix = list[tuple[int, int, tuple[int, ...]]]\n\n'
                    + getsource(_line_scores) + f'\nedges = {m.edges!r}\n'
                    + f'print(*_line_scores({word}, {m.left!r}, {m.right!r}, edges, {m.weighted}, {self.mod}))\n')
        prelude, word = word_input((*m.leaves, *m.edges), self.text)
        source += ('_Leaves = dict[Any, tuple[list[int], list[int]]]\n'
                   '_Tensor = list[tuple[int, int, int, int]]\n'
                   '_Joins = dict[Any, tuple[_Tensor, _Tensor, _Tensor, _Tensor]]\n\n')
        source += getsource(_tree_scores) + f'\nleaves: _Leaves = {m.leaves!r}\nedges: _Joins = {m.edges!r}\n'
        if m.fmt == 'postfix':
            source += 'from collections.abc import Iterator\n' + prelude
            source += getsource(_postfix) + f'\nsteps = _postfix({word}, leaves)\n'
        else:
            source += 'from ast import literal_eval\n'
            source += graph_input(m.fmt, 'literal_eval(input())', len(m.leaves), len(m.edges) > 1)
            source += '''steps: list[tuple[int, Any]] = []
stack: list[tuple[int, int, Any]] = [(root, -1, None)]
while stack:
    u, parent, edge = stack.pop()
    if u == -1:
        steps.append((-1, edge))
        continue
    steps.append((u, labels[u]))
    for v, op in reversed(graph[u]):
        if v != parent:
            stack.append((-1, u, op))
            stack.append((v, u, op))
'''
        return source + f'print(*_tree_scores(steps, leaves, edges, {m.final!r}, {m.tokens}, {self.mod}))\n'


def _postfix(word: Iterable[Any], leaves: _Leaves) -> Iterator[tuple[int, Any]]:
    vertex = 0
    for c in word:
        if c in leaves:
            yield vertex, c
            vertex += 1
        else:
            yield -1, c


_T = TypeVar('_T')


class _OutsideSpan(Exception):
    pass


class _RankLimit(Exception):
    pass


class _Basis(Generic[_T]):
    """Coordinates of observations on the selected independent input rows."""

    def __init__(self, samples: Iterable[_T], row: Callable[[_T], list[int]], mod: int, limit: int,
                 extend: Callable[[_T], Iterable[_T]] | None = None):
        self.row = row
        self.span = RowSpan(mod)
        self.items: list[_T] = []
        todo = list(samples)
        for item in todo:
            values = row(item)
            if self.span.solve(values) is None:
                if len(self.items) >= limit:
                    raise _RankLimit
                self.span.add(values)
                self.items.append(item)
                if extend:
                    todo.extend(extend(item))

    def coords(self, item: _T) -> list[int]:
        result = self.span.solve(self.row(item))
        if result is None:
            raise _OutsideSpan
        return result


def _matrix(data: Sequence[Sequence[Sequence[int]]]) -> _Matrix:
    return [(i, j, tuple(poly)) for i, row in enumerate(data) for j, poly in enumerate(row) if any(poly)]


def _line_model(
    read: Callable[[_Word], _Vector], symbols: _Word, prefixes: list[_Word] | None, contexts: list[_Word],
    weighted: bool, mod: int, limit: int,
) -> _Line:
    # A prefix is observed only through scores on its right, and a suffix
    # only through scores on its left. Their ranks need not agree.
    def after(p: _Word) -> list[int]:
        return [x for s in contexts for x in read(p+s)[len(p):]]

    def before(s: _Word) -> list[int]:
        return [x for p in contexts for x in read(p+s)[:len(p)]]

    left = _Basis[_Word](prefixes or [()], after, mod, limit,
                         None if prefixes else lambda p: (p+(c,) for c in symbols))
    right = _Basis[_Word](prefixes or [()], before, mod, limit,
                          None if prefixes else lambda s: ((c,)+s for c in symbols))
    forward = [[left.coords(p+(c,)) for p in left.items] for c in symbols]
    backward = [[right.coords((c,)+s) for s in right.items] for c in symbols]
    middle = [[[read(p+(c,)+s)[len(p)] for s in right.items] for p in left.items] for c in symbols]
    edges: dict[Any, tuple[_Matrix, _Matrix, _Matrix]] = {}
    if weighted:
        def interpolate(matrices: list[list[list[int]]]) -> _Matrix:
            return _matrix(interpolate_transitions(symbols, matrices, mod))

        edges[None] = interpolate(forward), interpolate(backward), interpolate(middle)
    else:
        def constant(matrix: list[list[int]]) -> _Matrix:
            return [(i, j, (x,)) for i, row in enumerate(matrix) for j, x in enumerate(row) if x]

        for c, a, b, f in zip(symbols, forward, backward, middle):
            edges[c] = constant(a), constant(b), constant(f)
    return _Line(left.coords(()), right.coords(()), edges, weighted)


def active_elements(
    read: Callable[[_Word], _Vector], symbols: _Word, text: bool, mod: int, opt: WordSearchLimits,
    observed: dict[_Word, _Vector], checks: dict[_Word, _Vector], challenges: Iterable[_Word],
    bound: int | None, can_probe: Callable[[], bool], log: Callable[[str], None],
) -> ElementFit | None:
    # Grow only independent prefixes and suffixes. A counterexample can
    # reveal a previously invisible direction on either side of the mark.
    read(())
    contexts = {(c,): None for c in symbols[:4]}
    tests = iter(challenges)
    while True:
        try:
            model = _line_model(read, symbols, None, list(contexts), False, mod, opt.max_dimension)
        except _RankLimit:
            return None
        fit = ElementFit(model, mod, text).checked(bound, sum(w not in observed for w in checks), 0)
        log(f'active per_element ranks={model.ranks} contexts={len(contexts)}')
        if fit.status == 'FAILED':
            return None
        bad = next((w for w, y in observed.items() if tuple(fit.evaluate(w)) != y), None)
        if bad is None and fit.status != 'PROVEN':
            tested = 0
            for w in tests:
                if w in observed or w in checks:
                    continue
                if not can_probe():
                    if not tested:
                        return None
                    break
                tested += 1
                if tuple(fit.evaluate(w)) != read(w):
                    bad = w
                    break
        if bad is None:
            bad = next((w for w, y in checks.items() if tuple(fit.evaluate(w)) != y), None)
            if bad is None:
                return fit
            if len(bad) > opt.max_length or read(bad) != checks[bad]:
                return None
        previous = len(contexts)
        for i in range(1, len(bad)+1):
            contexts[bad[:i]] = contexts[bad[-i:]] = None
        if len(contexts) == previous:
            return None


def _tensor(rows: Iterable[Iterable[list[int]]]) -> _Tensor:
    return [(i, j, k, x) for i, row in enumerate(rows) for j, col in enumerate(row)
            for k, x in enumerate(col) if x]


def _tree_model(
    samples: dict[_Word, _Vector], leaves: _Word, ops: _Word, layers: list[list[_Word]], budget: int,
    contexts: list[tuple[_Word, _Word, int]], tokens: bool, mod: int, limit: int,
) -> _Tree:
    # For the plain subtree, the distinguished vertex is in the context.
    # For the marked subtree, it is at position i inside the hole.
    def outer(t: _Word) -> list[int]:
        row: list[int] = []
        width = len(samples[t])
        for a, b, offset in contexts:
            scores = samples[a+t+b]
            row.extend(scores[:offset])
            row.extend(scores[offset+width:])
        return row

    def inner(mark: tuple[_Word, int]) -> list[int]:
        t, i = mark
        return [samples[a+t+b][offset+i] for a, b, offset in contexts]

    # The two children can use at most 'budget' joins together. A marked
    # child is only paired with a plain one, so it can use any spare join.
    plain = _Basis(chain.from_iterable(layers[:budget//2+1]), outer, mod, limit)
    largest = max((len(t)//2 for t in plain.items), default=0)
    trees = chain.from_iterable(layers[:budget-largest+1])
    marked = _Basis(((t, i) for t in trees for i in range(len(samples[t]))), inner, mod, limit)
    initial = {c: (plain.coords((c,)), marked.coords(((c,), 0))) for c in leaves}
    edges: _Joins = {}
    for c in ops:
        # Mark in left child, right child or the join itself. No query
        # needs more than one mark, so no marked-marked tensor is needed.
        up = _tensor([plain.coords(a+b+(c,)) for b in plain.items] for a in plain.items)
        left = _tensor([marked.coords((a+b+(c,), i)) for b in plain.items] for a, i in marked.items)
        right = _tensor([marked.coords((a+b+(c,), len(samples[a])+j)) for b, j in marked.items]
                        for a in plain.items)
        here = _tensor([marked.coords((a+b+(c,), len(a)+len(b))) for b in plain.items]
                       for a in plain.items) if tokens else []
        edges[c] = up, left, right, here
    return _Tree(initial, edges, [samples[t][i] for t, i in marked.items], tokens)


def fit_elements(
    trial: Trial, oracle: Callable[[_Word], _Vector], shape: ElementShape, symbols: _Word, ops: _Word,
    text: bool, mod: int, opt: WordSearchLimits,
) -> ElementFit | None:
    # Reserve the last layer for validation. To learn transitions each
    # basis row must be extendible by a letter or a join with a basis tree.
    n = trial.length
    if n < 3:
        return None
    weighted = trial.method == 'weights'
    if weighted:
        symbols = symbols[:trial.degree+1]
    if shape.tree:
        layers = tree_layers(symbols, ops, n, opt.max_cases)
    else:
        layers = [list(product(symbols, repeat=i)) for i in range(n+1)]
    samples = {w: oracle(w) for layer in layers[:-1] for w in layer}
    tokens = bool(shape.tokens)
    max_size = n-3 if shape.tree else (n-2)//2
    for r in reversed(range(max_size+1)):
        model: _Tree | _Line
        try:
            if shape.tree:
                # Replacing the first leaf symbol enumerates each hole once.
                contexts = [(t[:i], t[i+1:], i if tokens else sum(x in symbols for x in t[:i]))
                            for layer in layers[:n-1-r] for t in layer
                            for i, c in enumerate(t) if c == symbols[0]]
                model = _tree_model(samples, symbols, ops, layers, r, contexts, tokens, mod, opt.max_dimension)
            else:
                basis = list(chain.from_iterable(layers[:r+1]))
                tails = list(chain.from_iterable(layers[1:n-1-r]))
                model = _line_model(samples.__getitem__, symbols, basis, tails, weighted, mod, opt.max_dimension)
        except _OutsideSpan:
            continue
        except _RankLimit:
            return None
        fit = ElementFit(model, mod, text)
        if any(tuple(fit.evaluate(w)) != y for w, y in samples.items()):
            continue
        for w in layers[-1]:
            if tuple(fit.evaluate(w)) != oracle(w):
                return replace(fit, status='FAILED', reason=f'holdout mismatch on {w!r}')
        return fit
    return None
