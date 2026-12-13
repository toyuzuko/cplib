#!/usr/bin/env python3

from __future__ import annotations

import argparse
import ast
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ROOT = Path(__file__).resolve().parents[1]
CPLIB = ROOT / 'cplib'
SIGNATURE_LIMIT = 96

PACKAGES: dict[str, str] = {
    'algorithm': '`cplib.algorithm` contains common competitive-programming algorithms. Knapsack and SAT solvers now live in [optimization](../optimization/README.md). Their original import paths remain available.',
    'datastructure': '`cplib.datastructure` contains data structure implementations.',
    'geometry': '`cplib.geometry` contains integer, rational, and floating-point geometry algorithms.',
    'graph': '`cplib.graph` contains graph and tree algorithms.\n\nUse `cplib.graph` as the common import entry point for graph and tree APIs. Direct imports from individual modules are also supported.\n\n- `core`: graph and tree containers; `base`: shared types.\n- `walk`: DFS, cycles, and walks; `reachability`: SCC, DAG order, reachability, and dominators.\n- `lowlink`: undirected decompositions and compressed forests.\n- `planarity`: planarity tests, clockwise embeddings, face boundaries, and weighted dual graphs.\n- `tree`: static tree algorithms; `treedecomp`: decompositions and LCA; `treequery`: queries; `treedp`: rerooting and fixed-root tree DP.\n- `linkcut` and `eulertourtree`: dynamic forests; `toptree`: static and dynamic top-tree DP; `connectivity`: dynamic graph connectivity.\n\n`Namori` and its alias `Pseudotree` require a connected undirected graph with exactly one cycle. `Pseudoforest` also accepts disconnected graphs and tree components; it is the former `Pseudotree` class.\n\n`planar_embedding(graph)` returns a snapshot or `None` for a nonplanar graph. Pass the result to `planar_faces` or `planar_dual`. Half-edge `2*e` follows the original edge endpoints; `2*e+1` reverses them. Face zero is the chosen outer face, shared by disconnected components. Face boundaries can therefore have multiple walks. Dual edges retain original edge IDs and weights. All four planarity operations, including `is_planar`, take `O(n + m)` time and space.\n\n`TopTree` supports dynamic tree DP with a commutative rake monoid, without inverses. `RerootingLinkCutTree` is an alternative when inverses are available. All top-tree variants live in `toptree`:\n\n| Payloads | Fixed topology and root | Dynamic forest |\n| --- | --- | --- |\n| Vertices | `StaticTopTree` | `TopTree` |\n| Vertices and edges | `StaticTopTreeWithEdges` | `TopTreeWithEdges` |\n\nThe vertex variants share `point_identity`, `add_vertex(point, value)`, `add_edge(path)`, `rake`, `compress`, and `set`/`get`. The edge variants instead share `vertex_cluster(point, vertex_value)`, `edge_cluster(point, edge_value)`, and `set_vertex`/`get_vertex`/`set_edge`/`get_edge`. Both static constructors take a built `Tree`; the dynamic edge constructor takes endpoint pairs in edge-ID order. Dynamic edge slots are detached with `cut_edge(edge_id)` and reused with `link_edge(edge_id, child, parent)`.\n\nStatic `tree_value()` uses the fixed root; dynamic `tree_value(vertex)` changes the represented root. Subtree results exclude the incoming parent edge. Dynamic `path_cluster_value(u, v)` includes off-path branches. Callbacks must define a consistent DP across decompositions; only the static versions permit noncommutative rake with fixed light-child order.\n\n```python\nfrom cplib.graph import EulerTourTree, HeavyLightDecomposition, LinkCutTree, StaticTopTree, TopTree\n```',
    'heuristic': '`cplib.heuristic` contains utilities for heuristic and optimization problems.',
    'mathematics': '`cplib.mathematics` contains number-theoretic and algebraic algorithms.',
    'optimization': """`cplib.optimization` provides mathematical programming, combinatorial search and convex optimization.

Import solvers and result types directly from `cplib.optimization`. To migrate
an older import such as `from cplib.optimization.exactcover import ExactCover`,
use `from cplib.optimization import ExactCover`. The same change applies to
imports from `integer`, `lowdim`, `isotonic`, `maxsat`, `setcover` and `smawk`.

## Linear and integer programming

```python
from cplib.optimization import IntegerProgramming, LinearProgramming

for model in (LinearProgramming(2, exact=True), IntegerProgramming(2)):
    model.add_leq([2, 1], 4)
    model.add_leq([1, 2], 4)
    result = model.maximize([3, 2])
    print(result.status, result.value, result.solution)
    # LP gives 20/3 at (4/3, 4/3). ILP gives 6 at (2, 0).
```

- Variables start nonnegative. Use `set_bounds(i, lower, upper)` with `None` for an absent bound.
  Add rows with `add_leq`, `add_geq` or `add_eq`. Reuse the model with `maximize(c)` or `minimize(c)`.
- Dense LP defaults to floating-point arithmetic with an absolute tolerance of 1e-9.
  Use `exact=True` with integers or `cplib.mathematics.rational.Rational` for ill-scaled or exact problems.
- For a small MILP use `IntegerProgramming(n, integer_variables=[...])`. By default all variables
  are integral. `set_binary(i)` sets both integrality and bounds. Branch and bound uses exact
  rational arithmetic. The default limit is 10,000 visited nodes. Use `node_limit=None` only
  if termination is assured, for example with finite integer domains.
- Check `result.status` before using `value` and `solution`. Only `OPTIMAL` certifies an optimum
  within the chosen arithmetic. `INFEASIBLE` and `UNBOUNDED` have no solution attached.
  `LIMIT` may include the best feasible solution found so far.
- `linear_programming_2d(rows, (p, q))` takes integer triples `(a, b, c)` representing
  `a*x + b*y <= c`. Both coordinates are unrestricted by default.
- `linear_programming_3d(rows, (p, q, r))` similarly takes quadruples `(a, b, c, d)` for
  `a*x + b*y + c*z <= d`. It eliminates a coordinate on each violated plane.
  Use `minimize=True` to minimize and `seed=0` for reproducible shuffling. Float inputs
  are converted to exact binary fractions, which may increase arithmetic costs.

## Project selection

`ProjectSelection(n)` maximizes the sum of the selected projects' integer profits
minus disagreement costs. `add_profit(i, value)` adds a profit or a negative cost,
`imply(i, j)` requires j when i is selected, and `add_disagreement_cost(i, j, cost)`
charges a nonnegative integer when exactly one is selected. Repeated calls accumulate.
`solve()` returns the maximum net profit in `value` and a Boolean list in `selected`.
Projects selected in this list belong to every optimum.

## Combinatorial search

```python
from cplib.optimization import ExactCover, MaxSatSolver

cover = ExactCover(2, secondary=1)
for row in ([0, 2], [1, 2], [0, 1]):
    cover.add_row(row)
assert cover.solve() == [2]

sat = MaxSatSolver(2)
sat.add_hard_clause([(0, False), (1, False)])
sat.add_soft_clause([(0, True)], weight=10)
sat.add_soft_clause([(1, True)], weight=7)
assert sat.solve().value == 10
```

`ExactCover(primary, secondary=0)` numbers primary columns first. They must be covered
once, secondary columns at most once. `solve()` returns row IDs or `None`, `solutions()`
yields every cover and `count()` counts them. Rows are distinguished by insertion order.

`WeightedSetCover(n)` covers each of n elements at least once. Call
`add_set(elements, cost)` for each available set. With the default cost of 1,
`solve()` gives a minimum-cardinality cover. The result contains the total
`cost` and the chosen set IDs in `selected`, or is `None` if coverage is
impossible. The bitmask DP is intended for small n and permits overlapping sets.

`MaxSatSolver` accepts literals as `(variable, desired_value)` pairs. All hard clauses
must hold. The score is the sum of satisfied soft weights, each a nonnegative integer.
If the hard clauses conflict, both `value` and `assignment` are `None`. Both solvers
have exponential worst-case running time.

## Isotonic regression, matrix row minima and difference constraints

- `isotonic_regression(values, weights=None)` minimizes weighted squared error
  over nondecreasing fits. It accepts integer or finite Rational observations
  and positive integer weights, and returns exact Rational values in linear
  arithmetic time. Use `increasing=False` for a nonincreasing fit.
  `IsotonicRegression.append(value, weight=1)` returns the current fitted
  endpoint in amortized constant time. `fitted()` expands the current blocks.
- `smawk(rows, columns, value)` returns the leftmost minimum column of every
  row of a totally monotone matrix in O(rows + columns) evaluations.
  `min_plus_convolution_convex(a, b)` computes the min-plus convolution of
  an arbitrary integer sequence a with a discrete convex sequence b in linear time.
- `DifferenceConstraints(n).add_leq(i, j, c)` models `x[i] - x[j] <= c`.
  Use `add_geq` and `add_eq` for lower bounds and equalities. `solve()`
  returns a feasible integer assignment or None. `upper_bounds(s)` returns
  the tight upper bounds on each `x[i] - x[s]`, with None for an unbounded
  difference. It raises ValueError if any component is infeasible.

## Unimodal search and geometric median

Searches take `(f, left, right)` on a closed interval and return a minimizing coordinate.
Use `maximize=True` with `ternary_search`, `golden_section_search` or `fibonacci_search`
for a maximum. Assume strict monotonicity outside the optimal plateau.

- Real intervals support `ternary_search` and `golden_section_search`. Golden section
  reuses a function value at each step.
- Integer intervals support `fibonacci_search` and `discrete_convex_minimize`. Both return
  the leftmost optimum. The latter uses adjacent values of a discrete convex function.
- `geometric_median(points, weights=None)` returns an approximate planar point
  minimizing the weighted sum of Euclidean distances. Adjust `eps` and `iterations`
  for the step tolerance and iteration limit. The last iterate may be approximate.""",
    'sequence': """`cplib.sequence` contains sequence, range-query, and permutation algorithms.

Import public APIs directly from `cplib.sequence` or from the modules below.
Each public function, class, and method includes a runnable example in its docstring.

```python
from cplib.sequence import SuffixMaxSum, bit_lcs_length, lcs, shortest_sum_at_least

sums = SuffixMaxSum()
assert [sums.push(x) for x in [3, 1, 4]] == [3, 4, 12]
assert shortest_sum_at_least([2, -1, 2], 3) == 3
assert lcs("abcde", "ace") == ["a", "c", "e"]
assert bit_lcs_length("abcde", "ace") == 3
```

- `alignment` provides edit distance and LCS. Use `lcs` to recover a subsequence,
  `lcs_length` for equality-only inputs, or `bit_lcs_length` for small hashable alphabets.
- `stack` finds nearest smaller or greater elements and sums subarray extrema.
  Use `strict=False` to allow equal neighbors. Missing left and right neighbors
  have indices `-1` and `n`. In the sums by length, index `k - 1` represents length `k`.
  `SuffixMinSum` and `SuffixMaxSum` update the sum over all suffixes on each push.
  The optional weight belongs to the suffix starting at that position.
- `window` includes fixed-width sliding extrema and variable-length windows.
  Sliding argmin and argmax return absolute indices and break ties to the left.
  `shortest_sum_at_least` supports negative values and requires a nonempty window.
  It returns 0 if no such window exists. `count_sum_at_most` requires nonnegative inputs.
- `subseq` handles LIS on integer sequences. Use `strict=False` for nondecreasing
  subsequences. In `offline_prefix_lis`, a query `(r, x)` uses values at most `x`
  in `arr[:r]`.
- `permutation` uses zero-based permutations for composition, inversion, cycles,
  and powers. `compose_permutations(p, q)` applies `q` first. Lexicographic ranks
  start at zero and range up to n! - 1.
- `rangestat` answers order, distinct-count, majority, and mode queries.
  On nonnegative arrays, `StaticRangeOrderQuery.sum_k_smallest(l, r, k)` and
  `sum_k_largest(l, r, k)` sum exactly `k` elements of `arr[l:r]` in O(log V).
- `rangeoffline` answers batches of inversion-count and mex queries.
- `rangelis` answers LIS queries on subranges of a permutation.

## Migrating older solutions

Import `cartesian_tree` and `largest_rectangle_area` from
`cplib.sequence` or `cplib.sequence.stack`. The former LIS and offline queries
in `rangestat` now live in `rangelis` and `rangeoffline`, respectively.
For a nonpositive lower bound the old shortest-sum function allowed the empty
window. The new function returns 1 if a single element meets the bound and 0 otherwise.

| Previous name | Current name |
| --- | --- |
| `longest_common_subsequence_length` | `lcs_length` |
| `longest_increasing_subsequence` | `lis` |
| `count_subarrays_with_sum_at_most_nonnegative` | `count_sum_at_most` |
| `minimum_subarray_length_with_sum_at_least_nonnegative` | `shortest_sum_at_least` |
| `minimum_window_covering_multiset` | `min_cover_length` |
| `largest_rectangle_area_in_grid` | `grid_rectangle_area` |
| `largest_square_area_in_grid` | `grid_square_area` |
| `sum_subarray_maximums_by_length` | `max_sums_by_length` |
| `sum_subarray_minimums_by_length` | `min_sums_by_length` |
| `offline_static_range_inversions` | `range_inversions` |
| `offline_static_range_mex` | `range_mex` |
| `static_range_count_distinct` | `range_distinct` |
| `static_range_lis` | `range_lis` |""",
    'string': '`cplib.string` contains string algorithms and data structures.',
    'tools': '`cplib.tools` contains utility code for I/O, testing, and shared types.',
}


