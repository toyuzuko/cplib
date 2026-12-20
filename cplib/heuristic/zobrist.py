"""Incremental hashes for fixed-size boards."""

from collections.abc import Sequence

from cplib.heuristic.random import SplitMix64


class ZobristHash:
    """Maintain a 64-bit board hash under single-cell changes.

    A seed fixes one random word for every position and value. Hashes can
    collide. Compare the original states when exact equality matters.

    Space Complexity:
        O(positions * values)

    Examples:
        >>> table = ZobristHash(3, 2, seed=42)
        >>> h = table.hash([0, 1, 0])
        >>> table.update(h, 2, 0, 1) == table.hash([0, 1, 1])
        True
    """

    __slots__ = ('_table', '_values')

    def __init__(self, positions: int, values: int, seed: int = 0) -> None:
        """Precompute the random words.

        Args:
            positions: Number of cells, possibly zero.
            values: Number of cell values, numbered from zero.
            seed: Seed for SplitMix64.

        Raises:
            ValueError: If positions is negative or values is not positive.

        Time Complexity:
            O(positions * values)
        """
        if positions < 0 or values <= 0:
            raise ValueError('positions must be non-negative and values positive')
        rng = SplitMix64(seed)
        self._values = values
        self._table = [[rng.next_uint64() for _ in range(values)] for _ in range(positions)]

    def hash(self, board: Sequence[int]) -> int:
        """Compute the XOR of the words for a complete board.

        Args:
            board: One value per position in index order.

        Raises:
            ValueError: If the length or a cell value is invalid.

        Time Complexity:
            O(positions)
        """
        if len(board) != len(self._table):
            raise ValueError('board length must match positions')
        result = 0
        for row, value in zip(self._table, board):
            if not 0 <= value < self._values:
                raise ValueError('cell value out of range')
            result ^= row[value]
        return result

    def update(self, h: int, index: int, old_value: int, new_value: int) -> int:
        """Return the new hash after replacing one cell.

        Args:
            h: Hash before the change.
            index: Zero-based cell index.
            old_value: Value before the change.
            new_value: Value after the change.

        Raises:
            IndexError: If the position is out of range.
            ValueError: If either cell value is out of range.

        Time Complexity:
            O(1)
        """
        if not 0 <= index < len(self._table):
            raise IndexError('position out of range')
        if not (0 <= old_value < self._values and 0 <= new_value < self._values):
            raise ValueError('cell value out of range')
        row = self._table[index]
        return h ^ row[old_value] ^ row[new_value]
