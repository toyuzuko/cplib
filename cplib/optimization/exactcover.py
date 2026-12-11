"""Algorithm X with integer bitsets and an explicit backtracking stack."""

from collections.abc import Iterable, Iterator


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
