#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from typing import NamedTuple

from cplib.datastructure.dsu import DisjointSetUnion, UndoableDSU
from cplib.datastructure.queue import OffsetPriorityQueue
from cplib.graph.base import EdgeNum, Node, Weight
from cplib.graph.core import Graph
from cplib.graph.shortest import dijkstra_with_prev


class MinimumSpanningTreeResult(NamedTuple):
    """
    Result of minimum spanning tree computation.

    Attributes:
        edges (list[EdgeNum]): a list of edge indices in the original graph that are included in the minimum spanning tree or arborescence.
                            The indices refer to the original graph; their order is unspecified.
        weight (Weight): the total weight of the edges included in the minimum spanning tree or arborescence.

    The result type is shared by both undirected and directed variants.

    Space Complexity:
        O(n)

    Examples:
        >>> graph = Graph(3)
        >>> graph.add_edge(0, 1, 2)
        >>> graph.add_edge(1, 2, 3)
        >>> graph.add_edge(0, 2, 8)
        >>> result = minimum_spanning_tree(graph)
        >>> result.weight, sorted(result.edges)
        (5, [0, 1])
    """

    edges: list[EdgeNum]
    weight: Weight


def minimum_spanning_tree(graph: Graph) -> MinimumSpanningTreeResult:
    """
    Find the minimum spanning tree using Kruskal's algorithm.

    Args:
        graph: An undirected graph.

    Returns:
        MinimumSpanningTreeResult containing:
            - edges: List of edge indices in the MST
            - weight: Total weight of the MST

    Raises:
        ValueError: If the graph is directed or not connected.

    Examples:
        >>> g = Graph(3)
        >>> g.add_edge(0, 1, 10)
        >>> g.add_edge(1, 2, 5)
        >>> g.add_edge(0, 2, 15)
        >>> result = minimum_spanning_tree(g)
        >>> print(result.weight)  # 15
        15

    Space Complexity:
        O(n + m)

    Time Complexity:
        O(m log m)
    """

    if graph.is_directed:
        raise ValueError('The graph must be undirected')
    wt_and_idx = [graph.wt[i] * graph.m + i for i, _ in enumerate(graph.edges)]
    wt_and_idx.sort()
    mst_edges: list[EdgeNum] = []
    mst_weight = 0
    dsu = DisjointSetUnion(graph.n)
    for wi in wt_and_idx:
        w, i = divmod(wi, graph.m)
        w = Weight(w)
        u, v = graph.edges[i]
        if dsu.merge(u, v):
            mst_edges.append(EdgeNum(i))
            mst_weight += w
    if len(mst_edges) != graph.n - 1:
        raise ValueError('The graph is not connected')
    return MinimumSpanningTreeResult(edges=mst_edges, weight=Weight(mst_weight))


def boruvka(
    n: int, candidates: Callable[[Sequence[int]], Iterable[tuple[int, int, int]]],
) -> list[tuple[int, int, int]]:
    """Build a minimum spanning forest of an implicit undirected graph.

    Args:
        n: Number of vertices.
        candidates: Called once per round with the component ID of every
            vertex. Yield edges (u, v, weight) including a cheapest outgoing
            edge of each component that has one. Additional edges are allowed.

    Returns:
        Selected edge triples. Component IDs are representatives in [0, n).
        Loops, repeated edges and ties are allowed. The caller must ensure
        that the candidates cover all components as specified.

    Raises:
        ValueError: If n is negative.
        IndexError: If a candidate endpoint is out of range.

    Time Complexity:
        O(log(n + 1)) rounds, each taking O(n α(n) + c) time for c candidates,
        excluding the callback.

    Space Complexity:
        O(n) excluding the callback.

    Examples:
        >>> edges = [(0, 1, 5), (0, 2, 1), (1, 2, 3)]
        >>> sorted(boruvka(4, lambda component: edges))
        [(0, 2, 1), (1, 2, 3)]
    """
    if n < 0:
        raise ValueError('n must be non-negative')
    dsu = DisjointSetUnion(n)
    forest: list[tuple[int, int, int]] = []
    while len(forest) < n - 1:
        component = [dsu.leader(v) for v in range(n)]
        best: list[tuple[int, int, int] | None] = [None] * n
        for edge in candidates(component):
            u, v, weight = edge
            if not (0 <= u < n and 0 <= v < n):
                raise IndexError('vertex out of range')
            a, b = component[u], component[v]
            if a == b:
                continue
            for root in (a, b):
                previous = best[root]
                if previous is None or weight < previous[2]:
                    best[root] = edge
        # Select against the same snapshot, then discard any cycles from ties.
        before = len(forest)
        for edge in best:
            if edge is not None and dsu.merge(edge[0], edge[1]):
                forest.append(edge)
        if len(forest) == before:
            break
    return forest


