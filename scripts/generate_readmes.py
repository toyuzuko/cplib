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
    'geometry': """`cplib.geometry` contains integer, rational, and floating-point geometry algorithms.

Import one of the modules explicitly. Use `integer` for lattice geometry, `rational`
for exact intersections and squared distances, and `floating` for angles, lengths
and approximate constructions. Use `Rational.from_string` to parse decimal coordinates
exactly. Rational complexity bounds count arithmetic operations.

```python
from cplib.geometry import integer as g

points = [g.Point(0, 0), g.Point(3, 0), g.Point(0, 3)]
vertices = [points[i] for i in g.convex_hull(points)]
assert g.contains_point_in_convex_polygon(vertices, g.Point(1, 1)) == g.POINT_INSIDE_POLYGON
circle = g.minimum_enclosing_circle(points)
boundary = [circle.on_circle(p) for p in points]
```

- All three `convex_hull` functions return original indices, including the floating version.
  Use the default strict hull for logarithmic point queries. Set `keep_collinear=True` to retain every boundary point.
- All three `minimum_enclosing_circle` functions return a circle and reject empty input.
  Integer circles store scaled coordinates. Rational circles store the squared radius.
- Use `segment.direction()` for the vector from start to end. A rational segment may be
  a single point, in which case accessing `slope` raises `ValueError`.
- Floating `orient` tests the represented binary coordinates, recovering ambiguous signs
  with integer arithmetic. Boundary tests use `EPS` (default 1e-10). Adjust it with
  `set_eps` for small-scale inputs. Converting large integers to float can already lose information.

## Affine transformations

All three modules provide `AffineTransform(a, b, c, d, tx, ty)`. The identity
is the default. The linear rows are `(a, b)` and `(c, d)`. The translation
is `(tx, ty)`. Use `apply_vector` for displacements. The constructors
`translation(dx, dy)`, `scaling(sx, sy)` and `rotation90(turns)` are available
in each module. The floating version also accepts `rotation(angle)` in radians.

```python
A = g.AffineTransform
f = A.translation(4, 0) @ A.rotation90()  # rotate, then translate
assert f(g.Point(1, 2)) == g.Point(2, 1)
assert f.apply_vector(g.Point(1, 2)) == g.Point(-2, 1)
assert A.scaling(2).inverse()(g.Point(1, 0)).x.as_integer_ratio() == (1, 2)
```

Composition, application and inversion take O(1) arithmetic operations.
Integer transforms have rational inverses. Singular maps raise `ValueError`
on inversion.

## Convex polygons and half-planes

Pass vertices in clockwise or counterclockwise order. For an unordered point
set, first extract the hull as in the example above.

| Operation | `integer` and `rational` | `floating` | Time |
| --- | --- | --- | --- |
| Minimum distance | `squared_convex_polygon_distance` | `convex_polygon_distance` | O(n + m) |
| Minimum width | `squared_convex_polygon_width` | `convex_polygon_width` | O(n) |
| Minimum-area rectangle | `minimum_bounding_rectangle` | `minimum_bounding_rectangle` | O(n) |
| Closed left half-planes | `half_plane_intersection` | `half_plane_intersection` | O(n log n) |

The squared quantities are `Rational`. Intersecting or nested polygons have
distance zero. Rectangles and half-plane intersections use rational vertices
for both exact modules. The floating half-plane algorithm converts binary
coordinates to exact fractions and rounds the output.

- Direct each line so the allowed side is on its left. The intersection is
  `[]` if empty and `None` if unbounded. To clip to a box, include its four
  sides in counterclockwise order. A point or segment gives one or two vertices.
- Build `ConvexPolygon(vertices)` on a nonempty strict hull in O(n) time.
  Its `max_dot(d)`, `max_dot_index(d)` and `tangents(p)` queries take O(log n).
  Indices refer to the supplied vertices. For an exterior point p the first
  tangent ray keeps the polygon on its left, the second on its right.
- On the same index, `line_intersection(line)` returns zero, one or two
  points in the direction of the line in O(log n) time. An overlapping edge
  gives both endpoints. Integer input yields rational coordinates.
- `rational.convex_polygon_intersection` and `floating.convex_polygon_intersection`
  sweep two cyclic polygons in O(n + m) arithmetic operations. The strict
  boundary starts at the lexicographic minimum and follows the first polygon's
  orientation. Empty sets, points and segments are supported. The floating
  version uses exact binary inputs and rounds the resulting vertices.

## Integer point sets and floating disks

- `integer.delaunay_triangles(points)` returns counterclockwise index triples.
  `integer.voronoi_diagram(points)` returns exact vertices, edges and unordered
  incident edge indices per site. Each edge begins at `origin` and follows
  `direction`. A finite edge has an `end`. The other edges are rays or full
  bisectors (`is_line`). Duplicate sites share a cell.
- `floating.circle_union_area(circles)` integrates exposed arcs in O(n² log n)
  time with O(n) extra space. Contained and duplicate disks contribute once.
- `integer.DynamicConvexHull(points)` supports `add(p)` and `discard(p)` in
  O(log² n), and `max_dot(d)`, `max_dot_point(d)` and `locate(p)` in O(log n).
  Each removal consumes one copy. `hull()` returns strict CCW vertices.
  For a known initial set, use the O(n log n) bulk constructor. Keep stored
  coordinates unchanged.

```python
dynamic = g.DynamicConvexHull(points)
dynamic.add(g.Point(3, 3))
assert dynamic.max_dot(g.Point(1, 1)) == 6
assert dynamic.locate(g.Point(2, 2)) == g.POINT_INSIDE_POLYGON
dynamic.discard(g.Point(3, 3))
assert dynamic.hull() == vertices
```""",
    'graph': '`cplib.graph` contains graph and tree algorithms.\n\nUse `cplib.graph` as the common import entry point for graph and tree APIs. Direct imports from individual modules are also supported.\n\n- `core`: graph and tree containers; `base`: shared types.\n- `walk`: DFS, cycles, and walks; `reachability`: SCC, DAG order, reachability, and dominators.\n- `lowlink`: undirected decompositions and compressed forests.\n- `planarity`: planarity tests, clockwise embeddings, face boundaries, and weighted dual graphs.\n- `tree`: static tree algorithms; `treedecomp`: decompositions and LCA; `treequery`: queries; `treedp`: rerooting and fixed-root tree DP.\n- `linkcut` and `eulertourtree`: dynamic forests; `toptree`: static and dynamic top-tree DP; `connectivity`: dynamic graph connectivity.\n\n`Namori` and its alias `Pseudotree` require a connected undirected graph with exactly one cycle. `Pseudoforest` also accepts disconnected graphs and tree components; it is the former `Pseudotree` class.\n\n`planar_embedding(graph)` returns a snapshot or `None` for a nonplanar graph. Pass the result to `planar_faces` or `planar_dual`. Half-edge `2*e` follows the original edge endpoints; `2*e+1` reverses them. Face zero is the chosen outer face, shared by disconnected components. Face boundaries can therefore have multiple walks. Dual edges retain original edge IDs and weights. All four planarity operations, including `is_planar`, take `O(n + m)` time and space.\n\n`TopTree` supports dynamic tree DP with a commutative rake monoid, without inverses. `RerootingLinkCutTree` is an alternative when inverses are available. All top-tree variants live in `toptree`:\n\n| Payloads | Fixed topology and root | Dynamic forest |\n| --- | --- | --- |\n| Vertices | `StaticTopTree` | `TopTree` |\n| Vertices and edges | `StaticTopTreeWithEdges` | `TopTreeWithEdges` |\n\nThe vertex variants share `point_identity`, `add_vertex(point, value)`, `add_edge(path)`, `rake`, `compress`, and `set`/`get`. The edge variants instead share `vertex_cluster(point, vertex_value)`, `edge_cluster(point, edge_value)`, and `set_vertex`/`get_vertex`/`set_edge`/`get_edge`. Both static constructors take a built `Tree`; the dynamic edge constructor takes endpoint pairs in edge-ID order. Dynamic edge slots are detached with `cut_edge(edge_id)` and reused with `link_edge(edge_id, child, parent)`.\n\nStatic `tree_value()` uses the fixed root; dynamic `tree_value(vertex)` changes the represented root. Subtree results exclude the incoming parent edge. Dynamic `path_cluster_value(u, v)` includes off-path branches. Callbacks must define a consistent DP across decompositions; only the static versions permit noncommutative rake with fixed light-child order.\n\n```python\nfrom cplib.graph import EulerTourTree, HeavyLightDecomposition, LinkCutTree, StaticTopTree, TopTree\n```',
    'heuristic': '`cplib.heuristic` contains utilities for heuristic and optimization problems.',
    'mathematics': """`cplib.mathematics` contains number-theoretic and algebraic algorithms.

## From a small DP to a distant term

Import from `cplib.mathematics`. Indices start at zero. The fitting routines
use the prime modulus configured by `FormalPowerSeriesMod` (default 998244353).
`find_affine_cycle` uses ordinary integer vectors.

```python
from cplib.mathematics import extrapolate_linear_recurrence

def counts():
    # Binary strings without adjacent ones, grouped by the final bit.
    zero, one = 1, 0
    while True:
        yield zero + one
        zero, one = (zero + one) % 998244353, zero

assert extrapolate_linear_recurrence(counts(), 20, order_bound=2) == 17711
```

A fixed linear transition on D states and a fixed linear output give a
recurrence of order at most D by Cayley–Hamilton. With a generator and
this bound, at most D+d terms are consumed for a degree-d fit. The residuals
obey the same order-D recurrence, so D zero residuals suffice. The generator
can also stop earlier at the target. Its remaining terms are never checked.

For a list or another `Sequence`, a known term is returned directly.
When extrapolating, all supplied terms are checked against the order bound.
Without a proven bound a finite prefix only gives a prediction.

- [ABC204 F](../../test/atcoder/abc204f/recurrence.py) scans a column at a
  time with a boundary mask. [ABC305 G](../../test/atcoder/abc305g/recurrence.py)
  stores short suffixes, including the initially empty string.
- [ABC198 F](../../test/atcoder/abc198f/quasipolynomial.py) fits one polynomial
  per residue from small coin DPs. Use `find_quasipolynomial` with period
  bound 1 for ordinary polynomial fitting.

## Skipping repeated states with an additive shift

Use `find_affine_cycle` when the complete state has a fixed deterministic
transition satisfying `T(v + c) = T(v) + c`, with c added to every coordinate.
The first repeated vector of differences from coordinate zero determines
the period and the common gain. A repeated score alone is insufficient.

- [AGC036 B](../../test/atcoder/agc036b/affine_cycle.py) jumps between empty
  stacks. The cursor and the start of its current block advance together
  over a cycle. Their difference follows a permutation of N indices, so
  the search takes at most N+1 states. The gain counts consumed elements
  and lets us skip whole cycles in O(N) total time and space.
- [ABC358 G](../../test/atcoder/abc358g/affine_cycle.py) tracks the best
  score at every cell. A uniform increase between two consecutive turns
  persists forever. Use `cycle.reduce` on the remaining turn count to skip
  ahead. Even without that shortcut, an optimal walk can stay in place
  after V-1 moves for V cells. Checking only adjacent vectors takes O(V)
  space and O(V L) time for L visited vectors.

## Guessing polynomial relations

```python
from cplib.mathematics import (
    evaluate_polynomial_recurrence, find_polynomial_recurrence,
    find_algebraic_generating_function,
)

# Catalan numbers from a quadratic DP.
a = [1]
for n in range(12):
    a.append(sum(a[i] * a[n-i] for i in range(n+1)))
coef = find_polynomial_recurrence(a, max_order=2, max_degree=1)
assert coef == [[998244351, 998244349], [2, 1]]
assert evaluate_polynomial_recurrence(coef, [1], 15) == 9694845
assert find_algebraic_generating_function(a, 2, 1) == [[1], [998244352], [0, 1]]
```

Polynomials use ascending degrees. The first fit means
`(n+2) a[n+1] = (4n+2) a[n]`. The second means
`1 - F(x) + x F(x)^2 = 0` through the supplied precision.
`find_sequence_relation` searches for polynomial dependencies between
arbitrary equal-length columns. These routines solve homogeneous systems
with at least as many rows as unknowns and return `None` on failure.
For an algebraic fit P(x,y), factors x and (for nonconstant F) y-F(0)
can hide errors by shifting them past the end of the samples. Such fits
are skipped. Prove a candidate separately before relying on extrapolation.

Two AtCoder examples infer the recurrence directly from a short DP prefix
and justify the fit before evaluating the requested term.

- [ARC145 C](../../test/atcoder/arc145c/holonomic.py) counts open and closed
  pairs for sizes 0 through 6. The ratio of consecutive counts certifies
  a first-order recurrence with quadratic coefficients.
- [ABC222 H](../../test/atcoder/abc222h/holonomic.py) counts binary trees
  through size 23. Substituting the generating function into the residual
  gives a polynomial of degree at most 23 after clearing denominators.
  The 24 samples certify an order-three recurrence with cubic coefficients.

Two other examples use the fitted polynomials directly.

- [ABC222 H, algebraic solution](../../test/atcoder/abc222h/algebraic.py)
  uses `find_algebraic_generating_function` on ten tree counts. It reads
  the polynomial H from the equation T = x H(T), then uses Lagrange
  inversion to compute the coefficient of degree N-1 in H raised to N,
  divided by N. Differentiating the power gives a recurrence with linear
  coefficients, evaluated in O(sqrt(N) log(N+1)) time.
- [ABC290 F](../../test/atcoder/abc290f/sequence_relation.py) enumerates
  degree sequences for N = 2 through 7. With m = N-2, `find_sequence_relation`
  fits P(m) C(m) + Q(m) D(m) = 0 between their count C and the sum D of
  their maximum diameters. Stars and bars supplies C at larger indices.
  Batch inversion of Q gives O(max(N) + T) total time for T queries.

## Direct products of polynomial matrices

[ABC266 G](../../test/atcoder/abc266g/matrix_product.py) uses
`polynomial_matrix_product` to sum inclusion-exclusion terms. When
`T[i+1] / T[i] = p(i) / q(i)`, keep the column of the partial sum and
the current term. Multiply by `[[q(i), p(i)], [0, p(i)]]` at each step.
The product's top-left entry is the accumulated denominator, so one
division at the end suffices. Each q(i) must be invertible.
The same function computes each factorial as a 1 by 1 matrix product.
For L = R + G + B the example takes O(sqrt(L) log(L+1)) time and
O(sqrt(L)) space under modulus 998244353.

`evaluate_polynomial_recurrence` multiplies polynomial companion matrices
in blocks using `polynomial_matrix_product`. For fixed order and degree
the cost is quasi-linear in the square root of the index with sufficient
NTT capacity. Large dense interpolation steps can use CRT convolution
when the current prime has insufficient NTT capacity. Quadratic fallback
can bring the cost back to linear time. A zero of the leading polynomial
at n prevents division. For an order-d relation, supply terms through
index n+d to restart after that step.""",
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
    'string': """`cplib.string` provides string matching, indexing and repetition algorithms.
Import directly from `cplib.string`. Positions are zero-based and ranges are
half-open. Each public function, class and method has a runnable example.

`automaton` now contains `AhoCorasick`, `prefix_function` and the dense
automata. `suffixautomaton` contains both suffix automata and
`count_distinct_substrings`. Previous imports from `matching` and `suffix`
continue to work.

## Matching and periods

```python
from cplib.string import knuth_morris_pratt, minimum_period, overlap_length, prefix_match_lengths

assert knuth_morris_pratt([2, 1, 2, 1, 2], [2, 1, 2]) == [0, 2]
assert prefix_match_lengths("ababa", "aba") == [1, 2, 3, 2, 3]
assert overlap_length("banana", "nanas") == 4
assert minimum_period("ababa") == 2
assert minimum_period("ababa", exact=True) == 5
```

- Z, KMP, prefix and period functions work on arbitrary sequences with
  constant-time indexing and equality. `z_algorithm(s)[i]` starts at i.
  `prefix_match_lengths(text, pattern)[i]` ends at i and allows a full match.
  `prefix_function(s)[i]` gives the longest proper border of `s[:i+1]`.
- `periods(s)` includes partial final copies. `enumerate_runs(s)` lists
  maximal repetitions as sorted triples (least period, left, right).
- `cyclic_shift_order(s)` sorts all rotation starts, breaking ties by
  smaller index. `cyclic_shift_ranks(s)` gives equal rotations the same
  dense rank. For just the smallest rotation use `minimum_representation`.
- `hamming_distances(text, pattern)` counts literal mismatches for each
  alignment and works best on small alphabets. `wildcard_pattern_matching`
  treats `*` on either side as one arbitrary character. Both use exact
  convolution with a private modulus. For a nonempty pattern of length m
  and text of length n, require m <= n and n + m - 1 <= 2**23.
- For short patterns, `bitap(text, pattern, max_mismatches, wildcard='?')`
  returns match starts, allowing substitutions and wildcards on both sides.
  The default is exact matching with every character taken literally.

## Many patterns and prefix queries

```python
from cplib.string import AhoCorasick, SuffixArray

ac = AhoCorasick()
for word in ("a", "ana", "na"):
    ac.insert(word)
assert ac.count_occurrences("banana") == [3, 2, 2]

sa = SuffixArray("banana")
l, r = sa.equal_range("ana")
assert sa.arr[l:r] == [3, 1]
assert sa.compare_substrings(1, 4, 3, 6) == 0
```

- Use `KMPAutomaton(pattern)` in DP for a single required or forbidden
  substring. Start at 0, apply `transition(state, c)` and record a match
  whenever the result equals the pattern length. Continuing preserves overlaps.
- For noncontiguous matches, `SubsequenceAutomaton(text).contains(word, l, r)`
  tests a subsequence of `text[l:r]`. The state is the next unused index,
  and a failed transition returns -1. Both dense automata use O(nσ) entries
  for n input characters and σ distinct letters, with O(1) expected transitions.
  Use them for small alphabets.
- `SubsequenceAutomaton.kth_subsequence(k)` selects the zero-based kth
  distinct nonempty subsequence and caps counts at k+1. Its inverse is
  `subsequence_rank(word)`. For long texts, pass `limit` to rank and
  `count_distinct_subsequences` to avoid caching n unbounded integers
  that may use a quadratic number of bits in total.
- With all patterns known, use `AhoCorasick` for lowercase ASCII.
  `insert` returns a terminal node. Pattern IDs follow insertion order
  including duplicates. Call `build()` before reading the transition table
  `trie[v][0:26]`. Queries build automatically and close insertion.
  For DP, use `transition(v, c)` and `match_ids(v)`. The legacy `output`
  table copies inherited IDs only when explicitly accessed.
- `count_occurrences` takes O(n + V + P) after construction for V states
  and P patterns, even with many overlaps. Empty patterns match n + 1 times.
  Use `search_ids` when positions are needed.
- For a fixed Unicode text, `SuffixArray.equal_range` gives ranks in
  O((m + 1) log(n + 1)). It indexes nonempty suffixes, so an empty pattern
  gives [0, n). `lcp_sums(weights)` computes weighted sums for every suffix
  in O(n) without the sparse table. `get_lcp` and `compare_substrings`
  take O(1) after lazy O(n log n) preprocessing.
- For an append-only string, `SuffixAutomaton.count_distinct_substrings()`
  takes O(1) after each extension. `count_occurrences`, `occurrences` and
  `frequency_histogram` share an O(n) index rebuilt on demand after edits.
  Use `ordered=False` for linear output time. `CompactSuffixAutomaton`
  stores edges in arrays and scans outgoing edges on lookup.
- `Trie` stores a lowercase ASCII multiset. `lcp_sum(word)` weights matches
  by multiplicity. `erase` keeps node IDs valid even when counts reach zero.
  `rank(word)` counts strictly smaller copies. `kth(k)` selects a zero-based
  copy. `lower_bound(word)` returns the first word >= word or None.
  `prefix_lengths(word)` lists each stored prefix length once.

## Counting strings with automata

```python
from cplib.string import AhoCorasick, AutomatonDP, count_avoiding

assert count_avoiding(4, ["aa"], "ab", power=True) == 8
ac = AhoCorasick()
for word in ("ab", "ba"):
    ac.insert(word)
ac.build()
hits = [sum(1 << j for j in ac.match_ids(v)) for v in range(len(ac.trie))]
dp = AutomatonDP([row[:2] for row in ac.trie])  # alphabet a, b
assert dp.count_covering(3, hits, 2) == 2  # aba, bab
```

`AutomatonDP(rows)` groups repeated destinations in each row and discards
-1 transitions. `counts(length, mod)` gives the number of walks ending at
each state. For long walks and small state sets, `power=True` uses matrix
exponentiation. `transition_matrix()` uses [destination][source] order.
`count_covering` includes the starting mask and uses 2^bits entries per state.
`count_avoiding` constructs only reachable safe states for the DP.

## Multiple input strings

```python
from cplib.string import GeneralizedSuffixArray, shortest_common_superstring

index = GeneralizedSuffixArray(["banana", "band", "ananas"])
assert index.longest_common_substring(2) == "anana"
assert index.longest_common_substring() == "an"
assert shortest_common_superstring(["abc", "bcd", "bc"]) == "abcd"
```

`GeneralizedSuffixArray.arr` stores (document, offset) pairs. Use
`equal_range` to find pattern occurrences or `longest_common_substring(k)`
for the longest substring in at least k different documents. The default
requires every document. Empty documents are retained.

`maximal_strings` drops duplicates and contained words before
`shortest_common_superstring` uses subset DP to reconstruct an optimum.
Use small sets. For n remaining words the table has n × 2^n entries,
about 80 MiB at n = 20 with 32-bit scores.

## Distinct substrings and LCP intervals

```python
from cplib.string import LCPIntervalTree, SuffixArray

sa = SuffixArray("banana")
assert sa.kth_substring(2) == "ana"
assert sa.substring_rank("ana") == 2
assert sa.longest_repeated_substring(3) == "a"
tree = LCPIntervalTree(sa)
v = tree.parent[tree.leaf[3]]
assert sa.arr[tree.left[v]:tree.right[v]] == [3, 1]
```

Distinct nonempty substrings are numbered from zero. Rank and selection
share a lazy O(n) table. `kth_substring_range(k)` locates an occurrence in
O(log n) without copying the substring. `substring_rank` returns -1 for
missing or empty patterns. `longest_repeated_substring(k)` allows overlaps
and returns the lexicographically first longest answer in O(n).

`LCPIntervalTree(sa)` uses O(n) time and space. Node 0 is the root.
`leaf[i]` identifies the suffix starting at text position i.
Each edge from parent p to child v introduces `depth[v] - depth[p]`
distinct substrings, each occurring `right[v] - left[v]` times.
An edge may have length zero when a suffix ends at an internal node.
Use `tree.postorder` for bottom-up DP and its reverse for top-down DP.
Child lists in suffix order are allocated only on access to `tree.children`.

## Palindromes and hashes

`PalindromeQuery(s).is_palindrome(l, r)` tests a slice exactly in O(1)
after O(n) construction. For online suffixes and counts of distinct
palindromes, use `PalindromicTree`. Its `series_link` skips suffixes with
the same length difference. `palindrome_partition_lengths(s)[i]` gives the
fewest palindromic pieces for `s[:i]`. `palindrome_partition(s)` returns
one optimal partition as ranges. Both use O(n log n) expected time.

```python
from cplib.string import DynamicRollingHashMersenneMod, RollingHashMersenneMod

rh = DynamicRollingHashMersenneMod("abc")
rh.set_char(2, "a")
assert rh.is_palindrome(0, 3)
assert rh.lcp(0, 1, RollingHashMersenneMod("cab")) == 2
assert rh.lcs(1, 3) == 1
```

Both rolling hashes support `get_reverse_hash(l, r)` and
`concat(left_hash, right_hash, left_length)`. Use equal bases for comparisons.
`lcp(i, j)` compares from two starts. `lcs(i, j)` compares backwards from
exclusive ends. Pass `other` for a different string and `limit` to cap the
length. Each takes O(log n) on static hashes or O(log² n) with updates.
Dynamic updates and palindrome tests take O(log n). Hash comparisons can
collide. Compare lengths too and use `search_substring` for exact search.

Use `EditableRollingHash` when the length or order changes. Single-character
`insert`, `erase`, `set_char`, range `reverse`, `move` and range hashes take
expected O(log n) time. In `move(l, r, dest)`, dest is a position in the
shortened string after cutting [l, r). `str(rh)` extracts the current text
in O(n). The hash convention matches the fixed-size classes.""",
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
        if path.name.startswith('_'):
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
