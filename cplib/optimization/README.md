# cplib.optimization

[日本語](README.ja.md)

`cplib.optimization` provides mathematical programming, combinatorial search and convex optimization.

Use [linear models](docs/linear.md) for linear objectives and constraints, [SAT](docs/sat.md) for Boolean clauses or [knapsack](docs/knapsack.md) for item selection under a capacity limit.
See the [API reference](#api-reference) for signatures, examples and operation costs.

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

## Binary quadratic costs

[reduce_binary_quadratic](docs/quadratic.md#reduce_binary_quadratic) minimizes
out bits with at most two neighbors. Forests and cycles leave no variables.
For a remaining problem, [minimize_binary_quadratic](docs/project_selection.md#minimize_binary_quadratic)
tries bit flips and a minimum cut. Add the reduction constant to the remaining
cost and call `restore` to recover the bits. For score functions and automatic
solver selection, see [auto_qubo](../tools/docs/auto_qubo.md#auto_qubo).

## Variable elimination

[variable_elimination](docs/elimination.md#variable_elimination) minimizes or
maximizes the sum of local integer scores. Each variable has its own domain
size. Pair a tuple of variables with a flat table in `itertools.product` order,
with the last variable changing fastest. A table can depend on any number of
variables. For two variables with 2 and 3 choices, entry `3*x + y` scores
the choice `(x, y)`.

```python
from cplib.optimization import variable_elimination

terms = [((0, 1), [5, 3, 7, 4, 6, -2]), ((0,), [0, 1])]
r = variable_elimination([2, 3], terms)
assert r is not None and (r.value, r.assignment) == (-1, [1, 2])
best = variable_elimination([2, 3], terms, objective='max', decomposition=r.decomposition)
assert best is not None and best.value == 7
```

The solver builds a [tree decomposition](../graph/docs/treewidth.md#tree_decomposition)
by connecting every pair of variables in each table. Reuse a decomposition
when every table fits in a bag. Each bag contributes the product of its
domain sizes to `states`. If the chosen width exceeds `max_width` (12) or the
sum exceeds `max_states` (2²²), the solver returns `None`. A successful call
always returns an exact optimum and an assignment attaining it.

## Combinatorial search

Use [BoundedIntegerTwoSatSolver](docs/sat.md#boundedintegertwosatsolver)
when each integer lies between 0 and a small M. Each variable uses M
Boolean tests of the form `x >= t`. For example, `x + y >= 3` for nonnegative
integers requires `x >= 1 or y >= 3`, `x >= 2 or y >= 2` and `x >= 3 or y >= 1`.
See [ABC277 Ex](../../test/atcoder/abc277ex/bounded_integer_two_sat.py).

```python
from cplib.optimization import BoundedIntegerTwoSatSolver

solver = BoundedIntegerTwoSatSolver(2, 4)
solver.add_sum(0, 1, 5, 5)
solver.add_difference(0, 1, 1, 1)
assert solver.solve() == [3, 2]
```

Use `knapsack` directly for [EDPC D](../../test/atcoder/dpd/knapsack.py) and [EDPC E](../../test/atcoder/dpe/knapsack.py). For 0/1 items, use `limits` to bound the weight already selected in input order as in [EDPC X](../../test/atcoder/dpx/knapsack.py), or `groups` and `max_groups` to bound the number of colors as in [TDPC H](../../test/atcoder/tdpch/knapsack.py).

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

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package optimization
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`convex.py`](docs/convex.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ternary_search`](docs/convex.md#ternary_search) | function | Approximate an extremizer of a unimodal function on [left, right]. |
| [`golden_section_search`](docs/convex.md#golden_section_search) | function | Approximate an extremizer under the same assumptions as ternary_search. |
| [`discrete_convex_minimize`](docs/convex.md#discrete_convex_minimize) | function | Return the leftmost minimizer of a discrete convex function on [left, right]. |
| [`fibonacci_search`](docs/convex.md#fibonacci_search) | function | Return the leftmost integer optimum on [left, right] using Fibonacci search. |
| [`geometric_median`](docs/convex.md#geometric_median) | function | Approximate a point minimizing the weighted sum of Euclidean distances. |
| [`IsotonicRegression`](docs/convex.md#isotonicregression) | class | Fit successive observations by pooling adjacent blocks with unordered means. |
| [`isotonic_regression`](docs/convex.md#isotonic_regression) | function | Return the weighted least-squares monotone fit, with unit weights by default. |

### [`cover.py`](docs/cover.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ExactCover`](docs/cover.md#exactcover) | class | Cover primary columns exactly once and secondary columns at most once. |
| [`SetCoverResult`](docs/cover.md#setcoverresult) | class | Minimum total cost and the chosen set IDs in insertion order. |
| [`WeightedSetCover`](docs/cover.md#weightedsetcover) | class | Cover every element at least once at minimum total integer cost. |

### [`difference_constraints.py`](docs/difference_constraints.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`DifferenceConstraints`](docs/difference_constraints.md#differenceconstraints) | class | Model inequalities x[i] - x[j] <= bound on unrestricted integer variables. |

### [`elimination.py`](docs/elimination.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`EliminationResult`](docs/elimination.md#eliminationresult) | class | An optimum, one attaining assignment, the decomposition and total bag states. |
| [`variable_elimination`](docs/elimination.md#variable_elimination) | function | Optimize a sum of integer tables over finite-domain variables and recover a witness. |

### [`knapsack.py`](docs/knapsack.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SubsetSumResult`](docs/knapsack.md#subsetsumresult) | class | Result of a subset-sum style meet-in-the-middle query. |
| [`subset_sum_meet_in_the_middle`](docs/knapsack.md#subset_sum_meet_in_the_middle) | function | Find one subset whose sum is exactly ``target``. |
| [`maximum_subset_sum_at_most_meet_in_the_middle`](docs/knapsack.md#maximum_subset_sum_at_most_meet_in_the_middle) | function | Find a maximum-sum subset whose sum is at most ``limit``. |
| [`KnapsackItem`](docs/knapsack.md#knapsackitem) | class | One item description for unified knapsack solving. |
| [`KnapsackResult`](docs/knapsack.md#knapsackresult) | class | Result of a knapsack query with reconstruction. |
| [`bounded_knapsack_small_values`](docs/knapsack.md#bounded_knapsack_small_values) | function | Return the bounded-knapsack optimum for small item values. |
| [`knapsack`](docs/knapsack.md#knapsack) | function | Return the maximum obtainable value under a weight limit. |
| [`fractional_knapsack`](docs/knapsack.md#fractional_knapsack) | function | Return the maximum value obtainable when items can be split. |
| [`subset_sum_bitset`](docs/knapsack.md#subset_sum_bitset) | function | Encode achievable 0/1 subset sums up to ``limit`` in a Python integer. |

### [`linear.py`](docs/linear.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`OptimizationResult`](docs/linear.md#optimizationresult) | class | Objective and a primal optimizer, or a status explaining their absence. |
| [`LinearProgramming`](docs/linear.md#linearprogramming) | class | Solve a dense linear program by two-phase simplex. |
| [`IntegerProgramming`](docs/linear.md#integerprogramming) | class | Solve a rational MILP with exact LP bounds and dual simplex warm starts. |
| [`linear_programming_2d`](docs/linear.md#linear_programming_2d) | function | Optimize p*x + q*y over unrestricted reals with integer half-planes a*x + b*y <= c. |
| [`linear_programming_3d`](docs/linear.md#linear_programming_3d) | function | Optimize a linear form over unrestricted x,y,z subject to a*x + b*y + c*z <= d. |

### [`monge.py`](docs/monge.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`smawk`](docs/monge.md#smawk) | function | Return each row's leftmost minimizing column in an implicit matrix. |
| [`min_plus_convolution_convex`](docs/monge.md#min_plus_convolution_convex) | function | Return c[k] = min(a[j] + b[k-j]) over valid indices, with convex b. |
| [`min_plus_convolution_convex_convex`](docs/monge.md#min_plus_convolution_convex_convex) | function | Compute min-plus convolution of two discrete convex sequences. |
| [`aliens_minimize`](docs/monge.md#aliens_minimize) | function | Recover an exact-count minimum from a penalized solver (Alien Trick). |
| [`monotone_minima`](docs/monge.md#monotone_minima) | function | Find the leftmost minimum column of every row of a monotone matrix. |

### [`project_selection.py`](docs/project_selection.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ProjectSelectionResult`](docs/project_selection.md#projectselectionresult) | class | Maximum net profit and a Boolean selection indexed by project ID. |
| [`ProjectSelection`](docs/project_selection.md#projectselection) | class | Maximize signed project profits subject to prerequisites and disagreement costs. |
| [`BinarySubmodularResult`](docs/project_selection.md#binarysubmodularresult) | class | Minimum cost and one attaining assignment of bits. |
| [`BinarySubmodularMinimizer`](docs/project_selection.md#binarysubmodularminimizer) | class | Minimize a sum of finite signed integer costs over binary variables. |
| [`minimize_binary_quadratic`](docs/project_selection.md#minimize_binary_quadratic) | function | Minimize linear terms plus w*x[i]*x[j] for each triple (i,j,w) by bit flips and a cut. |

### [`quadratic.py`](docs/quadratic.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`BinaryQuadraticReduction`](docs/quadratic.md#binaryquadraticreduction) | class | A reduced objective and the decisions needed to recover the original bits. |
| [`reduce_binary_quadratic`](docs/quadratic.md#reduce_binary_quadratic) | function | Minimize out bits with at most two neighbors in a binary quadratic cost. |

### [`sat.py`](docs/sat.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`TwoSatResult`](docs/sat.md#twosatresult) | class | Result of 2-SAT solving. |
| [`TwoSatSolver`](docs/sat.md#twosatsolver) | class | 2-SAT solver based on strongly connected components. |
| [`BoundedIntegerTwoSatSolver`](docs/sat.md#boundedintegertwosatsolver) | class | Solve bounds on sums and differences of two bounded integers using 2-SAT. |
| [`ThreeSatResult`](docs/sat.md#threesatresult) | class | Result of 3-SAT solving. |
| [`CnfSatResult`](docs/sat.md#cnfsatresult) | class | Result of general CNF-SAT solving via reduction to 3-SAT. |
| [`ThreeSatSolver`](docs/sat.md#threesatsolver) | class | 3-SAT solver using iterative backtracking with propagation. |
| [`CnfSatSolver`](docs/sat.md#cnfsatsolver) | class | General CNF-SAT solver via Tseitin-style reduction to 3-SAT. |
| [`MaxSatResult`](docs/sat.md#maxsatresult) | class | Maximum satisfied soft weight and a witness, both None for infeasible hard clauses. |
| [`MaxSatSolver`](docs/sat.md#maxsatsolver) | class | Maximize satisfied soft weight subject to all hard clauses. |

<!-- END GENERATED API -->
