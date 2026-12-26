"""Compact retrograde analysis on an implicit game graph with dense integer IDs."""

from __future__ import annotations

from array import array
from collections.abc import Callable, Iterable, Iterator
from mmap import ACCESS_READ, mmap
from pathlib import Path
from struct import Struct
from sys import byteorder
from tempfile import NamedTemporaryFile
from typing import Literal, NamedTuple


class Evaluation(NamedTuple):
    """Value from the perspective of the player to move.

    Attributes:
        outcome: Win (1), draw (0) or loss (-1).
        distance: Plies until termination under fastest wins and slowest losses, or -1 for draws.

    Space Complexity:
        O(1)
    """

    outcome: int
    distance: int


class Tablebase:
    """Query optimal play using a packed table of state values.

    Each move is identified by its target ID. Include the turn and any
    rule-relevant history in the state ID. Keep the move generator consistent
    with the one used to build the table.

    Space Complexity:
        O(n)

    Examples:
        >>> solver = RetrogradeSolver(4, lambda i: range(i), lambda i: range(i+1, 4))
        >>> table = solver.solve()
        >>> table.probe(3)
        Evaluation(outcome=1, distance=1)
        >>> table.principal_variation(3)
        [3, 0]
    """

    _header = Struct('<8sQBB6x')
    _magic = b'CPLIBTB1'

    def __init__(
        self,
        codes: array[int],
        successors: Callable[[int], Iterable[int]] | None = None,
        *,
        explicit_winner: bool = False,
    ) -> None:
        """Wrap packed values. Usually obtained from solve or load.

        Args:
            codes: Unsigned array shared with the table. 0 is absent, 1 drawn, 2 terminal draw.
                Other codes are 3 plus distance, with odd distances winning.
            successors: Move generator for nonterminal states.
            explicit_winner: Encode twice the distance plus a win bit instead of distance.

        Time Complexity:
            O(1)
        """
        if codes.typecode not in ('B', 'H', 'I', 'Q'):
            raise ValueError('expected unsigned table entries')
        self._values = memoryview(codes)
        self._file: mmap | None = None
        self._explicit = explicit_winner
        self._successors = successors

    def __len__(self) -> int:
        """Return the number of slots including absent states.

        Time Complexity:
            O(1)
        """
        return len(self._values)

    def __enter__(self) -> Tablebase:
        """Return the table for use in a with statement.

        Time Complexity:
            O(1)
        """
        return self

    def __exit__(self, *args: object) -> None:
        """Release the file mapping when leaving the context.

        Time Complexity:
            O(1)
        """
        self.close()

    def close(self) -> None:
        """Release a mapped file. In-memory tables remain usable.

        Time Complexity:
            O(1)
        """
        if self._file is not None:
            self._values.release()
            self._file.close()
            self._file = None

    def save(self, path: str | Path) -> None:
        """Atomically write values and encoding metadata without the callbacks.

        Args:
            path: Destination file.

        Time Complexity:
            O(n)
        """
        values = self._values
        flags = int(self._explicit) | (int(byteorder == 'big') << 1)
        header = self._header.pack(self._magic, len(values), values.itemsize, flags)
        with NamedTemporaryFile(dir=Path(path).parent, delete=False) as stream:
            temporary = Path(stream.name)
            try:
                stream.write(header)
                stream.write(values)
                stream.close()
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)

    @classmethod
    def load(
        cls,
        path: str | Path,
        successors: Callable[[int], Iterable[int]] | None = None,
    ) -> Tablebase:
        """Memory-map a saved table read-only. Use a context manager to close it.

        Args:
            path: Table file with the same byte order as the host.
            successors: Original move generator. Optional for value lookups.

        Returns:
            A table backed by the file.

        Raises:
            ValueError: If the format, byte order or file size is invalid.

        Time Complexity:
            O(1)
        """
        with open(path, 'rb') as stream:
            header = stream.read(cls._header.size)
            if len(header) != cls._header.size:
                raise ValueError('incomplete table header')
            magic, size, width, flags = cls._header.unpack(header)
            formats: dict[int, Literal['B', 'H', 'I', 'Q']] = {1: 'B', 2: 'H', 4: 'I', 8: 'Q'}
            if magic != cls._magic or width not in formats or flags >> 1 != int(byteorder == 'big'):
                raise ValueError('incompatible table format')
            if stream.seek(0, 2) != len(header) + size * width:
                raise ValueError('incorrect table length')
            table = cls(array('B'), successors, explicit_winner=bool(flags & 1))
            data = mmap(stream.fileno(), 0, access=ACCESS_READ)
            table._file = data
            table._values = memoryview(data)[len(header):].cast(formats[width])
            return table

    def _code(self, state: int) -> int:
        if not 0 <= state < len(self):
            raise IndexError('state out of range')
        return self._values[state]

    def probe(self, state: int) -> Evaluation | None:
        """Look up a state, returning None outside the enumerated subset.

        Args:
            state: Integer ID in the table.

        Returns:
            Outcome and distance, or None for an absent state.

        Time Complexity:
            O(1)
        """
        code = self._code(state)
        if not code:
            return None
        if code < 3:
            return Evaluation(0, -1)
        value = code - 3
        return Evaluation(1 if value & 1 else -1, value >> self._explicit)

    def _moves(self, state: int) -> Iterable[int]:
        code = self._code(state)
        if not code:
            raise KeyError(state)
        if 2 <= code <= 3 + self._explicit:
            return ()
        if self._successors is None:
            raise ValueError('supply successors to query moves')
        return self._successors(state)

    def evaluate_moves(self, state: int) -> list[tuple[int, Evaluation]]:
        """Evaluate each move from the current player's perspective.

        Args:
            state: Included state ID.

        Returns:
            Target and evaluation including the move, in generator order.

        Time Complexity:
            O(d) for d moves.
        """
        result: list[tuple[int, Evaluation]] = []
        for v in self._moves(state):
            child = self.probe(v)
            if child is None:
                raise ValueError('successor outside the solved subset')
            result.append((v, Evaluation(-child.outcome, child.distance + 1 if child.outcome else -1)))
        return result

    def best_moves(self, state: int) -> list[int]:
        """Return all optimal targets in generator order.

        Args:
            state: Included state ID.

        Time Complexity:
            O(d) for d moves.
        """
        expected = self.probe(state)
        return [v for v, value in self.evaluate_moves(state) if value == expected]

    def best_move(self, state: int) -> int | None:
        """Return the first optimal target or None at a terminal.

        Args:
            state: Included state ID.

        Time Complexity:
            O(d) for d moves.
        """
        moves = self.best_moves(state)
        return moves[0] if moves else None

    def principal_variation(self, state: int) -> list[int]:
        """Follow first optimal moves up to a terminal or the first repeated state.

        Args:
            state: Included starting ID.

        Returns:
            State IDs including both endpoints.

        Time Complexity:
            O(k + e) for k visited states and e moves examined.
        """
        path = [state]
        seen: set[int] = set()
        while state not in seen:
            seen.add(state)
            target = self.best_move(state)
            if target is None:
                break
            state = target
            path.append(state)
        return path

    def validate(self, terminal: Callable[[int], int | None] | None = None) -> None:
        """Check every stored value using only forward moves and the terminal rule.

        Args:
            terminal: Same terminal function as for the solver.

        Raises:
            ValueError: If a value disagrees with optimal play or a successor is absent.

        Time Complexity:
            O(n + m)
        """
        if self._successors is None:
            raise ValueError('supply successors to validate the table')
        for v in range(len(self)):
            actual = self.probe(v)
            if actual is None:
                continue
            end = None if terminal is None else terminal(v)
            best: Evaluation | None = None
            if end is None:
                for w in self._successors(v):
                    child = self.probe(w)
                    if child is None:
                        raise ValueError(f'absent successor {w} of state {v}')
                    candidate = Evaluation(-child.outcome, child.distance + 1 if child.outcome else -1)
                    if best is None or (candidate.outcome, -candidate.outcome * candidate.distance) > (
                        best.outcome, -best.outcome * best.distance
                    ):
                        best = candidate
            if best is None:
                best = Evaluation(-1 if end is None else end, -1 if end == 0 else 0)
            if actual != best or (self._code(v) == 2) != (end == 0):
                raise ValueError(f'incorrect value at state {v}: expected {best}, got {actual}')


