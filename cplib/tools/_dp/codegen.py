"""Input expressions and standalone source expansion for fitted models."""

from ast import literal_eval
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from typing import Any, Literal

from cplib.mathematics import MaxPlusAutomaton, PolynomialTransition, TreeAutomaton, WeightedAutomaton
from cplib.mathematics._alphabet import Symbol
from cplib.tools._dp.choices import choice_edges, choice_steps
from cplib.tools._dp.digits import exclusive_mask

WordOperation = Literal['evaluate', 'sum_choices', 'sum_subsequences', 'sum_substrings']


def word_input(symbols: Iterable[Symbol], text: bool) -> tuple[str, str]:
    # Return optional setup code and the expression for a single input word.
    if text:
        return '', 'input()'
    keys = tuple(symbols)
    if all(type(c) is int for c in keys):
        return '', 'map(int, input().split())'
    try:
        if literal_eval(repr(keys)) != keys:
            raise ValueError
    except (SyntaxError, ValueError) as exc:
        raise ValueError('code generation requires literal symbols') from exc
    return 'from ast import literal_eval\n', "literal_eval(input() or '[]')"


def automaton_source(machine: WeightedAutomaton[Symbol], digits: bool, text: bool = True) -> str:
    prelude, word = word_input(machine.matrices, text)
    expr = 'evaluate_index(int(input()))' if digits else f'evaluate({word})'
    return (prelude + 'from cplib.mathematics import WeightedAutomaton\n\n'
            f'machine = WeightedAutomaton({machine.initial!r}, {machine.matrices!r}, '
            f'{machine.final!r}, {machine.mod})\nprint(machine.{expr})\n')


