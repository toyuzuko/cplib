#!/usr/bin/env python3

from collections import Counter, defaultdict, deque
from collections.abc import Hashable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from typing import TypeVar

from cplib.tools.type import KeyT


HashableT = TypeVar('HashableT', bound=Hashable)


def count_subarrays_with_sum(arr: Sequence[int], target: int) -> int:
    """
    Count non-empty contiguous subarrays whose sum is exactly ``target``.

    Args:
        arr: Integer sequence.
        target: Target subarray sum.

    Returns:
        Number of contiguous subarrays with sum equal to ``target``.

    Time Complexity:
        O(n), where ``n`` is ``len(arr)``.

    Space Complexity:
        O(n)

    Examples:
        >>> count_subarrays_with_sum([1, -1, 1], 1)
        3
    """
    counts: defaultdict[int, int] = defaultdict(int)
    counts[0] = 1
    prefix = 0
    result = 0
    for value in arr:
        prefix += value
        result += counts[prefix - target]
        counts[prefix] += 1
    return result


def count_sum_at_most(arr: Sequence[int], upper: int) -> int:
    """
    Count non-empty contiguous subarrays whose sum is at most ``upper``.

    Args:
        arr: Non-negative integer sequence.
        upper: Inclusive upper bound for subarray sums.

    Returns:
        Number of contiguous subarrays with sum at most ``upper``.

    Raises:
        ValueError: If ``arr`` contains a negative value.

    Time Complexity:
        O(n), where ``n`` is ``len(arr)``.

    Space Complexity:
        O(1)

    Examples:
        >>> count_sum_at_most([1, 2, 1], 3)
        5
    """
    if upper < 0:
        if any(value < 0 for value in arr):
            raise ValueError('all values must be non-negative')
        return 0

    left = 0
    total = 0
    result = 0
    for right, value in enumerate(arr):
        if value < 0:
            raise ValueError('all values must be non-negative')
        total += value
        while total > upper:
            total -= arr[left]
            left += 1
        result += right - left + 1
    return result


def shortest_sum_at_least(arr: Sequence[int], lower: int) -> int:
    """Return the shortest nonempty subarray length with sum >= lower, or 0.

    Signed values are allowed. On nonnegative input, a sliding window
    suffices. With negative values, keep increasing prefix sums in a deque.

    Time Complexity:
        O(n)

    Space Complexity:
        O(1) for nonnegative input, O(n) otherwise

    Examples:
        >>> shortest_sum_at_least([2, -1, 2], 3)
        3
        >>> shortest_sum_at_least([0], 0)
        1
        >>> shortest_sum_at_least([1, 2], 4)
        0
    """
    if lower <= 0:
        return int(any(x >= lower for x in arr))

    best = len(arr) + 1
    if all(x >= 0 for x in arr):
        left = total = 0
        for right, x in enumerate(arr, 1):
            total += x
            while total >= lower:
                best = min(best, right - left)
                total -= arr[left]
                left += 1
    else:
        prefix = 0
        starts = deque([(0, 0)])
        for right, x in enumerate(arr, 1):
            prefix += x
            while starts and prefix - starts[0][1] >= lower:
                best = min(best, right - starts.popleft()[0])
            # A later start with a smaller prefix dominates earlier ones.
            while starts and starts[-1][1] >= prefix:
                starts.pop()
            starts.append((right, prefix))
    return 0 if best > len(arr) else best


def min_cover_length(arr: Sequence[HashableT], required: Iterable[HashableT]) -> int:
    """
    Return the shortest contiguous window covering a required multiset.

    Args:
        arr: Sequence to search.
        required: Required values with multiplicities.

    Returns:
        Minimum window length, or ``0`` if no window covers ``required``.
        If ``required`` is empty, returns ``0``.

    Time Complexity:
        O(n + k), where ``n`` is ``len(arr)`` and ``k`` is the number of
        required elements including multiplicities.

    Space Complexity:
        O(d), where ``d`` is the number of distinct required values.

    Examples:
        >>> min_cover_length('abaca', 'aac')  # 'aca' contains two copies of 'a'.
        3
    """
    need = Counter(required)
    if not need:
        return 0

    have: defaultdict[HashableT, int] = defaultdict(int)
    satisfied = 0
    distinct_required = len(need)
    left = 0
    best = len(arr) + 1

    for right, value in enumerate(arr):
        if value in need:
            have[value] += 1
            if have[value] == need[value]:
                satisfied += 1

        while satisfied == distinct_required:
            length = right - left + 1
            if length < best:
                best = length
            removed = arr[left]
            if removed in need:
                if have[removed] == need[removed]:
                    satisfied -= 1
                have[removed] -= 1
            left += 1

    return 0 if best == len(arr) + 1 else best