class RetrogradeSolver:
    """Solve an implicit finite alternating game without storing edges.

    IDs must be dense integers in [0, size). Infinite plays are draws.
    Repeated neighbors count once in both directions. The two generators
    must describe the same arcs between nonterminal parents and their children.
    The solver starts with one byte per state for values and one for remaining
    counts. Each array widens independently when needed.

    Space Complexity:
        O(n) for n state slots.

    Examples:
        >>> solver = RetrogradeSolver(6, lambda i: range(max(0, i-2), i),
        ...                           lambda i: range(i+1, min(6, i+3)))
        >>> solver.enumerate(4)
        5
        >>> table = solver.solve()
        >>> table.probe(4), table.probe(5)
        (Evaluation(outcome=1, distance=3), None)
    """

    class _Frontier:
        """Visit nonempty words only. Each state is inserted at most once."""

        def __init__(self, size: int) -> None:
            self.words = array('Q', [0]) * ((size + 63) >> 6)
            self.active = array('I' if size <= 1 << 38 else 'Q')

        def add(self, v: int) -> None:
            word = v >> 6
            if not self.words[word]:
                self.active.append(word)
            self.words[word] |= 1 << (v & 63)

        def drain(self) -> Iterator[int]:
            while self.active:
                word = self.active.pop()
                bits = self.words[word]
                self.words[word] = 0
                while bits:
                    bit = bits & -bits
                    yield (word << 6) + bit.bit_length() - 1
                    bits ^= bit

    def __init__(
        self,
        size: int,
        successors: Callable[[int], Iterable[int]],
        predecessors: Callable[[int], Iterable[int]],
        terminal: Callable[[int], int | None] | None = None,
    ) -> None:
        """Configure the state space and its move generators.

        Args:
            size: Number of ID slots.
            successors: Generate targets for a nonterminal state.
            predecessors: Generate all parent IDs, including when the child is a sink.
            terminal: Return 1, 0 or -1 for a terminal, None otherwise. Other sinks lose.

        Time Complexity:
            O(1)
        """
        if size < 0:
            raise ValueError('size must be nonnegative')
        self.size = size
        self._successors = successors
        self._predecessors = predecessors
        self._terminal = terminal
        self._reachable: bytearray | None = None
        self._table: Tablebase | None = None

    def _check(self, v: int) -> None:
        if not 0 <= v < self.size:
            raise IndexError('state out of range')

    def _end(self, v: int) -> int | None:
        value = self._terminal(v) if self._terminal is not None else None
        if value not in (None, -1, 0, 1):
            raise ValueError('terminal outcome must be -1, 0, 1 or None')
        return value

    def enumerate(self, initial_state: int) -> int:
        """Restrict the next solve to states reachable from one starting ID.

        Args:
            initial_state: Starting state. Enumeration stops at declared terminals.

        Returns:
            Number of distinct states reached.

        Time Complexity:
            O(n + m) for n slots and m generated arcs.
        """
        self._check(initial_state)
        seen = bytearray((self.size + 7) >> 3)
        seen[initial_state >> 3] |= 1 << (initial_state & 7)
        count = 1
        frontier = self._Frontier(self.size)
        frontier.add(initial_state)
        for v in frontier.drain():
            if self._end(v) is not None:
                continue
            for w in self._successors(v):
                self._check(w)
                bit = 1 << (w & 7)
                if not seen[w >> 3] & bit:
                    seen[w >> 3] |= bit
                    count += 1
                    frontier.add(w)
        self._reachable = seen
        self._table = None
        return count

    def solve(self) -> Tablebase:
        """Solve all IDs or the subset specified by the last enumeration.

        Returns:
            Packed outcomes and distances with on-demand move generation.

        Time Complexity:
            Expected O(n + m) for n slots and m generated arcs.

        Space Complexity:
            O(n)
        """
        n = self.size
        seen = self._reachable
        codes = array('B', [0]) * n
        left = array('B', [0]) * n
        current = self._Frontier(n)
        following = self._Frontier(n)
        explicit = False
        for v in range(n):
            if seen is not None and not (seen[v >> 3] & (1 << (v & 7))):
                continue
            end = self._end(v)
            if end is None:
                children = set(self._successors(v))
                for w in children:
                    self._check(w)
                count = len(children)
                if count:
                    if count > 255 and left.itemsize == 1:
                        left = array('I' if n < 1 << 32 else 'Q', left)
                    left[v] = count
                    codes[v] = 1  # Pending states become draws at the fixed point.
                    continue
                end = -1
            if end == 0:
                codes[v] = 2
            else:
                explicit |= end == 1
                codes[v] = 3 + (end == 1)
                current.add(v)

        # With only losing decisive terminals, distance parity encodes the winner.
        distance = 0
        while current.active:
            distance += 1
            base = 3 + (distance << explicit)
            for child in current.drain():
                winning_child = (codes[child] - 3) & 1
                for parent in set(self._predecessors(child)):
                    self._check(parent)
                    if codes[parent] != 1:
                        continue
                    left[parent] -= 1
                    if winning_child and left[parent]:
                        continue
                    code = base + int(explicit and not winning_child)
                    if code >= 1 << (8 * codes.itemsize):
                        codes = array({1: 'H', 2: 'I', 4: 'Q'}[codes.itemsize], codes)
                    codes[parent] = code
                    following.add(parent)
            current, following = following, current

        self._table = Tablebase(codes, self._successors, explicit_winner=explicit)
        return self._table

    def save(self, path: str | Path) -> None:
        """Save the last solved table.

        Args:
            path: Destination file.

        Raises:
            RuntimeError: If no solution is available.

        Time Complexity:
            O(n)
        """
        if self._table is None:
            raise RuntimeError('solve the game before saving')
        self._table.save(path)
