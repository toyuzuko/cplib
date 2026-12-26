# Changelog

## Unreleased

### Graph optimization and alternating games

- Added `minimum_weight_bipartite_edge_cover` and `EdgeCoverResult` for
  covering both sides with minimum total cost, including signed weights
  and parallel edges. Added an ABC231 H example.
- Added `boruvka` for minimum spanning forests from a callback supplying
  candidate edges. The ABC250 Ex example now combines it with
  `multi_source_dijkstra` and `KruskalReconstructionTree`.
- Added `weighted_retrograde_analysis` and `WeightedRetrogradeResult` for
  optimal costs and moves on both turns, including infinite play.
  Added an ABC261 Ex example.
- Added `earliest_reachability` for the first prefix of a vertex order
  connecting each queried pair. Added an ABC287 Ex example.
- Added `shortest_cycle_through` and `ShortestCycleResult` for minimum-cost
  undirected cycles through a vertex with an optional edge exclusion.
  Added an ABC308 Ex example. All five functions and their result types
  are available from `cplib.graph`.

### Counting paths, subspaces and permutations

- Added `LinearAlgebraFp.lgv()` for the signed sum of vertex-disjoint
  path families with fixed or selectable sinks. Added an ABC216 H example.
- Added `QFactorialMod` in `mathematics.factorial` and `enumerate_cycle_types`
  in `mathematics.combinatorics`. Both are exported by `cplib.mathematics`.
  Added ABC278 Ex and ABC284 Ex examples.
- Added the optional `free_bits` keyword to `coefficient_of_rational_polynomial`
  for sums over indices obtained by clearing selected bits. Added an ABC300 Ex example.
- Added `ConvolutionMod.convolution_add_xor` and `power_add_xor_coefficient`
  for addition on the first axis and XOR on the second. The new `mod` keyword
  of `BitwiseXorConvolution.hadamard` sets the modulus for a single call.
  Added an ABC265 Ex example.

### Tree paths, multiple sources and bounded constraints

- Added `HeavyLightDecomposition.kth_ancestor` and `jump` in
  `cplib.graph.treedecomp`. Both count edges and return -1 past the endpoint.
  Added ABC267 F and ABC298 Ex examples.
- Added `multi_source_dijkstra` in `cplib.graph.shortest` and
  `constrained_topological_sort` in `cplib.graph.scheduling`. Both are
  available from `cplib.graph`. Added ABC250 Ex and ABC304 Ex examples.
- Added `point_pairs_within_distance` in `cplib.geometry.integer` for
  enumerating nearby pairs of integer points. Added an ABC234 Ex example.
- Added `BoundedIntegerTwoSatSolver` in `cplib.optimization.sat` and
  `cplib.optimization` for inclusive bounds on sums and differences of two
  integer variables. Added an ABC277 Ex example.

### Frontier connectivity

- Added `FrontierConnectivity` for canonical connectivity states, slot updates
  and cached grid transitions.
- Added `connected_grid_dp` to optimize or count nonempty
  4-connected cell sets with user-defined transitions and aggregation.
  Added the ABC296 Ex example.
- Import both APIs from `cplib.graph` or `cplib.graph.treewidth`.
  If you used the draft `cplib.graph.frontier` module, update that import.

### DAG orders, merge forests and sparse prefix maxima

- Added `dilworth` and `DilworthResult` in `cplib.graph.reachability` and
  `cplib.graph`. The solver checks for cycles, computes a minimum chain
  partition and a maximum antichain, and can check transitivity of the input.
- Added `KruskalReconstructionTree` in `cplib.graph.spanning` and
  `cplib.graph`. It groups simultaneous merges, reports a minimum spanning
  forest and supports threshold components and pairwise merge queries.
- Added `CompressedFenwickMax2D` in `cplib.datastructure.range2d` and
  `cplib.datastructure` for point chmax and strict or inclusive prefix maxima.
  Added examples for ABC235 Ex, ABC237 Ex and ABC266 Ex.

