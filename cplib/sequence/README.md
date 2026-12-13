# cplib.sequence

`cplib.sequence` contains sequence, range-query, and permutation algorithms.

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
| `static_range_lis` | `range_lis` |

## Modules

### `alignment.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `edit_distance` | function | `edit_distance(s: Sequence[object], t: Sequence[object], insert_cost: int = 1, delete_cost: int…` | Return the weighted edit distance between two sequences. | Time: O(nm), where ``n = len(s)`` and ``m = len(t)``. |
| `lcs_length` | function | `lcs_length(s: Sequence[object], t: Sequence[object]) -> int` | Return the length of a longest common subsequence using equality only. | Time: O(nm) |
| `lcs` | function | `lcs(s: Sequence[T], t: Sequence[T]) -> list[T]` | Return one longest common subsequence as a list, using Hirschberg's algorithm. | Time: O(nm) |
| `bit_lcs_length` | function | `bit_lcs_length(s: Sequence[Hashable], t: Sequence[Hashable]) -> int` | Return the LCS length using integer bitsets for hashable elements. | Time: O(n ceil(m / w)) expected word operations |

### `grid.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `grid_square_area` | function | `grid_square_area(grid: Sequence[Sequence[int]], available_value: int = 0) -> int` | Return the largest square area consisting only of one cell value. | Time: O(hw), where ``h`` and ``w`` are grid dimensions. |
| `count_squares_in_grid` | function | `count_squares_in_grid(grid: Sequence[Sequence[int]], available_value: int = 0) -> int` | Count square subgrids consisting only of one cell value. | Time: O(hw), where ``h`` and ``w`` are grid dimensions. |
| `grid_rectangle_area` | function | `grid_rectangle_area(grid: Sequence[Sequence[int]], available_value: int = 0) -> int` | Return the largest rectangle area consisting only of one cell value. | Time: O(hw), where ``h`` and ``w`` are grid dimensions. |
| `count_rectangles_in_grid` | function | `count_rectangles_in_grid(grid: Sequence[Sequence[int]], available_value: int = 0) -> int` | Count rectangular subgrids consisting only of one cell value. | Time: O(hw), where ``h`` and ``w`` are grid dimensions. |

### `permutation.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `next_permutation` | function | `next_permutation(perm: list[int]) -> bool` | Find the next lexicographically greater permutation of a sequence. | Time: O(n) |
| `prev_permutation` | function | `prev_permutation(perm: list[int]) -> bool` | Find the previous lexicographically smaller permutation of a sequence. | Time: O(n) |
| `count_inversions` | function | `count_inversions(arr: Sequence[KeyT]) -> int` | Count inversions in a sequence. | Time: O(n log n), where ``n = len(arr)``. |
| `is_permutation` | function | `is_permutation(p: Sequence[int]) -> bool` | Return whether p contains every integer in range(len(p)) exactly once. | Time: O(n) |
| `inverse_permutation` | function | `inverse_permutation(p: Sequence[int]) -> list[int]` | Return the inverse permutation, with result[p[i]] equal to i. | Time: O(n) |
| `compose_permutations` | function | `compose_permutations(p: Sequence[int], q: Sequence[int]) -> list[int]` | Return the composition p after q, with result[i] equal to p[q[i]]. | Time: O(n) |
| `permutation_cycles` | function | `permutation_cycles(p: Sequence[int]) -> list[list[int]]` | Decompose a permutation into cycles, including fixed points. | Time: O(n) |
| `permutation_power` | function | `permutation_power(p: Sequence[int], k: int) -> list[int]` | Return the k-th power of a permutation under composition. | Time: O(n) assuming constant-time remainder |
| `permutation_rank` | function | `permutation_rank(p: Sequence[int]) -> int` | Return the zero-based lexicographic rank of a permutation of range(n). | Time: O(n log n) excluding big-integer costs |
| `permutation_unrank` | function | `permutation_unrank(n: int, rank: int) -> list[int]` | Return the permutation of range(n) at a zero-based lexicographic rank. | Time: O(n log n) excluding big-integer costs |

### `rangelis.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `StaticRangeLISQuery` | class | `StaticRangeLISQuery(p: Sequence[int])` | Static range LIS queries on a permutation. | Space: O(n log n) |
| `range_lis` | function | `range_lis(p: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]` | Answer static range LIS queries on a permutation. | Time: O(n log^2 n + q log n) |

