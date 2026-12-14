#!/usr/bin/env python3

from __future__ import annotations

import bisect
import math
from collections import defaultdict
from collections.abc import Sequence

from cplib.datastructure.wavelet import WaveletMatrix


class StaticRangeOrderQuery:
    """
    Static order-statistics queries on a non-negative integer array.

    The structure is a thin range-query wrapper around :class:`WaveletMatrix`.
    It supports frequency, rank/count, quantile, thresholded sums, and sums
    of the k smallest or largest elements.

    Args:
        arr: Input array of non-negative integers.
        log: Optional number of value bits. If omitted, it is inferred from
            the maximum value in ``arr``.

    Space Complexity:
        O(n log V)

    Examples:
        >>> order = StaticRangeOrderQuery([4, 1, 1, 3])
        >>> order.sum_k_largest(0, 4, 2)
        7
    """

    def __init__(self, arr: Sequence[int], log: int | None = None) -> None:
        """
        Initialize the static range order query structure.

        Args:
            arr: Input array of non-negative integers.
            log: Optional number of value bits.

        Returns:
            None.

        Raises:
            ValueError: If a value is negative or does not fit in ``log`` bits.

        Time Complexity:
            O(n log V)
        """
        self.arr = list(arr)
        self.n = len(self.arr)
        if log is None:
            max_value = max(self.arr, default=0)
            log = max(1, max_value.bit_length())
        if log <= 0:
            raise ValueError('log must be positive')
        self.log = log
        self.universe = 1 << log
        for value in self.arr:
            if not 0 <= value < self.universe:
                raise ValueError('all values must satisfy 0 <= value < 2**log')

        self.prefix_sum = [0] * (self.n + 1)
        for i, value in enumerate(self.arr):
            self.prefix_sum[i + 1] = self.prefix_sum[i] + value

        self.wm = WaveletMatrix(log)
        self.wm.build(self.arr)

    def _validate_range(self, l: int, r: int) -> None:
        if not 0 <= l <= r <= self.n:
            raise ValueError('query interval must satisfy 0 <= l <= r <= n')

    def range_sum(self, l: int, r: int) -> int:
        """
        Return the sum of ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.

        Returns:
            Sum of values in ``arr[l:r]``.

        Time Complexity:
            O(1)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).range_sum(1, 4)
            5
        """
        self._validate_range(l, r)
        return self.prefix_sum[r] - self.prefix_sum[l]

    def freq(self, l: int, r: int, x: int) -> int:
        """
        Count occurrences of ``x`` in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            x: Queried value.

        Returns:
            Number of occurrences of ``x`` in ``arr[l:r]``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).freq(0, 4, 1)
            2
        """
        self._validate_range(l, r)
        if not 0 <= x < self.universe:
            return 0
        return self.wm.range_freq(l, r, x)

    def count_lt(self, l: int, r: int, x: int) -> int:
        """
        Count values less than ``x`` in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            x: Exclusive upper bound.

        Returns:
            Number of values ``< x`` in ``arr[l:r]``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).count_lt(0, 4, 3)
            2
        """
        self._validate_range(l, r)
        if x <= 0:
            return 0
        if x >= self.universe:
            return r - l
        return self.wm.range_freq_lt(l, r, x)

    def count_le(self, l: int, r: int, x: int) -> int:
        """
        Count values at most ``x`` in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            x: Inclusive upper bound.

        Returns:
            Number of values ``<= x`` in ``arr[l:r]``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).count_le(0, 4, 3)
            3
        """
        return self.count_lt(l, r, x + 1)

    def count_between(self, l: int, r: int, lower: int, upper: int) -> int:
        """
        Count values in ``[lower, upper)`` in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            lower: Inclusive lower bound.
            upper: Exclusive upper bound.

        Returns:
            Number of values ``x`` satisfying ``lower <= x < upper``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).count_between(0, 4, 1, 3)
            2
        """
        if lower >= upper:
            self._validate_range(l, r)
            return 0
        return self.count_lt(l, r, upper) - self.count_lt(l, r, lower)

    def sum_lt(self, l: int, r: int, x: int) -> int:
        """
        Return the sum of values less than ``x`` in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            x: Exclusive upper bound.

        Returns:
            Sum of values ``< x`` in ``arr[l:r]``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).sum_lt(0, 4, 3)
            2
        """
        self._validate_range(l, r)
        if x <= 0:
            return 0
        if x >= self.universe:
            return self.range_sum(l, r)
        return self.wm.range_sum_lt(l, r, x)

    def sum_le(self, l: int, r: int, x: int) -> int:
        """
        Return the sum of values at most ``x`` in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            x: Inclusive upper bound.

        Returns:
            Sum of values ``<= x`` in ``arr[l:r]``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).sum_le(0, 4, 3)
            5
        """
        return self.sum_lt(l, r, x + 1)

    def sum_between(self, l: int, r: int, lower: int, upper: int) -> int:
        """
        Return the sum of values in ``[lower, upper)`` in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            lower: Inclusive lower bound.
            upper: Exclusive upper bound.

        Returns:
            Sum of values ``x`` satisfying ``lower <= x < upper``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).sum_between(0, 4, 1, 4)
            5
        """
        if lower >= upper:
            self._validate_range(l, r)
            return 0
        return self.sum_lt(l, r, upper) - self.sum_lt(l, r, lower)

    def kth_smallest(self, l: int, r: int, k: int) -> int:
        """
        Return the ``k``-th smallest value in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            k: Zero-based order index.

        Returns:
            The ``k``-th smallest value in ``arr[l:r]``.

        Raises:
            ValueError: If ``k`` is outside ``[0, r - l)``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).kth_smallest(0, 4, 2)
            3
        """
        self._validate_range(l, r)
        if not 0 <= k < r - l:
            raise ValueError('k must satisfy 0 <= k < r - l')
        return self.wm.quantile(l, r, k)

    def sum_k_smallest(self, l: int, r: int, k: int) -> int:
        """Sum the k smallest elements of ``arr[l:r]``, counting duplicates.

        Raises:
            ValueError: If the interval is invalid or k is outside [0, r - l].

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).sum_k_smallest(0, 4, 2)
            2
        """
        self._validate_range(l, r)
        if not 0 <= k <= r - l:
            raise ValueError('k must satisfy 0 <= k <= r - l')
        if k == 0:
            return 0
        if k == r - l:
            return self.range_sum(l, r)
        cutoff = self.kth_smallest(l, r, k - 1)
        return self.sum_lt(l, r, cutoff) + (k - self.count_lt(l, r, cutoff)) * cutoff

    def sum_k_largest(self, l: int, r: int, k: int) -> int:
        """Sum the k largest elements of ``arr[l:r]``, counting duplicates.

        Raises:
            ValueError: If the interval is invalid or k is outside [0, r - l].

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).sum_k_largest(0, 4, 2)
            7
        """
        return self.range_sum(l, r) - self.sum_k_smallest(l, r, r - l - k)

    def quantile(self, l: int, r: int, k: int) -> int:
        """
        Return the ``k``-th smallest value in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            k: Zero-based order index.

        Returns:
            The ``k``-th smallest value in ``arr[l:r]``.

        Time Complexity:
            O(log V)

        Examples:
            >>> StaticRangeOrderQuery([4, 1, 1, 3]).quantile(0, 4, 0)
            1
        """
        return self.kth_smallest(l, r, k)


