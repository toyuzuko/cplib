#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Iterator, Sequence

from cplib.datastructure.fenwicktree import FenwickTree
from cplib.datastructure.segtree import RangeMinPointSet


class OfflineStaticRangeInversionsQuery:
    """
    Offline static range inversion-count queries.

    All queries are answered with Mo's algorithm and a Fenwick tree over
    coordinate-compressed values.

    Args:
        arr: Input array.
        block_size: Optional block size passed to :class:`Mo`.

    Space Complexity:
        O(n + q)

    Examples:
        >>> solver = OfflineStaticRangeInversionsQuery([3, 1, 2])
        >>> solver.solve([(0, 3), (1, 3)])
        [2, 0]
    """

    def __init__(self, arr: Sequence[int], block_size: int | None = None) -> None:
        """
        Initialize the offline static range inversion solver.

        Args:
            arr: Input array.
            block_size: Optional Mo block size.

        Returns:
            None.

        Time Complexity:
            O(n log n)
        """
        self.arr = list(arr)
        self.n = len(self.arr)
        values = sorted(set(self.arr))
        comp = {value: i for i, value in enumerate(values)}
        self.compressed = [comp[value] for value in self.arr]
        self.value_count = len(values)
        self.block_size = block_size

    def solve(self, queries: Sequence[tuple[int, int]]) -> list[int]:
        """
        Answer inversion-count queries for half-open intervals.

        Args:
            queries: Query intervals ``(l, r)`` representing ``arr[l:r]``.

        Returns:
            Inversion counts in the same order as ``queries``.

        Raises:
            ValueError: If a query interval is outside ``[0, n]`` or ``l > r``.

        Time Complexity:
            O((n + q) sqrt(n) log n) with the standard Mo ordering

        Space Complexity:
            O(n + q)

        Examples:
            >>> OfflineStaticRangeInversionsQuery([2, 2, 1]).solve([(0, 2), (0, 3)])
            [0, 2]
        """
        from cplib.algorithm.mo import Mo

        mo = Mo[int](self.n, block_size=self.block_size)
        for l, r in queries:
            mo.add_query(l, r)

        fenwick = FenwickTree(max(1, self.value_count))
        active_count = 0
        inversions = 0

        def add_left(index: int) -> None:
            nonlocal active_count, inversions
            value = self.compressed[index]
            inversions += fenwick.sum(value)
            active_count += 1
            fenwick.add(value, 1)

        def add_right(index: int) -> None:
            nonlocal active_count, inversions
            value = self.compressed[index]
            inversions += active_count - fenwick.sum(value + 1)
            active_count += 1
            fenwick.add(value, 1)

        def remove_left(index: int) -> None:
            nonlocal active_count, inversions
            value = self.compressed[index]
            inversions -= fenwick.sum(value)
            active_count -= 1
            fenwick.add(value, -1)

        def remove_right(index: int) -> None:
            nonlocal active_count, inversions
            value = self.compressed[index]
            inversions -= active_count - fenwick.sum(value + 1)
            active_count -= 1
            fenwick.add(value, -1)

        return mo.run(add_left, add_right, remove_left, remove_right, lambda _: inversions)


def range_inversions(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]:
    """
    Answer static range inversion-count queries offline.

    Args:
        arr: Input array.
        queries: Query intervals ``(l, r)`` representing ``arr[l:r]``.

    Returns:
        Inversion counts in the same order as ``queries``.

    Time Complexity:
        O((n + q) sqrt(n) log n) with the standard Mo ordering

    Space Complexity:
        O(n + q)

    Examples:
        >>> range_inversions([3, 1, 2], [(0, 3), (0, 2)])
        [2, 1]
    """
    return OfflineStaticRangeInversionsQuery(arr).solve(queries)


