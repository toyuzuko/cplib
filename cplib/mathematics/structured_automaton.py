"""Recover bilinear tree folds, max-plus transitions and polynomial states."""

from collections.abc import Callable, Iterable, Mapping, Sequence
from itertools import product
from typing import Generic, Literal, cast, overload

from cplib.mathematics._alphabet import Symbol, distinct_symbols, tree_layers, tuple_oracle
from cplib.mathematics._row_span import RowSpan
from cplib.mathematics._tree_input import (
    GraphCodec, GraphFormat, GraphTree, TreeFormat, check_tree_format, graph_steps,
)
from cplib.mathematics.convolution import ConvolutionMod, set_convolution_mod
from cplib.mathematics.factorization import PrimeFactor
from cplib.mathematics.polynomial import FormalPowerSeriesMod as FPS
from cplib.mathematics.power_sum import sum_polynomial_powers


def _prime(mod: int | None) -> int:
    if mod is None:
        return FPS.get_prime_mod()
    if mod < 2 or not PrimeFactor.is_prime(mod):
        raise ValueError('expected a prime modulus')
    return mod


class TreeAutomaton(Generic[Symbol]):
    """Fold ordered binary trees with a bilinear tensor for each operation.

    A postfix word uses one hashable symbol per leaf or operation. In `ab*`,
    a is the left child. For rooted trees, start each vertex at a leaf
    and attach its children one at a time with combine.

    Graph formats use leaf symbols as vertex labels and operations as
    edge labels. With multiple vertex types, pass labels in vertex order.
    With multiple edge types use (v, label) in both adjacency rows,
    (u, v, label) in edge lists or (parent, label) in parent arrays
    with (-1, None) at the root. A single type retains the plain format.
    Children follow neighbour order, edge order or increasing vertex number.

    Space Complexity:
        O(b d + m d³) for b leaf types, m operations and dimension d.
    """

    def __init__(self, leaves: Mapping[Symbol, Sequence[int]],
                 tensors: Mapping[Symbol, Sequence[Sequence[Sequence[int]]]],
                 final: Sequence[int], mod: int = 998244353,
                 tree_format: TreeFormat = 'postfix') -> None:
        check_tree_format(tree_format)
        self.tree_format: TreeFormat = tree_format
        d = len(final)
        self._overlap = not leaves.keys().isdisjoint(tensors)
        if (mod < 2 or not leaves or not tensors or (tree_format == 'postfix' and self._overlap)
                or any(len(v) != d for v in leaves.values())):
            raise ValueError('invalid modulus, labels or leaf vectors')
        self.mod = mod
        self.dimension = d
        self.leaves = {c: tuple(x % mod for x in v) for c, v in leaves.items()}
        self.final = tuple(x % mod for x in final)
        self.tensors: dict[Symbol, tuple[tuple[tuple[int, ...], ...], ...]] = {}
        self._edges: dict[Symbol, list[tuple[int, int, int, int]]] = {}
        for c, tensor in tensors.items():
            if len(tensor) != d or any(len(row) != d or any(len(v) != d for v in row)
                                       for row in tensor):
                raise ValueError('expected a cubic transition tensor')
            data = tuple(tuple(tuple(x % mod for x in v) for v in row) for row in tensor)
            self.tensors[c] = data
            self._edges[c] = [(i, j, k, x) for i, row in enumerate(data)
                              for j, v in enumerate(row) for k, x in enumerate(v) if x]

    def combine(self, left: Sequence[int], right: Sequence[int], op: Symbol = '*') -> list[int]:
        """Contract left[i] right[j] with tensor[i][j][k] in O(d + E) time for E nonzeros."""
        if len(left) != self.dimension or len(right) != self.dimension:
            raise ValueError('incompatible state dimension')
        out = [0] * self.dimension
        for i, j, k, x in self._edges[op]:
            out[k] += left[i] * right[j] * x
        return [x % self.mod for x in out]

    def output(self, state: Sequence[int]) -> int:
        """Apply the final vector in O(d) time."""
        if len(state) != self.dimension:
            raise ValueError('incompatible state dimension')
        return sum(x*y for x, y in zip(state, self.final)) % self.mod

    def evaluate(self, tree: Iterable[Symbol] | GraphTree, *, tree_format: TreeFormat | None = None,
                 root: int | None = None, labels: Iterable[Symbol] | None = None) -> int:
        """Evaluate iteratively in O(n (1 + d + E)) time, optionally overriding tree_format.

        Adjacency and edge lists default to root 0. Parent arrays specify their own root.
        Supply vertex labels with labels= or as (tree, labels) in graph formats.
        """
        fmt = self.tree_format if tree_format is None else tree_format
        check_tree_format(fmt)
        if fmt == 'postfix':
            if root is not None or labels is not None:
                raise ValueError('postfix trees already specify the root and labels')
            if self._overlap:
                raise ValueError('postfix trees require disjoint vertex and edge labels')
            steps = ((c in self.leaves, c) for c in cast(Iterable[Symbol], tree))
        else:
            steps = graph_steps(cast(GraphTree, tree), fmt, self.leaves, self.tensors, root, labels)
        stack: list[Sequence[int]] = []
        for vertex, c in steps:
            if vertex:
                stack.append(self.leaves[c])
            elif c in self.tensors and len(stack) >= 2:
                right = stack.pop()
                stack.append(self.combine(stack.pop(), right, c))
            else:
                raise ValueError('invalid postfix tree')
        if len(stack) != 1:
            raise ValueError('invalid postfix tree')
        return self.output(stack[0])