class StaticRangeCountDistinctQuery:
    """
    Static range distinct-count queries.

    For each position, the previous occurrence index of the same value is
    stored in a wavelet matrix. The number of distinct values in ``arr[l:r]``
    is the number of positions ``i`` in ``[l, r)`` whose previous occurrence
    is smaller than ``l``.

    Args:
        arr: Input array.

    Space Complexity:
        O(n log n)

    Examples:
        >>> counts = StaticRangeCountDistinctQuery([3, 3, 1])
        >>> counts.count_distinct(0, 3)
        2
    """

    def __init__(self, arr: Sequence[int]) -> None:
        """
        Initialize the static range distinct-count structure.

        Args:
            arr: Input array.

        Returns:
            None.

        Time Complexity:
            O(n log n)
        """
        self.arr = list(arr)
        self.n = len(self.arr)
        last: dict[int, int] = {}
        previous = [0] * self.n
        for i, value in enumerate(self.arr):
            previous[i] = last.get(value, -1) + 1
            last[value] = i

        self.wm = WaveletMatrix(max(1, (self.n + 1).bit_length()))
        self.wm.build(previous)

    def count_distinct(self, l: int, r: int) -> int:
        """
        Return the number of distinct values in ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.

        Returns:
            Number of distinct values in ``arr[l:r]``.

        Raises:
            ValueError: If the query interval is outside ``[0, n]`` or ``l > r``.

        Time Complexity:
            O(log n)

        Examples:
            >>> StaticRangeCountDistinctQuery([3, 3, 1]).count_distinct(0, 2)
            1
        """
        if not 0 <= l <= r <= self.n:
            raise ValueError('query interval must satisfy 0 <= l <= r <= n')
        return self.wm.range_freq_lt(l, r, l + 1)