### `rangeoffline.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `OfflineStaticRangeInversionsQuery` | class | `OfflineStaticRangeInversionsQuery(arr: Sequence[int], block_size: int \| None = None)` | Offline static range inversion-count queries. | Space: O(n + q) |
| `range_inversions` | function | `range_inversions(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]` | Answer static range inversion-count queries offline. | Time: O((n + q) sqrt(n) log n) with the standard Mo ordering |
| `OfflineStaticRangeMexQuery` | class | `OfflineStaticRangeMexQuery(n: int, arr: Sequence[int])` | Offline static range mex queries on an immutable integer array. | Space: O(n + q) |
| `range_mex` | function | `range_mex(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]` | Answer static range mex queries offline on an immutable integer array. | Time: O((n + q) log n) |

### `rangestat.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `StaticRangeOrderQuery` | class | `StaticRangeOrderQuery(arr: Sequence[int], log: int \| None = None)` | Static order-statistics queries on a non-negative integer array. | Space: O(n log V) |
| `StaticRangeCountDistinctQuery` | class | `StaticRangeCountDistinctQuery(arr: Sequence[int])` | Static range distinct-count queries. | Space: O(n log n) |
| `range_distinct` | function | `range_distinct(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]` | Answer static range distinct-count queries. | Time: O(n log n + q log n) |
| `StaticRangeMajorityQuery` | class | `StaticRangeMajorityQuery(arr: Sequence[int])` | Static range strict-majority queries. | Space: O(n) |
| `StaticRangeModeQuery` | class | `StaticRangeModeQuery(n: int, arr: Sequence[int])` | Static range mode query with sqrt decomposition. | Space: O(n + num_blocks^2) |

### `stack.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `matched_interval_areas` | function | `matched_interval_areas(text: str, open_char: str = '(', close_char: str = ')', area_func: Calla…` | Compute merged areas for matched character intervals. | Time: O(n) |
| `cartesian_parents` | function | `cartesian_parents(arr: Sequence[KeyT]) -> list[int]` | Return parent indices of the min-Cartesian tree, using -1 for the root. | Time: O(n) |
| `cartesian_tree` | function | `cartesian_tree(arr: Sequence[KeyT]) -> Tree` | Build a Cartesian tree from the given sequence of comparable elements. | Time: O(n) |
| `largest_rectangle_area` | function | `largest_rectangle_area(histogram: Sequence[int]) -> int` | Return the largest rectangle area in a histogram. | Time: O(n), where ``n`` is ``len(histogram)``. |
| `previous_smaller_indices` | function | `previous_smaller_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]` | Find the nearest smaller element to the left of each index. | Time: O(n) |
| `previous_greater_indices` | function | `previous_greater_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]` | Find the nearest greater element to the left of each index. | Time: O(n) |
| `next_smaller_indices` | function | `next_smaller_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]` | Find the nearest smaller element to the right of each index. | Time: O(n) |
| `next_greater_indices` | function | `next_greater_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]` | Find the nearest greater element to the right of each index. | Time: O(n) |
| `sum_subarray_minimums` | function | `sum_subarray_minimums(arr: Sequence[int]) -> int` | Sum the minimum values of all nonempty contiguous subarrays. | Time: O(n) |
| `sum_subarray_maximums` | function | `sum_subarray_maximums(arr: Sequence[int]) -> int` | Sum the maximum values of all nonempty contiguous subarrays. | Time: O(n) |
| `min_sums_by_length` | function | `min_sums_by_length(arr: Sequence[int]) -> list[int]` | Return the sum of window minima for each length from 1 to n, in order. | Time: O(n) |
| `max_sums_by_length` | function | `max_sums_by_length(arr: Sequence[int]) -> list[int]` | Return the sum of window maxima for each length from 1 to n, in order. | Time: O(n) |
| `SuffixMinSum` | class | `SuffixMinSum()` | Maintain the weighted sum of minima of all nonempty suffixes. | Space: O(n) after n pushes |
| `SuffixMaxSum` | class | `SuffixMaxSum()` | Maintain the weighted sum of maxima of all nonempty suffixes. | Space: O(n) after n pushes |

