"""Minimum-cost set cover for a small universe."""

from collections.abc import Iterable
from operator import index
from typing import NamedTuple


class SetCoverResult(NamedTuple):
    """Minimum total cost and the chosen set IDs in insertion order.

    Space Complexity:
        O(m) for m sets.
    """
    cost: int
    selected: list[int]


class WeightedSetCover:
    """Cover every element at least once at minimum total integer cost.

    Elements have IDs 0 through n-1. Sets may overlap and each set can be
    selected once. Negative-cost sets are always profitable, even if empty.

    Space Complexity:
        O(m) stored masks and costs for m sets. Each mask uses up to n bits.

    Examples:
        >>> cover = WeightedSetCover(3)
        >>> cover.add_set([0, 1], 4)
        0
        >>> cover.add_set([1, 2], 3)
        1
        >>> cover.add_set([0, 1, 2], 10)
        2
        >>> cover.solve()
        SetCoverResult(cost=7, selected=[0, 1])
    """

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError('number of elements must be nonnegative')
        self._n = n
        self._sets: list[tuple[int, int]] = []

    def add_set(self, elements: Iterable[int], cost: int = 1) -> int:
        """Add a set and return its zero-based insertion ID. Repeated elements count once."""
        mask = 0
        for element in elements:
            if not 0 <= element < self._n:
                raise IndexError(element)
            mask |= 1 << element
        set_id = len(self._sets)
        self._sets.append((mask, index(cost)))
        return set_id

    def solve(self) -> SetCoverResult | None:
        """Return one optimal cover, or None if some element cannot be covered.

        Time Complexity:
            O((m+1) * 2^n) integer operations for n elements and m sets.
        Space Complexity:
            O(2^n + m) auxiliary entries, including reconstruction.
        """
        full = (1 << self._n) - 1
        available = covered = total = 0
        selected: list[int] = []
        candidates: list[tuple[int, int, int]] = []
        for set_id, (mask, cost) in enumerate(self._sets):
            available |= mask
            if cost < 0:
                selected.append(set_id)
                covered |= mask
                total += cost
            elif mask:
                candidates.append((mask, cost, set_id))
        if available != full:
            return None
        if covered == full:
            return SetCoverResult(total, selected)

        # Adding a set that covers a new element strictly increases the mask.
        # Thus each source cost is final when visited, and each chosen set
        # can contribute at most once along a path.
        best: list[int | None] = [None] * (full + 1)
        parent: list[tuple[int, int] | None] = [None] * (full + 1)
        best[covered] = total
        for state in range(covered, full):
            previous = best[state]
            if previous is None:
                continue
            for mask, cost, set_id in candidates:
                target = state | mask
                if target == state:
                    continue
                value = previous + cost
                current = best[target]
                if current is None or value < current:
                    best[target] = value
                    parent[target] = (state, set_id)

        optimum = best[full]
        assert optimum is not None  # The union of all input sets covers every element.
        state = full
        while state != covered:
            step = parent[state]
            assert step is not None
            state, set_id = step
            selected.append(set_id)
        selected.sort()
        return SetCoverResult(optimum, selected)
