#!/usr/bin/env python3

from __future__ import annotations

from collections import deque
from collections.abc import Sequence
from heapq import heappop, heappush
from typing import NamedTuple, Literal, Union


class MatchingSuccess(NamedTuple):
    """
    Successful matching result.

    Attributes:
        weight: Total weight of the matching.
        edges: Matched vertex pairs. General matching solvers report original
            vertex pairs with ``u < v``; bipartite solvers report
            ``(left_vertex, right_vertex)`` in separate index spaces.
        success: Always ``True``.

    This variant is returned when the requested matching exists.
    Check ``result.success`` to distinguish success from failure. An empty
    successful matching is falsy because its length is zero.
    The matched edges are reported on original vertex indices.

    Space Complexity:
        O(k), where k is the number of matched edges.

    Examples:
        >>> solver = MaximumWeightMatching(2)
        >>> solver.add_edge(0, 1, 5)
        >>> result = solver.solve()
        >>> result.success, result.weight, result.edges
        (True, 5, [(0, 1)])
    """
    weight: int
    edges: list[tuple[int, int]]
    success: Literal[True]

    def __len__(self) -> int:
        """
        Return the number of matched edges.

        Returns:
            Number of matched edges.

        Time Complexity:
            O(1)
        """
        return len(self.edges)


class MatchingFailure(NamedTuple):
    """
    Failed matching result.

    Attributes:
        weight: Always ``None``.
        edges: Always ``None``.
        success: Always ``False``.

    This variant is returned when the requested matching does not exist.
    It behaves like a falsy result in typical matching APIs.
    No edge information is available in this case.

    Space Complexity:
        O(1)

    Examples:
        >>> result = MinimumWeightPerfectMatching(2).solve()
        >>> result.success, result.edges
        (False, None)
    """
    weight: None
    edges: None
    success: Literal[False]

    def __len__(self) -> int:
        """
        Return the number of matched edges.

        Returns:
            Always ``0``.

        Time Complexity:
            O(1)
        """
        return 0


MatchingResult = Union[MatchingSuccess, MatchingFailure]


class MaximumMatching:
    """Maximum-cardinality matching in a general undirected graph.

    Start with a greedy matching and use Edmonds' blossom algorithm to find
    augmenting paths. Only adjacency lists and linear workspace are needed.

    Args:
        n: Number of vertices.

    Raises:
        ValueError: If n is negative.

    Complexity Notation:
        n: Number of vertices.
        m: Number of edges added with ``add_edge``.

    Space Complexity:
        O(n + m)

    Examples:
        >>> solver = MaximumMatching(4)
        >>> for u, v in [(0, 1), (1, 2), (2, 0), (1, 3)]:
        ...     solver.add_edge(u, v)
        >>> result = solver.solve()
        >>> result.weight, result.edges
        (2, [(0, 2), (1, 3)])
    """

    def __init__(self, n: int) -> None:
        """Initialize an empty undirected graph.

        Time Complexity:
            O(n)
        """
        if n < 0:
            raise ValueError('n must be non-negative')
        self.n = n
        self.graph: list[list[int]] = [[] for _ in range(n)]

    def add_edge(self, u: int, v: int) -> None:
        """Add an undirected edge between zero-based vertices. Parallel edges are allowed.

        Raises:
            IndexError: If either vertex is outside [0, n).
            ValueError: If the edge is a self-loop.

        Time Complexity:
            O(1) amortized
        """
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise IndexError('vertex id out of range')
        if u == v:
            raise ValueError('self-loops are not matching edges')
        self.graph[u].append(v)
        self.graph[v].append(u)

    def _augment(self, start: int, match: list[int]) -> None:
        n = self.n
        parent = [-1] * n
        base = list(range(n))
        outer = [False] * n
        outer[start] = True
        queue = [start]

        def lca(u: int, v: int) -> int:
            ancestors: set[int] = set()
            u = base[u]
            while u != start:
                ancestors.add(u)
                u = base[parent[match[u]]]
            v = base[v]
            while v != start and v not in ancestors:
                v = base[parent[match[v]]]
            return v

        def mark_path(u: int, v: int, common: int, inside: list[bool]) -> None:
            # Redirect parents so augmentation can traverse the odd cycle
            # in either direction without explicitly expanding it.
            while base[u] != common:
                inside[base[u]] = inside[base[match[u]]] = True
                parent[u] = v
                v = match[u]
                u = parent[v]

        for u in queue:
            for v in self.graph[u]:
                if base[u] == base[v] or match[u] == v:
                    continue
                if outer[v]:
                    common = lca(u, v)
                    inside = [False] * n
                    mark_path(u, v, common, inside)
                    mark_path(v, u, common, inside)
                    for x in range(n):
                        if inside[base[x]]:
                            base[x] = common
                            if not outer[x]:
                                outer[x] = True
                                queue.append(x)
                elif parent[v] < 0:
                    parent[v] = u
                    mate = match[v]
                    if mate < 0:
                        while v >= 0:
                            x = parent[v]
                            prev = match[x]
                            match[x], match[v] = v, x
                            v = prev
                        return
                    outer[mate] = True
                    queue.append(mate)

    def solve(self) -> MatchingSuccess:
        """Compute a maximum matching from the currently registered edges.

        Returns:
            The number of matched pairs and the list of pairs with u < v.

        Time Complexity:
            O(n^3 + n m), or O(n^3) for simple graphs.
        """
        match = [-1] * self.n
        for u, row in enumerate(self.graph):
            if match[u] < 0:
                for v in row:
                    if match[v] < 0:
                        match[u], match[v] = v, u
                        break
        for u in range(self.n):
            if match[u] < 0 and self.graph[u]:
                self._augment(u, match)
        edges = [(u, v) for u, v in enumerate(match) if u < v]
        return MatchingSuccess(len(edges), edges, True)


