#!/usr/bin/env python3

from bisect import bisect_left, bisect_right
from collections.abc import Sequence
from heapq import heapify, heappop, heappush


def _lis_append(tails: list[int], x: int, strict: bool) -> int:
    """Update minimum tails and return the best length ending at x."""
    i = bisect_left(tails, x) if strict else bisect_right(tails, x)
    if i == len(tails):
        tails.append(x)
    else:
        tails[i] = x
    return i + 1


def lis_length(arr: Sequence[int], *, strict: bool = True) -> int:
    """Return the LIS length, allowing nondecreasing subsequences if strict=False.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(L) for LIS length L

    Examples:
        >>> lis_length([1, 1, 3])
        2
        >>> lis_length([1, 1, 3], strict=False)
        3
    """
    tails: list[int] = []
    for x in arr:
        _lis_append(tails, x, strict)
    return len(tails)


def lis_lengths_ending_at(arr: Sequence[int], *, strict: bool = True) -> list[int]:
    """Return the longest increasing subsequence length ending at each index.

    Each subsequence includes that index. Set strict=False to allow equal values.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(n)

    Examples:
        >>> lis_lengths_ending_at([1, 4, 2, 3])
        [1, 2, 2, 3]
    """
    tails: list[int] = []
    return [_lis_append(tails, x, strict) for x in arr]


def lis_lengths_starting_at(arr: Sequence[int], *, strict: bool = True) -> list[int]:
    """Return the longest increasing subsequence length starting at each index.

    Each subsequence includes that index. Set strict=False to allow equal values.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(n)

    Examples:
        >>> lis_lengths_starting_at([1, 4, 2, 3])
        [3, 1, 2, 1]
    """
    tails: list[int] = []
    lengths = [_lis_append(tails, -x, strict) for x in reversed(arr)]
    lengths.reverse()
    return lengths


def lis_membership(arr: Sequence[int], *, strict: bool = True) -> list[bool]:
    """Mark indices belonging to at least one LIS of the whole array.

    Set strict=False to consider longest nondecreasing subsequences.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(n)

    Examples:
        >>> lis_membership([1, 4, 2, 2, 3])
        [True, False, True, True, True]
    """
    left = lis_lengths_ending_at(arr, strict=strict)
    right = lis_lengths_starting_at(arr, strict=strict)
    length = max(left, default=0)
    return [a + b - 1 == length for a, b in zip(left, right)]


def offline_prefix_lis(arr: Sequence[int], queries: Sequence[tuple[int, int]], *, strict: bool = True) -> list[int]:
    """Answer LIS length queries on prefixes with inclusive value bounds.

    A query (r, x) uses only values at most x from arr[:r]. Answers follow
    input order. Set strict=False to allow equal consecutive values.

    Raises:
        ValueError: If any r is outside [0, len(arr)].

    Time Complexity:
        O((n + q) log(n + 2))

    Space Complexity:
        O(n + q)

    Examples:
        >>> offline_prefix_lis([2, 4, 1, 3], [(2, 4), (4, 2), (0, 3)])
        [2, 1, 0]
    """
    buckets: list[list[tuple[int, int]]] = [[] for _ in range(len(arr) + 1)]
    for i, (r, x) in enumerate(queries):
        if not 0 <= r <= len(arr):
            raise ValueError('prefix length must satisfy 0 <= r <= n')
        buckets[r].append((i, x))

    tails: list[int] = []
    answers = [0] * len(queries)
    for r, value in enumerate(arr, 1):
        _lis_append(tails, value, strict)
        # A length is achievable iff its minimum tail is at most the bound.
        for i, bound in buckets[r]:
            answers[i] = bisect_right(tails, bound)
    return answers


def lis(arr: Sequence[int], return_idx: bool = False, *, strict: bool = True) -> list[int]:
    """Return one longest increasing subsequence.

    The implementation uses the standard patience-sorting style dynamic
    programming with binary search and reconstructs one valid LIS.

    Args:
        arr: Input array.
        return_idx: If true, return indices instead of values.
        strict: Set to False for a longest nondecreasing subsequence.

    Returns:
        One longest increasing subsequence. When ``return_idx=True``, returns
        the indices of the chosen subsequence in increasing order.

    Time Complexity:
        ``O(n log n)``

    Space Complexity:
        ``O(n)``

    Examples:
        >>> lis([10, 9, 2, 5, 3, 7, 101, 18])
        [2, 3, 7, 18]
        >>> lis([10, 9, 2, 5, 3, 7, 101, 18], return_idx=True)
        [2, 4, 5, 7]
    """
    lengths = lis_lengths_ending_at(arr, strict=strict)
    remaining = max(lengths, default=0)
    result = [0] * remaining
    for i in range(len(arr) - 1, -1, -1):
        if lengths[i] == remaining:
            remaining -= 1
            result[remaining] = i if return_idx else arr[i]
            if remaining == 0:
                break
    return result