def _sliding_indices(arr: Sequence[KeyT], k: int, *, minimum: bool) -> Iterator[int]:
    if not 1 <= k <= len(arr):
        raise ValueError('window size must satisfy 1 <= k <= len(arr)')
    candidates: deque[int] = deque()
    for i, value in enumerate(arr):
        if candidates and candidates[0] <= i - k:
            candidates.popleft()
        while candidates:
            last = arr[candidates[-1]]
            if not (value < last if minimum else last < value):
                break
            candidates.pop()
        candidates.append(i)
        if i + 1 >= k:
            yield candidates[0]


def sliding_argmin(arr: Sequence[KeyT], k: int) -> list[int]:
    """Return the leftmost minimum's absolute index in each length-k window.

    Raises ValueError unless 1 <= k <= len(arr).

    Time Complexity:
        O(n)

    Space Complexity:
        O(k) excluding output

    Examples:
        >>> sliding_argmin([3, 1, 1, 4, 2], 3)
        [1, 1, 2]
    """
    return list(_sliding_indices(arr, k, minimum=True))


def sliding_argmax(arr: Sequence[KeyT], k: int) -> list[int]:
    """Return the leftmost maximum's absolute index in each length-k window.

    Raises ValueError unless 1 <= k <= len(arr).

    Time Complexity:
        O(n)

    Space Complexity:
        O(k) excluding output

    Examples:
        >>> sliding_argmax([3, 1, 1, 4, 2], 3)
        [0, 3, 3]
    """
    return list(_sliding_indices(arr, k, minimum=False))


def sliding_minimum(arr: Sequence[KeyT], k: int) -> list[KeyT]:
    """Return the minimum value in each length-k window, from left to right.

    Raises ValueError unless 1 <= k <= len(arr).

    Time Complexity:
        O(n)

    Space Complexity:
        O(k) excluding output

    Examples:
        >>> sliding_minimum([3, 1, 1, 4, 2], 3)
        [1, 1, 1]
    """
    return [arr[i] for i in _sliding_indices(arr, k, minimum=True)]


def sliding_maximum(arr: Sequence[KeyT], k: int) -> list[KeyT]:
    """Return the maximum value in each length-k window, from left to right.

    Raises ValueError unless 1 <= k <= len(arr).

    Time Complexity:
        O(n)

    Space Complexity:
        O(k) excluding output

    Examples:
        >>> sliding_maximum([3, 1, 1, 4, 2], 3)
        [3, 4, 4]
    """
    return [arr[i] for i in _sliding_indices(arr, k, minimum=False)]


def max_subarray_sum(arr: Sequence[int]) -> int:
    """Return the largest sum of a nonempty contiguous subarray.

    Raises ValueError on empty input. Kadane's recurrence either extends
    the previous suffix or starts a new one at the current element.

    Time Complexity:
        O(n)

    Space Complexity:
        O(1)

    Examples:
        >>> max_subarray_sum([5, -3, 5])
        7
        >>> max_subarray_sum([-4, -1, -3])
        -1
    """
    if not arr:
        raise ValueError('arr must be non-empty')
    best = ending = arr[0]
    for i in range(1, len(arr)):
        ending = arr[i] + max(0, ending)
        best = max(best, ending)
    return best


