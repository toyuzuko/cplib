#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Generic

from cplib.datastructure.treap import Treap
from cplib.tools.type import ValueT


class IntervalSet:
    """
    Disjoint interval set with add/remove and point queries.

    Maintains a set of disjoint half-open intervals [l, r) over integers.
    Intervals are merged on insertion, and deletions may split intervals.

    Attributes:
        covered: Total covered length.

    Examples:
        >>> s = IntervalSet()
        >>> s.add(2, 5)
        >>> s.add(7, 9)
        >>> s.contains(3)
        True
        >>> s.remove(3, 8)
        >>> s.get(0)
        (2, 3)
        >>> s.mex(2)
        3

    Space Complexity:
        O(m), where m is the maximum number of stored intervals so far.
        The backing Treap reuses deleted nodes; the endpoint map stores only
        the currently active intervals.
    """
    INF: int = 1 << 60

    def __init__(self) -> None:
        """
        Initialize an empty interval set.

        Returns:
            None.

        Time Complexity:
            O(1)
        """
        self.tr = Treap[int]()
        self.R: dict[int, int] = {}
        self.covered = 0

    def __len__(self) -> int:
        """
        Return the number of stored intervals.

        Returns:
            Number of stored disjoint intervals.

        Time Complexity:
            O(1)
        """
        return self.tr.size()

    def covered_count(self) -> int:
        """
        Return the total length covered by all intervals.

        Returns:
            Total covered length.

        Time Complexity:
            O(1)
        """
        return self.covered

    def get(self, i: int) -> tuple[int, int] | None:
        """
        Return the i-th interval in sorted order.

        Args:
            i: 0-based index of the interval

        Returns:
            ``(l, r)`` if the interval exists, otherwise ``None``.

        Time Complexity:
            Expected O(log(n + 1)), where n is the number of active intervals.
        """
        if not (0 <= i < self.tr.size()):
            return None
        l = self.tr.get(i)
        return (l, self.R[l])

    def find_point(self, p: int) -> int:
        """
        Return the index of the interval containing p, or -1.

        Args:
            p: Query point

        Returns:
            Index in sorted order if ``p`` is covered, otherwise ``-1``.

        Time Complexity:
            Expected O(log(n + 1)), where n is the number of active intervals.
        """
        if self.tr.size() == 0:
            return -1
        idx = self.tr.bisect_right(p)
        if idx == 0:
            return -1
        l = self.tr.get(idx - 1)
        r = self.R[l]
        return (idx - 1) if (l <= p < r) else -1

    def contains(self, p: int) -> bool:
        """
        Check whether p is covered by any interval.

        Args:
            p: Integer point to query.

        Returns:
            Whether ``p`` belongs to some stored interval.

        Time Complexity:
            Expected O(log(n + 1)), where n is the number of active intervals.
        """
        return self.find_point(p) != -1

    def add(self, l: int, r: int) -> None:
        """
        Add interval [l, r), merging overlaps and touching endpoints.

        Time Complexity:
            Expected O((k + 1) log(n + 1)), where k intervals are affected.
            Expected amortized O(log(n + 1)) across additions and removals,
            where n is the maximum number of active intervals in the sequence.

        Args:
            l: Left endpoint, inclusive.
            r: Right endpoint, exclusive. If l >= r, do nothing.

        Returns:
            None.

        """
        if l >= r:
            return
        idx = self.tr.bisect_left(l)
        if idx > 0:
            pl = self.tr.get(idx - 1)
            pr = self.R[pl]
            if pr >= l:
                if pl < l:
                    l = pl
                if pr > r:
                    r = pr
                self.covered -= pr - pl
                self.tr.discard(pl, validity_check=False)
                del self.R[pl]
                idx -= 1
        while idx < self.tr.size():
            cl = self.tr.get(idx)
            if cl > r:
                break
            cr = self.R.pop(cl)
            if cr > r:
                r = cr
            self.covered -= cr - cl
            self.tr.discard(cl, validity_check=False)
        self.tr.add(l, validity_check=True)
        self.R[l] = r
        self.covered += r - l

    def remove(self, l: int, r: int) -> None:
        """
        Remove interval [l, r), splitting overlaps if needed.

        Time Complexity:
            Expected O((k + 1) log(n + 1)), where k intervals are affected.
            Expected amortized O(log(n + 1)) across additions and removals,
            where n is the maximum number of active intervals in the sequence.

        Args:
            l: Left endpoint, inclusive.
            r: Right endpoint, exclusive. If l >= r, do nothing.

        Returns:
            None.
        """
        if l >= r:
            return
        idx = self.tr.bisect_left(l)
        if idx > 0:
            pl = self.tr.get(idx - 1)
            if self.R[pl] > l:
                idx -= 1
        to_add: list[tuple[int, int]] = []
        while idx < self.tr.size():
            cl = self.tr.get(idx)
            if cl >= r:
                break
            cr = self.R[cl]
            if cr <= l:
                idx += 1
                continue
            self.covered -= cr - cl
            self.tr.discard(cl, validity_check=False)
            del self.R[cl]
            if cl < l:
                to_add.append((cl, min(cr, l)))
            if cr > r:
                to_add.append((max(cl, r), cr))
        for a, b in to_add:
            if a < b:
                self.tr.add(a, validity_check=True)
                self.R[a] = b
                self.covered += b - a

    def is_disjoint(self, l: int, r: int) -> bool:
        """
        Check if [l, r) is disjoint from all stored intervals.

        Args:
            l: Inclusive left boundary of a range.
            r: Exclusive right boundary of a range.

        Returns:
            ``True`` if the range is disjoint from every stored interval.

        Time Complexity:
            Expected O(log(n + 1)), where n is the number of active intervals.
        """
        if l >= r:
            return True
        idx = self.tr.bisect_left(l)
        if idx < self.tr.size():
            nl = self.tr.get(idx)
            if nl < r:
                return False
        if idx > 0:
            pl = self.tr.get(idx - 1)
            if self.R[pl] > l:
                return False
        return True

    def mex(self, p: int) -> int:
        """
        Return the minimum x >= p that is not covered.

        Args:
            p: Integer point to query.

        Returns:
            The smallest integer ``x >= p`` not covered by the set.

        Time Complexity:
            Expected O(log(n + 1)), where n is the number of active intervals.
        """
        if self.tr.size() == 0:
            return p
        idx = self.tr.bisect_right(p)
        if idx == 0:
            return p
        l = self.tr.get(idx - 1)
        r = self.R[l]
        if r <= p:
            return p
        p = r
        idx = self.tr.bisect_right(p)
        if idx == 0:
            return p
        l = self.tr.get(idx - 1)
        r = self.R[l]
        if r <= p:
            return p
        return r


