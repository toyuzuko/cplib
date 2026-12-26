#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Sequence

from cplib.datastructure.wavelet import WaveletMatrix
from cplib.sequence.permutation import is_permutation


_NONE = -1


class StaticRangeLISQuery:
    """
    Static range LIS queries on a permutation.

    The input must be a permutation of ``0, 1, ..., n - 1``. The structure
    builds the seaweed representation for semi-local LIS and stores it in a
    wavelet matrix.

    Args:
        p: Input permutation.

    Space Complexity:
        O(n log n)

    Examples:
        >>> solver = StaticRangeLISQuery([2, 0, 1])
        >>> solver.range_lis(0, 3)
        2
    """

    @staticmethod
    def _inverse_permutation_with_none(p: Sequence[int]) -> list[int]:
        q = [_NONE] * len(p)
        for i, x in enumerate(p):
            if x != _NONE:
                q[x] = i
        return q

    def _unit_monge_dmul(self, a: Sequence[int], b: Sequence[int]) -> list[int]:
        n = len(a)
        if n == 1:
            return [0]

        c_row = [0] * n
        c_col = [0] * n
        mid = n // 2

        for start, stop in ((0, mid), (mid, n)):
            a_map = [i for i, x in enumerate(a) if start <= x < stop]
            b_map = [i for i, x in enumerate(b) if start <= x < stop]
            a_half = [a[i] - start for i in a_map]
            b_half = [b[i] - start for i in b_map]
            for i, j in enumerate(self._unit_monge_dmul(a_half, b_half)):
                row, col = a_map[i], b_map[j]
                c_row[row] = col
                c_col[col] = row

        neg_delta = 0
        neg_col = 0
        pos_delta = 0
        pos_col = 0
        row = n

        def right(delta: int, col: int) -> tuple[int, int]:
            if b[col] < mid:
                if c_col[col] >= row:
                    delta += 1
            else:
                if c_col[col] < row:
                    delta += 1
            return delta, col + 1

        def up(delta: int, col: int) -> int:
            if a[row] < mid:
                if c_row[row] >= col:
                    delta -= 1
            else:
                if c_row[row] < col:
                    delta -= 1
            return delta

        while row:
            while pos_col != n:
                next_delta, next_col = right(pos_delta, pos_col)
                if next_delta != 0:
                    break
                pos_delta, pos_col = next_delta, next_col
            row -= 1
            neg_delta = up(neg_delta, neg_col)
            pos_delta = up(pos_delta, pos_col)
            while neg_delta != 0:
                neg_delta, neg_col = right(neg_delta, neg_col)
            if neg_col > pos_col:
                c_row[row] = pos_col

        return c_row

    def _subunit_monge_dmul(self, a: list[int], b: list[int]) -> list[int]:
        n = len(a)
        a_inv = self._inverse_permutation_with_none(a)
        b_inv = self._inverse_permutation_with_none(b)
        b, b_inv = b_inv, b

        a_map: list[int] = []
        for i in range(n - 1, -1, -1):
            if a[i] != _NONE:
                a_map.append(i)
                a[n - len(a_map)] = a[i]
        a_map.reverse()

        cnt = 0
        for i in range(n):
            if a_inv[i] == _NONE:
                a[cnt] = i
                cnt += 1

        b_map: list[int] = []
        for i in range(n):
            if b[i] != _NONE:
                b[len(b_map)] = b[i]
                b_map.append(i)

        cnt = len(b_map)
        for i in range(n):
            if b_inv[i] == _NONE:
                b[cnt] = i
                cnt += 1

        c = self._unit_monge_dmul(a, b)
        result = [_NONE] * n
        offset = n - len(a_map)
        for i, row in enumerate(a_map):
            t = c[offset + i]
            if t < len(b_map):
                result[row] = b_map[t]
        return result

    def _seaweed_doubling(self, p: Sequence[int]) -> list[int]:
        n = len(p)
        if n == 1:
            return [_NONE]

        mid = n // 2
        lo: list[int] = []
        hi: list[int] = []
        lo_map: list[int] = []
        hi_map: list[int] = []
        for i, x in enumerate(p):
            if x < mid:
                lo.append(x)
                lo_map.append(i)
            else:
                hi.append(x - mid)
                hi_map.append(i)

        lo = self._seaweed_doubling(lo)
        hi = self._seaweed_doubling(hi)

        lo_pad = list(range(n))
        hi_pad = list(range(n))
        for i in range(mid):
            if lo[i] == _NONE:
                lo_pad[lo_map[i]] = _NONE
            else:
                lo_pad[lo_map[i]] = lo_map[lo[i]]
        for i in range(n - mid):
            if hi[i] == _NONE:
                hi_pad[hi_map[i]] = _NONE
            else:
                hi_pad[hi_map[i]] = hi_map[hi[i]]

        return self._subunit_monge_dmul(lo_pad, hi_pad)

    def __init__(self, p: Sequence[int]) -> None:
        """
        Initialize the static range LIS structure.

        Args:
            p: Input permutation of ``0, 1, ..., n - 1``.

        Returns:
            None.

        Raises:
            ValueError: If ``p`` is not a permutation.

        Time Complexity:
            O(n log^2 n)
        """
        self.n = len(p)
        self.p = list(p)
        if not is_permutation(self.p):
            raise ValueError('p must be a permutation of 0, 1, ..., n - 1')

        row = self._seaweed_doubling(self.p) if self.n else []
        row = [self.n if x == _NONE else x for x in row]
        self.wm = WaveletMatrix(max(1, self.n.bit_length()))
        self.wm.build(row)

    def range_lis(self, l: int, r: int) -> int:
        """
        Return the LIS length of ``p[l:r]``.

        Args:
            l: Left endpoint of the query interval, inclusive.
            r: Right endpoint of the query interval, exclusive.

        Returns:
            Length of the longest increasing subsequence in ``p[l:r]``.

        Raises:
            ValueError: If the query interval is outside ``[0, n]`` or ``l > r``.

        Time Complexity:
            O(log n)

        Examples:
            >>> StaticRangeLISQuery([2, 0, 1]).range_lis(0, 2)
            1
        """
        if not 0 <= l <= r <= self.n:
            raise ValueError('query interval must satisfy 0 <= l <= r <= n')
        return (r - l) - self.wm.range_freq_lt(l, self.n, r)


def range_lis(p: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]:
    """
    Answer static range LIS queries on a permutation.

    Args:
        p: Input permutation of ``0, 1, ..., n - 1``.
        queries: Query intervals ``(l, r)`` representing ``p[l:r]``.

    Returns:
        LIS lengths in the same order as ``queries``.

    Time Complexity:
        O(n log^2 n + q log n)

    Space Complexity:
        O(n log n + q)

    Examples:
        >>> range_lis([2, 0, 1], [(0, 3), (0, 2)])
        [2, 1]
    """
    solver = StaticRangeLISQuery(p)
    return [solver.range_lis(l, r) for l, r in queries]