### Range queries and set power series

- Added `OfflineStaticRangeXorBasisQuery` in `cplib.sequence.rangeoffline`
  and `cplib.sequence` for subset XOR membership, maximum XOR and rank.
- Added `IntervalMap` in `cplib.datastructure.intervalset` and
  `cplib.datastructure`. Range assignments and per-run updates return
  the previous clipped runs and merge adjacent equal values.
- Added `SubsetConvolution.exp` and `SubsetConvolution.log` for weighted
  set partitions and the inverse transform under any positive modulus.
  Added Library Checker solutions for both transforms and AtCoder examples
  for ABC223 H, ABC236 Ex, ABC255 Ex and ABC256 Ex.

### Exact game search

- Added `retrograde_analysis`, `RetrogradeResult`, `grundy_numbers` and
  `winning_move` for directed `Graph` and `CSRGraph` games in `cplib.graph.game`.
- Added `RetrogradeSolver`, `Tablebase` and `Evaluation` in `cplib.graph.tablebase`
  for implicit games, reachable subsets, packed storage and memory-mapped queries.
  Both modules export their APIs through `cplib.graph`.
- Added `grundy_number`, `minimax`, `negamax`, `AlphaBetaSearch`,
  `ProofNumberSearch`, `GameSearchResult` and `ProofResult` in
  `cplib.algorithm.game` and `cplib.algorithm`. Added ABC209 E and ABC349 E examples.

### Online convolution

- Added `RelaxedConvolutionMod` to `cplib.mathematics.convolution` and
  `cplib.mathematics`. Each `append(a, b)` returns the next coefficient of
  the product in input order. Added an ABC315 Ex example and Library Checker
  solutions for convolution and formal power series inversion.
- Added `ConvolutionMod.get_primitive_root()` to read the root used by the
  current transforms alongside `ConvolutionMod.get_mod()`.
- Added `SemiRelaxedConvolutionMod(kernel)` in `cplib.mathematics.convolution`
  and `cplib.mathematics` for one fixed sequence. Use `append(value)` for the
  other sequence and `new_stream()` to share cached transforms across streams.
  Added ABC213 H and Library Checker formal power series exponential examples.

### Number theory for intervals and counting

- Added `DivisibilityTable` with exact GCD pair and subset counts, bounded
  LCM subset counts and maximum GCD queries. Added `divisor_sum`,
  `multiple_sum`, `divisor_max`, `multiple_max` and `coprime_candidates`.
  The existing modular GCD and LCM convolutions share the transforms.
- Added `LinearSieve`, `SegmentedSieve`, `smallest_prime_factors`,
  `enumerate_primes_range` and `enumerate_prime_powers` in `mathematics.sieve`.
- Added `simplest_fraction`, `count_fractions`, `farey_select`,
  `farey_predecessor`, `farey_successor`, `best_lower_approximation`,
  `best_upper_approximation` and `egyptian_fraction` in `mathematics.rational`.
  `Rational` and `QuadraticSurd` now support mutual comparisons and
  `approximation_bounds`. `farey_rank` accepts a reusable `sums` table.
  Added `beatty_sum` and optional lower bounds to `count_coprime_pairs` in
  `mathematics.summatory`.
- Added `NumericalSemigroup`, `linear_lattice_sums`, `reduced_forms`,
  `DirichletCharacter` and `ramanujan_sum` in `mathematics.arithmetic`.
  Added `PlaneConic.integer_slices`, `PlaneConic.count_integer_points_inside`,
  `BinaryQuadraticForm.count_below` and `BinaryQuadraticForm.reduced`.
  Added `sum_of_squares_count` in `mathematics.elliptic`.
- Added `binomial_row_mod`, `binomial_nonzero_count`, `binomial_valuation_counts`,
  `factorial_unit_part`, `multinomial_mod` and `multinomial_valuation` in
  `mathematics.factorial`. Added `necklace_count`, `bracelet_count`,
  `cycle_index` and `restricted_partition` in `mathematics.combinatorics`.