def max_circular_sum(arr: Sequence[int]) -> int:
    """Return the largest nonempty subarray sum with wraparound allowed.

    Each position may be used at most once. Raises ValueError on empty input.

    Time Complexity:
        O(n)

    Space Complexity:
        O(1)

    Examples:
        >>> max_circular_sum([5, -3, 5])  # Last and first positions
        10
    """
    best = max_subarray_sum(arr)
    if best <= 0:
        return best
    # A wrapping subarray omits one contiguous interval.
    total = worst = ending = 0
    for x in arr:
        total += x
        ending = x + min(0, ending)
        worst = min(worst, ending)
    return max(best, total - worst)


def count_at_most_k_distinct(arr: Sequence[HashableT], k: int) -> int:
    """Count nonempty subarrays containing at most k different values.

    Time Complexity:
        O(n) expected

    Space Complexity:
        O(min(n, k)) for positive k

    Examples:
        >>> count_at_most_k_distinct('abac', 2)
        8
    """
    if k <= 0:
        return 0
    counts: Counter[HashableT] = Counter()
    left = total = 0
    for right, x in enumerate(arr):
        counts[x] += 1
        while len(counts) > k:
            y = arr[left]
            counts[y] -= 1
            if not counts[y]:
                del counts[y]
            left += 1
        total += right - left + 1
    return total


def longest_unique_window(arr: Sequence[HashableT]) -> int:
    """Return the longest contiguous length with no repeated value.

    Time Complexity:
        O(n) expected

    Space Complexity:
        O(d) for d distinct values

    Examples:
        >>> longest_unique_window('abaca')  # 'bac'
        3
    """
    last: dict[HashableT, int] = {}
    left = best = 0
    for i, x in enumerate(arr):
        left = max(left, last.get(x, -1) + 1)
        best = max(best, i - left + 1)
        last[x] = i
    return best


def sum_distinct_counts(arr: Sequence[HashableT]) -> int:
    """Sum the number of distinct values over all nonempty subarrays.

    Time Complexity:
        O(n) expected

    Space Complexity:
        O(d) for d distinct values

    Examples:
        >>> sum_distinct_counts('aba')  # 1 + 1 + 1 + 2 + 2 + 2
        9
    """
    last: dict[HashableT, int] = {}
    total = 0
    for i, x in enumerate(arr):
        # Count the intervals where i is the first occurrence of x.
        total += (i - last.get(x, -1)) * (len(arr) - i)
        last[x] = i
    return total


@dataclass(frozen=True, slots=True)
class SubarraySummary:
    """Total and maximum nonempty prefix, suffix and subarray sums.

    Use None for the empty interval. Negate inputs and outputs for minima.

    Space Complexity:
        O(1)

    Examples:
        >>> SubarraySummary.merge(SubarraySummary.single(-3), SubarraySummary.single(2))
        SubarraySummary(total=-1, prefix=-1, suffix=2, best=2)
    """

    total: int
    prefix: int
    suffix: int
    best: int

    @staticmethod
    def single(value: int) -> 'SubarraySummary':
        """Summarize one element in O(1) time.

        Examples:
            >>> SubarraySummary.single(-2).best
            -2
        """
        return SubarraySummary(value, value, value, value)

    @staticmethod
    def merge(left: 'SubarraySummary | None', right: 'SubarraySummary | None') -> 'SubarraySummary | None':
        """Summarize concatenation in O(1) time.

        Examples:
            >>> left = SubarraySummary.single(3)
            >>> SubarraySummary.merge(left, SubarraySummary.single(2)).best
            5
        """
        if left is None or right is None:
            return right if left is None else left
        return SubarraySummary(
            left.total + right.total,
            max(left.prefix, left.total + right.prefix),
            max(right.suffix, right.total + left.suffix),
            max(left.best, right.best, left.suffix + right.prefix),
        )

    @staticmethod
    def merge_prefix(
        left: tuple[int, int] | None, right: tuple[int, int] | None,
    ) -> tuple[int, int] | None:
        """Merge just the total and maximum nonempty prefix in O(1) time.

        Examples:
            >>> SubarraySummary.merge_prefix((2, 4), (1, 3))
            (3, 5)
        """
        if left is None or right is None:
            return right if left is None else left
        return left[0] + right[0], max(left[1], left[0] + right[1])