def directed_minimum_spanning_tree(graph: Graph, root: Node) -> MinimumSpanningTreeResult:
    """
    Find the minimum spanning tree in a directed graph (minimum arborescence).

    Computes a directed spanning tree rooted at the given vertex with minimum
    total edge weight. Also known as minimum cost arborescence or minimum
    branching.

    Args:
        graph: A directed graph.
        root: Root vertex of the arborescence (0-indexed).

    Returns:
        MinimumSpanningTreeResult containing:
            - edges: List of edge indices in the minimum arborescence
            - weight: Total weight of the minimum arborescence

    Raises:
        ValueError: If the graph is undirected.
        ValueError: If no spanning tree exists from the given root.

    Space Complexity:
        O(n + m)

    Time Complexity:
        O((n + m) log n)

    Examples:
        >>> graph = Graph(3, is_directed=True)
        >>> graph.add_edge(0, 1, 2)
        >>> graph.add_edge(1, 2, 3)
        >>> graph.add_edge(0, 2, 8)
        >>> directed_minimum_spanning_tree(graph, root=0).weight
        5
    """

    if not graph.is_directed:
        raise ValueError('The graph must be directed')
    n, m = graph.n, graph.m
    heaps = [OffsetPriorityQueue(ascending=True) for _ in range(n)]
    for u in range(n):
        for v, e in graph.graph[u]:
            heaps[v].push(graph.wt[e] * m + e)
    dsu = UndoableDSU(n)
    seen = [-1] * n
    seen[root] = root
    in_edge: list[tuple[int, int, int]] = [(-1, -1, -1)] * n
    cycs: list[tuple[int, int, list[tuple[int, int, int]]]] = []
    total_weight = 0
    for s in range(n):
        u = s
        stack: list[tuple[int, int, int, int]] = []
        while seen[u] < 0:
            if len(heaps[u]) == 0:
                raise ValueError('Given root does not lead to a spanning tree')
            seen[u] = s
            w, e = divmod(heaps[u].pop(), m)
            a, _ = graph.edges[e]
            total_weight += w
            heaps[u].add_offset(-w * m)
            stack.append((a, e, w, u))
            u = dsu.leader(a)
            if seen[u] == s:
                heap = OffsetPriorityQueue(ascending=True)
                snap = dsu.snapshot()
                comp: list[tuple[int, int, int]] = []
                while True:
                    ai, ei, wi, vi = stack.pop()
                    comp.append((ai, ei, wi))
                    heap.meld(heaps[vi])
                    if not dsu.merge(u, vi):
                        break
                u = dsu.leader(u)
                heaps[u] = heap
                seen[u] = -1
                cycs.append((u, snap, comp))
        for ai, ei, wi, _ in stack:
            _, bi = graph.edges[ei]
            in_edge[dsu.leader(bi)] = (ai, ei, wi)
    for u, snap, comp in cycs[::-1]:
        dsu.rollback(snap)
        a_sup, e_sup, w_sup = in_edge[u]
        for a, e, w in comp:
            _, b = graph.edges[e]
            in_edge[dsu.leader(b)] = (a, e, w)
        _, b_sup = graph.edges[e_sup]
        in_edge[dsu.leader(b_sup)] = (a_sup, e_sup, w_sup)
    mst_edges: list[EdgeNum] = []
    for v in range(graph.n):
        if v == root:
            continue
        _, e_idx, _ = in_edge[v]
        mst_edges.append(EdgeNum(e_idx))
    return MinimumSpanningTreeResult(edges=mst_edges, weight=Weight(total_weight))


class MinimumDiameterSpanningTreeResult(NamedTuple):
    """
    Result of a minimum-diameter spanning tree query.

    Attributes:
        edges: Edge indices of one spanning tree attaining the returned diameter.
        diameter: Diameter of that spanning tree.

    The edges use original graph indices; their order is unspecified.
    They form a spanning tree of the original graph.
    Any one optimal tree may be returned when multiple optima exist.

    Space Complexity:
        - ``O(n)``

    Examples:
        >>> graph = Graph(3)
        >>> graph.add_edge(0, 1, 2)
        >>> graph.add_edge(1, 2, 3)
        >>> result = minimum_diameter_spanning_tree(graph)
        >>> result.diameter, sorted(result.edges)
        (5, [0, 1])
    """

    edges: list[EdgeNum]
    diameter: Weight