- Exported these APIs from `cplib.mathematics` and added examples for ABC170 D,
  ABC191 D, ABC206 E, ABC215 D, ABC297 E, ABC389 D, ABC393 E, ABC408 G,
  ABC412 E and ARC117 C.

### Exact number theory

- Added `integer_nth_root` and `floor_sum_moments` in `mathematics.utility`.
  Added `min_mod_linear`, `argmin_mod_linear`, `count_mod_less`,
  `kth_mod_linear` and `count_mod_increases` in `mathematics.modular`.
- Added `is_perfect_power`, `perfect_power_decomposition`,
  `count_perfect_powers`, `power_free_part`, `squarefree_part`, `radical` and
  `valuation` in `mathematics.factorization`. Added `factorial_valuation`,
  `binomial_valuation`, `factorial_trailing_zeros`, `min_factorial_multiple`
  and `binomial_factorization` in `mathematics.factorial`.
- Added `Rational.continued_fraction`, `Rational.limit_denominator`,
  `QuadraticSurd`, `sqrt_continued_fraction`, `continued_fraction_convergents`,
  `farey_sequence` and `farey_rank` in `mathematics.rational`.
- Added `QuadraticInteger`, `EisensteinInteger`, `PellEquation`, `PlaneConic`,
  `BinaryQuadraticForm`, `pythagorean_triples` and `DivisorLattice` in
  `mathematics.arithmetic`.
- Added `DirichletSeries`, `Summatory`, `sum_multiplicative`, `sum_of_totients`,
  `mertens`, `sum_of_divisor_counts`, `sum_of_divisor_sums`, `count_k_free`,
  `count_coprime_pairs`, `sum_of_gcd` and `sum_of_lcm` in `mathematics.summatory`.
  All new public functions and classes are exported from `cplib.mathematics`.
- Added AtCoder examples for ABC156 F, ABC162 E, ABC193 C, ABC227 G, ABC254 D,
  ABC280 D, ABC304 F, ABC333 G, ABC342 D, ABC349 F and ABC361 F.

### Finite fields and elliptic functions

- Added `PrimeField` and the `FiniteField` type alias to
  `cplib.mathematics.finite_field`. Prime and binary fields expose
  `order`, `characteristic`, `subtract`, `trace`, `norm`, `frobenius` and `sqrt`.
  Added `frobenius_orbit` and `field_minimal_polynomial` over the prime field.
- Added `cplib.mathematics.elliptic`. Its `EllipticCurve` and
  `EllipticPoint` cover finite-field points, point arithmetic, counts
  over extensions and zeta functions. Affine coordinates must be integers,
  including when passed as a pair. Use `point_counts` for consecutive
  extension degrees, `closed_point_counts` for Frobenius orbits, and
  `zeta_coefficient` for one coefficient. `count_points`, `point_counts`,
  `zeta_coefficient` and `zeta_series` accept a positive `mod`.
- Added `IntegralEllipticCurve` and the `RationalEllipticPoint` type alias
  to `cplib.mathematics.elliptic` and the package exports. The new class
  enumerates integer points in an inclusive x interval and performs exact
  group operations on normalized integer triples (X, Y, Z) representing
  (X/Z², Y/Z³), with `None` for infinity. It exposes integral invariants,
  the rational j-invariant, local minimal models, reduction of curves and
  points, Frobenius traces and Euler factors. `l_coefficient` and `l_series`
  compute Hasse-Weil L-function coefficients with an optional positive modulus.
- Added `FermatCubic` to `cplib.mathematics.elliptic` and the package
  exports. It maps rational solutions of x³ ± y³ = n for nonzero integers n
  to and from `IntegralEllipticCurve` points and enumerates ordered integer
  solutions. Added AtCoder examples for ABC397 D, ABC292 C and ABC172 D.