def postfix_tree_layers(
    leaves: Iterable[Symbol], max_nodes: int, *, operations: Iterable[Symbol] = '*',
    max_trees: int = 10000,
) -> list[list[str]] | list[list[tuple[Symbol, ...]]]:
    """Group all labelled postfix trees by number of binary operations, starting with leaves.

    Return strings when both label sets are strings and tuples otherwise.

    Time Complexity:
        O(N (max_nodes+1)) for N trees, also the space bound.
    """
    layers = tree_layers(distinct_symbols(leaves), distinct_symbols(operations), max_nodes, max_trees)
    if isinstance(leaves, str) and isinstance(operations, str):
        return [[''.join(cast(tuple[str, ...], tree)) for tree in layer] for layer in layers]
    return layers


@overload
def find_tree_automaton(
    naive: Callable[[str], int],
    leaves: str = 'x', max_nodes: int | None = None, *,
    operations: str = '*', max_dimension: int = 16, max_trees: int = 10000,
    mod: int | None = None, tree_format: Literal['postfix'] = 'postfix',
) -> TreeAutomaton[str] | None:
    ...


@overload
def find_tree_automaton(
    naive: Callable[[tuple[Symbol, ...]], int],
    leaves: Iterable[Symbol] = 'x', max_nodes: int | None = None, *,
    operations: Iterable[Symbol] = '*', max_dimension: int = 16, max_trees: int = 10000,
    mod: int | None = None, tree_format: Literal['postfix'] = 'postfix',
) -> TreeAutomaton[Symbol] | None:
    ...


@overload
def find_tree_automaton(
    naive: Callable[..., int],
    leaves: Iterable[Symbol] = 'x', max_nodes: int | None = None, *,
    operations: Iterable[Symbol] = '*', max_dimension: int = 16, max_trees: int = 10000,
    mod: int | None = None, tree_format: GraphFormat,
) -> TreeAutomaton[Symbol] | None:
    ...


