# cplib.sequence

[日本語](README.ja.md)

`cplib.sequence` contains sequence, range-query, and permutation algorithms.

Choose [alignment](docs/alignment.md) for two sequences, [windows](docs/window.md) for contiguous ranges or [subsequences](docs/subseq.md) when elements can be skipped.
See the [API reference](#api-reference) for signatures, examples and operation costs.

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
- `rangeoffline` answers batches of inversion-count, mex and subset XOR queries.
  Use `OfflineStaticRangeXorBasisQuery` for membership, maximum XOR and binary rank.
- `rangelis` answers LIS queries on subranges of a permutation.

The rank is the number of independent bit vectors in a basis for the range.
For example, in `[3, 5, 6]`, the first two values are independent and
`3 ^ 5 == 6`. The rank is 2, so the subsets give 2² distinct XOR values
including zero.

[ABC223 H](../../test/atcoder/abc223h/range_xor_basis.py) converts each
one-based inclusive range to a zero-based half-open range before calling
`solve`. The empty subset always represents zero.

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
| `static_range_lis` | `range_lis` |

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package sequence
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`alignment.py`](docs/alignment.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`edit_distance`](docs/alignment.md#edit_distance) | function | Return the weighted edit distance between two sequences. |
| [`lcs_length`](docs/alignment.md#lcs_length) | function | Return the length of a longest common subsequence using equality only. |
| [`lcs`](docs/alignment.md#lcs) | function | Return one longest common subsequence as a list, using Hirschberg's algorithm. |
| [`bit_lcs_length`](docs/alignment.md#bit_lcs_length) | function | Return the LCS length using integer bitsets for hashable elements. |

### [`grid.py`](docs/grid.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`grid_square_area`](docs/grid.md#grid_square_area) | function | Return the largest square area consisting only of one cell value. |
| [`count_squares_in_grid`](docs/grid.md#count_squares_in_grid) | function | Count square subgrids consisting only of one cell value. |
| [`grid_rectangle_area`](docs/grid.md#grid_rectangle_area) | function | Return the largest rectangle area consisting only of one cell value. |
| [`count_rectangles_in_grid`](docs/grid.md#count_rectangles_in_grid) | function | Count rectangular subgrids consisting only of one cell value. |

### [`permutation.py`](docs/permutation.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`next_permutation`](docs/permutation.md#next_permutation) | function | Find the next lexicographically greater permutation of a sequence. |
| [`prev_permutation`](docs/permutation.md#prev_permutation) | function | Find the previous lexicographically smaller permutation of a sequence. |
| [`count_inversions`](docs/permutation.md#count_inversions) | function | Count inversions in a sequence. |
| [`is_permutation`](docs/permutation.md#is_permutation) | function | Return whether p contains every integer in range(len(p)) exactly once. |
| [`inverse_permutation`](docs/permutation.md#inverse_permutation) | function | Return the inverse permutation, with result[p[i]] equal to i. |
| [`compose_permutations`](docs/permutation.md#compose_permutations) | function | Return the composition p after q, with result[i] equal to p[q[i]]. |
| [`permutation_cycles`](docs/permutation.md#permutation_cycles) | function | Decompose a permutation into cycles, including fixed points. |
| [`permutation_power`](docs/permutation.md#permutation_power) | function | Return the k-th power of a permutation under composition. |
| [`permutation_rank`](docs/permutation.md#permutation_rank) | function | Return the zero-based lexicographic rank of a permutation of range(n). |
| [`permutation_unrank`](docs/permutation.md#permutation_unrank) | function | Return the permutation of range(n) at a zero-based lexicographic rank. |

### [`rangelis.py`](docs/rangelis.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`StaticRangeLISQuery`](docs/rangelis.md#staticrangelisquery) | class | Static range LIS queries on a permutation. |
| [`range_lis`](docs/rangelis.md#range_lis) | function | Answer static range LIS queries on a permutation. |

### [`rangeoffline.py`](docs/rangeoffline.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`OfflineStaticRangeInversionsQuery`](docs/rangeoffline.md#offlinestaticrangeinversionsquery) | class | Offline static range inversion-count queries. |
| [`range_inversions`](docs/rangeoffline.md#range_inversions) | function | Answer static range inversion-count queries offline. |
| [`OfflineStaticRangeMexQuery`](docs/rangeoffline.md#offlinestaticrangemexquery) | class | Offline static range mex queries on an immutable integer array. |
| [`range_mex`](docs/rangeoffline.md#range_mex) | function | Answer static range mex queries offline on an immutable integer array. |
| [`OfflineStaticRangeXorBasisQuery`](docs/rangeoffline.md#offlinestaticrangexorbasisquery) | class | Answer subset XOR queries on half-open ranges of a fixed array. |
| [`range_frequency_sums`](docs/rangeoffline.md#range_frequency_sums) | function | Sum f(count) over distinct values in each half-open interval with Mo's algorithm. |

### [`rangestat.py`](docs/rangestat.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`StaticRangeOrderQuery`](docs/rangestat.md#staticrangeorderquery) | class | Static order-statistics queries on a non-negative integer array. |
| [`StaticRangeCountDistinctQuery`](docs/rangestat.md#staticrangecountdistinctquery) | class | Static range distinct-count queries. |
| [`range_distinct`](docs/rangestat.md#range_distinct) | function | Answer static range distinct-count queries. |
| [`StaticRangeMajorityQuery`](docs/rangestat.md#staticrangemajorityquery) | class | Static range strict-majority queries. |
| [`StaticRangeModeQuery`](docs/rangestat.md#staticrangemodequery) | class | Static range mode query with sqrt decomposition. |

### [`stack.py`](docs/stack.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`matched_interval_areas`](docs/stack.md#matched_interval_areas) | function | Compute merged areas for matched character intervals. |
| [`cartesian_parents`](docs/stack.md#cartesian_parents) | function | Return parent indices of the min-Cartesian tree, using -1 for the root. |
| [`cartesian_tree`](docs/stack.md#cartesian_tree) | function | Build a Cartesian tree from the given sequence of comparable elements. |
| [`largest_rectangle_area`](docs/stack.md#largest_rectangle_area) | function | Return the largest rectangle area in a histogram. |
| [`previous_smaller_indices`](docs/stack.md#previous_smaller_indices) | function | Find the nearest smaller element to the left of each index. |
| [`previous_greater_indices`](docs/stack.md#previous_greater_indices) | function | Find the nearest greater element to the left of each index. |
| [`next_smaller_indices`](docs/stack.md#next_smaller_indices) | function | Find the nearest smaller element to the right of each index. |
| [`next_greater_indices`](docs/stack.md#next_greater_indices) | function | Find the nearest greater element to the right of each index. |
| [`sum_subarray_minimums`](docs/stack.md#sum_subarray_minimums) | function | Sum the minimum values of all nonempty contiguous subarrays. |
| [`sum_subarray_maximums`](docs/stack.md#sum_subarray_maximums) | function | Sum the maximum values of all nonempty contiguous subarrays. |
| [`min_sums_by_length`](docs/stack.md#min_sums_by_length) | function | Return the sum of window minima for each length from 1 to n, in order. |
| [`max_sums_by_length`](docs/stack.md#max_sums_by_length) | function | Return the sum of window maxima for each length from 1 to n, in order. |
| [`SuffixMinSum`](docs/stack.md#suffixminsum) | class | Maintain the weighted sum of minima of all nonempty suffixes. |
| [`SuffixMaxSum`](docs/stack.md#suffixmaxsum) | class | Maintain the weighted sum of maxima of all nonempty suffixes. |

### [`subseq.py`](docs/subseq.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`lis_length`](docs/subseq.md#lis_length) | function | Return the LIS length, allowing nondecreasing subsequences if strict=False. |
| [`lis_lengths_ending_at`](docs/subseq.md#lis_lengths_ending_at) | function | Return the longest increasing subsequence length ending at each index. |
| [`lis_lengths_starting_at`](docs/subseq.md#lis_lengths_starting_at) | function | Return the longest increasing subsequence length starting at each index. |
| [`lis_membership`](docs/subseq.md#lis_membership) | function | Mark indices belonging to at least one LIS of the whole array. |
| [`offline_prefix_lis`](docs/subseq.md#offline_prefix_lis) | function | Answer LIS length queries on prefixes with inclusive value bounds. |
| [`lis`](docs/subseq.md#lis) | function | Return one longest increasing subsequence. |
| [`number_of_subsequences`](docs/subseq.md#number_of_subsequences) | function | Count distinct subsequences modulo ``mod``. |
| [`bitonic_length`](docs/subseq.md#bitonic_length) | function | Return the longest subsequence length that increases then decreases. |
| [`minimum_non_adjacent_sums`](docs/subseq.md#minimum_non_adjacent_sums) | function | Return minimum sums for every feasible non-adjacent selection size. |
| [`maximum_non_adjacent_sums`](docs/subseq.md#maximum_non_adjacent_sums) | function | Return maximum sums for every feasible non-adjacent selection size. |

### [`window.py`](docs/window.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`count_subarrays_with_sum`](docs/window.md#count_subarrays_with_sum) | function | Count non-empty contiguous subarrays whose sum is exactly ``target``. |
| [`count_sum_at_most`](docs/window.md#count_sum_at_most) | function | Count non-empty contiguous subarrays whose sum is at most ``upper``. |
| [`shortest_sum_at_least`](docs/window.md#shortest_sum_at_least) | function | Return the shortest nonempty subarray length with sum >= lower, or 0. |
| [`min_cover_length`](docs/window.md#min_cover_length) | function | Return the shortest contiguous window covering a required multiset. |
| [`sliding_argmin`](docs/window.md#sliding_argmin) | function | Return the leftmost minimum's absolute index in each length-k window. |
| [`sliding_argmax`](docs/window.md#sliding_argmax) | function | Return the leftmost maximum's absolute index in each length-k window. |
| [`sliding_minimum`](docs/window.md#sliding_minimum) | function | Return the minimum value in each length-k window, from left to right. |
| [`sliding_maximum`](docs/window.md#sliding_maximum) | function | Return the maximum value in each length-k window, from left to right. |
| [`max_subarray_sum`](docs/window.md#max_subarray_sum) | function | Return the largest sum of a nonempty contiguous subarray. |
| [`max_circular_sum`](docs/window.md#max_circular_sum) | function | Return the largest nonempty subarray sum with wraparound allowed. |
| [`count_at_most_k_distinct`](docs/window.md#count_at_most_k_distinct) | function | Count nonempty subarrays containing at most k different values. |
| [`longest_unique_window`](docs/window.md#longest_unique_window) | function | Return the longest contiguous length with no repeated value. |
| [`sum_distinct_counts`](docs/window.md#sum_distinct_counts) | function | Sum the number of distinct values over all nonempty subarrays. |
| [`SubarraySummary`](docs/window.md#subarraysummary) | class | Total and maximum nonempty prefix, suffix and subarray sums. |

<!-- END GENERATED API -->