def minimum_diameter_spanning_tree(graph: Graph) -> MinimumDiameterSpanningTreeResult:
    """
    Find a spanning tree with minimum possible diameter.

    Args:
        graph: Connected undirected graph with non-negative edge weights.

    Returns:
        MinimumDiameterSpanningTreeResult: Edge set of one optimal spanning tree
        and its diameter.

    Raises:
        ValueError: If ``graph`` is directed, disconnected, or has negative edges.

    Time Complexity:
        - Dominated by all-pairs Dijkstra: typically ``O(n m log n + n^3)``

    Space Complexity:
        - ``O(n^2)``

    Examples:
        >>> graph = Graph(3)
        >>> graph.add_edge(0, 1)
        >>> graph.add_edge(1, 2)
        >>> graph.add_edge(2, 0)
        >>> minimum_diameter_spanning_tree(graph).diameter
        2
    """

    if graph.is_directed:
        raise ValueError('The graph must be undirected')
    if graph.has_negative_edge:
        raise ValueError('minimum_diameter_spanning_tree does not support negative edge weights')

    n = graph.n
    if n == 1:
        return MinimumDiameterSpanningTreeResult([], Weight(0))

    edge_id = [-1] * (n * n)
    for ei, (u, v) in enumerate(graph.edges):
        if edge_id[u * n + v] == -1 or graph.wt[ei] < graph.wt[edge_id[u * n + v]]:
            edge_id[u * n + v] = ei
        if edge_id[v * n + u] == -1 or graph.wt[ei] < graph.wt[edge_id[v * n + u]]:
            edge_id[v * n + u] = ei

    dist = [Graph.dst_inf] * (n * n)
    parent_edge = [-1] * (n * n)
    for s in range(n):
        ds, prev = dijkstra_with_prev(graph, Node(s))
        for v in range(n):
            dist[s * n + v] = ds[v]
            if ds[v] == Graph.dst_inf:
                raise ValueError(f'Node {v} and node {s} are not connected')
            if v != s and prev[v] != -1:
                parent_edge[s * n + v] = edge_id[prev[v] * n + v]

    best_vertex_diam = Graph.dst_inf
    best_vertex = -1
    best_edge_diam = Graph.dst_inf
    best_edge_info: tuple[int, list[int]] = (-1, [])

    for r in range(n):
        h = max(dist[r * n: r * n + n])
        diam = Weight(h * 2)
        if diam < best_vertex_diam:
            best_vertex = r
            best_vertex_diam = diam

    for ei, (u, v) in enumerate(graph.edges):
        if u == v:
            continue
        if graph.wt[ei] >= best_edge_diam or graph.wt[ei] >= best_vertex_diam:
            continue

        du = [dist[u * n + i] for i in range(n)]
        dv = [dist[v * n + i] for i in range(n)]
        sorted_idx = [i for i in range(n) if i != u and i != v]
        sorted_idx.sort(key=du.__getitem__)
        sorted_idx.sort(key=lambda i: du[i] - dv[i])

        prefix_max_du = [0] * (n - 1)
        for i in range(n - 2):
            prefix_max_du[i + 1] = max(prefix_max_du[i], du[sorted_idx[i]])

        suffix_max_dv = [0] * (n - 1)
        for i in range(n - 2)[::-1]:
            suffix_max_dv[i] = max(suffix_max_dv[i + 1], dv[sorted_idx[i]])

        for split in range(n - 1):
            maxdu = prefix_max_du[split]
            maxdv = suffix_max_dv[split]
            diam = max(
                Weight(maxdu * 2),
                Weight(maxdv * 2),
                Weight(maxdu + graph.wt[ei] + maxdv),
            )
            if diam < best_edge_diam:
                best_edge_diam = diam
                best_edge_info = (ei, [sorted_idx[i] for i in range(split)])

    edges: list[EdgeNum] = []
    if best_vertex_diam <= best_edge_diam:
        for v in range(n):
            if v == best_vertex:
                continue
            edges.append(EdgeNum(parent_edge[best_vertex * n + v]))
    else:
        ei, assign_u = best_edge_info
        u, v = graph.edges[ei]
        assign_u_set = set(assign_u)
        for x in range(n):
            if x == u or x == v:
                continue
            if x in assign_u_set:
                edges.append(EdgeNum(parent_edge[u * n + x]))
            else:
                edges.append(EdgeNum(parent_edge[v * n + x]))
        edges.append(EdgeNum(ei))

    assert len(edges) == n - 1
    return MinimumDiameterSpanningTreeResult(edges=edges, diameter=Weight(min(best_vertex_diam, best_edge_diam)))