@dataclass(frozen=True)
class Api:
    package: str
    module: str
    name: str
    kind: str
    signature: str
    summary: str
    complexity: str
    lineno: int

    @property
    def key(self) -> str:
        return f'{self.package}/{self.module}::{self.name}'


def public_modules(package_dir: Path) -> list[Path]:
    modules = []
    for path in sorted(package_dir.glob('*.py')):
        if path.name == '__init__.py':
            continue
        modules.append(path)
    return modules


def annotation_text(node: ast.AST | None) -> str:
    if node is None:
        return ''
    return ast.unparse(node).replace('\n', ' ')


def default_text(node: ast.AST) -> str:
    return ast.unparse(node).replace('\n', ' ')


def format_arg(arg: ast.arg, default: ast.AST | None = None) -> str:
    text = arg.arg
    ann = annotation_text(arg.annotation)
    if ann:
        text += f': {ann}'
    if default is not None:
        text += f' = {default_text(default)}'
    return text


def function_signature(name: str, node: ast.FunctionDef | ast.AsyncFunctionDef, *, drop_self: bool = False, include_return: bool = True) -> str:
    args = node.args
    positional = list(args.posonlyargs) + list(args.args)
    if drop_self and positional and positional[0].arg in {'self', 'cls'}:
        positional = positional[1:]

    defaults: list[ast.AST | None] = [None] * (len(positional) - len(args.defaults)) + list(args.defaults)
    parts = [format_arg(arg, default) for arg, default in zip(positional, defaults)]

    posonly_count = len(args.posonlyargs)
    if drop_self and node.args.posonlyargs and node.args.posonlyargs[0].arg in {'self', 'cls'}:
        posonly_count -= 1
    if posonly_count > 0:
        parts.insert(posonly_count, '/')

    if args.vararg is not None:
        parts.append('*' + format_arg(args.vararg))
    elif args.kwonlyargs:
        parts.append('*')

    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        parts.append(format_arg(arg, default))

    if args.kwarg is not None:
        parts.append('**' + format_arg(args.kwarg))

    signature = f'{name}({", ".join(parts)})'
    ret = annotation_text(node.returns)
    if include_return and ret:
        signature += f' -> {ret}'
    return truncate(signature)


