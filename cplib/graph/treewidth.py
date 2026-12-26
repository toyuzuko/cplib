"""Tree decompositions and frontier DP for bounded-width graphs."""

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from heapq import heapify, heappop, heappush
from itertools import combinations
from operator import index

from cplib.tools.type import T, ValueT

__all__ = ['TreeDecomposition', 'tree_decomposition', 'FrontierConnectivity', 'connected_grid_dp']


@dataclass(frozen=True)
class TreeDecomposition:
    """A tree of bags in elimination order, one bag per vertex.

    Bag i starts with the vertex eliminated at step i. Its remaining vertices
    form the separator with its parent, sorted by elimination step. Parents
    have larger indices. The final bag is the root with parent -1. Components
    are joined to that root through empty separators.

    Space Complexity:
        O(n (w+1)) for n vertices and width w.
    """

    bags: tuple[tuple[int, ...], ...]
    parent: tuple[int, ...]

    def __post_init__(self) -> None:
        n = len(self.bags)
        if len(self.parent) != n or any(not bag for bag in self.bags):
            raise ValueError('expected one nonempty bag per step')
        pos = _positions(n, self.order)
        for i in reversed(range(n)):
            bag = self.bags[i]
            if any(not 0 <= v < n for v in bag) or any(
                    pos[u] >= pos[v] for u, v in zip(bag, bag[1:])):
                raise ValueError('bag vertices must follow the elimination order')
            p = self.parent[i]
            if i == n-1:
                if p != -1:
                    raise ValueError('the last bag must be the root')
            elif not i < p < n or (len(bag) > 1 and (
                    pos[bag[1]] != p or not set(bag[1:]).issubset(self.bags[p]))):
                raise ValueError('parent must contain the full separator')

    @property
    def order(self) -> tuple[int, ...]:
        """Return the vertices in elimination order."""
        return tuple(bag[0] for bag in self.bags)

    @property
    def width(self) -> int:
        """Return the largest bag size minus one, or -1 for an empty graph."""
        return max(map(len, self.bags), default=0) - 1


def _positions(n: int, order: tuple[int, ...]) -> list[int]:
    pos = [-1] * n
    if len(order) != n:
        raise ValueError('expected a permutation of the vertices')
    for i, v in enumerate(order):
        if not 0 <= v < n or pos[v] != -1:
            raise ValueError('expected a permutation of the vertices')
        pos[v] = i
    return pos


def tree_decomposition(
    n: int, edges: Iterable[tuple[int, int]], *, order: Iterable[int] | None = None,
    max_width: int | None = None,
) -> TreeDecomposition | None:
    """Build a tree decomposition by filling in edges among surviving neighbors.

    Pass n and undirected edges, e.g. graph.n and graph.edges. Parallel edges
    and loops have no effect. Supply a permutation to choose the elimination
    order. Otherwise use minimum current degree, breaking ties by vertex ID.
    If this exceeds max_width, also try vertex order. None means the tried
    orders exceeded the bound. The width found need not be minimum.

    Time Complexity:
        Expected O(n+m+n (w+1) (w+log(n+1))) for m edges and maximum
        elimination degree w across the attempted orders.

    Space Complexity:
        O(n+m+n w).

    Examples:
        >>> t = tree_decomposition(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
        >>> t.width, t.bags[0], t.parent
        (2, (0, 1, 3), (1, 2, 3, -1))
    """
    if n < 0 or (max_width is not None and max_width < 0):
        raise ValueError('negative vertex count or width limit')
    adjacency: list[set[int]] = [set() for _ in range(n)]
    for u, v in edges:
        if not (0 <= u < n and 0 <= v < n):
            raise IndexError('vertex outside [0,n)')
        if u != v:
            adjacency[u].add(v)
            adjacency[v].add(u)

    def build(g: list[set[int]], given: tuple[int, ...] | None) -> TreeDecomposition | None:
        heap = [(len(row), v) for v, row in enumerate(g)] if given is None else []
        heapify(heap)
        pos = [-1] * n
        rows: list[tuple[int, ...]] = []
        for step in range(n):
            if given is None:
                while True:
                    degree, v = heappop(heap)
                    if pos[v] < 0 and degree == len(g[v]):
                        break
            else:
                v = given[step]
            if max_width is not None and len(g[v]) > max_width:
                return None
            pos[v] = step
            neighbors = tuple(g[v])
            rows.append((v, *neighbors))
            for u in neighbors:
                g[u].remove(v)
            for u, w in combinations(neighbors, 2):
                g[u].add(w)
                g[w].add(u)
            if given is None:
                for u in neighbors:
                    heappush(heap, (len(g[u]), u))
        bags = tuple((row[0], *sorted(row[1:], key=pos.__getitem__)) for row in rows)
        # The first later neighbor still sees every other member of the clique.
        parent = tuple(pos[bag[1]] if len(bag) > 1 else n-1 if i < n-1 else -1
                       for i, bag in enumerate(bags))
        return TreeDecomposition(bags, parent)

    if order is not None:
        permutation = tuple(map(index, order))
        _positions(n, permutation)
        return build(adjacency, permutation)
    if max_width is None:
        return build(adjacency, None)
    result = build([row.copy() for row in adjacency], None)
    if result is None:
        result = build(adjacency, tuple(range(n)))
    return result