class IntervalMap(Generic[ValueT]):
    """Store maximal constant runs on a fixed half-open integer interval.

    Updates return the old runs clipped to the updated range, in order.
    Equal neighbors coalesce. Values are stored by reference and must have
    stable equality. Let m be the peak number of runs and k the number touched.

    Space Complexity:
        O(m)

    Examples:
        >>> a = IntervalMap(0, 8, initial=2)
        >>> a.assign(4, 8, 5)
        [(4, 8, 2)]
        >>> a.assign(2, 6, 9)
        [(2, 4, 2), (4, 6, 5)]
    """

    def __init__(self, left: int, right: int, initial: ValueT) -> None:
        """Set every point in [left, right) to initial. Allow an empty domain.

        Raises:
            ValueError: If left exceeds right.

        Time Complexity:
            O(1)
        """
        if left > right:
            raise ValueError('left must not exceed right')
        self._left = left
        self._right = right
        self._starts = Treap[int]()
        self._values: dict[int, ValueT] = {}
        if left < right:
            self._starts.add(left)
            self._values[left] = initial

    def __len__(self) -> int:
        """Return the number of maximal runs.

        Time Complexity:
            O(1)

        Examples:
            >>> len(IntervalMap(0, 10, None))
            1
        """
        return self._starts.size()

    def build(self, values: Sequence[ValueT]) -> None:
        """Replace the domain with consecutive values starting at its left endpoint.

        Raises:
            ValueError: If the sequence length differs from the domain size.

        Time Complexity:
            O(n) for n input values.

        Examples:
            >>> a = IntervalMap(-2, 2, 0)
            >>> a.build([1, 1, 3, 3])
            >>> a.intervals(-2, 2)
            [(-2, 0, 1), (0, 2, 3)]
        """
        if len(values) != self._right - self._left:
            raise ValueError('length must match the domain size')
        runs: dict[int, ValueT] = {}
        for i, value in enumerate(values):
            if i == 0 or value != values[i - 1]:
                runs[self._left + i] = value
        self._starts.build(list(runs), is_sorted=True)
        self._values = runs

    def get(self, p: int) -> ValueT:
        """Return the value at integer point p.

        Raises:
            IndexError: If p is outside the domain.

        Time Complexity:
            Expected O(log(m + 1)).

        Examples:
            >>> IntervalMap(-3, 2, 'red').get(-1)
            'red'
        """
        if not self._left <= p < self._right:
            raise IndexError('point outside interval map')
        start = self._starts.predecessor(p)
        assert start is not None
        return self._values[start]

    def intervals(self, l: int, r: int) -> list[tuple[int, int, ValueT]]:
        """List the runs within [l, r) as clipped (start, end, value) triples.

        Raises:
            ValueError: If the interval is reversed or outside the domain.

        Time Complexity:
            Expected O(log(m + 1) + k).

        Examples:
            >>> IntervalMap(0, 8, 7).intervals(1, 5)
            [(1, 5, 7)]
        """
        if not self._left <= l <= r <= self._right:
            raise ValueError('range must satisfy left <= l <= r <= right')
        if l == r:
            return []
        result: list[tuple[int, int, ValueT]] = []
        value = self.get(l)
        for start in self._starts.iter_range(l + 1, r - 1):
            result.append((l, start, value))
            l, value = start, self._values[start]
        result.append((l, r, value))
        return result

    def _boundary(self, p: int, value: ValueT, needed: bool) -> None:
        if needed:
            if p not in self._values:
                self._starts.add(p, validity_check=False)
            self._values[p] = value
        elif p in self._values:
            self._starts.remove(p)
            del self._values[p]

    def assign(self, l: int, r: int, value: ValueT) -> list[tuple[int, int, ValueT]]:
        """Assign value to [l, r) and return the previous clipped runs.

        Raises:
            ValueError: If the interval is reversed or outside the domain.

        Time Complexity:
            Expected O((k + 1) log(m + 1)), amortized O(log(m + 1)) for assignments alone.

        Examples:
            >>> a = IntervalMap(0, 10, 0)
            >>> a.assign(3, 6, 1)
            [(3, 6, 0)]
            >>> a.assign(2, 7, 0)
            [(2, 3, 0), (3, 6, 1), (6, 7, 0)]
            >>> len(a)
            1
        """
        return self.apply(l, r, lambda _: value)

    def apply(self, l: int, r: int, f: Callable[[ValueT], ValueT]) -> list[tuple[int, int, ValueT]]:
        """Map each run in [l, r) through f and return the previous clipped runs.

        Call f once per run from left to right before changing the map.
        The callback must not mutate the map or its stored values.

        Raises:
            ValueError: If the interval is reversed or outside the domain.

        Time Complexity:
            Expected O((k + 1) log(m + 1)) plus k calls to f.

        Examples:
            >>> a = IntervalMap(0, 5, 4)
            >>> a.apply(2, 5, lambda x: x // 2)
            [(2, 5, 4)]
            >>> a.intervals(0, 5)
            [(0, 2, 4), (2, 5, 2)]
        """
        old = self.intervals(l, r)
        if not old:
            return old
        values = [f(value) for _, _, value in old]
        # Preserve the untouched suffix before changing its predecessor.
        if r < self._right:
            after = self.get(r)
            self._boundary(r, after, values[-1] != after)
        self._boundary(l, values[0], l == self._left or self.get(l - 1) != values[0])
        for i in range(1, len(old)):
            self._boundary(old[i][0], values[i], values[i - 1] != values[i])
        return old