### `subseq.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `lis_length` | function | `lis_length(arr: Sequence[int], *, strict: bool = True) -> int` | Return the LIS length, allowing nondecreasing subsequences if strict=False. | Time: O(n log n) |
| `lis_lengths_ending_at` | function | `lis_lengths_ending_at(arr: Sequence[int], *, strict: bool = True) -> list[int]` | Return the longest increasing subsequence length ending at each index. | Time: O(n log n) |
| `lis_lengths_starting_at` | function | `lis_lengths_starting_at(arr: Sequence[int], *, strict: bool = True) -> list[int]` | Return the longest increasing subsequence length starting at each index. | Time: O(n log n) |
| `lis_membership` | function | `lis_membership(arr: Sequence[int], *, strict: bool = True) -> list[bool]` | Mark indices belonging to at least one LIS of the whole array. | Time: O(n log n) |
| `offline_prefix_lis` | function | `offline_prefix_lis(arr: Sequence[int], queries: Sequence[tuple[int, int]], *, strict: bool = Tr…` | Answer LIS length queries on prefixes with inclusive value bounds. | Time: O((n + q) log(n + 2)) |
| `lis` | function | `lis(arr: Sequence[int], return_idx: bool = False, *, strict: bool = True) -> list[int]` | Return one longest increasing subsequence. | Time: ``O(n log n)`` |
| `number_of_subsequences` | function | `number_of_subsequences(arr: list[int], mod: int) -> int` | Count distinct subsequences modulo ``mod``. | Time: ``O(n)`` |
| `bitonic_length` | function | `bitonic_length(arr: Sequence[int], *, strict: bool = True) -> int` | Return the longest subsequence length that increases then decreases. | Time: O(n log n) |

### `window.py`

| API | Kind | Signature | Summary | Complexity |
| --- | --- | --- | --- | --- |
| `count_subarrays_with_sum` | function | `count_subarrays_with_sum(arr: Sequence[int], target: int) -> int` | Count non-empty contiguous subarrays whose sum is exactly ``target``. | Time: O(n), where ``n`` is ``len(arr)``. |
| `count_sum_at_most` | function | `count_sum_at_most(arr: Sequence[int], upper: int) -> int` | Count non-empty contiguous subarrays whose sum is at most ``upper``. | Time: O(n), where ``n`` is ``len(arr)``. |
| `shortest_sum_at_least` | function | `shortest_sum_at_least(arr: Sequence[int], lower: int) -> int` | Return the shortest nonempty subarray length with sum >= lower, or 0. | Time: O(n) |
| `min_cover_length` | function | `min_cover_length(arr: Sequence[HashableT], required: Iterable[HashableT]) -> int` | Return the shortest contiguous window covering a required multiset. | Time: O(n + k), where ``n`` is ``len(arr)`` and ``k`` is the number of required elements including multiplicities. |
| `sliding_argmin` | function | `sliding_argmin(arr: Sequence[KeyT], k: int) -> list[int]` | Return the leftmost minimum's absolute index in each length-k window. | Time: O(n) |
| `sliding_argmax` | function | `sliding_argmax(arr: Sequence[KeyT], k: int) -> list[int]` | Return the leftmost maximum's absolute index in each length-k window. | Time: O(n) |
| `sliding_minimum` | function | `sliding_minimum(arr: Sequence[KeyT], k: int) -> list[KeyT]` | Return the minimum value in each length-k window, from left to right. | Time: O(n) |
| `sliding_maximum` | function | `sliding_maximum(arr: Sequence[KeyT], k: int) -> list[KeyT]` | Return the maximum value in each length-k window, from left to right. | Time: O(n) |
| `max_subarray_sum` | function | `max_subarray_sum(arr: Sequence[int]) -> int` | Return the largest sum of a nonempty contiguous subarray. | Time: O(n) |
| `max_circular_sum` | function | `max_circular_sum(arr: Sequence[int]) -> int` | Return the largest nonempty subarray sum with wraparound allowed. | Time: O(n) |
| `count_at_most_k_distinct` | function | `count_at_most_k_distinct(arr: Sequence[HashableT], k: int) -> int` | Count nonempty subarrays containing at most k different values. | Time: O(n) expected |
| `longest_unique_window` | function | `longest_unique_window(arr: Sequence[HashableT]) -> int` | Return the longest contiguous length with no repeated value. | Time: O(n) expected |
| `sum_distinct_counts` | function | `sum_distinct_counts(arr: Sequence[HashableT]) -> int` | Sum the number of distinct values over all nonempty subarrays. | Time: O(n) expected |