class KruskalReconstructionTree:
    """Record how components merge as the edge weight limit increases.

    Original vertices are leaves 0 through n-1. Each internal node joins
    two or more components at one weight. Parents have larger IDs than
    their children, so increasing ID order works for bottom-up DP.
    Disconnected graphs produce a forest.

    Attributes:
        n: Number of original vertices.
        roots: One root per final connected component.
        parent: Parent node IDs, with -1 at roots.
        children: Child node IDs for each node, empty for leaves.
        weight: Merge weights, with None at leaves.
        size: Number of original vertices in each component.
        edges: Original edge indices of one minimum spanning forest.

    Space Complexity:
        O(n) retained, O(n + m) during construction.

    Examples:
        >>> g = Graph(4)
        >>> g.add_edge(0, 1, 5)
        >>> g.add_edge(1, 2, 5)
        >>> tree = KruskalReconstructionTree(g)
        >>> node = tree.component(0, 5)
        >>> tree.size[node], sorted(tree.children[node])
        (3, [0, 1, 2])
    """

    def __init__(self, graph: Graph) -> None:
        """Build the merge forest and its heavy path index.

        Raises:
            ValueError: If the graph is directed.

        Time Complexity:
            O(n + m log(m + 1))
        """
        if graph.is_directed:
            raise ValueError('the graph must be undirected')
        n = self.n = graph.n
        self.parent = [-1] * n
        self.children: list[list[int]] = [[] for _ in range(n)]
        self.weight: list[Weight | None] = [None] * n
        self.size = [1] * n
        self.edges: list[EdgeNum] = []
        dsu = DisjointSetUnion(n)
        top = list(range(n))
        order = sorted(range(graph.m), key=graph.wt.__getitem__)
        i = 0
        while i < graph.m:
            w = graph.wt[order[i]]
            # Keep top unchanged until all unions of this weight are done.
            # Every DSU leader encountered was also a leader before the batch.
            touched: set[int] = set()
            while i < graph.m and graph.wt[order[i]] == w:
                edge = order[i]
                i += 1
                u, v = graph.edges[edge]
                a, b = dsu.leader(u), dsu.leader(v)
                if a != b:
                    touched.add(a)
                    touched.add(b)
                    dsu.merge(a, b)
                    self.edges.append(EdgeNum(edge))
            groups: dict[int, list[int]] = {}
            for old in touched:
                groups.setdefault(dsu.leader(old), []).append(top[old])
            for leader, group in groups.items():
                node = top[leader] = len(self.parent)
                self.parent.append(-1)
                self.children.append(group)
                self.weight.append(w)
                self.size.append(dsu.size(leader))
                for child in group:
                    self.parent[child] = node
        self.roots = [top[r] for r in dsu.roots()]

        # Lay out heavy paths contiguously from head to leaf. Each light
        # step toward a root at least doubles the number of leaves.
        count = len(self.parent)
        self._head = [-1] * count
        self._pos = [0] * count
        self._order: list[int] = []
        for head in reversed(range(count)):
            if self._head[head] != -1:
                continue
            x = head
            while True:
                self._head[x] = head
                self._pos[x] = len(self._order)
                self._order.append(x)
                if not self.children[x]:
                    break
                x = max(self.children[x], key=self.size.__getitem__)

    def component(self, vertex: int, limit: int) -> int:
        """Return the component node for vertex using edges of weight at most limit.

        Raises:
            IndexError: If vertex is not an original vertex.

        Time Complexity:
            O(log(n + 1))

        Examples:
            >>> g = Graph(2)
            >>> g.add_edge(0, 1, -4)
            >>> tree = KruskalReconstructionTree(g)
            >>> tree.component(1, -5), tree.component(1, -4)
            (1, 2)
        """
        if not 0 <= vertex < self.n:
            raise IndexError('vertex out of range')
        x = vertex
        while (p := self.parent[self._head[x]]) != -1:
            w = self.weight[p]
            assert w is not None
            if w > limit:
                break
            x = p
        # Weights decrease down a heavy path. The current node qualifies
        # even when it is a leaf, so only internal nodes are probed.
        lo, hi = self._pos[self._head[x]], self._pos[x]
        while lo < hi:
            mid = (lo + hi) // 2
            w = self.weight[self._order[mid]]
            assert w is not None
            if w > limit:
                lo = mid + 1
            else:
                hi = mid
        return self._order[lo]

    def merge_node(self, u: int, v: int) -> int | None:
        """Return the first common component, the leaf for u == v, or None if disconnected.

        For distinct connected vertices its weight is the minimum possible
        maximum edge weight on a path between them.

        Raises:
            IndexError: If either endpoint is not an original vertex.

        Time Complexity:
            O(log(n + 1))

        Examples:
            >>> g = Graph(3)
            >>> g.add_edge(0, 1, 7)
            >>> tree = KruskalReconstructionTree(g)
            >>> tree.merge_node(0, 1), tree.merge_node(1, 1), tree.merge_node(0, 2)
            (3, 1, None)
        """
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise IndexError('vertex out of range')
        while self._head[u] != self._head[v]:
            # The smaller head ID cannot be an ancestor of the larger.
            if self._head[u] > self._head[v]:
                u, v = v, u
            u = self.parent[self._head[u]]
            if u == -1:
                return None
        return max(u, v)