class MaximumWeightMatching:
    """
    General weighted matching algorithm for undirected graphs.

    Implements Edmonds' blossom algorithm for finding maximum weight
    matching in general (non-bipartite) graphs.

    Reference:
        wleungBVG, https://judge.yosupo.jp/submission/54445.

    Attributes:
        n: Number of vertices in the graph (0-indexed)

    Examples:
        >>> # Create a graph with 4 vertices
        >>> matching = MaximumWeightMatching(4)
        >>> # Add edges with weights
        >>> matching.add_edge(0, 1, 5)
        >>> matching.add_edge(1, 2, 11)
        >>> matching.add_edge(2, 3, 5)
        >>> # Find maximum weight matching
        >>> result = matching.solve()
        >>> print(result.weight)
        11
        >>> print(result.edges)
        [(1, 2)]

    Args:
        n: Number of vertices.

    Complexity Notation:
        n: Number of vertices.

    Space Complexity:
        O(n^2)
    """

    inf: int = 1 << 60

    def __init__(self, n: int) -> None:
        """Initialize a general weighted matching instance.

        Args:
            n: Number of vertices in the graph (0-indexed)

        Returns:
            None.

        Raises:
            ValueError: If n is negative.

        Time Complexity:
            O(n^2)

        """
        if n < 0:
            raise ValueError('n must be non-negative')
        self.n: int = n
        self.nx: int = n
        # Each live blossom reduces the number of top-level vertices by
        # at least two. Expanded blossoms release their indices for reuse.
        self.m = n + n // 2 + 1
        # u[i, j] is the original endpoint on side i. The opposite
        # endpoint is u[j, i], including for edges between two blossoms.
        self.u = [0] * (self.m * self.m)
        self.w = [0] * (self.m * self.m)
        self._neighbors: list[list[int]] | None = [[] for _ in range(n + 1)]
        self._edge_count = 0
        self._max_weight = 0
        self.match: list[int] = [0] * self.m
        self.slack: list[int] = [0] * self.m
        self.flower: list[list[int]] = [[] for _ in range(self.m)]
        # The second index is always an original vertex.
        self.flower_from = [0] * (self.m * (n + 1))
        for u in range(1, n + 1):
            self.flower_from[u * (n + 1) + u] = u
        self.label: list[int] = [0] * self.m
        self.root: list[int] = [0] * self.m
        self.par: list[int] = [0] * self.m
        self.col: list[int] = [0] * self.m
        self.vis: list[int] = [0] * self.m
        self.que: deque[int] = deque()
        self.t: int = 0

    def _dist(self, u: int, v: int) -> int:
        u, v = self.u[u * self.m + v], self.u[v * self.m + u]
        return self.label[u] + self.label[v] - self.w[u * self.m + v] * 2

    def add_edge(self, u: int, v: int, w: int) -> None:
        """
        Add a weighted edge between vertices u and v.

        Args:
            u: First vertex (0-indexed)
            v: Second vertex (0-indexed)
            w: Weight of the edge

        Returns:
            None.

        Raises:
            IndexError: If either vertex is outside [0, n).
            ValueError: If the edge is a self-loop.

        Notes:
            Parallel edges keep the largest weight. Non-positive edges may be
            omitted because the empty matching is allowed.

        Time Complexity:
            O(1) amortized

        """
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise IndexError('vertex id out of range')
        if u == v:
            raise ValueError('self-loops are not matching edges')
        u += 1
        v += 1
        uv = u * self.m + v
        vu = v * self.m + u
        if w <= self.w[uv]:
            return
        if not self.w[uv]:
            self.u[uv], self.u[vu] = u, v
            if self._neighbors is not None:
                self._edge_count += 1
                # Above 1/4 density, scan the matrix directly.
                if 8 * self._edge_count > self.n * (self.n - 1):
                    self._neighbors = None
                else:
                    self._neighbors[u].append(v)
                    self._neighbors[v].append(u)
        self.w[uv] = self.w[vu] = w
        self._max_weight = max(self._max_weight, w)

    def _update_slack(self, u: int, x: int) -> None:
        if not self.slack[x] or self._dist(u, x) < self._dist(self.slack[x], x):
            self.slack[x] = u

    def _set_slack(self, x: int) -> None:
        self.slack[x] = 0
        candidates = self._neighbors[x] if self._neighbors is not None and x <= self.n else range(1, self.n + 1)
        for u in candidates:
            if self.w[u * self.m + x] > 0 and self.root[u] != x and self.col[self.root[u]] == 0:
                self._update_slack(u, x)

    def _que_push(self, x: int) -> None:
        stack = [x]
        while stack:
            x = stack.pop()
            if x <= self.n:
                self.que.append(x)
                continue
            stack.extend(self.flower[x])

    def _set_root(self, x: int, b: int) -> None:
        stack = [x]
        while stack:
            x = stack.pop()
            self.root[x] = b
            if x <= self.n:
                continue
            stack.extend(self.flower[x])

    def _get_pr(self, b: int, xr: int) -> int:
        f = self.flower[b]
        pr = f.index(xr)
        if pr % 2 == 1:
            f = self.flower[b] = f[0:1] + f[1:][::-1]
            return len(f) - pr
        else:
            return pr

    def _set_match(self, u: int, v: int) -> None:
        self.match[u] = self.u[v * self.m + u]
        if u <= self.n:
            return
        xr = self.flower_from[u * (self.n + 1) + self.u[u * self.m + v]]
        pr = self._get_pr(u, xr)
        f = self.flower[u]
        for i in range(pr):
            self._set_match(f[i], f[i ^ 1])
        self._set_match(xr, v)
        self.flower[u] = f[pr:] + f[:pr]

    def _augment(self, u: int, v: int) -> None:
        xnv = self.root[self.match[u]]
        self._set_match(u, v)
        while xnv:
            self._set_match(xnv, self.root[self.par[xnv]])
            u, v = self.root[self.par[xnv]], xnv
            xnv = self.root[self.match[u]]
            self._set_match(u, v)

    def _get_lca(self, u: int, v: int) -> int:
        self.t += 1
        while u or v:
            if not u:
                u, v = v, u
                continue
            if self.vis[u] == self.t:
                return u
            self.vis[u] = self.t
            u = self.root[self.match[u]]
            if u: u = self.root[self.par[u]]
            u, v = v, u
        return 0

    def _add_blossom(self, u: int, lca: int, v: int) -> None:
        b = self.n + 1
        while b <= self.nx and self.root[b]:
            b += 1
        if b > self.nx:
            self.nx += 1
        self.label[b] = 0
        self.col[b] = 0
        self.match[b] = self.match[lca]
        f = self.flower[b] = []
        f.append(lca)
        x = u
        while x != lca:
            f.append(x)
            y = self.root[self.match[x]]
            f.append(y)
            self._que_push(y)
            x = self.root[self.par[y]]
        f = self.flower[b] = f[0:1] + f[1:][::-1]
        x = v
        while x != lca:
            f.append(x)
            y = self.root[self.match[x]]
            f.append(y)
            self._que_push(y)
            x = self.root[self.par[y]]
        self._set_root(b, b)
        for x in range(1, self.nx + 1):
            self.w[b * self.m + x] = self.w[x * self.m + b] = 0
        offset = b * (self.n + 1)
        for x in range(1, self.n + 1):
            self.flower_from[offset + x] = 0
        for xs in f:
            for x in range(1, self.nx + 1):
                if not self.w[xs * self.m + x]:
                    continue
                if self.w[b * self.m + x] == 0 or self._dist(xs, x) < self._dist(b, x):
                    self.u[b * self.m + x] = self.u[xs * self.m + x]
                    self.u[x * self.m + b] = self.u[x * self.m + xs]
                    self.w[b * self.m + x] = self.w[xs * self.m + x]
                    self.w[x * self.m + b] = self.w[x * self.m + xs]
            for x in range(1, self.n + 1):
                if self.flower_from[xs * (self.n + 1) + x]:
                    self.flower_from[offset + x] = xs
        self._set_slack(b)

    def _expand_blossom(self, b: int) -> None:
        f = self.flower[b]
        for fi in f:
            self._set_root(fi, fi)
        xr = self.flower_from[b * (self.n + 1) + self.u[b * self.m + self.par[b]]]
        pr = self._get_pr(b, xr)
        f = self.flower[b]
        for i in range(0, pr, 2):
            xs = f[i]
            xns = f[i + 1]
            self.par[xs] = self.u[xns * self.m + xs]
            self.col[xs] = 1
            self.col[xns] = 0
            self.slack[xs] = 0
            self._set_slack(xns)
            self._que_push(xns)
        self.col[xr] = 1
        self.par[xr] = self.par[b]
        for i in range(pr + 1, len(f)):
            xs = f[i]
            self.col[xs] = -1
            self._set_slack(xs)
        self.root[b] = 0

    def _on_found_edge(self, u: int, v: int) -> int:
        eu = self.u[u * self.m + v]
        ev = self.u[v * self.m + u]
        u = self.root[eu]
        v = self.root[ev]
        if self.col[v] == -1:
            self.par[v] = eu
            self.col[v] = 1
            nu = self.root[self.match[v]]
            self.slack[v] = self.slack[nu] = 0
            self.col[nu] = 0
            self._que_push(nu)
        elif self.col[v] == 0:
            lca = self._get_lca(u, v)
            if not lca:
                self._augment(u, v)
                self._augment(v, u)
                return 1
            else:
                self._add_blossom(u, lca, v)
        return 0

    def _matching(self) -> int:
        w, m, root, label, slack = self.w, self.m, self.root, self.label, self.slack
        neighbors = self._neighbors
        vertices = range(1, self.n + 1)
        for i in range(self.nx + 1):
            self.col[i] = -1
            self.slack[i] = 0
        self.que.clear()
        for x in range(1, self.nx + 1):
            if self.root[x] == x and not self.match[x]:
                self.par[x] = 0
                self.col[x] = 0
                self._que_push(x)
        if not self.que:
            return 0
        while True:
            while self.que:
                u = self.que.popleft()
                if self.col[self.root[u]] == 1:
                    continue
                offset = u * m
                for v in vertices if neighbors is None else neighbors[u]:
                    weight = w[offset + v]
                    x = root[v]
                    if not weight or root[u] == x:
                        continue
                    # For an original destination, label[v] cancels when
                    # comparing slacks. A blossom needs its representative edge.
                    delta = label[u] - 2 * weight
                    if delta + label[v] == 0:
                        if self._on_found_edge(u, v):
                            return 1
                    elif x == v:
                        old = slack[v]
                        if not old or delta < label[old] - 2 * w[old * m + v]:
                            slack[v] = u
                    else:
                        self._update_slack(u, x)
            # Reaching a zero outer-vertex label is also a stopping event.
            # Use its exact bound instead of a fixed-width infinity sentinel.
            d = min(self.label[u] for u in range(1, self.n + 1) if self.col[self.root[u]] == 0)
            for b in range(self.n + 1, self.nx + 1):
                if self.root[b] == b and self.col[b] == 1:
                    d = min(d, self.label[b] // 2)
            for x in range(1, self.nx + 1):
                if self.root[x] == x and self.slack[x]:
                    if self.col[x] == -1:
                        d = min(d, self._dist(self.slack[x], x))
                    elif self.col[x] == 0:
                        d = min(d, self._dist(self.slack[x], x) // 2)
            for u in range(1, self.n + 1):
                if self.col[self.root[u]] == 0:
                    if self.label[u] <= d:
                        return 0
                    self.label[u] -= d
                elif self.col[self.root[u]] == 1:
                    self.label[u] += d
            for b in range(self.n + 1, self.nx + 1):
                if self.root[b] == b:
                    if self.col[b] == 0:
                        self.label[b] += d * 2
                    elif self.col[b] == 1:
                        self.label[b] -= d * 2
            self.que.clear()
            for x in range(1, self.nx + 1):
                if self.root[x] == x and self.slack[x] and self.root[self.slack[x]] != x and self._dist(self.slack[x], x) == 0:
                    if self._on_found_edge(self.slack[x], x):
                        return 1
            for b in range(self.n + 1, self.nx + 1):
                if self.root[b] == b and self.col[b] == 1 and self.label[b] == 0:
                    self._expand_blossom(b)

    def solve(self) -> MatchingResult:
        """
        Find the maximum weight matching.

        Each call recomputes a matching from the currently registered edges.
        Edges may be added between calls. Integer weights are unbounded;
        complexity counts arithmetic operations.

        Returns:
            MatchingResult containing the total weight and list of matched edges

        Examples:
            >>> matching = MaximumWeightMatching(4)
            >>> matching.add_edge(0, 1, 2)
            >>> matching.add_edge(1, 2, 3)
            >>> matching.add_edge(2, 3, 4)
            >>> matching.add_edge(3, 0, 1)
            >>> result = matching.solve()
            >>> print(result.weight)  # 6
            6
            >>> print(result.edges)   # [(0, 1), (2, 3)]
            [(0, 1), (2, 3)]

        Time Complexity:
            O(n^3)

        """
        if not self._max_weight:
            return MatchingSuccess(0, [], True)
        self.nx = self.n
        self.t = 0
        self.que.clear()
        for u in range(self.m):
            self.root[u] = u if u <= self.n else 0
            self.match[u] = self.label[u] = self.vis[u] = 0
            self.par[u] = self.slack[u] = self.col[u] = 0
            self.flower[u].clear()
        # Initially only maximum-weight edges are tight. A greedy matching
        # on these edges preserves complementary slackness.
        vertices = range(1, self.n + 1)
        for u in vertices:
            self.label[u] = self._max_weight
            if self.match[u]:
                continue
            for v in vertices if self._neighbors is None else self._neighbors[u]:
                if not self.match[v] and self.w[u * self.m + v] == self._max_weight:
                    self.match[u], self.match[v] = v, u
                    break
        while self._matching():
            pass
        ans = 0
        edges: list[tuple[int, int]] = []
        for u in vertices:
            v = self.match[u]
            if u < v:
                ans += self.w[u * self.m + v]
                edges.append((u - 1, v - 1))

        return MatchingSuccess(weight=ans, edges=edges, success=True)


class MinimumWeightPerfectMatching:
    """
    Minimum‑weight **perfect** matching for general (non‑bipartite) graphs.

    Force edges incident to degree-one vertices, then solve the remaining
    connected components independently. An isolated vertex or an odd-sized
    component rules out a perfect matching.

    In each component, transform each cost c to C - c, where C exceeds the
    cost of any matching in that component. ``MaximumWeightMatching`` then
    maximizes cardinality first and minimizes cost among ties.

    Examples:
        >>> mwpm = MinimumWeightPerfectMatching(4)
        >>> mwpm.add_edge(0, 1, 1)
        >>> mwpm.add_edge(1, 2, 5)
        >>> mwpm.add_edge(2, 3, 1)
        >>> mwpm.add_edge(3, 0, 5)
        >>> result = mwpm.solve()
        >>> result.weight
        2
        >>> sorted(result.edges)
        [(0, 1), (2, 3)]

    Args:
        n: Number of vertices.

    Raises:
        ValueError: If n is negative or odd.

    Space Complexity:
        O(n + m) for stored edges.

    Complexity Notation:
        n: Number of vertices.
        m: Number of distinct vertex pairs with an edge.
    """

    def __init__(self, n: int) -> None:
        """Initialize a minimum-weight perfect matching instance.

        Args:
            n: Non-negative even number of vertices; zero is allowed.

        Returns:
            None.

        Raises:
            ValueError: If n is negative or odd.

        Time Complexity:
            O(n)
        """
        if n < 0 or n % 2:
            raise ValueError('n must be non-negative and even')
        self.n: int = n
        self._cost: list[dict[int, int]] = [{} for _ in range(n)]

    def add_edge(self, u: int, v: int, cost: int) -> None:
        """
        Add an undirected edge (u, v) with non‑negative *cost* to be minimised.

        Args:
            u: First zero-based vertex index.
            v: Second zero-based vertex index.
            cost: Non-negative edge cost to minimize.

        Returns:
            None. Only the minimum cost for each vertex pair is kept.

        Raises:
            IndexError: If either vertex is outside [0, n).
            ValueError: If the edge is a self-loop or cost is negative.

        Time Complexity:
            O(1) amortized
        """
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise IndexError("Vertex id out of range")
        if u == v:
            raise ValueError("No self‑loops allowed in matching graph")
        if cost < 0:
            raise ValueError("Edge cost must be non‑negative")
        if v not in self._cost[u] or cost < self._cost[u][v]:
            self._cost[u][v] = self._cost[v][u] = cost

    def _force_leaves(self, degree: list[int], match: list[int]) -> bool:
        # A leaf must use its only remaining edge. Zero degree marks a
        # removed vertex, so reject newly isolated vertices immediately.
        if 0 in degree:
            return False
        leaves = [u for u, d in enumerate(degree) if d == 1]
        while leaves:
            u = leaves.pop()
            if not degree[u]:
                continue
            v = next(x for x in self._cost[u] if degree[x])
            match[u], match[v] = v, u
            degree[u] = degree[v] = 0
            for x in self._cost[v]:
                if degree[x]:
                    degree[x] -= 1
                    if not degree[x]:
                        return False
                    if degree[x] == 1:
                        leaves.append(x)
        return True

    def _components(self, degree: list[int], index: list[int]) -> list[list[int]] | None:
        # Check parity everywhere before allocating the first dense solver.
        groups: list[list[int]] = []
        for start in range(self.n):
            if not degree[start] or index[start] >= 0:
                continue
            group = [start]
            index[start] = 0
            for u in group:
                for v in self._cost[u]:
                    if degree[v] and index[v] < 0:
                        index[v] = len(group)
                        group.append(v)
            if len(group) % 2:
                return None
            groups.append(group)
        return groups

    def _solve_component(self, group: list[int], index: list[int], match: list[int]) -> bool:
        size = len(group)
        # One more edge must outweigh the cost of any matching in the component.
        bound = (size // 2) * max(max(self._cost[u].values()) for u in group) + 1
        solver = MaximumWeightMatching(size)
        for i, u in enumerate(group):
            for v, cost in self._cost[u].items():
                j = index[v]
                if i < j:  # Also skips endpoints removed by _force_leaves.
                    solver.add_edge(i, j, bound - cost)
        result = solver.solve()
        if result.edges is None or 2 * len(result) != size:
            return False
        for i, j in result.edges:
            u, v = group[i], group[j]
            match[u], match[v] = v, u
        return True

    def solve(self) -> MatchingResult:
        """
        Compute a minimum‑weight perfect matching.

        Returns:
            Matching result. On success, ``weight`` is the total minimum cost
            and ``edges`` is the list of matched original-vertex pairs with
            ``u < v``. On failure, ``success`` is ``False``.
            With zero vertices, the empty matching succeeds with weight zero.

        Time Complexity:
            O(n + m + sum of cubes of remaining component sizes)

        Space Complexity:
            O(n + m + k^2), where k is the largest remaining component size.
        """
        if not self.n:
            return MatchingSuccess(0, [], True)
        match = [-1] * self.n
        degree = [len(row) for row in self._cost]
        if self.n > 2 and min(degree) >= self.n // 2:
            # Each component would contain more than half the vertices.
            index = list(range(self.n))
            groups = [index]
        else:
            if not self._force_leaves(degree, match):
                return MatchingFailure(None, None, False)
            index = [-1] * self.n
            groups = self._components(degree, index)
            if groups is None:
                return MatchingFailure(None, None, False)
        for group in groups:
            if not self._solve_component(group, index, match):
                return MatchingFailure(None, None, False)
        edges = [(u, v) for u, v in enumerate(match) if u < v]
        return MatchingSuccess(sum(self._cost[u][v] for u, v in edges), edges, True)


class BipartiteMaximumMatching:
    """
    Maximum-cardinality bipartite matching using greedy initialization, DFS and Hopcroft-Karp.

    Attributes:
        n1: Number of vertices in the left partition
        n2: Number of vertices in the right partition
        graph: Adjacency list for vertices in the left partition

    Examples:
        >>> # Job assignment: assign workers to jobs
        >>> bm = BipartiteMaximumMatching(3, 3)  # 3 workers, 3 jobs
        >>> # Worker 0 can do jobs 0 and 1
        >>> bm.add_edge(0, 0)
        >>> bm.add_edge(0, 1)
        >>> # Worker 1 can do jobs 1 and 2
        >>> bm.add_edge(1, 1)
        >>> bm.add_edge(1, 2)
        >>> # Worker 2 can do job 0
        >>> bm.add_edge(2, 0)
        >>> result = bm.solve()
        >>> result.weight, sorted(result.edges)
        (3, [(0, 1), (1, 2), (2, 0)])

        >>> # Bipartite graph coloring check
        >>> bm2 = BipartiteMaximumMatching(4, 4)
        >>> # Add edges for a cycle of length 8
        >>> for i in range(4):
        ...     bm2.add_edge(i, i)
        ...     bm2.add_edge(i, (i + 1) % 4)
        >>> result2 = bm2.solve()
        >>> assert result2.weight == 4  # Perfect matching exists

    Args:
        n1: Integer parameter ``n1``.
        n2: Integer parameter ``n2``.

    Complexity Notation:
        n1: Number of vertices in the left partition.
        n2: Number of vertices in the right partition.
        m: Number of edges added with ``add_edge``.

    Space Complexity:
        O(n1 + n2 + m)
    """

    def __init__(self, n1: int, n2: int) -> None:
        """Initialize a bipartite matching solver.

        Args:
            n1: Number of vertices in the left partition (0-indexed: 0 to n1-1)
            n2: Number of vertices in the right partition (0-indexed: 0 to n2-1)

        Returns:
            None.

        Raises:
            ValueError: If either partition size is negative.

        Time Complexity:
            O(n1)

        """
        if n1 < 0 or n2 < 0:
            raise ValueError('partition sizes must be non-negative')
        self.n1 = n1
        self.n2 = n2
        self.graph: list[list[int]] = [[] for _ in range(n1)]

    def add_edge(self, u: int, v: int) -> None:
        """
        Add an edge from left vertex u to right vertex v.

        Args:
            u: Vertex in the left partition (0 ≤ u < n1)
            v: Vertex in the right partition (0 ≤ v < n2)

        Returns:
            None.

        Notes:
            - Multiple edges between the same vertices are allowed but redundant
            - The graph is stored as an adjacency list for left vertices only
            - This is consistent with the BipartiteMatching API in flow.py

        Raises:
            IndexError: If either vertex is outside its partition.

        Time Complexity:
            O(1) amortized
        """
        if not (0 <= u < self.n1 and 0 <= v < self.n2):
            raise IndexError('vertex id out of range')
        self.graph[u].append(v)

    def _hopcroft_karp(
        self, left: list[int], right: list[int], free: list[int], remaining: int
    ) -> None:
        """Complete the current matching using disjoint shortest augmenting paths."""
        graph = self.graph
        while free and remaining:
            # Distances count left-to-right steps. Do not extend the BFS
            # past the first layer with a free right vertex.
            dist = [-1] * self.n1
            for u in free:
                dist[u] = 0
            queue = free.copy()
            end = self.n1 + 1
            for u in queue:
                step = dist[u] + 1
                if step > end:
                    break
                for v in graph[u]:
                    mate = right[v]
                    if mate < 0:
                        end = step
                        break
                    if step < end and dist[mate] < 0:
                        dist[mate] = step
                        queue.append(mate)
            if end > self.n1:
                return

            # Retire both exhausted vertices and those on completed paths.
            # The old matches recover the right vertices when unwinding.
            cursor = [0] * self.n1
            for start in free:
                stack = [start]
                while stack:
                    u = stack[-1]
                    row = graph[u]
                    step = dist[u] + 1
                    i = cursor[u]
                    while i < len(row):
                        v = row[i]
                        i += 1
                        mate = right[v]
                        if mate < 0:
                            if step != end:
                                continue
                            while stack:
                                x = stack.pop()
                                dist[x] = -1
                                right[v] = x
                                left[x], v = v, left[x]
                            remaining -= 1
                            if not remaining:
                                return
                            break
                        if step < end and dist[mate] == step:
                            cursor[u] = i
                            stack.append(mate)
                            break
                    else:
                        dist[u] = -1
                        stack.pop()
            free = [u for u in free if left[u] < 0]

    def _augment(self, left: list[int], right: list[int], free: list[int], remaining: int) -> None:
        # Multi-source DFS is inexpensive on typical sparse inputs. Bound
        # the number of rounds in case one tree claims most of the graph.
        root = list(range(self.n1))
        for _ in range(32):
            parent = [-1] * self.n1
            stack = free[::-1]
            before = remaining
            while stack:
                u = stack.pop()
                if left[root[u]] >= 0:
                    continue
                for v in self.graph[u]:
                    mate = right[v]
                    if mate < 0:
                        while v >= 0:
                            right[v] = u
                            left[u], v = v, left[u]
                            u = parent[u]
                        remaining -= 1
                        if not remaining:
                            return
                        break
                    if parent[mate] < 0:
                        parent[mate] = u
                        root[mate] = root[u]
                        stack.append(mate)
            if remaining == before:
                return
            free = [u for u in free if left[u] < 0]
            if not free:
                return
        self._hopcroft_karp(left, right, free, remaining)

    def solve(self) -> MatchingSuccess:
        """Compute a maximum matching from the currently registered edges.

        Returns:
            The number of matched pairs and zero-based (left, right) pairs sorted by left vertex.

        Notes:
            Start greedily, then try up to 32 rounds of multi-source DFS.
            Hopcroft-Karp completes the matching if more rounds are needed.
            Both searches are iterative.

        Time Complexity:
            O((n1 + n2 + m) sqrt(n1 + n2))
        """
        left = [-1] * self.n1
        right = [-1] * self.n2
        free: list[int] = []
        remaining = self.n2
        for u in range(self.n1 - 1, -1, -1):
            row = self.graph[u]
            for v in row:
                if right[v] < 0:
                    left[u] = v
                    right[v] = u
                    remaining -= 1
                    break
            else:
                if row:
                    free.append(u)
            if not remaining:
                break
        if free and remaining:
            self._augment(left, right, free, remaining)
        edges = [(u, v) for u, v in enumerate(left) if v >= 0]
        return MatchingSuccess(len(edges), edges, True)


def linear_sum_assignment(matrix: Sequence[Sequence[int]], *, maximize: bool = False) -> MatchingSuccess:
    """
    Find an optimal assignment for a complete rectangular integer matrix.

    Match every vertex on the smaller side. For graphs with missing edges,
    use ``BipartiteMinimumWeightMaximumMatching`` or ``BipartiteMaximumWeightMatching``.

    Args:
        matrix: Rectangular matrix of signed weights. Rows and columns are the two partitions.
        maximize: Maximize the sum if true, otherwise minimize it.

    Returns:
        The optimal weight and zero-based (row, column) pairs sorted by row.
        An empty dimension gives an empty matching of weight zero.

    Raises:
        ValueError: If the rows have different lengths.

    Notes:
        Uses a Jonker–Volgenant style shortest augmenting path algorithm.
        The input matrix is never modified.

    Examples:
        >>> a = [[4, 1, 4], [2, 0, 5]]
        >>> result = linear_sum_assignment(a)
        >>> result.weight, result.edges
        (3, [(0, 1), (1, 0)])
        >>> linear_sum_assignment(a, maximize=True).weight
        9

    Complexity Notation:
        r: Smaller dimension.
        c: Larger dimension.

    Time Complexity:
        O(r^2 c + c)

    Space Complexity:
        O(c) auxiliary for minimization with rows <= columns, O(r c + c) otherwise.
    """
    n = len(matrix)
    m = len(matrix[0]) if n else 0
    if any(len(row) != m for row in matrix):
        raise ValueError('matrix must be rectangular')
    if not n or not m:
        return MatchingSuccess(0, [], True)

    transposed = n > m
    cost = matrix
    if transposed:
        n, m = m, n
        cost = [[-w for w in col] if maximize else list(col) for col in zip(*matrix)]
    elif maximize:
        cost = [[-w for w in row] for row in cost]

    match = [-1] * n
    owner = [-1] * m
    price = [0] * m

    if n == m:
        # Column reduction is safe only when every column must be used.
        # Start with a disjoint subset of the resulting zero-cost edges.
        price = list(cost[0])
        argmin = [0] * m
        for i in range(1, n):
            row = cost[i]
            for j in range(m):
                if row[j] < price[j]:
                    price[j] = row[j]
                    argmin[j] = i
        for j, i in enumerate(argmin):
            if match[i] < 0:
                match[i] = j
                owner[j] = i

    order = list(range(m))
    for root in range(n):
        if match[root] >= 0:
            continue
        row = cost[root]
        dist = [row[j] - price[j] for j in range(m)]
        pred = [root] * m
        left = m
        k = 0
        best = dist[order[0]]
        for t in range(1, m):
            j = order[t]
            d = dist[j]
            if d < best or (d == best and owner[j] < 0):
                best, k = d, t

        # Keep settled columns in order[left:]. On ties a free column
        # finishes the search without expanding another matched row.
        while owner[order[k]] >= 0:
            h = order[k]
            left -= 1
            order[k], order[left] = order[left], h
            i = owner[h]
            row = cost[i]
            # The matched edge is tight, so the row potential is implicit.
            base = best - (row[h] - price[h])
            best = dist[order[0]]
            k = 0
            for t in range(left):
                j = order[t]
                d = dist[j]
                candidate = base + row[j] - price[j]
                if candidate < d:
                    d = dist[j] = candidate
                    pred[j] = i
                if d < best or (d == best and owner[j] < 0):
                    best, k = d, t

        # Distances stay absolute during the search. Update prices just once.
        for t in range(left, m):
            j = order[t]
            price[j] += dist[j] - best
        # Follow the old matched columns back to the new row.
        j = order[k]
        while j >= 0:
            i = pred[j]
            owner[j] = i
            match[i], j = j, match[i]

    if transposed:
        pairs = sorted((j, i) for i, j in enumerate(match))
    else:
        pairs = list(enumerate(match))
    return MatchingSuccess(sum(matrix[i][j] for i, j in pairs), pairs, True)


class BipartiteMinimumWeightMaximumMatching:
    """
    Minimize total weight among maximum-cardinality bipartite matchings.

    Edges may have negative weights. For a complete matrix, use
    ``linear_sum_assignment(matrix)`` to skip edge registration.

    Args:
        n1: Number of vertices in the left partition.
        n2: Number of vertices in the right partition.

    Raises:
        ValueError: If either partition size is negative.

    Examples:
        >>> solver = BipartiteMinimumWeightMaximumMatching(3, 4)
        >>> solver.add_edge(0, 0, 5)
        >>> solver.add_edge(0, 1, 3)
        >>> solver.add_edge(1, 1, 2)
        >>> solver.add_edge(1, 2, 4)
        >>> solver.add_edge(2, 2, 1)
        >>> solver.add_edge(2, 3, 6)
        >>> result = solver.solve()
        >>> result.weight, len(result.edges)
        (8, 3)
        >>> solver.add_edge(2, 2, -1)
        >>> solver.solve(method='sparse').weight
        6

    Complexity Notation:
        r: Smaller partition size.
        c: Larger partition size.
        m: Number of distinct vertex pairs with an edge.

    Space Complexity:
        O(r + m)
    """

    def __init__(self, n1: int, n2: int) -> None:
        """Initialize the two partitions without allocating a cost matrix.

        Time Complexity:
            O(min(n1, n2))
        """
        if n1 < 0 or n2 < 0:
            raise ValueError('partition sizes must be non-negative')
        self.n1 = n1
        self.n2 = n2
        self._rows: list[dict[int, int]] = [{} for _ in range(min(n1, n2))]

    def add_edge(self, u: int, v: int, w: int) -> None:
        """
        Add a weighted edge from left vertex u to right vertex v.

        Args:
            u: Vertex in the left partition (0 ≤ u < n1)
            v: Vertex in the right partition (0 ≤ v < n2)
            w: Integer weight, which can be negative.

        Returns:
            None. Only the minimum weight for each vertex pair is kept.

        Raises:
            IndexError: If either vertex is outside its partition.

        Time Complexity:
            O(1) amortized
        """
        if not (0 <= u < self.n1 and 0 <= v < self.n2):
            raise IndexError('vertex id out of range')
        if self.n1 > self.n2:
            u, v = v, u
        row = self._rows[u]
        if v not in row or w < row[v]:
            row[v] = w

    def _solve_sparse(self, penalty: int) -> list[int]:
        """Shortest augmenting paths over real edges and one private dummy per row."""
        rows = self._rows
        n, m = len(rows), max(self.n1, self.n2)
        match = [-1] * n
        owner = [-1] * (m + n)
        pred = [-1] * (m + n)
        price = [0] * m
        dist = [0] * m
        # Timestamps avoid clearing all columns between searches.
        seen = [-1] * m
        settled = [-1] * m
        for root in range(n):
            if not rows[root]:
                continue
            heap: list[tuple[int, int]] = []
            visited: list[int] = []
            i = root
            base = 0
            best, sink = penalty, m + root
            pred[sink] = root
            while True:
                # Any reached row can give up its match. Its private dummy
                # column is always free and never needs to enter the heap.
                if base + penalty < best:
                    best, sink = base + penalty, m + i
                    pred[sink] = i
                for j, cost in rows[i].items():
                    if settled[j] == root:
                        continue
                    d = base + cost - price[j]
                    if d >= best or (seen[j] == root and d >= dist[j]):
                        continue
                    pred[j] = i
                    if owner[j] < 0:
                        best, sink = d, j
                    else:
                        dist[j] = d
                        seen[j] = root
                        heappush(heap, (d, j))

                while heap and settled[heap[0][1]] == root:
                    heappop(heap)
                if not heap or heap[0][0] >= best:
                    break
                d, h = heappop(heap)
                settled[h] = root
                visited.append(h)
                i = owner[h]
                base = d - (rows[i][h] - price[h])

            for j in visited:
                price[j] += dist[j] - best
            # The predecessor chain may end at a private dummy column.
            j = sink
            while j >= 0:
                i = pred[j]
                owner[j] = i
                match[i], j = j, match[i]
        return match

    def solve(self, *, method: Literal['auto', 'dense', 'sparse'] = 'auto') -> MatchingSuccess:
        """
        Maximize cardinality, then minimize the total weight.

        Args:
            method: ``'auto'`` chooses by edge density. Use ``'dense'`` for a rectangular
                cost matrix or ``'sparse'`` for adjacency lists and a binary heap.

        Returns:
            The optimal weight and zero-based (left, right) pairs sorted by left vertex.
            A graph without edges gives an empty matching of weight zero.

        Raises:
            ValueError: If the method is unknown.

        Notes:
            Solves from scratch, so more edges can be added between calls.
            Different methods may choose different optimal pairs.

        Time Complexity:
            O(r^2 c + c) dense, O(c + r m log(m + 2)) sparse.

        Space Complexity:
            O(r c + c) dense, O(c + m) sparse.
        """
        if method not in ('auto', 'dense', 'sparse'):
            raise ValueError("method must be 'auto', 'dense' or 'sparse'")
        rows = self._rows
        n, m = len(rows), max(self.n1, self.n2)
        count = sum(map(len, rows))
        if not count:
            return MatchingSuccess(0, [], True)

        # With costs shifted by -lo, a single missing edge must cost more
        # than n real edges. Keep the original costs throughout the search.
        lo = min(min(row.values()) for row in rows if row)
        hi = max(max(row.values()) for row in rows if row)
        penalty = lo + n * (hi - lo) + 1
        if method == 'auto':
            # On small squares column reduction often beats heap searches
            # even for low degrees. Favor sparse storage on larger inputs.
            factor = 64 if n == m and n <= 1024 else 8
            method = 'sparse' if factor * count < n * m else 'dense'
        if method == 'sparse':
            assignments = enumerate(self._solve_sparse(penalty))
        else:
            cost = [[penalty] * m for _ in range(n)]
            for i, row in enumerate(rows):
                for j, w in row.items():
                    cost[i][j] = w
            assignments = linear_sum_assignment(cost).edges

        total = 0
        pairs: list[tuple[int, int]] = []
        for i, j in assignments:
            if j in rows[i]:
                total += rows[i][j]
                pairs.append((j, i) if self.n1 > self.n2 else (i, j))
        if self.n1 > self.n2:
            pairs.sort()
        return MatchingSuccess(total, pairs, True)


class EdgeCoverResult(NamedTuple):
    """A minimum-weight edge cover.

    Attributes:
        weight: Total weight of the selected edges.
        edges: Zero-based indices into the input edge sequence, in increasing order.

    Space Complexity:
        O(m)
    """

    weight: int
    edges: list[int]


def minimum_weight_bipartite_edge_cover(
    n1: int, n2: int, edges: Sequence[tuple[int, int, int]],
) -> EdgeCoverResult | None:
    """Choose minimum-cost edges incident to every vertex of a bipartite graph.

    Args:
        n1: Number of vertices in the left partition.
        n2: Number of vertices in the right partition.
        edges: Triples (left, right, cost) with each side numbered from zero.
            Parallel edges and negative costs are allowed.

    Returns:
        An optimal edge cover, or None if there is an isolated vertex.

    Raises:
        ValueError: If either partition size is negative.
        IndexError: If an endpoint is outside its partition.

    Time Complexity:
        O(n + m + r (m + r) log(m + r + 2)) for n vertices, m edges
        and smaller partition size r.

    Space Complexity:
        O(n + m)

    Examples:
        >>> edges = [(0, 0, 4), (0, 1, 1), (1, 0, 2)]
        >>> minimum_weight_bipartite_edge_cover(2, 2, edges)
        EdgeCoverResult(weight=3, edges=[1, 2])
        >>> minimum_weight_bipartite_edge_cover(2, 3, edges) is None
        True
    """
    if n1 < 0 or n2 < 0:
        raise ValueError('partition sizes must be non-negative')
    cheapest = [-1] * (n1 + n2)
    chosen = bytearray(len(edges))
    for i, (u, v, w) in enumerate(edges):
        if not (0 <= u < n1 and 0 <= v < n2):
            raise IndexError('vertex outside its partition')
        if w < 0:
            chosen[i] = 1
        for x in (u, n1 + v):
            if cheapest[x] < 0 or w < edges[cheapest[x]][2]:
                cheapest[x] = i
    if -1 in cheapest:
        return None

    # Every negative edge is already paid for. Otherwise budget the cheapest
    # edge per vertex, then match pairs that save money by sharing an edge.
    cost = [max(0, edges[i][2]) for i in cheapest]
    r, c = min(n1, n2), max(n1, n2)
    solver = BipartiteMinimumWeightMaximumMatching(r, c + r)
    for a in range(r):
        solver.add_edge(a, c + a, 0)  # A private dummy allows no match.
    by_pair: dict[tuple[int, int], int] = {}
    for i, (u, v, w) in enumerate(edges):
        saving = cost[u] + cost[n1 + v] - max(0, w)
        if saving <= 0:
            continue
        a, b = (u, v) if n1 <= n2 else (v, u)
        if (a, b) not in by_pair or w < edges[by_pair[a, b]][2]:
            by_pair[a, b] = i
            solver.add_edge(a, b, -saving)
    for a, b in solver.solve(method='sparse').edges:
        if b < c:
            i = by_pair[a, b]
            chosen[i] = 1
            u, v, _ = edges[i]
            cheapest[u] = cheapest[n1 + v] = -1
    for i in cheapest:
        if i != -1:
            chosen[i] = 1
    selected = [i for i, used in enumerate(chosen) if used]
    return EdgeCoverResult(sum(edges[i][2] for i in selected), selected)


class BipartiteMaximumWeightMatching:
    """
    Maximize total weight among maximum-cardinality bipartite matchings.

    Edge weights must be nonnegative. For a complete matrix, use
    ``linear_sum_assignment(matrix, maximize=True)`` to skip edge registration.

    Args:
        n1: Number of vertices in the left partition.
        n2: Number of vertices in the right partition.

    Raises:
        ValueError: If either partition size is negative.

    Examples:
        >>> solver = BipartiteMaximumWeightMatching(2, 2)
        >>> solver.add_edge(0, 0, 10)
        >>> solver.add_edge(0, 1, 1)
        >>> solver.add_edge(1, 0, 0)
        >>> result = solver.solve()
        >>> result.weight, result.edges
        (1, [(0, 1), (1, 0)])

    Complexity Notation:
        r: Smaller partition size.
        c: Larger partition size.
        m: Number of distinct vertex pairs with an edge.

    Space Complexity:
        O(r + m)
    """

    def __init__(self, n1: int, n2: int) -> None:
        """Initialize the two partitions without allocating a cost matrix.

        Time Complexity:
            O(min(n1, n2))
        """
        self._solver = BipartiteMinimumWeightMaximumMatching(n1, n2)
        self.n1 = n1
        self.n2 = n2

    def add_edge(self, u: int, v: int, w: int) -> None:
        """
        Add a weighted edge from left vertex u to right vertex v.

        Args:
            u: Vertex in the left partition (0 ≤ u < n1)
            v: Vertex in the right partition (0 ≤ v < n2)
            w: Nonnegative integer weight.

        Returns:
            None. Only the maximum weight for each vertex pair is kept.

        Raises:
            IndexError: If either vertex is outside its partition.
            ValueError: If w is negative.

        Time Complexity:
            O(1) amortized
        """
        if not (0 <= u < self.n1 and 0 <= v < self.n2):
            raise IndexError('vertex id out of range')
        if w < 0:
            raise ValueError('weight must be non-negative')
        self._solver.add_edge(u, v, -w)

    def solve(self, *, method: Literal['auto', 'dense', 'sparse'] = 'auto') -> MatchingSuccess:
        """
        Maximize cardinality, then maximize the total weight.

        Args:
            method: ``'auto'`` chooses by edge density. Use ``'dense'`` for a rectangular
                cost matrix or ``'sparse'`` for adjacency lists and a binary heap.

        Returns:
            The optimal weight and zero-based (left, right) pairs sorted by left vertex.
            A graph without edges gives an empty matching of weight zero.

        Raises:
            ValueError: If the method is unknown.

        Notes:
            Solves from scratch, so more edges can be added between calls.
            Different methods may choose different optimal pairs.

        Time Complexity:
            O(r^2 c + c) dense, O(c + r m log(m + 2)) sparse.

        Space Complexity:
            O(r c + c) dense, O(c + m) sparse.
        """
        result = self._solver.solve(method=method)
        return MatchingSuccess(-result.weight, result.edges, True)