- Added `PlaneCubic`, `BinaryQuartic` and `WeierstrassTransform` to
  `cplib.mathematics.elliptic` and the package exports. On a smooth curve,
  `to_weierstrass(base_point)` builds an `IntegralEllipticCurve` and maps
  rational points in both directions. The given base point maps to infinity.
  The maps use integer triples throughout, including at branch points.
- Added `points_mod`, `has_point_mod`, `local_obstructions`,
  `points_at_infinity`, `integer_points`, `rational_points` and
  `find_rational_point` to `PlaneCubic` and `BinaryQuartic`. Modular searches
  include primitive points over composite moduli. A local obstruction proves
  nonexistence, while a bounded search can return `None` even for a soluble
  curve. Wide intervals in `IntegralEllipticCurve.integer_points` now use
  the same modular sieve.
- Added `points_mod(m, affine_only=True)` to skip nonunit Z coordinates
  before lifting points on a cubic or quartic. Added AtCoder examples for
  ABC166 D, ABC397 D and High Rate 2025 B.
- Added `JacobiElliptic` for real elliptic integrals and Jacobi elliptic
  functions. Import it from `cplib.mathematics` or `cplib.mathematics.floating`.
  The draft implementation was in `cplib.mathematics.elliptic`.
- Omitted the draft `EllipticLattice` class. There is no replacement for numerical
  complex lattice evaluation. Use `j_invariant_series` for the integer
  coefficients of q·j(q) or `EllipticCurve.j_invariant` for a finite field.
- Added `q_series_power`, `divisor_power_sums`, `sum_of_squares_series`,
  `triangular_sum_series`, `eta_power_series` and `j_invariant_series`.
  These functions, `theta_series`, `modular_discriminant_series` and
  `eisenstein_series` return integers by default and accept a positive
  `mod`. Eisenstein weights 8, 10 and 14 join 2, 4 and 6. All new names are
  exported from `cplib.mathematics`.

### Binary field arithmetic and convolution

- Moved `BinaryField64` from `cplib.mathematics.convolution` to
  `cplib.mathematics.finite_field`. Both the former import and the package
  export still work. Added `BinaryExtensionField`, `BinaryField8`,
  `BinaryField16` and the `BinaryField` type alias. The arithmetic API
  includes `square` and `divide`.
- Added reusable `AdditiveFFT` plans and binary-field matrices and series
  via `MatrixBinaryField` and `FormalPowerSeriesBinaryField`. Their aliases
  `MatrixBinaryField64` and `FormalPowerSeriesBinaryField64` have the same
  default field. Added `berlekamp_massey_binary`,
  `evaluate_linear_recurrence_binary` and `extrapolate_linear_recurrence_binary`.
- Added `cplib.mathematics.coding.ReedSolomon` for encoding, decoding and
  repair, with optional systematic encoding and custom evaluation points.
- Added `RollingHashBinaryField64` and `DynamicRollingHashBinaryField64`
  to `cplib.string` for strings and integer sequences. The dynamic version
  supports point assignment and range XOR.
- `BinaryField64` uses a 128 KiB byte-product table and Karatsuba multiplication.
  Squaring has a separate lookup table and inversion uses polynomial Euclid.
- `ConvolutionBinaryField64` uses an additive FFT for large products,
  direct multiplication for short operands and linear-time squaring for
  equal inputs. Public signatures, bit representation and length limits
  are unchanged.

### Matrices and transitions

- Added `cplib.mathematics.polynomial_map` and exported `PolynomialMap`,
  `LiftedMap` and `ExpansionLimit`. Polynomial updates can be evaluated
  directly or converted to exact matrix transitions for repeated updates
  and state sums. `PolynomialMap.linearize_many` builds a common basis
  for composing different updates in order.
- Added `outputs` and `outputs_only` to polynomial linearization.
  `LiftedMap.pow_outputs` and `sum_outputs` read these polynomials, with
  `pow_outputs_many` and `sum_outputs_many` for batches. Use
  `LiftedMap.weighted_sum` for branches on a shared basis.
