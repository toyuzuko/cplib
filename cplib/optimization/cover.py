"""Exact cover by Algorithm X and weighted set cover by bitmask DP."""

from collections.abc import Iterable, Iterator
from operator import index
from typing import NamedTuple


class ExactCover:
    """Cover primary columns exactly once and secondary columns at most once.

    Primary columns are numbered 0 through primary-1, followed by secondary
    columns. Solutions contain zero-based row IDs in selection order. Equal
    rows have distinct IDs. Rows with only optional columns are optional too.

    Space Complexity:
        O(n*m) bits for n columns and m rows, plus the search stack.

    Examples:
        >>> cover = ExactCover(2, secondary=1)
        >>> [cover.add_row(row) for row in ([0, 2], [1, 2], [0, 1])]
        [0, 1, 2]
        >>> cover.solve()
        [2]
        >>> cover.count()  # Rows 0 and 1 cannot share the secondary column.
        1
    """

    def __init__(self, primary: int, secondary: int = 0) -> None:
        if primary < 0 or secondary < 0:
            raise ValueError('column counts must be nonnegative')
        self._required = (1 << primary) - 1
        self._columns = [0] * (primary + secondary)
        self._rows: list[int] = []

    def add_row(self, columns: Iterable[int]) -> int:
        """Add a set of column indices and return its row ID."""
        mask = 0
        for j in columns:
            if not 0 <= j < len(self._columns):
                raise IndexError(j)
            mask |= 1 << j
        i = len(self._rows)
        self._rows.append(mask)
        while mask:
            bit = mask & -mask
            self._columns[bit.bit_length() - 1] |= 1 << i
            mask ^= bit
        return i

    def solutions(self) -> Iterator[list[int]]:
        """Enumerate all covers lazily, using the shortest uncovered column first.

        Time Complexity:
            Exponential in the worst case, O(n) bitset operations per search node.

        Space Complexity:
            O(d*(n+m)) bits for the stack at depth d, plus the model snapshot.
        """
        rows, columns = self._rows.copy(), self._columns.copy()
        active = (1 << len(rows)) - 1
        required = self._required
        chosen: list[int] = []
        stack: list[tuple[int, int, int]] = []
        while True:
            if required:
                remaining = required
                candidates = active
                while remaining:
                    bit = remaining & -remaining
                    options = columns[bit.bit_length() - 1] & active
                    if options.bit_count() < candidates.bit_count():
                        candidates = options
                        if not candidates:
                            break
                    remaining ^= bit
            else:
                yield chosen.copy()
                # Every surviving row is optional. Select in increasing order
                # so that every compatible subset occurs exactly once.
                candidates = active
            while not candidates:
                if not stack:
                    return
                required, active, candidates = stack.pop()
                chosen.pop()
            bit = candidates & -candidates
            candidates ^= bit
            if not required:
                active = candidates
            stack.append((required, active, candidates))
            i = bit.bit_length() - 1
            chosen.append(i)
            mask = rows[i]
            required &= ~mask
            while mask:
                bit = mask & -mask
                active &= ~columns[bit.bit_length() - 1]
                mask ^= bit

    def solve(self) -> list[int] | None:
        """Return one cover, or None if no cover exists."""
        return next(self.solutions(), None)

    def count(self) -> int:
        """Count all covers without retaining the solutions."""
        return sum(1 for _ in self.solutions())


class SetCoverResult(NamedTuple):
    """Minimum total cost and the chosen set IDs in insertion order.

    Space Complexity:
        O(m) for m sets.

    Examples:
        >>> cover = WeightedSetCover(2)
        >>> cover.add_set([0, 1], cost=5)
        0
        >>> result = cover.solve()
        >>> result.cost, result.selected
        (5, [0])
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