def compact_word_source(
    machine: WeightedAutomaton[Any], text: bool, outputs: Sequence[tuple[int, ...]],
    operation: WordOperation, choices: Mapping[Any, Iterable[Any]] | None,
    *, input_spec: tuple[str, str] | None = None, range_mask: int | None = None,
) -> str:
    """Emit a sparse row-vector DP without importing the learner or the automaton."""
    if operation not in ('evaluate', 'sum_choices', 'sum_subsequences', 'sum_substrings'):
        raise ValueError('unsupported word operation')
    if choices is not None and operation != 'sum_choices':
        raise ValueError('choices requires operation="sum_choices"')
    mod = machine.mod

    def edges(symbols: Iterable[Any]) -> list[tuple[int, int, int]]:
        weights: dict[tuple[int, int], int] = {}
        for c in symbols:
            if c not in machine.matrices:
                raise ValueError(f'unknown choice {c!r}')
            for i, row in enumerate(machine.matrices[c]):
                for j, x in enumerate(row):
                    if x:
                        weights[i, j] = (weights.get((i, j), 0) + x) % mod
        # Use small signed representatives, especially -1 instead of mod-1.
        return [(i, j, x if x <= mod//2 else x-mod) for (i, j), x in weights.items() if x]

    transitions = {c: edges((c,)) for c in machine.matrices}
    if choices is not None:
        # Sum the original matrices once, even for overlapping replacement keys.
        for key, row in choices.items():
            if text and (not isinstance(key, str) or len(key) != 1):
                raise ValueError('text replacement keys must be single characters')
            transitions[key] = edges(row)
    prelude, word = input_spec or word_input(transitions, text)
    rows = operation == 'sum_choices' and choices is None
    if rows:
        prelude, word = 'from ast import literal_eval\n', 'literal_eval(input())'
    source = prelude + f'mod = {mod}\ninitial = {machine.initial!r}\n'
    source += f'final = {outputs[0]!r}\n' if len(outputs) == 1 else f'outputs = {tuple(outputs)!r}\n'
    key_type = 'tuple[int, ...]' if range_mask is not None else 'object'
    source += f'edges: dict[{key_type}, list[tuple[int, int, int]]] = {{\n'
    source += ''.join(f'    {c!r}: {row!r},\n' for c, row in transitions.items())
    source += '}\n\n'
    if range_mask is not None:
        source += _digit_ranges(range_mask)
    else:
        source += _word_loop(word, rows, operation, machine.dimension)
        if operation == 'sum_substrings':
            return source
    if len(outputs) == 1:
        return source + 'print(sum(x * y for x, y in zip(state, final)) % mod)\n'
    return source + 'print(*(sum(x * y for x, y in zip(state, col)) % mod for col in outputs))\n'


def _word_loop(word: str, rows: bool, operation: WordOperation, dimension: int) -> str:
    intervals = operation == 'sum_substrings'
    start = f'[0] * {dimension}' if intervals else 'initial'
    keep = 'list(state)' if operation == 'sum_subsequences' else f'[0] * {dimension}'
    value = '(state[i] + initial[i])' if intervals else 'state[i]'
    source = f'state = {start}\n'
    if intervals:
        source += 'total = 0\n'
    source += f'for {"row" if rows else "c"} in {word}:\n    nxt = {keep}\n'
    if rows:
        source += '    for c in row:\n'
    indent = '        ' if rows else '    '
    source += (f'{indent}for i, j, weight in edges[c]:\n'
               f'{indent}    nxt[j] += {value} * weight\n'
               '    state = [x % mod for x in nxt]\n')
    if intervals:
        source += ('    total += sum(x * y for x, y in zip(state, final))\n'
                   'print(total % mod)\n')
    return source


def export_dp_source(source: str, standalone: bool) -> str:
    if not standalone:
        return source
    expander = Path(__file__).resolve().parents[3] / 'expander.sh'
    with TemporaryDirectory() as directory:
        main = Path(directory) / 'main.py'
        main.write_text(source, encoding='utf-8')
        return subprocess.run([str(expander), str(main), '-'], check=True,
                              stdout=subprocess.PIPE, text=True).stdout


def compact_digits_source(
    machine: WeightedAutomaton[Any], outputs: Sequence[tuple[int, ...]], base: int, arity: int,
    ranges: bool, inclusive: bool | Sequence[bool],
) -> str:
    mask = exclusive_mask(inclusive, arity) if ranges else None
    if base == 10:
        prelude = "rows = [list(map(int, s.lstrip('0'))) for s in input().split()]\n"
    else:
        prelude = f'''rows: list[list[int]] = []
for x in map(int, input().split()):
    if x < 0:
        raise ValueError('negative input')
    row: list[int] = []
    while x:
        x, digit = divmod(x, {base})
        row.append(digit)
    rows.append(row[::-1])
'''
    prelude += f'''if len(rows) != {arity * (2 if ranges else 1)}:
    raise ValueError('wrong input length')
width = max(map(len, rows))
rows = [[0] * (width - len(row)) + row for row in rows]
'''
    return compact_word_source(machine, False, outputs, 'evaluate', None,
                               input_spec=(prelude, 'zip(*rows)'), range_mask=mask)


def _digit_ranges(exclusive: int) -> str:
    # Interleaved lower/upper endpoints. Matching an open endpoint is
    # rejected after the last digit, without incrementing a long string.
    return f'''if any(l > r for l, r in zip(rows[::2], rows[1::2])):
    raise ValueError('expected L <= R')
full = (1 << (len(rows) // 2)) - 1
dp: dict[tuple[int, int], list[int]] = {{(full, full): list(initial)}}
for limits in zip(*rows):
    nxt: dict[tuple[int, int], list[int]] = {{}}
    for digits, transitions in edges.items():
        lt = gt = eq_l = eq_r = 0
        for i, x in enumerate(digits):
            l, r = limits[2 * i], limits[2 * i + 1]
            lt |= (x < l) << i
            gt |= (x > r) << i
            eq_l |= (x == l) << i
            eq_r |= (x == r) << i
        for (a, b), row in dp.items():
            if a & lt or b & gt:
                continue
            out = nxt.setdefault((a & eq_l, b & eq_r), [0] * len(initial))
            for i, j, w in transitions:
                out[j] += row[i] * w
    dp = {{key: [x % mod for x in row] for key, row in nxt.items()}}
state = [0] * len(initial)
for (_, b), row in dp.items():
    if not b & {exclusive}:
        for i, x in enumerate(row):
            state[i] += x
'''


def compact_weights_source(model: PolynomialTransition) -> str:
    edges = [(i, j, poly) for i, row in enumerate(model.coefficients)
             for j, poly in enumerate(row) if any(poly)]
    return f'''mod = {model.mod}
state = {model.initial!r}
edges = {edges!r}
final = {model.final!r}
for x in map(int, input().split()):
    x %= mod
    nxt = [0] * len(state)
    for i, j, poly in edges:
        value = 0
        for c in reversed(poly):
            value = (value * x + c) % mod
        nxt[j] += state[i] * value
    state = [v % mod for v in nxt]
print(sum(x * y for x, y in zip(state, final)) % mod)
'''


def compact_scores_source(model: MaxPlusAutomaton[Any], prelude: str, word: str, minimize: bool) -> str:
    edges = choice_edges(model)
    return prelude + f'''state: list[int | None] = {list(model.initial)!r}
edges = {edges!r}
final: list[int | None] = {list(model.final)!r}
for c in {word}:
    nxt: list[int | None] = [None] * len(state)
    for i, j, w in edges[c]:
        value, old = state[i], nxt[j]
        if value is not None:
            score = value + w
            if old is None or score > old:
                nxt[j] = score
    state = nxt
best = max((x + y for x, y in zip(state, final) if x is not None and y is not None), default=None)
print({"None if best is None else -best" if minimize else "best"})
'''


def compact_choices_source(
    model: MaxPlusAutomaton[Any], minimize: bool, steps: Mapping[Any, int] | None = None,
) -> str:
    edges = choice_edges(model)
    jumps = choice_steps(steps)
    word_input(edges, False)  # Verify that the action labels are literals.
    if jumps is not None:
        word_input(jumps, False)
    width = max(jumps.values(), default=1) if jumps is not None else 1
    setup = '' if jumps is None else f'steps: dict[object, int] = {jumps!r}\n'
    return f'''from ast import literal_eval
history: list[list[int | None]] = [{list(model.initial)!r}]
edges: dict[object, list[tuple[int, int, int]]] = {edges!r}
final: list[int | None] = {list(model.final)!r}
{setup}width = {width}
pos = 0
rows: list[dict[object, int] | list[int]] = literal_eval(input())
for pos, row in enumerate(rows, 1):
    nxt: list[int | None] = [None] * len(final)
    for c, score in (row.items() if isinstance(row, dict) else zip(edges, row, strict=True)):
        d = {"1" if jumps is None else "steps[c]"}
        if d > pos:
            continue
        prev = history[(pos - d) % width]
        for i, j, w in edges[c]:
            value, old = prev[i], nxt[j]
            if value is not None:
                x = value + w {"-" if minimize else "+"} score
                if old is None or x > old:
                    nxt[j] = x
    if pos < width:
        history.append(nxt)
    else:
        history[pos % width] = nxt
last = history[pos % width]
best = max((x + y for x, y in zip(last, final) if x is not None and y is not None), default=None)
print({"None if best is None else -best" if minimize else "best"})
'''


def compact_tree_source(model: TreeAutomaton[Any], prelude: str, word: str) -> str:
    edges = {c: [(i, j, k, x) for i, row in enumerate(tensor) for j, col in enumerate(row)
                 for k, x in enumerate(col) if x] for c, tensor in model.tensors.items()}
    source = prelude + f'''mod = {model.mod}
leaves: dict[object, tuple[int, ...]] = {model.leaves!r}
edges: dict[object, list[tuple[int, int, int, int]]] = {edges!r}
final = {model.final!r}

def merge(left: tuple[int, ...], right: tuple[int, ...], op: object) -> tuple[int, ...]:
    out = [0] * len(final)
    for i, j, k, x in edges[op]:
        out[k] += left[i] * right[j] * x
    return tuple(x % mod for x in out)

'''
    fmt = model.tree_format
    if fmt == 'postfix':
        source += f'''stack: list[tuple[int, ...]] = []
for c in {word}:
    if c in leaves:
        stack.append(leaves[c])
    else:
        right = stack.pop()
        stack.append(merge(stack.pop(), right, c))
state, = stack
'''
    else:
        labelled = len(edges) > 1
        if fmt == 'parent':
            source += 'tree: list[tuple[int, object]]\n' if labelled else 'tree: list[int]\n'
        elif fmt == 'edges':
            source += 'tree: list[tuple[int, int, object]]\n' if labelled else 'tree: list[tuple[int, int]]\n'
        source += f'{"tree, labels" if len(model.leaves) > 1 else "tree"} = {word}\nroot = 0\n'
        if not labelled:
            source += 'op = next(iter(edges))\n'
        if fmt == 'adjacency':
            source += 'graph: list[list[tuple[int, object]]] = '
            source += 'tree\n' if labelled else '[[(v, op) for v in row] for row in tree]\n'
        elif fmt == 'parent':
            source += 'graph: list[list[tuple[int, object]]] = [[] for _ in tree]\n'
            source += f'for v, {"(u, op)" if labelled else "u"} in enumerate(tree):\n'
            source += '''    if u == -1:
        root = v
    else:
        graph[u].append((v, op))
'''
        else:
            source += 'graph: list[list[tuple[int, object]]] = [[] for _ in range(len(tree) + 1)]\n'
            source += f'for {"u, v, op" if labelled else "u, v"} in tree:\n'
            source += '''    graph[u].append((v, op))
    graph[v].append((u, op))
'''
        if len(model.leaves) == 1:
            source += 'labels = [next(iter(leaves))] * len(graph)\n'
        # Visit each vertex once, then combine its children in input order.
        source += '''order = [root]
parent = [-2] * len(graph)
parent[root] = -1
for u in order:
    for v, op in graph[u]:
        if parent[v] == -2:
            parent[v] = u
            order.append(v)
dp = [leaves[c] for c in labels]
for u in reversed(order):
    for v, op in graph[u]:
        if parent[v] == u:
            dp[u] = merge(dp[u], dp[v], op)
state = dp[root]
'''
    return source + 'print(sum(x * y for x, y in zip(state, final)) % mod)\n'