- Added `PolynomialMap(parameters=...)` and `compile_action()`. The exported
  `PolynomialAction` supports fixed bindings, lifted updates and a
  `PolynomialRange` lazy segment tree for sums after range updates.
- Added `PolynomialMap.orbit` and exported `StateOrbit` for cycle detection
  with exact or modular prefix sums.
- Added `MatrixMod.pow_vec_many` and `sum_vec_many` to share matrix squares
  across multiple exponents or prefix lengths.
- Added `MatrixMod.shape`, `trace`, `transpose_matvec`, `pow_vec`, `power_sum`,
  `permanent` and `then` for chronological products in a segment tree.
  Multiplication batches products for suitable dense rows. Determinants
  now skip eliminated columns and combine rows by gcd for composite moduli.
- Added `rref`, `null_space` and `solve_one` to `LinearAlgebraFp` and `MatrixBit`.
  `LinearAlgebraFp.factorize()` returns a reusable `LUFactorization` with
  `solve`, `solve_many` and `determinant`. Rank uses forward elimination.
  Prime-field inverses and adjugates reuse eliminated columns.
- Moved `~A` to `MatrixMod`. Both dense classes now support inverses modulo
  any positive integer when the determinant is a unit. For composite moduli,
  `~LinearAlgebraFp` now computes the inverse or raises `ValueError` for
  singular matrices instead of raising `NotImplementedError`.
- Added dense `minimum_polynomial` and `vector_minimum_polynomial` in ascending
  degree order. Large prime-field vector powers and cyclic Frobenius forms
  reuse Krylov relations. Both dense and sparse prime-field matrices support
  `bilinear_power`. These polynomial paths can align the shared FPS modulus.
- Added `SparseMatrixMod.shape` and `solve`. Short powers and low-degree
  polynomial actions skip random projections when no relation is supplied.
- Added `BitSet.repacked` and `MatrixBit.shape`, `identity`, `matvec` and
  nonnegative powers. Use `boolean_product` and `boolean_power` for existence
  of walks. The operators `*` and `**` compute parity over GF(2).
- Added `score_product` and `score_power` for min-plus and max-plus transitions.
  `AutomatonDP.count_total` and `count_avoiding` can use a bounded recurrence
  for long walks with the configured prime FPS modulus.

### Tree DP in cplib.graph

- `FixedRootTreeDP` now composes transforms in a weighted binary tree for
  each heavy path. Construction takes O(n) time and vertex and edge updates
  take O(log n) worst-case time. Subtree queries at path heads take O(1).
  The old `seg`, `chain_end` and `subtree_value_cache` attributes are
  removed. Use `subtree_value(v)` for current subtree values and
  `tree_value()` for the fixed root. The parent and heavy-path arrays
  now share storage with `Tree` and `HeavyLightDecomposition`.
- `rerooting_dp` evaluates each directed edge once and skips prefix arrays
  at vertices of degree at most two. Merges retain adjacency-list order.

### Centroid decomposition in cplib.graph

- Added `CentroidDecomposition.root`, `ancestors(v)` and `centroid_lca(u, v)`
  for navigating the centroid tree. Both callbacks to `build_with_callbacks`
  can now be omitted independently.
- `RangeContourSum` now builds in O(n log n) time. It aggregates values
  by distance and omits the combined table for centroids with at most
  two child components.
- `RangeContourAdd` now follows the centroid parent links and stores only
  distances along each ancestor path. It applies updates directly to the
  relevant branches when a centroid has at most two child components.
- `tree_distance_frequency_table` now counts cross-component pairs once
  per merge and handles paths and stars in linear time.

### Dynamic trees in cplib.graph

- `EulerTourTree` splits tours directly at known nodes and merges them
  iteratively. Marker changes update only marker counts.
- `BidirectionalLinkCutTree` reuses both path aggregates during rotations.
  `LazySubtreeLinkCutTree` and `DynamicTreeAddTreeSum` now query and update
  subtrees without cutting and reconnecting the parent edge.
- `TopTree` and `TopTreeWithEdges` check connectivity while exposing a path.
  Both static variants compute initial aggregates as they build clusters.