class OfflineStaticRangeMexQuery:
    """
    Offline static range mex queries on an immutable integer array.

    All queries are answered offline. For each right endpoint, the structure
    keeps the latest occurrence of every value in ``[0, n]``. The mex of
    ``arr[l:r]`` is the smallest value whose latest occurrence is smaller than
    ``l``.

    Args:
        n: Length of the array.
        arr: Initial array of length ``n``.

    Space Complexity:
        O(n + q)

    Examples:
        >>> solver = OfflineStaticRangeMexQuery(3, [1, 0, 3])
        >>> solver.solve([(0, 3), (1, 3)])
        [2, 1]
    """

    def __init__(self, n: int, arr: Sequence[int]) -> None:
        """
        Initialize the offline static range mex solver.

        Args:
            n: Array length.
            arr: Initial array.

        Returns:
            None.

        Raises:
            ValueError: If ``len(arr) != n``.

        Time Complexity:
            O(n)
        """
        if len(arr) != n:
            raise ValueError('Length of arr must be equal to n.')
        self.n = n
        self.arr = list(arr)

    def solve(self, queries: Sequence[tuple[int, int]]) -> list[int]:
        """
        Answer mex queries for half-open intervals.

        Args:
            queries: Query intervals ``(l, r)`` representing ``arr[l:r]``.

        Returns:
            Mex values in the same order as ``queries``.

        Raises:
            ValueError: If a query interval is outside ``[0, n]`` or ``l > r``.

        Time Complexity:
            O((n + q) log n)

        Space Complexity:
            O(n + q)

        Examples:
            >>> OfflineStaticRangeMexQuery(2, [1, 0]).solve([(0, 1), (0, 2)])
            [0, 2]
        """
        buckets: list[list[tuple[int, int]]] = [[] for _ in range(self.n + 1)]
        for i, (l, r) in enumerate(queries):
            if not 0 <= l <= r <= self.n:
                raise ValueError('query interval must satisfy 0 <= l <= r <= n')
            buckets[r].append((i, l))

        tree = RangeMinPointSet(self.n + 1, inf=self.n + 1)
        tree.build([-1] * (self.n + 1))
        answers = [0] * len(queries)
        for r, batch in enumerate(buckets):
            if r and 0 <= self.arr[r - 1] <= self.n:
                tree.set(self.arr[r - 1], r - 1)
            for i, l in batch:
                # The first value last seen before l is missing from arr[l:r].
                answers[i] = tree.max_right(0, lambda last: last >= l)
        return answers


def range_mex(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]:
    """
    Answer static range mex queries offline on an immutable integer array.

    Args:
        arr: Input array.
        queries: Query intervals ``(l, r)`` representing ``arr[l:r]``.

    Returns:
        Mex values in the same order as ``queries``.

    Time Complexity:
        O((n + q) log n)

    Space Complexity:
        O(n + q)

    Examples:
        >>> range_mex([1, 0, 3], [(0, 3), (1, 3), (0, 0)])
        [2, 1, 0]
    """
    return OfflineStaticRangeMexQuery(len(arr), arr).solve(queries)


