# cplib.optimization

`cplib.optimization` provides mathematical programming, combinatorial search and convex optimization.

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
  for the step tolerance and iteration limit. The last iterate may be approximate.

## Modules

### `convex.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `ternary_search` | function | `ternary_search(f: Callable[[float], float], left: float, right: float, *, maximize: bool = Fals…` | Approximate an extremizer of a unimodal function on [left, right]. | Time: O(iterations), at most two evaluations per step. |
| `golden_section_search` | function | `golden_section_search(f: Callable[[float], float], left: float, right: float, *, maximize: bool…` | Approximate an extremizer under the same assumptions as ternary_search. | Time: O(iterations), at most iterations + 1 function evaluations. |
| `discrete_convex_minimize` | function | `discrete_convex_minimize(f: Callable[[int], float], left: int, right: int) -> int` | Return the leftmost minimizer of a discrete convex function on [left, right]. | Time: O(log(right - left + 2)) function evaluations. |
| `fibonacci_search` | function | `fibonacci_search(f: Callable[[int], float], left: int, right: int, *, maximize: bool = False) -…` | Return the leftmost integer optimum on [left, right] using Fibonacci search. | Time: O(log(right - left + 2)) evaluations, reusing one probe per step. |
| `geometric_median` | function | `geometric_median(points: Iterable[tuple[float, float]], *, weights: Iterable[float] \| None = No…` | Approximate a point minimizing the weighted sum of Euclidean distances. | Time: O(n * (iterations + 1)), or O(n log n) for collinear points. |

### `difference_constraints.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `DifferenceConstraints` | class | `DifferenceConstraints(n: int)` | Model inequalities x[i] - x[j] <= bound on unrestricted integer variables. | Space: O(n + m) for n variables and m inequalities. |

### `exactcover.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `ExactCover` | class | `ExactCover(primary: int, secondary: int = 0)` | Cover primary columns exactly once and secondary columns at most once. | Space: O(n*m) bits for n columns and m rows, plus the search stack. |

### `integer.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `IntegerProgramming` | class | `IntegerProgramming(n: int, *, integer_variables: Iterable[int] \| None = None, node_limit: int \|…` | Solve a rational MILP with exact LP bounds and dual simplex warm starts. | Space: O((d+1)(m+d+1)(n+1)) for depth-first search to depth d. |

### `isotonic.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `IsotonicRegression` | class | `IsotonicRegression(*, increasing: bool = True)` | Fit successive observations by pooling adjacent blocks with unordered means. | Space: O(n) blocks for n observations. |
| `isotonic_regression` | function | `isotonic_regression(values: Sequence[int \| Rational], weights: Sequence[int] \| None = None, *,…` | Return the weighted least-squares monotone fit, with unit weights by default. | Time: O(n) arithmetic operations. |

### `knapsack.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `SubsetSumResult` | class | `SubsetSumResult(...)` | Result of a subset-sum style meet-in-the-middle query. | Space: O(k), where ``k`` is the number of selected values. |
| `subset_sum_meet_in_the_middle` | function | `subset_sum_meet_in_the_middle(values: Sequence[int], target: int) -> SubsetSumResult \| None` | Find one subset whose sum is exactly ``target``. | Time: O(n 2^(n/2)) |
| `maximum_subset_sum_at_most_meet_in_the_middle` | function | `maximum_subset_sum_at_most_meet_in_the_middle(values: Sequence[int], limit: int) -> SubsetSumRe…` | Find a maximum-sum subset whose sum is at most ``limit``. | Time: O(n 2^(n/2)) |
| `KnapsackItem` | class | `KnapsackItem(...)` | One item description for unified knapsack solving. | Space: ``O(1)`` |
| `KnapsackResult` | class | `KnapsackResult(...)` | Result of a knapsack query with reconstruction. | Space: ``O(n)``, where ``n`` is the number of original items. |
| `bounded_knapsack_small_values` | function | `bounded_knapsack_small_values(items: Sequence[KnapsackItem], capacity: int, *, window: int \| No…` | Return the bounded-knapsack optimum for small item values. | Time: O(n log n + n * (window + 1) + sum(item.value)) for retained items, where ``n`` is ``len(items)``. Integer arithmetic is treated as O(1). |
| `knapsack` | function | `knapsack(items: Sequence[KnapsackItem], capacity: int, *, restore: bool = False, mitm_threshold…` | Return the maximum obtainable value under a weight limit. | Time: Meet-in-the-middle branch: ``O(m 2^(m/2))`` where ``m`` is the expanded 0/1 item count. DP branches take ``O(m * min(capacity, total_value))``. |
| `fractional_knapsack` | function | `fractional_knapsack(items: Sequence[tuple[int, int]], capacity: int) -> float` | Return the maximum value obtainable when items can be split. | Time: O(n log n), where ``n = len(items)``. |

