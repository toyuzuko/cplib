# cplib.algorithm

[日本語](README.ja.md)

`cplib.algorithm` contains common competitive-programming algorithms. Knapsack and SAT solvers now live in [optimization](../optimization/README.md). Their original import paths remain available.

See the [API reference](#api-reference) for signatures, examples and operation costs.

## Choosing an algorithm

| Task | Start with | What to check |
| --- | --- | --- |
| Locate a boundary | [`binary_search`](docs/bisearch.md#binary_search) | The predicate changes truth value once. Supply one false and one true endpoint. |
| Find duplicates in sorted data | [`bisect_left`](docs/bisearch.md#bisect_left) and [`bisect_right`](docs/bisearch.md#bisect_right) | Their difference counts equal keys. Both endpoints can equal the array length. |
| Find the earliest prefix satisfying each query | [`ParallelBinarySearch`](docs/bisearch.md#parallelbinarysearch) | Each predicate must stay true as the prefix grows. |
| Reorder offline range queries | [`Mo`](docs/mo.md#mo) or [`RollbackMo`](docs/mo.md#rollbackmo) | Use rollback when it is easier to undo recent changes than to delete arbitrary elements. |
| Sort or combine sequences | [Sorting and set operations](docs/sort.md) | Check whether the operation changes the input and whether it requires sorted sequences. |

## Quick start

Suppose each trip carries at most `capacity` items. To transport 23 items
in at most five trips, search for the smallest feasible positive capacity.

```python
from cplib.algorithm import binary_search

capacity = binary_search(0, 23, lambda size: 5 * size >= 23)
assert capacity == 5
```

Greedy choices need a proof for the input at hand. With coins of values
1, 3 and 4, taking the largest coin first uses three coins for 6. The
[dynamic program](docs/dp.md#minimum_coin_count) finds the two threes.

```python
from cplib.algorithm import greedy_coin_count, minimum_coin_count

coins = [1, 3, 4]
assert greedy_coin_count(coins, 6) == 3
assert minimum_coin_count(coins, 6) == 2
```

For LIS, LCS and sliding windows, see [sequence](../sequence/README.md).
The [knapsack](../optimization/docs/knapsack.md) and [SAT](../optimization/docs/sat.md)
pages document the solvers available through older import paths.

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package algorithm
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`bisearch.py`](docs/bisearch.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`binary_search`](docs/bisearch.md#binary_search) | function | Find the boundary of a monotone integer predicate. |
| [`float_binary_search`](docs/bisearch.md#float_binary_search) | function | Find an approximate boundary of a monotone real predicate. |
| [`bisect_left`](docs/bisearch.md#bisect_left) | function | Return the first index ``i`` such that ``arr[i] >= x``. |
| [`bisect_right`](docs/bisearch.md#bisect_right) | function | Return the first index ``i`` such that ``arr[i] > x``. |
| [`ParallelBinarySearch`](docs/bisearch.md#parallelbinarysearch) | class | Schedule multiple first-true searches on a growing prefix. |

### [`dp.py`](docs/dp.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`fibonacci_number`](docs/dp.md#fibonacci_number) | function | Return the n-th term of a Fibonacci-type sequence. |
| [`minimum_coin_count`](docs/dp.md#minimum_coin_count) | function | Return the minimum number of unlimited coins needed to make ``amount``. |
| [`matrix_chain_multiplication_cost`](docs/dp.md#matrix_chain_multiplication_cost) | function | Return the minimum scalar multiplication count for a matrix chain. |
| [`optimal_binary_search_tree_cost`](docs/dp.md#optimal_binary_search_tree_cost) | function | Return the minimum expected search cost of an optimal binary search tree. |

### [`greedy.py`](docs/greedy.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`maximum_profit`](docs/greedy.md#maximum_profit) | function | Return the maximum difference ``prices[j] - prices[i]`` for ``i < j``. |
| [`greedy_coin_count`](docs/greedy.md#greedy_coin_count) | function | Return the number of coins chosen by the standard greedy algorithm. |
| [`max_non_overlapping_intervals`](docs/greedy.md#max_non_overlapping_intervals) | function | Return the maximum number of non-overlapping intervals. |
| [`huffman_encoded_length`](docs/greedy.md#huffman_encoded_length) | function | Return the minimum encoded length for Huffman coding. |

### [`mo.py`](docs/mo.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`hilbert_order`](docs/mo.md#hilbert_order) | function | Return the Hilbert-curve index of a point in a square grid. |
| [`Mo`](docs/mo.md#mo) | class | Standard Mo's algorithm scheduler for half-open range queries. |
| [`HilbertMo`](docs/mo.md#hilbertmo) | class | Mo's algorithm variant that sorts queries by Hilbert order. |
| [`RollbackMo`](docs/mo.md#rollbackmo) | class | Rollback Mo's algorithm for data structures without deletions. |

### [`search.py`](docs/search.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`solve_n_queens`](docs/search.md#solve_n_queens) | function | Return one N-Queens placement satisfying fixed queens. |
| [`sliding_puzzle_distance`](docs/search.md#sliding_puzzle_distance) | function | Return the shortest solution length of a rectangular sliding puzzle. |

### [`sort.py`](docs/sort.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`insertion_sort`](docs/sort.md#insertion_sort) | function | Return a copy sorted within each gap-spaced subsequence by insertion sort. |
| [`bubble_sort`](docs/sort.md#bubble_sort) | function | Return a stably sorted copy using bubble sort. |
| [`selection_sort`](docs/sort.md#selection_sort) | function | Return a sorted copy using selection sort. |
| [`shell_sort`](docs/sort.md#shell_sort) | function | Return a sorted copy using shell sort. |
| [`merge_sort`](docs/sort.md#merge_sort) | function | Return a stably sorted copy of ``arr`` using the given comparator. |
| [`intro_sort`](docs/sort.md#intro_sort) | function | Return a sorted copy using introsort with the given comparator. |
| [`includes_sorted`](docs/sort.md#includes_sorted) | function | Return whether sorted ``values`` contains all sorted ``targets``. |
| [`sorted_set_union`](docs/sort.md#sorted_set_union) | function | Return the union of two sorted unique sequences. |
| [`sorted_set_intersection`](docs/sort.md#sorted_set_intersection) | function | Return the intersection of two sorted unique sequences. |
| [`sorted_set_difference`](docs/sort.md#sorted_set_difference) | function | Return the sorted set difference ``a - b``. |
| [`sorted_set_symmetric_difference`](docs/sort.md#sorted_set_symmetric_difference) | function | Return the symmetric difference of two sorted unique sequences. |
| [`counting_sort`](docs/sort.md#counting_sort) | function | Return the sorted values using counting sort. |
| [`partition`](docs/sort.md#partition) | function | Return a copy partitioned by the last element as pivot. |
| [`quick_sort`](docs/sort.md#quick_sort) | function | Return a sorted copy using iterative Lomuto quicksort. |
| [`minimum_cost_sort`](docs/sort.md#minimum_cost_sort) | function | Return the minimum swap cost needed to sort values in ascending order. |

<!-- END GENERATED API -->