class OfflineStaticRangeXorBasisQuery:
    """Answer subset XOR queries on half-open ranges of a fixed array.

    Each batch sweeps right endpoints once. Keeping the latest possible
    pivot positions lets a query ignore every pivot before its left endpoint.
    The empty subset has XOR zero. B is the maximum input bit width, at least one.

    Space Complexity:
        O(n + q + B)

    Examples:
        >>> solver = OfflineStaticRangeXorBasisQuery([3, 5, 6])
        >>> solver.solve([(0, 2, 6), (1, 2, 6)])
        [True, False]
    """

    def __init__(self, arr: Sequence[int]) -> None:
        """Copy the nonnegative input values.

        Raises:
            ValueError: If any value is negative.

        Time Complexity:
            O(n)
        """
        self._arr = list(arr)
        if any(x < 0 for x in self._arr):
            raise ValueError('array values must be nonnegative')
        self._width = max(self._arr, default=0).bit_length()

    def _sweep(
        self, queries: Sequence[tuple[int, int] | tuple[int, int, int]],
    ) -> Iterator[tuple[int, int, list[int], list[int]]]:
        n = len(self._arr)
        buckets: list[list[int]] = [[] for _ in range(n + 1)]
        for i, query in enumerate(queries):
            l, r = query[:2]
            if not 0 <= l <= r <= n:
                raise ValueError('query interval must satisfy 0 <= l <= r <= n')
            buckets[r].append(i)

        basis = [0] * self._width
        positions = [-1] * self._width
        for r, batch in enumerate(buckets):
            if r:
                pos = r - 1
                x = self._arr[pos]
                while x:
                    bit = x.bit_length() - 1
                    if not basis[bit]:
                        basis[bit], positions[bit] = x, pos
                        break
                    if positions[bit] < pos:
                        basis[bit], x = x, basis[bit]
                        positions[bit], pos = pos, positions[bit]
                    # The displaced vector can use this pivot without
                    # introducing an index earlier than its own position.
                    x ^= basis[bit]
            for i in batch:
                yield i, queries[i][0], basis, positions

    def solve(self, queries: Sequence[tuple[int, int, int]]) -> list[bool]:
        """Test whether a subset of arr[l:r] has XOR x for each (l, r, x).

        Returns:
            Membership flags in query order.

        Raises:
            ValueError: If a range is invalid or a target is negative.

        Time Complexity:
            O((n + q) B)

        Examples:
            >>> OfflineStaticRangeXorBasisQuery([2, 3]).solve([(0, 2, 1), (1, 1, 0)])
            [True, True]
        """
        answers = [False] * len(queries)
        for i, l, basis, positions in self._sweep(queries):
            x = queries[i][2]
            if x < 0:
                raise ValueError('target must be nonnegative')
            while x:
                bit = x.bit_length() - 1
                if bit >= self._width or positions[bit] < l:
                    break
                x ^= basis[bit]
            answers[i] = x == 0
        return answers

    def max_xor(self, queries: Sequence[tuple[int, int]]) -> list[int]:
        """Return the largest subset XOR of each valid range [l, r) in query order.

        Time Complexity:
            O((n + q) B)

        Examples:
            >>> OfflineStaticRangeXorBasisQuery([1, 2, 4]).max_xor([(0, 3), (1, 1)])
            [7, 0]
        """
        answers = [0] * len(queries)
        for i, l, basis, positions in self._sweep(queries):
            x = 0
            for bit in range(self._width - 1, -1, -1):
                if positions[bit] >= l:
                    x = max(x, x ^ basis[bit])
            answers[i] = x
        return answers

    def rank(self, queries: Sequence[tuple[int, int]]) -> list[int]:
        """Return the binary rank of each valid range [l, r) in query order.

        Time Complexity:
            O((n + q) B)

        Examples:
            >>> OfflineStaticRangeXorBasisQuery([3, 5, 6]).rank([(0, 3), (1, 2)])
            [2, 1]
        """
        answers = [0] * len(queries)
        for i, l, _, positions in self._sweep(queries):
            answers[i] = sum(pos >= l for pos in positions)
        return answers


def range_frequency_sums(
    values: Sequence[int], queries: Sequence[tuple[int, int]], delta: Sequence[int],
) -> list[int]:
    """Sum f(count) over distinct values in each half-open interval with Mo's algorithm.

    Supply delta[k] = f(k+1) - f(k) for 0 <= k < n, with f(0) = 0.

    Time Complexity:
        O(q log(q+1) + n sqrt(q+1) + q)

    Space Complexity:
        O(n+q)

    Examples:
        >>> range_frequency_sums([1, 2, 1], [(0, 3), (1, 3)], [0, 1, 2])
        [1, 0]
    """
    from cplib.algorithm.mo import Mo

    n = len(values)
    if len(delta) < n:
        raise ValueError('need at least n frequency differences')
    mo = Mo[int](n)
    for l, r in queries:
        mo.add_query(l, r)
    ids = {x: i for i, x in enumerate(dict.fromkeys(values))}
    codes = [ids[x] for x in values]
    counts = [0] * len(ids)
    total = 0

    def add(i: int) -> None:
        nonlocal total
        x = codes[i]
        total += delta[counts[x]]
        counts[x] += 1

    def remove(i: int) -> None:
        nonlocal total
        x = codes[i]
        counts[x] -= 1
        total -= delta[counts[x]]

    return mo.run(add, add, remove, remove, lambda _: total)