def class_signature(node: ast.ClassDef) -> str:
    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == '__init__':
            return function_signature(node.name, item, drop_self=True, include_return=False)
    return f'{node.name}(...)'


def truncate(text: str) -> str:
    text = ' '.join(text.split())
    if len(text) <= SIGNATURE_LIMIT:
        return text
    return text[: SIGNATURE_LIMIT - 1].rstrip() + '…'


def doc_summary(doc: str | None) -> str:
    if not doc:
        return ''
    for line in doc.splitlines():
        line = line.strip()
        if line:
            return line
    return ''


def extract_complexity(doc: str | None, label: str) -> str:
    if not doc:
        return ''
    lines = doc.splitlines()
    pattern = re.compile(rf'^\s*{re.escape(label)} Complexit(?:y|ies):\s*(.*)$')
    for i, line in enumerate(lines):
        match = pattern.match(line)
        if not match:
            continue
        parts = [cleanup_complexity(match.group(1))] if match.group(1).strip() else []
        indent = len(line) - len(line.lstrip())
        for next_line in lines[i + 1:]:
            if not next_line.strip():
                continue
            if len(next_line) - len(next_line.lstrip()) <= indent:
                break
            stripped = next_line.strip()
            if parts and re.match(r'^[-*]\s', stripped):
                parts[-1] += ';'
            parts.append(cleanup_complexity(stripped))
        return ' '.join(parts)
    return ''