### Dynamic connectivity in cplib.graph

- Fixed the promotion order in `HDLTOnlineDynamicConnectivity`. Deletions
  now search only live incidences at the current level. Replacement choices
  can change which later edges are tree edges, and thus the boolean returned
  by `erase_edge`. Upper forests are built on demand. Use `len(forest)`
  for the number of allocated levels and `get` and `component_aggregate`
  on the connectivity object for vertex data. The former edge-ID and
  incidence arrays are now private implementation details.
- `SimpleOnlineDynamicConnectivity` (also `OnlineDynamicConnectivity`)
  skips replacement searches when the remaining graph is a forest.
- `OfflineDynamicConnectivity.run` compresses timestamps that have queries,
  including updates, and specializes integer addition and sums. The `seg`
  attribute is built during `run` on the compressed timeline. Empty nodes
  contain `None`. The old `size` and `log` fields are gone. The number of
  leaf slots is now `len(seg) // 2`, zero when no queries are registered.
- `UndoableDSUWithComponentAggregate.rollback` rejects odd snapshot IDs
  with `ValueError` before changing the DSU. `UndoableDSUWithLazyAggregate`
  uses a compact history and skips known identity actions. Snapshot numbers
  are unchanged in both classes.

### Shortest paths in cplib.graph

- Fixed `update_dist_matrix(..., is_directed=False)` for asymmetric input
  matrices. Both directions are checked for negative cycles before any
  mutation. Only rows that improve at the new edge's endpoint are scanned.
- `bfs` and `bellman_ford` now explicitly support `CSRGraph` as well as
  `Graph`. Unit-weight `shortest_path` queries stop on discovery of the
  target. Bellman–Ford processes only updated vertices in subsequent rounds.
- `radix_dijkstra` and `radix_dijkstra_with_prev` use vertex buckets.
  Ties in radix Dijkstra and Bellman–Ford can yield different shortest paths.
  For the standalone `RadixHeap`, import it from `cplib.datastructure`.
- `warshall_floyd` skips unreachable rows and propagates negative-cycle
  influence during relaxation. `report_and_run` uses repeated BFS for
  unit weights and topological relaxation for weighted DAGs.

### Flow in cplib.graph

- Added `MaximumFlow.augment(source, target, flow_limit=None)` for the
  additional flow without an edge snapshot, and `reachable(source)` for
  the residual reachability mask. Once the target is unreachable, the
  mask identifies the source side of a minimum cut.
- `augment` and `solve` share the residual network and batch paths in
  Dinic's blocking flow. Use `add_edge` for insertions and treat `edges`
  and `flow` as read-only. `solve` still returns cumulative edge flows.
- `BipartiteMatching`, `ProjectSelection` and `BinarySubmodularMinimizer`
  now skip intermediate edge snapshots.
- Fixed false infeasibility in `MinimumCostBFlow` when the required flow
  exceeds `2**60`. The solver skips unnecessary feasibility and scaling
  work and recovers integer potentials in O(n) time. Tied solutions and
  the values in `dual` may change.

### General and unweighted matching in cplib.graph

- Added `MaximumMatching(n)` for maximum-cardinality matching in undirected
  graphs. Use `add_edge(u, v)` and `solve()` in place of assigning unit
  weights to `MaximumWeightMatching`. The result's `weight` is the pair count.
- `BipartiteMaximumMatching` now combines greedy initialization, iterative
  DFS and Hopcroft–Karp. Its time bound is O((V + E) sqrt(V)).
- `MaximumWeightMatching` uses smaller blossom tables and scans adjacency
  lists on sparse inputs. The internal `v` table was removed. Use
  `solve().edges` for matched pairs. The internal opposite endpoint at
  `v[i * m + j]` is now stored at `u[j * m + i]`.
- `MinimumWeightPerfectMatching` keeps the cheapest parallel edge, forces
  degree-one edges and solves the remaining components independently.
  Construction now takes O(n) time. Ties may produce different optimal
  pairs in all three existing solvers.

