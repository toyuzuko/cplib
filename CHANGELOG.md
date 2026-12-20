# Changelog

## Unreleased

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