def number_of_subsequences(arr: list[int], mod: int) -> int:
    """Count distinct subsequences modulo ``mod``.

    The count includes the empty subsequence. Equal values are handled with the
    standard last-occurrence DP recurrence.

    Args:
        arr: Input array.
        mod: Positive modulus for the result.

    Returns:
        Number of distinct subsequences modulo ``mod``, including the empty
        subsequence.

    Raises:
        ValueError: If ``mod`` is not positive.

    Time Complexity:
        ``O(n)``

    Space Complexity:
        ``O(k)`` where ``k`` is the number of distinct values.

    Examples:
        >>> # The distinct subsequences are: [], [1], [2], [1, 2], [2, 1], [1, 1], [1, 2, 1]. So the answer is 7.
        >>> number_of_subsequences([1, 2, 1], 100)
        7
    """
    if mod <= 0:
        raise ValueError('mod must be positive')
    dp = 1 % mod
    prev: dict[int, int] = {}
    for a in arr:
        previous_count = dp
        dp = (dp * 2 - prev.get(a, 0)) % mod
        prev[a] = previous_count
    return dp


def bitonic_length(arr: Sequence[int], *, strict: bool = True) -> int:
    """Return the longest subsequence length that increases then decreases.

    Either side of the peak may be empty. Set strict=False to allow ties
    on both sides. An empty input gives 0.

    Time Complexity:
        O(n log n)

    Space Complexity:
        O(n)

    Examples:
        >>> bitonic_length([1, 4, 2, 3, 1])  # One choice is 1, 2, 3, 1.
        4
    """
    left = lis_lengths_ending_at(arr, strict=strict)
    right = lis_lengths_ending_at(arr[::-1], strict=strict)
    return max((a + b - 1 for a, b in zip(left, reversed(right))), default=0)


def minimum_non_adjacent_sums(values: Sequence[int]) -> list[int]:
    """
    Return minimum sums for every feasible non-adjacent selection size.

    Args:
        values: Integer weights on a path. Negative weights are allowed.

    Returns:
        A list whose entry ``k`` is the minimum sum of exactly ``k`` elements
        with no two selected indices consecutive. It contains
        ``(len(values) + 1) // 2 + 1`` entries and starts with zero.
        The input is not modified.

    Examples:
        >>> minimum_non_adjacent_sums([3, 1, 4, 1, 5])
        [0, 1, 2, 12]
        >>> minimum_non_adjacent_sums([-5, -8, -5])
        [0, -8, -10]
        >>> minimum_non_adjacent_sums([])
        [0]

    Time Complexity:
        O(n log(n + 1)), where ``n`` is ``len(values)``.

    Space Complexity:
        O(n)
    """
    costs = list(values)
    n = len(costs)
    left = [i - 1 for i in range(n)]
    right = [i + 1 for i in range(n)]
    if n:
        right[-1] = -1
    alive = [True] * n
    heap = [(value, i) for i, value in enumerate(costs)]
    heapify(heap)
    result = [0]
    for _ in range((n + 1) // 2):
        value, i = heappop(heap)
        while not alive[i]:
            value, i = heappop(heap)
        result.append(result[-1] + value)
        l, r = left[i], right[i]
        if l == -1 or r == -1:
            # An endpoint cannot be exchanged for two neighbors. Delete it
            # and its sole neighbor, rather than using a finite sentinel.
            alive[i] = False
            if l != -1:
                alive[l] = False
                ll = left[l]
                if ll != -1:
                    right[ll] = -1
            if r != -1:
                alive[r] = False
                rr = right[r]
                if rr != -1:
                    left[rr] = -1
        else:
            # Contract the three vertices. Choosing this vertex in a later
            # step replaces the previous choice by its two neighbors.
            costs[i] = costs[l] + costs[r] - value
            alive[l] = alive[r] = False
            ll, rr = left[l], right[r]
            left[i], right[i] = ll, rr
            if ll != -1:
                right[ll] = i
            if rr != -1:
                left[rr] = i
            heappush(heap, (costs[i], i))
    return result


def maximum_non_adjacent_sums(values: Sequence[int]) -> list[int]:
    """
    Return maximum sums for every feasible non-adjacent selection size.

    Args:
        values: Integer weights on a path. Negative weights are allowed.

    Returns:
        A list whose entry ``k`` is the maximum sum of exactly ``k`` elements
        with no two selected indices consecutive. It contains
        ``(len(values) + 1) // 2 + 1`` entries and starts with zero.
        The input is not modified.

    Examples:
        >>> maximum_non_adjacent_sums([3, 1, 4, 1, 5])
        [0, 5, 9, 12]
        >>> maximum_non_adjacent_sums([-5, -8, -5])
        [0, -5, -10]
        >>> maximum_non_adjacent_sums([])
        [0]

    Time Complexity:
        O(n log(n + 1)), where ``n`` is ``len(values)``.

    Space Complexity:
        O(n)
    """
    return [-value for value in minimum_non_adjacent_sums([-value for value in values])]
