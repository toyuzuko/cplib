"""Tree decompositions of undirected graphs from elimination orders."""

from collections.abc import Iterable
from dataclasses import dataclass
from heapq import heapify, heappop, heappush
from itertools import combinations
from operator import index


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