def find_tree_automaton(
    naive: Callable[..., int],
    leaves: Iterable[Symbol] = 'x', max_nodes: int | None = None, *,
    operations: Iterable[Symbol] = '*', max_dimension: int = 16, max_trees: int = 10000,
    mod: int | None = None, tree_format: TreeFormat = 'postfix',
) -> TreeAutomaton[Symbol] | None:
    """Recover a bilinear fold from all postfix trees with at most max_nodes binary operations.

    With tree_format="postfix", supply disjoint finite sets of hashable
    labels. The oracle receives strings for two string alphabets and tuples
    otherwise. For "adjacency", "edges" or "parent", the oracle receives
    a fresh list numbered in preorder from root 0. Multiple leaves give
    naive(tree, labels), with a string for string leaves and a tuple otherwise.
    Multiple operations label the edges. Vertex and edge labels may overlap.
    Answers must be invariant under renumbering that preserves labels and
    child order. A tree with n vertices uses n-1 operations.

    The default max_nodes is 7. For labelled graph inputs it is reduced
    to fit max_trees. An explicit limit must fit the enumeration budget.

    Probe each subtree in contexts with one hole. Try subtree sizes r and
    context sizes s satisfying 2r+1+s = max_nodes so every basis pair can
    be joined and probed. Return None if no fit replays all observations.
    A matching rank certifies a trusted upper bound on the true dimension.

    Examples:
        >>> model = find_tree_automaton(lambda t: t.count('x'))
        >>> model.dimension, model.evaluate('xx*xx**')
        (2, 4)
        >>> model = find_tree_automaton(len, tree_format='parent')
        >>> model.evaluate([-1, 0, 0]), model.evaluate([(0, 1)], tree_format='edges')
        (3, 2)

    Time Complexity:
        N oracle calls. Per split with R subtrees and C contexts, O((R+m d²) (d+1)
        (C (L+1) + d+1) + N (L+1) (1+d+m d³)) for L = max_nodes and m operations.

    Space Complexity:
        O(N (L+1)² + (d+1) (C+d+1) + m d³) for N enumerated trees.
    """
    p = _prime(mod)
    if tree_format != 'postfix':
        codec = GraphCodec(tree_format, leaves, operations)
        if max_nodes is None:
            max_nodes = codec.default_nodes(7, max_trees)
        graph_fit = find_tree_automaton(codec.oracle(naive), codec.vertices.values(), max_nodes,
                                        operations=codec.edges.values(), mod=p,
                                        max_dimension=max_dimension, max_trees=max_trees)
        if graph_fit is None:
            return None
        return TreeAutomaton(codec.restore(graph_fit.leaves), codec.restore(graph_fit.tensors),
                             graph_fit.final, graph_fit.mod, codec.fmt)
    if max_nodes is None:
        max_nodes = 7
    if max_dimension < 0 or max_nodes < 1:
        raise ValueError('invalid dimension or tree size limit')
    leaf_symbols = distinct_symbols(leaves)
    op_symbols = distinct_symbols(operations)
    text = isinstance(leaves, str) and isinstance(operations, str)
    oracle: Callable[[tuple[Symbol, ...]], int] = tuple_oracle(naive, text)
    layers = tree_layers(leaf_symbols, op_symbols, max_nodes, max_trees)
    values = {t: oracle(t) % p for layer in layers for t in layer}
    for r in sorted(range((max_nodes+1)//2), key=lambda i: abs(3*i+1-max_nodes)):
        # Replacing the first leaf type at every possible position enumerates
        # each one-hole context exactly once, including the bare hole.
        contexts = [(t[:i], t[i+1:]) for layer in layers[:max_nodes-2*r]
                    for t in layer for i, c in enumerate(t) if c == leaf_symbols[0]]

        def row(tree: tuple[Symbol, ...]) -> list[int]:
            return [values[a+tree+b] for a, b in contexts]

        basis: list[tuple[Symbol, ...]] = []
        span = RowSpan(p)
        for layer in layers[:r+1]:
            for tree in layer:
                sample = row(tree)
                if span.solve(sample) is None:
                    if len(basis) == max_dimension:
                        return None
                    basis.append(tree)
                    span.add(sample)

        def coords(tree: tuple[Symbol, ...]) -> list[int]:
            result = span.solve(row(tree))
            if result is None:
                raise ArithmeticError
            return result

        try:
            initial = {c: coords((c,)) for c in leaf_symbols}
            tensors = {c: [[coords(a+b+(c,)) for b in basis] for a in basis] for c in op_symbols}
        except ArithmeticError:
            continue
        model = TreeAutomaton(initial, tensors, [values[t] for t in basis], p, tree_format)
        if all(model.evaluate(t, tree_format='postfix') == y for t, y in values.items()):
            return model
    return None


def _word_layers(alphabet: tuple[Symbol, ...], length: int, dimension: int,
                 cap: int) -> list[list[tuple[Symbol, ...]]]:
    if length < 1 or dimension < 1:
        raise ValueError('invalid alphabet, length or dimension')
    total = 1
    for _ in range(length):
        total = total * len(alphabet) + 1
        if total > cap:
            raise ValueError('word enumeration exceeds max_words')
    return [list(product(alphabet, repeat=i)) for i in range(length+1)]


_Score = int | None


class MaxPlusAutomaton(Generic[Symbol]):
    """Maximize the sum of integer path weights, with None for unreachable states.

    Space Complexity:
        O(b d²) for b letters and dimension d.
    """

    def __init__(self, initial: Sequence[int | None], matrices: Mapping[Symbol, Sequence[Sequence[int | None]]],
                 final: Sequence[int | None]) -> None:
        d = len(initial)
        if not matrices or not d or len(final) != d:
            raise ValueError('expected matching nonempty vectors and a nonempty alphabet')
        self.dimension = d
        self.initial = tuple(initial)
        self.final = tuple(final)
        self.identity = tuple(tuple(0 if i == j else None for j in range(d)) for i in range(d))
        self.matrices: dict[Symbol, tuple[tuple[int | None, ...], ...]] = {}
        self._edges: dict[Symbol, list[tuple[int, int, int]]] = {}
        for c, matrix in matrices.items():
            if len(matrix) != d or any(len(row) != d for row in matrix):
                raise ValueError('expected square matrices')
            self.matrices[c] = tuple(tuple(row) for row in matrix)
            self._edges[c] = [(i, j, x) for i, row in enumerate(matrix)
                              for j, x in enumerate(row) if x is not None]

    def compose(self, left: tuple[tuple[_Score, ...], ...],
                right: tuple[tuple[_Score, ...], ...]) -> tuple[tuple[_Score, ...], ...]:
        """Compose max-plus transitions in reading order in O(d³) time."""
        d = self.dimension
        if len(left) != d or len(right) != d:
            raise ValueError('incompatible matrix dimensions')
        rows: list[tuple[_Score, ...]] = []
        for row in left:
            out: list[_Score] = [None]*d
            for k, x in enumerate(row):
                if x is not None:
                    for j, y in enumerate(right[k]):
                        best = out[j]
                        if y is not None and (best is None or x+y > best):
                            out[j] = x+y
            rows.append(tuple(out))
        return tuple(rows)

    def evaluate_product(self, matrix: Sequence[Sequence[_Score]]) -> _Score:
        """Apply boundary scores to a transition product in O(d²) time."""
        if len(matrix) != self.dimension:
            raise ValueError('incompatible matrix dimensions')
        return max((x+y for x, row in zip(self.initial, matrix)
                    if x is not None and (y := self.output(row)) is not None), default=None)

    def step(self, state: Sequence[int | None], c: Symbol) -> list[int | None]:
        """Advance a state in O(d + E) time for E finite transitions."""
        if len(state) != self.dimension:
            raise ValueError('incompatible state dimension')
        nxt: list[int | None] = [None] * self.dimension
        for i, j, cost in self._edges[c]:
            x, y = state[i], nxt[j]
            if x is not None and (y is None or x + cost > y):
                nxt[j] = x + cost
        return nxt

    def evaluate(self, word: Iterable[Symbol]) -> int | None:
        """Return the best accepting score in O(d + len(word) (d + E)) time."""
        state: Sequence[int | None] = self.initial
        for c in word:
            state = self.step(state, c)
        return self.output(state)

    def output(self, state: Sequence[int | None]) -> int | None:
        """Apply final scores in O(d) time, returning None if unreachable."""
        if len(state) != self.dimension:
            raise ValueError('incompatible state dimension')
        return max((x+y for x, y in zip(state, self.final)
                    if x is not None and y is not None), default=None)


def _max_plus_solve(rows: list[list[_Score]], target: list[_Score]) -> list[_Score] | None:
    # Largest safe shift for each generator, then check that the envelope
    # attains every target. An all-infinite row never contributes.
    result: list[_Score] = []
    best: list[_Score] = [None] * len(target)
    for row in rows:
        shift = None
        for x, y in zip(row, target):
            if x is not None:
                if y is None:
                    shift = None
                    break
                if shift is None or y - x < shift:
                    shift = y - x
        result.append(shift)
        if shift is not None:
            for j, x in enumerate(row):
                prev = best[j]
                if x is not None and (prev is None or x + shift > prev):
                    best[j] = x + shift
    return result if best == target else None


def _prune_max_plus(
    matrices: dict[Symbol, list[list[_Score]]], final: list[_Score], values: dict[tuple[Symbol, ...], _Score],
) -> MaxPlusAutomaton[Symbol] | None:
    # A greatest feasible shift can introduce spurious paths on longer
    # inputs. Remove dispensable edges, preferring to retain self-loops.
    d = len(final)
    initial: list[_Score] = [0] + [None] * (d-1)

    def covers(*, exact: bool = False) -> bool:
        machine = MaxPlusAutomaton(initial, matrices, final)
        states: dict[tuple[Symbol, ...], list[_Score]] = {(): initial}
        for word, target in values.items():
            if word:
                state = machine.step(states[word[:-1]], word[-1])
                states[word] = state
            else:
                state = initial
            score = machine.output(state)
            if exact and score != target:
                return False
            if target is not None and (score is None or score < target):
                return False
        return True

    if not covers():
        return None
    edges = [(i == j, -i, j, c) for c, mat in matrices.items()
             for i, row in enumerate(mat) for j, x in enumerate(row) if x is not None]
    for _, neg_i, j, c in sorted(edges, key=lambda edge: edge[:3]):
        row = matrices[c][-neg_i]
        old, row[j] = row[j], None
        if not covers():
            row[j] = old
    return MaxPlusAutomaton(initial, matrices, final) if covers(exact=True) else None


@overload
def find_max_plus_automaton(
    naive: Callable[[str], int | None],
    alphabet: str, max_length: int = 5, *,
    max_dimension: int = 16, max_words: int = 10000,
) -> MaxPlusAutomaton[str] | None:
    ...


@overload
def find_max_plus_automaton(
    naive: Callable[[tuple[Symbol, ...]], int | None],
    alphabet: Iterable[Symbol], max_length: int = 5, *,
    max_dimension: int = 16, max_words: int = 10000,
) -> MaxPlusAutomaton[Symbol] | None:
    ...


def find_max_plus_automaton(
    naive: Callable[[str], int | None] | Callable[[tuple[Symbol, ...]], int | None],
    alphabet: Iterable[Symbol], max_length: int = 5, *,
    max_dimension: int = 16, max_words: int = 10000,
) -> MaxPlusAutomaton[Symbol] | None:
    """Fit a max-plus automaton to short words, using None for minus infinity.

    A string alphabet gives the oracle strings. Other finite iterables
    of hashable symbols give tuples, with duplicate symbols removed.

    Keep prefix rows that cannot be generated by maxima of shifted
    previous rows. This bounded search may miss a smaller representation.
    Remove edges greedily while preserving every sample. Longer words
    can still disagree. Negate finite costs for minimization.

    Examples:
        >>> model = find_max_plus_automaton(lambda s: s.count('a') - len(s), 'ab')
        >>> model.evaluate('abba')
        -2

    Time Complexity:
        N oracle calls and O(L N b d² (L+d²)) for N words through length L,
        b letters and at most d generators.

    Space Complexity:
        O(N (L+d+1) + b d²).
    """
    oracle = tuple_oracle(naive, isinstance(alphabet, str))
    alphabet = distinct_symbols(alphabet)
    layers = _word_layers(alphabet, max_length, max_dimension, max_words)
    values = {w: oracle(w) for layer in layers for w in layer}
    for r in range(max_length):
        suffixes = [w for layer in layers[:max_length-r] for w in layer]

        def row(prefix: tuple[Symbol, ...]) -> list[_Score]:
            return [values[prefix+s] for s in suffixes]

        basis: list[tuple[Symbol, ...]] = [()]
        rows = [row(())]
        for layer in layers[1:r+1]:
            for word in layer:
                v = row(word)
                if _max_plus_solve(rows, v) is None:
                    basis.append(word)
                    rows.append(v)
                    # An extreme row may make earlier generators redundant.
                    for i in range(len(rows)-2, 0, -1):
                        if _max_plus_solve(rows[:i]+rows[i+1:], rows[i]) is not None:
                            del rows[i], basis[i]
                    if len(rows) > max_dimension:
                        break
            if len(rows) > max_dimension:
                break
        if len(rows) > max_dimension:
            continue
        matrices: dict[Symbol, list[list[_Score]]] = {}
        for c in alphabet:
            matrix: list[list[_Score]] = []
            for w in basis:
                weights = _max_plus_solve(rows, row(w+(c,)))
                if weights is None:
                    break
                matrix.append(weights)
            if len(matrix) < len(rows):
                break
            matrices[c] = matrix
        else:
            model = _prune_max_plus(matrices, [v[0] for v in rows], values)
            if model is not None:
                return model
    return None


def _poly(values: Sequence[int], mod: int) -> list[int]:
    a = [x % mod for x in values]
    while a and not a[-1]:
        a.pop()
    return a


_PolyMatrix = list[list[FPS]]
_CoefficientMatrix = tuple[tuple[tuple[int, ...], ...], ...]


class FPSAutomaton(Generic[Symbol]):
    """Multiply polynomial letter matrices in order, starting from the first unit vector.

    The final vector also consists of polynomials. Coefficients use ascending
    order. The empty list denotes zero. Evaluation restores both global moduli.

    Space Complexity:
        O(b d² (h+1)) for b letters, d states and maximum stored degree h.
    """

    def __init__(self, matrices: Mapping[Symbol, Sequence[Sequence[Sequence[int]]]],
                 final: Sequence[Sequence[int]], mod: int = 998244353) -> None:
        self.mod = _prime(mod)
        d = self.dimension = len(final)
        if not d or not matrices:
            raise ValueError('expected nonempty states and alphabet')
        self.final = tuple(tuple(_poly(v, mod)) for v in final)
        self.matrices: dict[Symbol, _CoefficientMatrix] = {}
        for c, matrix in matrices.items():
            if len(matrix) != d or any(len(row) != d for row in matrix):
                raise ValueError('expected square polynomial matrices')
            self.matrices[c] = tuple(tuple(tuple(_poly(v, mod)) for v in row) for row in matrix)

    def _transition(self, symbol: Symbol) -> _CoefficientMatrix:
        return self.matrices[symbol]

    def factors(self, symbols: Iterable[Symbol]) -> list[list[int]]:
        """Extract transition factors of a one-state model in the given order.

        The output on a word is the product of these factors times the
        empty-word output. Weighted symbols may use new interpolation points.

        Time Complexity:
            One transition lookup and coefficient copy per symbol.
        """
        if self.dimension != 1:
            raise ValueError('scalar factors require one state')
        return [list(self._transition(c)[0][0]) for c in symbols]

    def sum_products(
        self, symbols: Iterable[Symbol], terms: Iterable[tuple[int, Sequence[int]]], *,
        precision: int | None = None,
    ) -> list[int]:
        """Sum scaled one-state outputs for words given by symbol counts.

        Each term pairs a scale with one multiplicity per supplied symbol.
        The final polynomial is included once per word. See sum_polynomial_powers
        for precision, ordering and complexity.

        Examples:
            >>> model = FPSAutomaton({'a': [[[1, 1]]], 'b': [[[0, 1]]]}, [[2]])
            >>> model.sum_products('ab', [(1, [2, 0]), (3, [0, 1])])
            [2, 10, 2]
        """
        bases = self.factors(symbols)
        fps, ntt = FPS.get_mod(), ConvolutionMod.get_mod()
        try:
            FPS.set_mod(self.mod)
            total = sum_polynomial_powers(bases, terms, precision=precision)
            if self.final[0] == (1,):
                return total
            return _poly((FPS(total)*FPS(self.final[0][:precision])).coef[:precision], self.mod)
        finally:
            FPS.set_mod(fps)
            set_convolution_mod(ntt)

    def evaluate(self, word: Iterable[Symbol], *, precision: int | None = None) -> list[int]:
        """Return trimmed coefficients, optionally modulo x**precision, by divide and conquer.

        Time Complexity:
            O(d³ M((n+1)(h+1)) log(n+2)) for length n and multiplication cost M.
        """
        return self.evaluate_repeated(word, 1, precision=precision)

    def evaluate_repeated(self, word: Iterable[Symbol], count: int, *, precision: int | None = None) -> list[int]:
        """Power a block of polynomial transitions, optionally retaining only low degrees.

        Time Complexity:
            One block product and O(d³ log(count+1)) polynomial multiplications
            up to the requested precision or the full product length.
        """
        if count < 0 or (precision is not None and precision < 0):
            raise ValueError('negative repetition count or precision')
        if not count:
            return _poly(self.final[0][:precision], self.mod)
        symbols = word if isinstance(word, Sequence) else tuple(word)
        if not symbols:
            return _poly(self.final[0][:precision], self.mod)

        def multiply(a: _PolyMatrix, b: _PolyMatrix) -> _PolyMatrix:
            out: _PolyMatrix = []
            for row in a:
                result: list[FPS] = []
                for col in zip(*b):
                    value = FPS([])
                    for x, y in zip(row, col):
                        if len(x) and len(y):
                            value = value + x*y
                    result.append(FPS(value.coef[:precision]).trimmed())
                out.append(result)
            return out

        def block(l: int, r: int) -> _PolyMatrix:
            if l+1 == r:
                return [[FPS(v[:precision]) for v in row] for row in self._transition(symbols[l])]
            mid = (l+r)//2
            return multiply(block(l, mid), block(mid, r))

        fps, ntt = FPS.get_mod(), ConvolutionMod.get_mod()
        try:
            FPS.set_mod(self.mod)
            power = block(0, len(symbols))
            result = [[FPS(v[:precision])] for v in self.final]
            while count:
                if count & 1:
                    result = multiply(power, result)
                count >>= 1
                if count:
                    power = multiply(power, power)
            return result[0][0].coef
        finally:
            FPS.set_mod(fps)
            set_convolution_mod(ntt)


@overload
def find_fps_automaton(
    naive: Callable[[str], Sequence[int]],
    alphabet: str, max_length: int = 5, *,
    max_degree: int = 1, max_dimension: int = 8, max_words: int = 10000,
    mod: int | None = None,
) -> FPSAutomaton[str] | None:
    ...


@overload
def find_fps_automaton(
    naive: Callable[[tuple[Symbol, ...]], Sequence[int]],
    alphabet: Iterable[Symbol], max_length: int = 5, *,
    max_degree: int = 1, max_dimension: int = 8, max_words: int = 10000,
    mod: int | None = None,
) -> FPSAutomaton[Symbol] | None:
    ...


def find_fps_automaton(
    naive: Callable[[str], Sequence[int]] | Callable[[tuple[Symbol, ...]], Sequence[int]],
    alphabet: Iterable[Symbol], max_length: int = 5, *,
    max_degree: int = 1, max_dimension: int = 8, max_words: int = 10000,
    mod: int | None = None,
) -> FPSAutomaton[Symbol] | None:
    """Fit polynomial transitions from complete coefficient lists for short words.

    A string alphabet gives the oracle strings. Other finite iterables
    of hashable symbols give tuples, with duplicate symbols removed.

    For each prefix p, flatten the polynomials f(pq) over suffixes q.
    Solve for transitions in the span of x**j f(pq) for 0 <= j <= max_degree.
    This also works when constant terms vanish. Missing high coefficients
    are assumed zero. Return None if no prefix basis replays every sample.

    Examples:
        >>> from math import comb
        >>> model = find_fps_automaton(lambda w: [comb(len(w), i) for i in range(len(w)+1)], 'a')
        >>> model.evaluate_repeated('a', 100, precision=3)
        [1, 100, 4950]

    Time Complexity:
        N oracle calls. Per split with R prefixes, C suffixes and b letters,
        O((R+b d) D (C K + D)) plus replay, where D = d (max_degree+1)
        for d states and K = maximum sample length in coefficients plus max_degree.

    Space Complexity:
        O(N (max_length+K) + D (C K + D + b d)) plus evaluation workspace.
    """
    p = _prime(mod)
    if max_degree < 0:
        raise ValueError('negative transition degree')
    oracle = tuple_oracle(naive, isinstance(alphabet, str))
    alphabet = distinct_symbols(alphabet)
    layers = _word_layers(alphabet, max_length, max_dimension, max_words)
    values = {w: _poly(oracle(w), p) for layer in layers for w in layer}
    width = max(map(len, values.values())) + max_degree
    stride = max_degree + 1
    for r in range(max_length):
        suffixes = [w for layer in layers[:max_length-r] for w in layer]

        def row(prefix: tuple[Symbol, ...], shift: int = 0) -> list[int]:
            result: list[int] = []
            for s in suffixes:
                v = values[prefix+s]
                result.extend([0]*shift + v + [0]*(width-shift-len(v)))
            return result

        span = RowSpan(p)
        basis: list[tuple[Symbol, ...]] = []
        for layer in layers[:r+1]:
            for word in layer:
                if not basis or span.solve(row(word)) is None:
                    basis.append(word)
                    if len(basis) > max_dimension:
                        break
                    for j in range(stride):
                        span.add(row(word, j))
            if len(basis) > max_dimension:
                break
        if len(basis) > max_dimension:
            continue
        matrices: dict[Symbol, list[list[list[int]]]] = {}
        for c in alphabet:
            matrix: list[list[list[int]]] = []
            for w in basis:
                coeff = span.solve(row(w+(c,)))
                if coeff is None:
                    break
                matrix.append([coeff[i:i+stride] for i in range(0, len(coeff), stride)])
            if len(matrix) < len(basis):
                break
            matrices[c] = matrix
        else:
            model = FPSAutomaton(matrices, [values[w] for w in basis], p)
            if all(model.evaluate(w) == y for w, y in values.items()):
                return model
    return None


class WeightedFPSAutomaton(FPSAutomaton[tuple[Symbol, int]]):
    """Evaluate polynomial matrices whose entries also depend on an integer weight.

    Each key (symbol, weight) specifies a sampled transition. For each symbol
    interpolate every coefficient at the requested weight over the stored field.
    The input word consists of (symbol, weight) pairs, including for string labels.

    Space Complexity:
        O(b d² (h+1)) for b sampled pairs, dimension d and FPS degree h.
    """

    def __init__(self, matrices: Mapping[tuple[Symbol, int], Sequence[Sequence[Sequence[int]]]],
                 final: Sequence[Sequence[int]], mod: int = 998244353) -> None:
        super().__init__(matrices, final, mod)
        self._nodes: dict[Symbol, list[int]] = {}
        self._inverse: dict[tuple[Symbol, int], int] = {}
        for c, x in self.matrices:
            self._nodes.setdefault(c, []).append(x)
        for c, xs in self._nodes.items():
            for x in xs:
                den = 1
                for y in xs:
                    if x != y:
                        den = den * (x-y) % mod
                if not den:
                    raise ValueError('duplicate weights modulo the prime')
                self._inverse[c, x] = pow(den, -1, mod)

    def _transition(self, symbol: tuple[Symbol, int]) -> _CoefficientMatrix:
        if symbol in self.matrices:
            return self.matrices[symbol]
        c, w = symbol
        if c not in self._nodes:
            raise ValueError('unknown weighted symbol')
        xs = self._nodes[c]
        p = self.mod
        # Lagrange coefficients via prefix and suffix products, including
        # weights congruent to a node. Keep only the training grid cached.
        left = [1]
        for x in xs:
            left.append(left[-1] * (w-x) % p)
        right = 1
        out: list[list[list[int]]] = [[[] for _ in self.final] for _ in self.final]
        for k in reversed(range(len(xs))):
            x = xs[k]
            scale = left[k] * right % p * self._inverse[c, x] % p
            right = right * (w-x) % p
            for row, sample in zip(out, self.matrices[c, x]):
                for dest, src in zip(row, sample):
                    if len(dest) < len(src):
                        dest.extend([0] * (len(src)-len(dest)))
                    for i, v in enumerate(src):
                        dest[i] += v * scale
        return tuple(tuple(tuple(_poly(v, p)) for v in row) for row in out)


def find_weighted_fps_automaton(
    naive: Callable[[tuple[tuple[Symbol, int], ...]], Sequence[int]],
    alphabet: Iterable[Symbol], weight_degree: int = 1, max_length: int = 4, *,
    nodes: Sequence[int] | None = None, max_degree: int = 1, max_dimension: int = 8,
    max_words: int = 10000, mod: int | None = None,
    checks: Iterable[tuple[Iterable[tuple[Symbol, int]], Sequence[int]]] = (),
) -> WeightedFPSAutomaton[Symbol] | None:
    """Fit FPS transitions polynomial in the weight attached to each symbol.

    Use weight_degree+1 distinct nodes modulo the prime, by default starting
    at zero. max_degree bounds the FPS degree of each transition. Fit all
    sampled pairs in one basis. Include checks at other weights to test
    the interpolation assumption. A mismatch or a failed fit returns None.

    Examples:
        >>> def naive(word):
        ...     from math import prod
        ...     return [0]*len(word) + [prod(w for _, w in word)]
        >>> model = find_weighted_fps_automaton(naive, 'a')
        >>> model.evaluate([('a', 3), ('a', 7)])
        [0, 0, 21]

    Time Complexity:
        One find_fps_automaton call over the product alphabet plus O(b t²)
        for b symbols and t nodes, and the cost of checks. Each new weight
        adds O(t d² (max_degree+1)) work to evaluation at dimension d.

    Space Complexity:
        FPS inference workspace on b t symbols plus the returned model.
    """
    p = _prime(mod)
    symbols = distinct_symbols(alphabet)
    size = weight_degree + 1
    if not 1 <= size <= p or max_length < 1:
        raise ValueError('invalid weight degree or length')
    if len(symbols)*size >= max_words:
        raise ValueError('word enumeration exceeds max_words')
    xs = tuple(range(size)) if nodes is None else tuple(nodes)
    if len(xs) != size or len({x % p for x in xs}) != size:
        raise ValueError('expected weight_degree+1 distinct nodes modulo the prime')
    grid = tuple(product(symbols, xs))
    fit = find_fps_automaton(naive, grid, max_length, max_degree=max_degree,
                             max_dimension=max_dimension, max_words=max_words, mod=p)
    if fit is None:
        return None
    model = WeightedFPSAutomaton(fit.matrices, fit.final, p)
    if any(model.evaluate(w) != _poly(y, p) for w, y in checks):
        return None
    return model