### Weighted bipartite matching in cplib.graph

- Added `linear_sum_assignment(matrix, maximize=False)` for complete rectangular
  integer matrices. It returns a `MatchingSuccess` with pairs sorted by row.
- `BipartiteMinimumWeightMaximumMatching` and `BipartiteMaximumWeightMatching`
  now store distinct edges and choose between rectangular and heap-based
  shortest augmenting paths. Use `solve(method='dense')` or
  `solve(method='sparse')` to override the default `'auto'`. Both solvers
  still maximize cardinality first. Tied solutions may use different edges.
- Removed the dense `cost_matrix`, `inf` and `weight_matrix` attributes.
  Pass complete weights to `linear_sum_assignment`, or keep your own edge
  data and call `add_edge` for each present pair, omitting missing edges.

### Strongly connected components in cplib.graph

- `strongly_connected_components_raw_csr(n, start, to)` is now also available
  directly from `cplib.graph`. The `cplib.graph.reachability` import still works.

### Individual benchmark trials in cplib.tools

- Added `BenchmarkTarget.measure(path, *, repeat_id=0, timeout=2.0)` to run a
  single trial and return its `Measurement`. Use `benchmark` for reports over
  multiple inputs or targets.

### Breaking changes in cplib.tools

| Previous call | Replacement |
| --- | --- |
| `auto_optimize(...)` from `cplib.tools.auto_optimize` | `auto_qubo(...)` from `cplib.tools.auto_qubo` |
| `auto_correlation(a, b, score)` | `cross_correlation(a, b, score)` from `cplib.mathematics.convolution` |
| `auto_pair_sum(a, score)` | `pair_sum(a, score)` from `cplib.mathematics.pair_sums` |
| `compile_pair_sum` and `PairSumPlan` from `cplib.tools.auto_pair_sum` | Import both from `cplib.mathematics.pair_sums` |
| `from cplib.tools.auto_sequence import auto_sequence` | `from cplib.tools.auto_dp import auto_sequence` |
| `from cplib.tools.auto_range import auto_range` | `from cplib.tools.auto_dp import auto_range` |
| `RangeResult`, `RangeTree`, `MultisetTracker` and `FrequencyFit` from `cplib.tools.auto_range` | Import the same names from `cplib.tools.auto_dp` |
| `auto_number(f)` | `auto_sequence(f)` from `cplib.tools.auto_dp` |
| `auto_number(f, max_degree=d, max_period=p)` | `auto_sequence(f, options=DPSearchOptions(max_degree=d, max_period=p))` |
| `auto_number(f, max_terms=n, validation_terms=k)` | `auto_sequence(f, options=DPSearchOptions(max_terms=n, probes=k))` |
| `NumberResult.formula` and `NumberResult.diagnostics` | `result.fit.formula` after a successful integer fit and `result.history` |
| `auto_multiset(f)` | `auto_range(f, kind='multiset')` from `cplib.tools.auto_dp` |
| `auto_multiset(f, max_degree=d)` | `auto_range(f, kind='multiset', options=DPSearchOptions(max_degree=d))` |
| `result.range_sums(a, queries)` | `result.solve(a, queries)` with the same half-open intervals |
| `MultisetResult.contribution(f)` | `result.fit.contribution(f)` after a successful frequency fit |
| `result.projection` or `result.word` | `result.fit` on a successful range search |

- `auto_sequence` returns `DPSearchResult`. Omit `mod` for integers or pass
  a prime for modular arithmetic. The corresponding integer call through
  `auto_dp` uses `kind='sequence', mod=0`. Its modular default is unchanged.
- `auto_range` now defaults to static queries. Specify `update='set'` or
  `update='swap'` to require a segment tree. Use `kind='multiset'` for
  nonnegative probe labels and `result.tracker()` for insertions and deletions.
  Frequency coefficients are available on the selected `result.fit`.