def cleanup_complexity(text: str) -> str:
    text = text.strip()
    if not text:
        return ''
    text = re.sub(r'^[-*]\s*', '', text)
    return text


def extract_apis(package: str, module_path: Path) -> list[Api]:
    tree = ast.parse(module_path.read_text(encoding='utf-8'), filename=str(module_path))
    apis: list[Api] = []
    for item in tree.body:
        if isinstance(item, ast.ClassDef):
            if item.name.startswith('_'):
                continue
            doc = ast.get_docstring(item, clean=True)
            apis.append(Api(
                package=package,
                module=module_path.name,
                name=item.name,
                kind='class',
                signature=class_signature(item),
                summary=doc_summary(doc),
                complexity=extract_complexity(doc, 'Space'),
                lineno=item.lineno,
            ))
        elif isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if item.name.startswith('_'):
                continue
            doc = ast.get_docstring(item, clean=True)
            apis.append(Api(
                package=package,
                module=module_path.name,
                name=item.name,
                kind='function',
                signature=function_signature(item.name, item),
                summary=doc_summary(doc),
                complexity=extract_complexity(doc, 'Time'),
                lineno=item.lineno,
            ))
    return apis


def collect() -> dict[str, dict[str, list[Api]]]:
    packages: dict[str, dict[str, list[Api]]] = {}
    for package in PACKAGES:
        package_dir = CPLIB / package
        modules: dict[str, list[Api]] = {}
        for module_path in public_modules(package_dir):
            modules[module_path.name] = extract_apis(package, module_path)
        packages[package] = modules
    return packages