### `linear.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `OptimizationResult` | class | `OptimizationResult(...)` | Objective and a primal optimizer, or a status explaining their absence. | Space: O(n) for n variables. |
| `LinearProgramming` | class | `LinearProgramming(n: int, *, exact: bool = False, eps: float = 1e-09)` | Solve a dense linear program by two-phase simplex. | Space: O((m+1)(n+1)). |

### `lowdim.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `linear_programming_2d` | function | `linear_programming_2d(constraints: Iterable[tuple[int, int, int]], objective: tuple[int, int],…` | Optimize p*x + q*y over unrestricted reals with integer half-planes a*x + b*y <= c. | Time: Expected O(m) integer operations for m constraints, worst case O(m^2). |
| `linear_programming_3d` | function | `linear_programming_3d(constraints: Iterable[tuple[LPNumber, LPNumber, LPNumber, LPNumber]], obj…` | Optimize a linear form over unrestricted x,y,z subject to a*x + b*y + c*z <= d. | Time: Expected O(m) integer operations for m constraints, worst case O(m^3). |

### `maxsat.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `MaxSatResult` | class | `MaxSatResult(...)` | Maximum satisfied soft weight and a witness, both None for infeasible hard clauses. | Space: O(n) for n variables. |
| `MaxSatSolver` | class | `MaxSatSolver(n: int)` | Maximize satisfied soft weight subject to all hard clauses. | Space: O(m*n + n^2) bits for m clauses and the depth-first stack, excluding weights. |

### `project_selection.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `ProjectSelectionResult` | class | `ProjectSelectionResult(...)` | Maximum net profit and a Boolean selection indexed by project ID. | Space: O(n) for n projects. |
| `ProjectSelection` | class | `ProjectSelection(n: int)` | Maximize signed project profits subject to prerequisites and disagreement costs. | Space: O(n + m) for n projects and m pairwise terms. |

### `sat.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `TwoSatResult` | class | `TwoSatResult(...)` | Result of 2-SAT solving. | Space: ``O(n)`` when an assignment is present. |
| `TwoSatSolver` | class | `TwoSatSolver(n: int)` | 2-SAT solver based on strongly connected components. | Space: ``O(n + m)`` |
| `ThreeSatResult` | class | `ThreeSatResult(...)` | Result of 3-SAT solving. | Space: ``O(n)`` when an assignment is present. |
| `CnfSatResult` | class | `CnfSatResult(...)` | Result of general CNF-SAT solving via reduction to 3-SAT. | Space: ``O(n)`` when an assignment is present. |
| `ThreeSatSolver` | class | `ThreeSatSolver(n: int)` | 3-SAT solver using iterative backtracking with propagation. | Space: ``O(n + m)`` |
| `CnfSatSolver` | class | `CnfSatSolver(n: int)` | General CNF-SAT solver via Tseitin-style reduction to 3-SAT. | Space: ``O(n + L)``, where ``L`` is the total number of stored literals. |

### `setcover.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `SetCoverResult` | class | `SetCoverResult(...)` | Minimum total cost and the chosen set IDs in insertion order. | Space: O(m) for m sets. |
| `WeightedSetCover` | class | `WeightedSetCover(n: int)` | Cover every element at least once at minimum total integer cost. | Space: O(m) stored masks and costs for m sets. Each mask uses up to n bits. |

### `smawk.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `smawk` | function | `smawk(rows: int, columns: int, value: Callable[[int, int], Comparable]) -> list[int]` | Return each row's leftmost minimizing column in an implicit matrix. | Time: O(rows + columns) evaluations and comparisons. |
| `min_plus_convolution_convex` | function | `min_plus_convolution_convex(a: Sequence[int], b: Sequence[int]) -> list[int]` | Return c[k] = min(a[j] + b[k-j]) over valid indices, with convex b. | Time: O(len(a) + len(b)) integer operations. |