- Import `DPSearchOptions` from `cplib.tools.auto_dp`. The integer sequence
  search uses up to 256 terms by default. It holds back the number of terms
  requested by `probes`, clamped to one through a third of the prefix. Frequency
  validation now includes constant tuples through length 12 by default.
  Use independent checks beyond the samples for `VALIDATED`.

### Changed

- `./expander.sh` now writes `# Library: https://github.com/toyuzuko/cplib`
  in the expanded file header.

### Added

- `auto_dp(..., output='per_element')` learns one modular score per position
  for `word` and `weights`, or per vertex for graph trees. Postfix trees
  support one score per leaf or per token. Evaluation and generated solvers
  share intermediate states across all positions.
- `auto_dp(..., output='vector')` supports `tree`, `weights`, `sequence` and
  `states`. Trees and integer weights share transitions across components.
  For states, return a vector from `accept`. Generated solvers print all
  components on one line, including trailing zeros.
- `TreeAutomaton.fold` and `PolynomialTransition.fold` return the state before
  applying the final vector. `GuessResult.expression` supplies setup code and
  an expression in `n` for combining fitted sequences.
- `cplib.heuristic` exports `AdaptiveBeamWidth`, `Trace`, `ChokudaiSearch`,
  `IncrementalBeamSearch` and `ZobristHash`. Pass `return_last=True` to
  `BeamSearch.run` to select from the deepest layer when no goal is found,
  or `keep_frontier=True` to retain the final beam. `BeamSearchResult.best_depth`
  reports the selected state's depth and `depth_reached` the deepest depth scored.
- `Annealer` and `HillClimbing` support reversible moves with `run_moves`.
  Use `NeighborhoodSelector` to mix moves, `SearchStats` to track results,
  and `MultiStart` or `hybrid_search` to combine searches. `SimulatedAnnealing.run`
  now accepts a `timer` in place of an iteration limit.
- `scripts/compare_heuristic.py` and `scripts/tune_heuristic.py` compare
  solvers and tune parameters on shared seeds. See `test/local/heuristic`
  for scored examples from AHC001, AHC002 and AHC006.
- `./expander.sh --strip-comments` preserves comments starting with `# keep:`
  or `#keep:`, including source links and license notices in expanded files.
- `cplib.mathematics` exports `cross_correlation`, `CorrelationScores`,
  `pair_sum`, `compile_pair_sum` and `PairSumPlan`. Omit the score in
  `cross_correlation` for sliding integer dot products. The XOR-specific
  `sum_of_all_pairs_of_xor` remains in `bit.py`.
- `cplib.optimization.reduce_binary_quadratic` eliminates bits with at most
  two neighbors and supports assignment recovery.
- `cplib.graph.tree_decomposition` builds a `TreeDecomposition` using
  minimum degree or a supplied elimination order.
- `cplib.optimization.variable_elimination` optimizes sums of finite-domain
  score tables. Its `EliminationResult` includes an optimal assignment and
  a reusable tree decomposition.
- `auto_qubo` tries degree-two elimination, minimum cut, `treewidth_dp` and
  weighted Max-SAT. The new DP reports `width` and `states` on the remaining
  variables. The defaults are `max_width=12`, `max_states=1 << 22` and
  `max_sat_variables=16`. Set both `max_states` and `max_sat_variables` to
  zero to disable the last two methods.
- `auto_greedy` compares static orders, repeated choices and named solvers.
  Pass `simulate(items, priority)` to search for a priority rule and reuse
  a unique generated rule through `result.priority`. Use `priority.choose`
  to recompute keys or `priority.queue` to add and remove actions.
  The search records counterexamples and shares validation, time limits
  and diagnostics with `auto_dp`, `auto_sequence` and `auto_range`.
- `cplib.datastructure.KeyedPriorityQueue` supports min and max ordering
  by a key function with insertion order for equal keys.
- Integer range models support individual minima and maxima with zero for
  empty intervals.

See the [tools guide](cplib/tools/README.md#automatic-reductions-and-finite-searches) for examples.