class FrontierConnectivity:
    """Track the partition of active frontier slots into connected components.

    State IDs are local to one instance and remain valid after every operation.
    Slot labels are zero for absent vertices and positive for active vertices.
    Equal labels mean connected through the processed part of the graph.
    Keep any data about completed components separately in the DP key.

    Attributes:
        width: Number of available slots.
        empty: ID of the all-zero state.

    Space Complexity:
        O((w + 1) S) for width w and S distinct states encountered.

    Examples:
        >>> f = FrontierConnectivity(3)
        >>> s = f.introduce(f.empty, 0)
        >>> t = f.introduce(s, 2)
        >>> f.labels(t), f.labels(f.merge(t, 0, 2))
        ((1, 0, 2), (1, 0, 1))
        >>> f.forget(s, 0) == (f.empty, True)
        True
    """

    empty = 0

    def __init__(self, width: int) -> None:
        """Create an empty frontier with slots numbered from zero.

        Raises:
            ValueError: If width is negative.

        Time Complexity:
            O(w + 1)
        """
        if width < 0:
            raise ValueError('width must be nonnegative')
        self.width = width
        zero = (0,) * width
        self._labels: list[tuple[int, ...]] = [zero]
        self._ids: dict[tuple[int, ...], int] = {zero: self.empty}
        self._steps: dict[tuple[int, int, bool], tuple[int, bool]] = {}

    def state(self, labels: Sequence[int]) -> int:
        """Return a state ID after renumbering positive labels in first occurrence order.

        Raises:
            ValueError: If the length differs from width or a label is negative.

        Time Complexity:
            O(w + 1) expected.

        Examples:
            >>> f = FrontierConnectivity(4)
            >>> f.state([4, 0, 7, 4]) == f.state([1, 0, 2, 1])
            True
        """
        if len(labels) != self.width:
            raise ValueError('label count must equal width')
        ids: dict[int, int] = {0: 0}
        normalized: list[int] = []
        for label in labels:
            if label < 0:
                raise ValueError('labels must be nonnegative')
            normalized.append(ids.setdefault(label, len(ids)))
        key = tuple(normalized)
        index = self._ids.setdefault(key, len(self._labels))
        if index == len(self._labels):
            self._labels.append(key)
        return index

    def labels(self, state: int) -> tuple[int, ...]:
        """Return the canonical labels of a state.

        Raises:
            IndexError: If the state ID is out of range.

        Time Complexity:
            O(1)

        Examples:
            >>> f = FrontierConnectivity(4)
            >>> f.labels(f.state([4, 0, 7, 4]))
            (1, 0, 2, 1)
        """
        if not 0 <= state < len(self._labels):
            raise IndexError('invalid state ID')
        return self._labels[state]

    def _check_slot(self, slot: int) -> None:
        if not 0 <= slot < self.width:
            raise IndexError('slot out of range')

    def introduce(self, state: int, slot: int) -> int:
        """Place an isolated vertex in an empty slot and return the new state ID.

        Raises:
            IndexError: If the state ID or slot is out of range.
            ValueError: If the slot is occupied.

        Time Complexity:
            O(w) expected.

        Examples:
            >>> f = FrontierConnectivity(2)
            >>> f.labels(f.introduce(f.empty, 1))
            (0, 1)
        """
        self._check_slot(slot)
        labels = list(self.labels(state))
        if labels[slot]:
            raise ValueError('slot is already occupied')
        labels[slot] = self.width + 1
        return self.state(labels)

    def merge(self, state: int, a: int, b: int) -> int:
        """Join the components at two occupied slots and return the new state ID.

        The ID stays unchanged if both vertices were already connected.

        Raises:
            IndexError: If the state ID or a slot is out of range.
            ValueError: If either slot is empty.

        Time Complexity:
            O(w) expected.

        Examples:
            >>> f = FrontierConnectivity(3)
            >>> f.labels(f.merge(f.state([1, 2, 1]), 0, 1))
            (1, 1, 1)
        """
        self._check_slot(a)
        self._check_slot(b)
        labels = self.labels(state)
        x, y = labels[a], labels[b]
        if not x or not y:
            raise ValueError('both slots must be occupied')
        if x == y:
            return state
        return self.state([x if label == y else label for label in labels])

    def forget(self, state: int, slot: int) -> tuple[int, bool]:
        """Remove a slot and report whether its component left the frontier.

        Forget a vertex only after processing all edges incident to it.
        Other vertices stay connected through the forgotten vertex.

        Returns:
            The new state ID and a flag that is true only for the last slot of a component.

        Raises:
            IndexError: If the state ID or slot is out of range.

        Time Complexity:
            O(w) expected.

        Examples:
            >>> f = FrontierConnectivity(3)
            >>> s, closed = f.forget(f.state([1, 2, 1]), 0)
            >>> f.labels(s), closed
            ((0, 1, 2), False)
            >>> f.forget(s, 1)[1]
            True
        """
        self._check_slot(slot)
        labels = list(self.labels(state))
        old = labels[slot]
        if not old:
            return state, False
        labels[slot] = 0
        return self.state(labels), old not in labels

    def grid_step(self, state: int, col: int, selected: bool) -> tuple[int, bool]:
        """Advance one cell in a left-to-right, top-to-bottom 4-neighbor scan.

        The cell replaces the slot above it. A selected cell connects to
        its selected upper and left neighbors. Column zero starts a new row.
        This operation reports a closure even if other components are active.

        Returns:
            The new state ID and a flag indicating that a component left the frontier.

        Raises:
            IndexError: If the state ID or column is out of range.

        Time Complexity:
            Expected O(w) on first use and O(1) for a cached transition.

        Examples:
            >>> f = FrontierConnectivity(3)
            >>> s = f.state([1, 2, 2])
            >>> f.labels(f.grid_step(s, 1, True)[0])
            (1, 1, 1)
            >>> f.grid_step(s, 0, False)[1]
            True
        """
        key = (state, col, selected)
        cached = self._steps.get(key)
        if cached is not None:
            return cached
        if not selected:
            result = self.forget(state, col)
        else:
            self._check_slot(col)
            labels = self.labels(state)
            left = labels[col - 1] if col else 0
            if labels[col]:
                # Reuse the upper component in this slot.
                nxt = self.merge(state, col - 1, col) if left else state
            elif left:
                row = list(labels)
                row[col] = left
                nxt = self.state(row)
            else:
                nxt = self.introduce(state, col)
            result = (nxt, False)
        self._steps[key] = result
        return result