def range_distinct(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]:
    """
    Answer static range distinct-count queries.

    Args:
        arr: Input array.
        queries: Query intervals ``(l, r)`` representing ``arr[l:r]``.

    Returns:
        Distinct counts in the same order as ``queries``.

    Time Complexity:
        O(n log n + q log n)

    Space Complexity:
        O(n log n + q)

    Examples:
        >>> range_distinct([3, 3, 1], [(0, 3), (0, 2), (1, 1)])
        [2, 1, 0]
    """
    solver = StaticRangeCountDistinctQuery(arr)
    return [solver.count_distinct(l, r) for l, r in queries]


class StaticRangeMajorityQuery:
    """
    Static range strict-majority queries.

    A strict majority is a value whose frequency is more than half of the
    queried interval length. The structure first obtains a Boyer-Moore
    candidate from a segment tree, then verifies the candidate frequency using
    occurrence positions.

    Args:
        arr: Input array.

    Space Complexity:
        O(n)

    Examples:
        >>> majority = StaticRangeMajorityQuery([1, 2, 2])
        >>> majority.range_majority(0, 3)
        2
    """

    def __init__(self, arr: Sequence[int]) -> None:
        """
        Initialize the static range majority structure.

        Args:
            arr: Input array.

        Returns:
            None.

        Time Complexity:
            O(n)
        """
        self.arr = list(arr)
        self.n = len(self.arr)
        self.positions: defaultdict[int, list[int]] = defaultdict(list)
        for i, value in enumerate(self.arr):
            self.positions[value].append(i)

        self.size = 1 << (self.n - 1).bit_length() if self.n else 1
        self.data = [(0, 0)] * (2 * self.size)
        for i, value in enumerate(self.arr):
            self.data[self.size + i] = (value, 1)
        for i in range(self.size - 1, 0, -1):
            self.data[i] = self._op(self.data[2 * i], self.data[2 * i + 1])

    @staticmethod
    def _op(left: tuple[int, int], right: tuple[int, int]) -> tuple[int, int]:
        value1, count1 = left
        value2, count2 = right
        if count1 == 0:
            return right
        if count2 == 0:
            return left
        if value1 == value2:
            return (value1, count1 + count2)
        if count1 > count2:
            return (value1, count1 - count2)
        return (value2, count2 - count1)

    def range_majority(self, l: int, r: int) -> int | None:
        """
        Return the strict majority value of ``arr[l:r]`` if it exists.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.

        Returns:
            The strict majority value, or ``None`` if it does not exist.

        Raises:
            ValueError: If the interval is empty or outside ``[0, n]``.

        Time Complexity:
            O(log n)

        Examples:
            >>> StaticRangeMajorityQuery([1, 2]).range_majority(0, 2) is None
            True
        """
        if not 0 <= l < r <= self.n:
            raise ValueError('query interval must satisfy 0 <= l < r <= n')
        start, stop = l, r
        sml = (0, 0)
        smr = (0, 0)
        l += self.size
        r += self.size
        while l < r:
            if l & 1:
                sml = self._op(sml, self.data[l])
                l += 1
            if r & 1:
                r -= 1
                smr = self._op(self.data[r], smr)
            l >>= 1
            r >>= 1
        candidate = self._op(sml, smr)[0]
        positions = self.positions[candidate]
        count = bisect.bisect_left(positions, stop) - bisect.bisect_left(positions, start)
        return candidate if count > (stop - start) // 2 else None

    def majority_or(self, l: int, r: int, default: int = -1) -> int:
        """
        Return the strict majority value of ``arr[l:r]`` or ``default``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.
            default: Value returned when no strict majority exists.

        Returns:
            The strict majority value, or ``default``.

        Time Complexity:
            O(log n)

        Examples:
            >>> StaticRangeMajorityQuery([1, 2]).majority_or(0, 2, default=99)
            99
        """
        value = self.range_majority(l, r)
        return default if value is None else value

