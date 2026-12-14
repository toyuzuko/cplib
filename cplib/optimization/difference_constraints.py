"""Integer difference constraints and tight bounds relative to a variable."""

from heapq import heappop, heappush
from operator import index


class DifferenceConstraints:
    """Model inequalities x[i] - x[j] <= bound on unrestricted integer variables.

    solve() returns a feasible assignment or None. upper_bounds(source)
    maximizes each x[i] - x[source] over all feasible assignments.

    Space Complexity:
        O(n + m) for n variables and m inequalities.

    Examples:
        >>> model = DifferenceConstraints(3)
        >>> model.add_leq(1, 0, -2)
        >>> model.add_eq(2, 1, 5)
        >>> model.upper_bounds(0)
        [0, -2, 3]
        >>> model.add_geq(1, 0, 0)  # Contradicts the first inequality.
        >>> model.solve() is None
        True
    """

    def __init__(self, n: int) -> None:
        n = index(n)
        if n < 0:
            raise ValueError('variable count must be nonnegative')
        self._n = n
        self._edges: list[tuple[int, int, int]] = []

    def add_leq(self, i: int, j: int, bound: int) -> None:
        """Require x[i] - x[j] <= bound."""
        i, j = index(i), index(j)
        if not (0 <= i < self._n and 0 <= j < self._n):
            raise IndexError('variable index out of range')
        self._edges.append((j, i, index(bound)))

    def add_geq(self, i: int, j: int, bound: int) -> None:
        """Require x[i] - x[j] >= bound."""
        self.add_leq(j, i, -index(bound))

    def add_eq(self, i: int, j: int, bound: int) -> None:
        """Require x[i] - x[j] == bound."""
        bound = index(bound)
        self.add_leq(i, j, bound)
        self.add_geq(i, j, bound)

    def solve(self) -> list[int] | None:
        """Return the greatest feasible assignment with every x[i] <= 0, or None.

        All variables start at zero, equivalent to Bellman-Ford from a
        zero-cost super-source. An update on pass n certifies a negative cycle.

        Time Complexity:
            O(n + n*m) worst case, O(n + m) for nonnegative edge weights.
        """
        potential = [0] * self._n
        if not self._edges:
            return potential
        for _ in range(self._n):
            changed = False
            for u, v, bound in self._edges:
                candidate = potential[u] + bound
                if candidate < potential[v]:
                    potential[v] = candidate
                    changed = True
            if not changed:
                return potential
        return None

    def upper_bounds(self, source: int) -> list[int | None]:
        """Return the tight upper bounds on x[i] - x[source].

        None at index i means that difference is unbounded above.
        Raise ValueError if the constraints are infeasible in any component.

        Time Complexity:
            One solve(), then O((n + m) log(m + 2)) for Dijkstra.

        Space Complexity:
            O(n + m).
        """
        source = index(source)
        if not 0 <= source < self._n:
            raise IndexError(source)
        potential = self.solve()
        if potential is None:
            raise ValueError('infeasible difference constraints')
        adj: list[list[tuple[int, int]]] = [[] for _ in range(self._n)]
        for u, v, bound in self._edges:
            # Feasibility makes this reduced weight nonnegative.
            adj[u].append((v, bound + potential[u] - potential[v]))
        dist: list[int | None] = [None] * self._n
        dist[source] = 0
        heap = [(0, source)]
        while heap:
            d, u = heappop(heap)
            if d != dist[u]:
                continue
            for v, weight in adj[u]:
                candidate = d + weight
                old = dist[v]
                if old is None or candidate < old:
                    dist[v] = candidate
                    heappush(heap, (candidate, v))
        return [None if d is None else d + potential[v] - potential[source]
                for v, d in enumerate(dist)]