def escape_cell(text: str) -> str:
    text = text or '—'
    text = text.replace('\n', ' ')
    text = text.replace('|', '\\|')
    return text


def render_package(package: str, modules: dict[str, list[Api]]) -> str:
    lines: list[str] = [
        f'# cplib.{package}',
        '',
        PACKAGES[package],
        '',
        '## Modules',
        '',
    ]
    headers = ('API', 'Kind', 'Signature', 'Summary', 'Complexity')

    for module_name in sorted(modules):
        apis = modules[module_name]
        if not apis:
            continue
        lines += [
            f'### `{module_name}`',
            '',
            f'| {headers[0]} | {headers[1]} | {headers[2]} | {headers[3]} | {headers[4]} |',
            '| --- | --- | --- | --- | --- |',
        ]
        for api in apis:
            complexity_kind = 'Space' if api.kind == 'class' else 'Time'
            complexity = f'{complexity_kind}: {api.complexity}' if api.complexity else ''
            lines.append(
                f'| `{escape_cell(api.name)}` | {api.kind} | `{escape_cell(api.signature)}` | {escape_cell(api.summary)} | {escape_cell(complexity)} |'
            )
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


def all_apis(packages: dict[str, dict[str, list[Api]]]) -> Iterable[Api]:
    for package in PACKAGES:
        for module_name in sorted(packages[package]):
            yield from packages[package][module_name]


def write_readmes(packages: dict[str, dict[str, list[Api]]]) -> None:
    for package, modules in packages.items():
        package_dir = CPLIB / package
        (package_dir / 'README.md').write_text(render_package(package, modules), encoding='utf-8')


def report_missing_complexity(packages: dict[str, dict[str, list[Api]]]) -> list[str]:
    return [api.key for api in all_apis(packages) if not api.complexity]


def main() -> int:
    parser = argparse.ArgumentParser(description='Generate concise module READMEs from cplib source docstrings.')
    parser.add_argument('--report-missing-complexity', action='store_true', help='List public APIs whose primary complexity section could not be parsed.')
    args = parser.parse_args()

    packages = collect()

    if args.report_missing_complexity:
        missing = report_missing_complexity(packages)
        for key in missing:
            print(key)
        print(f'missing primary complexities: {len(missing)}')
        return 1 if missing else 0

    write_readmes(packages)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