class StaticRangeModeQuery:
    """
    Static range mode query with sqrt decomposition.

    The array is immutable after construction. Each query returns the value
    with maximum frequency in a half-open interval ``[l, r)`` together with
    its frequency.

    Args:
        n: Length of the array.
        arr: Initial array of length ``n``.

    Space Complexity:
        O(n + num_blocks^2)

    Examples:
        >>> rmq = StaticRangeModeQuery(5, [1, 2, 2, 3, 2])
        >>> rmq.range_mode(1, 5)
        (2, 3)
    """

    def __init__(self, n: int, arr: Sequence[int]) -> None:
        """
        Initialize the structure from an immutable array.

        Args:
            n: Array length.
            arr: Initial array.

        Returns:
            None.

        Raises:
            ValueError: If ``len(arr) != n``.

        Time Complexity:
            O(num_blocks^2 * B), where ``B`` is the block size
        """
        self.n = n
        if len(arr) != n:
            raise ValueError('Length of arr must be equal to n.')
        self.arr = list(arr)

        block_size_limit = 150
        self.B = max(min(block_size_limit, math.isqrt(n)), 1)
        self.num_blocks = (self.n + self.B - 1) // self.B

        self.pos_lists: defaultdict[int, list[int]] = defaultdict(list)
        for idx, value in enumerate(self.arr):
            self.pos_lists[value].append(idx)

        self.block_mode = [[(-1, 0) for _ in range(self.num_blocks)] for _ in range(self.num_blocks)]
        for left_block in range(self.num_blocks):
            freq: dict[int, int] = {}
            current_mode = -1
            current_count = 0
            for right_block in range(left_block, self.num_blocks):
                start = right_block * self.B
                end = min((right_block + 1) * self.B, self.n)
                for index in range(start, end):
                    value = self.arr[index]
                    freq[value] = freq.get(value, 0) + 1
                    if freq[value] > current_count:
                        current_count = freq[value]
                        current_mode = value
                self.block_mode[left_block][right_block] = (current_mode, current_count)

    def range_mode(self, l: int, r: int) -> tuple[int, int]:
        """
        Return the mode of ``arr[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.

        Returns:
            A pair ``(value, count)`` where ``value`` is a mode of the range
            and ``count`` is its frequency. Ties may be resolved arbitrarily.

        Raises:
            ValueError: If the interval is empty or outside ``[0, n]``.

        Time Complexity:
            O(B log n) in the worst case, where ``B`` is the block size

        Examples:
            >>> StaticRangeModeQuery(4, [2, 1, 1, 3]).range_mode(0, 4)
            (1, 2)
        """
        if not 0 <= l < r <= self.n:
            raise ValueError('query interval must satisfy 0 <= l < r <= n')

        left_block = l // self.B
        right_block = (r - 1) // self.B

        if left_block == right_block:
            freq: dict[int, int] = {}
            mode_value = -1
            mode_count = 0
            for index in range(l, r):
                value = self.arr[index]
                freq[value] = freq.get(value, 0) + 1
                if freq[value] > mode_count:
                    mode_count = freq[value]
                    mode_value = value
            return (mode_value, mode_count)

        mode_value = -1
        mode_count = 0
        if left_block + 1 <= right_block - 1:
            mode_value, mode_count = self.block_mode[left_block + 1][right_block - 1]

        checked: set[int] = set()

        left_end = (left_block + 1) * self.B
        for index in range(l, left_end):
            value = self.arr[index]
            if value in checked:
                continue
            checked.add(value)
            positions = self.pos_lists[value]
            if len(positions) <= mode_count:
                continue
            count = bisect.bisect_left(positions, r) - bisect.bisect_left(positions, l)
            if count > mode_count:
                mode_count = count
                mode_value = value

        right_start = right_block * self.B
        for index in range(right_start, r):
            value = self.arr[index]
            if value in checked:
                continue
            checked.add(value)
            positions = self.pos_lists[value]
            if len(positions) <= mode_count:
                continue
            count = bisect.bisect_left(positions, r) - bisect.bisect_left(positions, l)
            if count > mode_count:
                mode_count = count
                mode_value = value

        return (mode_value, mode_count)