def connected_grid_dp(
    grid: Sequence[Sequence[T]],
    initial: ValueT,
    transition: Callable[[ValueT, T, bool], ValueT | None],
    combine: Callable[[ValueT, ValueT], ValueT],
) -> ValueT | None:
    """Aggregate nonempty 4-connected cell sets on a narrow rectangular grid.

    The shorter side is the frontier. Scan rows when columns are no more
    numerous than rows, otherwise scan columns. Each cell is selected or
    skipped exactly once. A finished component permits only skips.

    Args:
        grid: Rectangular grid of cell data.
        initial: DP value before processing any cell. None is reserved for infeasibility.
        transition: Map (value, cell, selected) to the next value or None to forbid that choice.
        combine: Combine alternatives with the same state, for example min, max or addition.

    Returns:
        The aggregate over all valid selections, or None if there are none.

    Notes:
        Use pure callbacks. The combine operation must be associative and commutative.
        Each transition must distribute over combine, treating None as the absent value.
        The number of states can grow exponentially with the shorter side.

    Raises:
        ValueError: If the grid is ragged or initial is None.

    Time Complexity:
        Expected O(h w S + w² S) for longer side h, shorter side w and S distinct frontier states, assuming constant-time callbacks.

    Space Complexity:
        O(w S) for nonempty grids, excluding input and callback data.

    Examples:
        >>> def cost(total: int, cell: str, take: bool) -> int | None:
        ...     if cell == '#':
        ...         return total if take else None
        ...     return total + int(take)
        >>> connected_grid_dp(['#.#', '...'], 0, cost, min)
        1
        >>> connected_grid_dp(['...'], 1, lambda ways, cell, take: ways, lambda a, b: a + b)
        6
    """
    if initial is None:
        raise ValueError('None is reserved for infeasibility')
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    if any(len(row) != cols for row in grid):
        raise ValueError('grid must be rectangular')
    if not rows or not cols:
        return None
    h, w = max(rows, cols), min(rows, cols)
    frontier = FrontierConnectivity(w)
    # Empty before the first selection and empty after completion have
    # different continuations. Only the former may start a component.
    finished = -1
    dp: dict[int, ValueT] = {frontier.empty: initial}
    for i in range(h):
        for j in range(w):
            cell = grid[i][j] if rows >= cols else grid[j][i]
            following: dict[int, ValueT] = {}
            for state, value in dp.items():
                for take in (False, True):
                    if state == finished:
                        if take:
                            continue
                        nxt = finished
                    else:
                        nxt, closed = frontier.grid_step(state, j, take)
                        if closed:
                            if nxt != frontier.empty:
                                continue
                            nxt = finished
                    candidate = transition(value, cell, take)
                    if candidate is not None:
                        prev = following.get(nxt)
                        following[nxt] = candidate if prev is None else combine(prev, candidate)
            if not following:
                return None
            dp = following

    answer = dp.get(finished)
    for state, value in dp.items():
        if state != finished and max(frontier.labels(state)) == 1:
            answer = value if answer is None else combine(answer, value)
    return answer
