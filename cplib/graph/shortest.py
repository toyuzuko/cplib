#!/usr/bin/env python3

"""Shortest paths with integer distance sentinels.

Finite distances and intermediate finite path sums must lie strictly between
``-Graph.dst_inf`` and ``Graph.dst_inf``. The endpoints of this range are
reserved for negative-cycle influence and unreachable vertices, respectively.
``simplify_graph`` only transforms edges and has no such weight restriction.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable
from heapq import heapify, heappop, heappush
from typing import NamedTuple, cast

from cplib.graph.base import EdgeNum, Node, Weight
from cplib.graph.core import CSRGraph, Graph
from cplib.graph.reachability import topological_sort


def dijkstra_with_prev(graph: Graph | CSRGraph, source: Node) -> tuple[list[Weight], list[Node]]:
    """
    Run Dijkstra's algorithm and keep predecessor information.

    Args:
        graph: Adjacency-list or CSR graph with non-negative edge weights.
        source: Source vertex.

    Returns:
        tuple[list[Weight], list[Node]]: Distances and predecessor tree.

    Raises:
        ValueError: If ``graph`` contains a negative edge.

    Time Complexity:
        - ``O((n + m) log n)``

    Space Complexity:
        - ``O(n + m)`` auxiliary space, including queued distance candidates.

    Examples:
        >>> graph = Graph(3)
        >>> graph.add_edge(0, 1, 4)
        >>> graph.add_edge(1, 2, 2)
        >>> distances, previous = dijkstra_with_prev(graph, 0)
        >>> (distances, previous)
        ([0, 4, 6], [-1, 0, 1])
    """
    return _dijkstra_with_prev(graph, (source,), None)


def multi_source_dijkstra(
    graph: Graph | CSRGraph, sources: Iterable[Node],
) -> tuple[list[Weight], list[Node], list[Node]]:
    """Find the distance, nearest source and predecessor of each vertex.

    Each source owns itself. Other ties keep the first shortest path found.
    Repeated sources are ignored. With no sources all vertices are unreachable.

    Args:
        graph: Adjacency-list or CSR graph with non-negative edge weights.
        sources: Vertices at which paths start with distance zero.

    Returns:
        Three lists in vertex order. Unreachable vertices have distance
        ``Graph.dst_inf``, owner -1 and predecessor -1. Sources have predecessor -1.

    Raises:
        IndexError: If a source is out of range.
        ValueError: If ``graph`` contains a negative edge.

    Time Complexity:
        O(s + (n + m) log(n + m + 1)) for s supplied sources.

    Space Complexity:
        O(n + m)

    Examples:
        >>> g = Graph(4)
        >>> g.add_edge(0, 1, 2)
        >>> g.add_edge(1, 2, 3)
        >>> g.add_edge(2, 3, 1)
        >>> multi_source_dijkstra(g, [0, 3])
        ([0, 2, 1, 0], [0, 0, 3, 3], [-1, 0, 3, -1])
    """
    owner = [Node(-1)] * graph.n
    dist, prev = _dijkstra_with_prev(graph, sources, None, owner)
    return dist, owner, prev


def _dijkstra_with_prev(
    graph: Graph | CSRGraph, sources: Iterable[Node], target: Node | None,
    owner: list[Node] | None = None,
) -> tuple[list[Weight], list[Node]]:
    if graph.has_negative_edge:
        raise ValueError('Dijkstra does not work with negative edge weights')
    n = graph.n
    dst = [Graph.dst_inf] * n
    prev = [Node(-1)] * n
    heap: list[int] = []
    for source in sources:
        if not 0 <= source < n:
            raise IndexError('source out of range')
        if dst[source] != 0:
            dst[source] = Weight(0)
            heap.append(source)
    heapify(heap)
    while heap:
        d, vertex = divmod(heappop(heap), n)
        u = Node(vertex)
        if d > dst[u]:
            continue
        if owner is not None:
            # Only settled vertices relax edges, so the parent's owner is final.
            owner[u] = u if prev[u] == -1 else owner[prev[u]]
        if u == target:
            break
        if isinstance(graph, CSRGraph):
            for arc in range(graph.start[u], graph.start[u + 1]):
                v = graph.to[arc]
                nd = d + graph.weight[arc]
                if nd < dst[v]:
                    dst[v] = Weight(nd)
                    prev[v] = u
                    heappush(heap, nd * n + v)
        else:
            for v, edge in graph.graph[u]:
                nd = d + graph.wt[edge]
                if nd < dst[v]:
                    dst[v] = Weight(nd)
                    prev[v] = u
                    heappush(heap, nd * n + v)
    return dst, prev


def radix_dijkstra_with_prev(graph: Graph, source: Node) -> tuple[list[Weight], list[Node]]:
    """
    Run Dijkstra's algorithm with a radix heap.

    Buckets store vertex IDs and use the current tentative distances as
    keys. Equal distances can yield different predecessor trees.

    Args:
        graph: Weighted graph with non-negative integer edge weights.
        source: Source vertex.

    Returns:
        tuple[list[Weight], list[Node]]: Distances and predecessor tree.

    Raises:
        ValueError: If ``graph`` contains a negative edge.

    Time Complexity:
        O(n + m B), where B is the bit length of the largest queued
        distance, at least 1.

    Space Complexity:
        O(n + m)

    Examples:
        >>> graph = Graph(2)
        >>> graph.add_edge(0, 1, 3)
        >>> radix_dijkstra_with_prev(graph, 0)
        ([0, 3], [-1, 0])
    """
    if graph.has_negative_edge:
        raise ValueError('Radix-heap Dijkstra does not work with negative edge weights')
    inf = Graph.dst_inf
    dst = [inf] * graph.n
    prev = [Node(-1)] * graph.n
    dst[source] = Weight(0)
    settled = bytearray(graph.n)
    buckets: list[list[Node]] = [[] for _ in range((inf - 1).bit_length() + 1)]
    ready = buckets[0]
    ready.append(source)
    last = 0
    pending = 1  # Distinct vertices with finite, unsettled labels.
    adj, weights = graph.graph, graph.wt
    while pending:
        if not ready:
            i = 1
            while not buckets[i]:
                i += 1
            bucket = buckets[i]
            # A decreased key stays in this bucket or moves to a lower
            # one. In the latter case the vertex has already been settled.
            lowest = inf
            for v in bucket:
                if not settled[v] and dst[v] < lowest:
                    lowest = dst[v]
            if lowest < inf:
                last = lowest
                for v in bucket:
                    if not settled[v]:
                        buckets[(dst[v] ^ last).bit_length()].append(v)
            bucket.clear()
            continue

        u = ready.pop()
        if settled[u]:
            continue
        settled[u] = 1
        pending -= 1
        for v, e in adj[u]:
            nd = last + weights[e]
            if nd < dst[v]:
                if dst[v] == inf:
                    pending += 1
                dst[v] = Weight(nd)
                prev[v] = u
                buckets[(nd ^ last).bit_length()].append(v)
    return dst, prev


def zero_one_bfs_with_prev(graph: Graph, source: Node) -> tuple[list[Weight], list[Node]]:
    """Find shortest paths for edge weights zero or one, with predecessors.

    Args:
        graph: Directed or undirected graph with all weights in ``{0, 1}``.
        source: Source vertex.

    Returns:
        Distances and predecessor vertices. Unreachable distances are
        ``Graph.dst_inf``; source and unreachable predecessors are ``-1``.
        Ties may choose a different predecessor tree from Dijkstra.

    Raises:
        IndexError: If the source is outside ``[0, graph.n)``.
        ValueError: If any edge, including an unreachable edge, has another weight.

    Notes:
        Select this function explicitly when weights are binary. The automatic
        ``shortest_path`` dispatch is unchanged and does not scan for this case.

    Time Complexity:
        O(n + m), including validation of all edge weights.

    Space Complexity:
        O(n + m), including queued distance candidates.

    Examples:
        >>> g = Graph(3, is_directed=True)
        >>> g.add_edge(0, 1, 1)
        >>> g.add_edge(0, 2, 0)
        >>> g.add_edge(2, 1, 0)
        >>> zero_one_bfs_with_prev(g, 0)
        ([0, 0, 0], [-1, 2, 0])
    """
    if not 0 <= source < graph.n:
        raise IndexError('source must be within [0, graph.n)')
    if any(w != 0 and w != 1 for w in graph.wt):
        raise ValueError('0-1 BFS requires edge weights zero or one')
    dst = [Graph.dst_inf] * graph.n
    prev = [Node(-1)] * graph.n
    dst[source] = Weight(0)
    queue: deque[tuple[Weight, Node]] = deque([(Weight(0), source)])
    while queue:
        d, u = queue.popleft()
        if d != dst[u]:
            continue
        for v, i in graph.graph[u]:
            w = graph.wt[i]
            nd = Weight(d + w)
            if nd < dst[v]:
                dst[v] = nd
                prev[v] = u
                if w == 0:
                    queue.appendleft((nd, v))
                else:
                    queue.append((nd, v))
    return dst, prev


def zero_one_bfs(graph: Graph, source: Node) -> list[Weight]:
    """Return distances for a graph whose edge weights are zero or one.

    Uses :func:`zero_one_bfs_with_prev`, with the same validation and distance
    sentinels. Select explicitly; ``shortest_path`` keeps its existing dispatch.

    Args:
        graph: Directed or undirected graph with all weights in ``{0, 1}``.
        source: Source vertex.

    Returns:
        Shortest distances, with ``Graph.dst_inf`` for unreachable vertices.

    Raises:
        IndexError: If the source is outside ``[0, graph.n)``.
        ValueError: If any edge weight is not zero or one.

    Time Complexity:
        O(n + m)

    Space Complexity:
        O(n + m)
    """
    return zero_one_bfs_with_prev(graph, source)[0]


def _bfs(
    graph: Graph | CSRGraph, source: Node, target: Node | None = None,
) -> tuple[list[Weight], list[Node]]:
    """Record parents only for a single-target path query."""
    inf = Graph.dst_inf
    dst = [inf] * graph.n
    prev = [Node(-1)] * graph.n if target is not None else []
    dst[source] = Weight(0)
    if source == target:
        return dst, prev
    queue = [source]
    if isinstance(graph, CSRGraph):
        start, to = graph.start, graph.to
        for u in queue:
            nd = Weight(dst[u] + 1)
            for arc in range(start[u], start[u + 1]):
                v = to[arc]
                if dst[v] == inf:
                    dst[v] = nd
                    if target is not None:
                        prev[v] = u
                        if v == target:
                            return dst, prev
                    queue.append(v)
    else:
        adj = graph.graph
        for u in queue:
            nd = Weight(dst[u] + 1)
            for v, _ in adj[u]:
                if dst[v] == inf:
                    dst[v] = nd
                    if target is not None:
                        prev[v] = u
                        if v == target:
                            return dst, prev
                    queue.append(v)
    return dst, prev


def _bellman_ford(
    graph: Graph | CSRGraph, source: Node | None, prev: list[Node] | None = None,
) -> list[Weight]:
    """With no source, compute global reweighting potentials or reject a negative cycle."""
    n = graph.n
    inf = Graph.dst_inf
    if not graph.is_directed and graph.has_negative_edge:
        # Traversing a negative edge in both directions affects its whole
        # component, but a single source may lie in a different component.
        if source is None:
            raise ValueError('graph contains a negative cycle')
        hops = bfs(graph, source)
        weights = graph.edge_weight if isinstance(graph, CSRGraph) else graph.wt
        for e, (a, _) in enumerate(graph.edges):
            if weights[e] < 0 and hops[a] != inf:
                return [Weight(-inf) if d != inf else inf for d in hops]

    if source is None:
        dst = [Weight(0)] * n
        active = list(range(n))
        queued = bytearray([1]) * n
    else:
        dst = [inf] * n
        dst[source] = Weight(0)
        active = [int(source)]
        queued = bytearray(n)
        queued[source] = 1

    # A vertex still waiting in this round will read its latest label.
    # Improvements after its turn schedule it once for the next round.
    for _ in range(n):
        following: list[int] = []
        for u in active:
            queued[u] = 0
            du = dst[u]
            if isinstance(graph, CSRGraph):
                for arc in range(graph.start[u], graph.start[u + 1]):
                    v = graph.to[arc]
                    nd = du + graph.weight[arc]
                    if nd < dst[v]:
                        dst[v] = Weight(nd)
                        if prev is not None:
                            prev[v] = Node(u)
                        if not queued[v]:
                            queued[v] = 1
                            following.append(v)
            else:
                for v, e in graph.graph[u]:
                    nd = du + graph.wt[e]
                    if nd < dst[v]:
                        dst[v] = Weight(nd)
                        if prev is not None:
                            prev[v] = Node(u)
                        if not queued[v]:
                            queued[v] = 1
                            following.append(v)
        if not following:
            return dst
        active = following

    # After n rounds, every pending vertex is affected by a reachable
    # negative cycle. Flood their union once, reusing the membership flags.
    if source is None:
        raise ValueError('graph contains a negative cycle')
    neg_inf = Weight(-inf)
    for u in active:
        dst[u] = neg_inf
        neighbors = graph.neighbor_edges(Node(u)) if isinstance(graph, CSRGraph) else graph.graph[u]
        for v, _ in neighbors:
            if not queued[v]:
                queued[v] = 1
                active.append(v)
    return dst


def simplify_graph(graph: Graph) -> Graph:
    """
    Remove self-loops and merge parallel edges by minimum weight.

    Args:
        graph: Input graph.

    Returns:
        Graph: Simplified graph on the same vertex set.

    Time Complexity:
        - ``O(n + m)``

    Space Complexity:
        - ``O(m)``

    Examples:
        >>> graph = Graph(2)
        >>> graph.add_edge(0, 0, 1)
        >>> graph.add_edge(0, 1, 5)
        >>> graph.add_edge(0, 1, 2)
        >>> simplified = simplify_graph(graph)
        >>> simplified.m, simplified.wt
        (1, [2])
    """
    seen_edges: dict[int, Weight] = {}
    new_graph = Graph(
        graph.n,
        is_directed=graph.is_directed,
        connectivity_check=graph.connectivity_check,
    )
    for u in range(graph.n):
        for v, e in graph.graph[u]:
            if u == v:
                continue
            if not graph.is_directed and u > v:
                continue
            key = u * graph.n + v
            seen_edges[key] = min(seen_edges.get(key, graph.wt[e]), graph.wt[e])
    for uv in seen_edges:
        u, v = divmod(uv, graph.n)
        new_graph.add_edge(Node(u), Node(v), seen_edges[uv])
    return new_graph


def dijkstra(graph: Graph | CSRGraph, source: Node) -> list[Weight]:
    """
    Return shortest distances from ``source`` using Dijkstra's algorithm.

    Args:
        graph: Adjacency-list or CSR graph with non-negative edge weights.
        source: Source vertex.

    Returns:
        list[Weight]: Distance from ``source`` to every vertex.

    Raises:
        ValueError: If ``graph`` contains a negative edge.

    Time Complexity:
        O((n + m) log n)

    Space Complexity:
        O(n + m), including queued distance candidates.

    Examples:
        >>> graph = Graph(2)
        >>> graph.add_edge(0, 1, 7)
        >>> dijkstra(graph, 0)
        [0, 7]
    """

    return dijkstra_with_prev(graph, source)[0]


def radix_dijkstra(graph: Graph, source: Node) -> list[Weight]:
    """
    Return shortest distances from ``source`` using radix-heap Dijkstra.

    Args:
        graph: Graph with non-negative integer edge weights.
        source: Source vertex.

    Returns:
        list[Weight]: Distance from ``source`` to every vertex.

    Raises:
        ValueError: If ``graph`` contains a negative edge.

    Time Complexity:
        O(n + m B), where B is the bit length of the largest queued
        distance, at least 1.

    Space Complexity:
        O(n + m)

    Examples:
        >>> graph = Graph(2)
        >>> graph.add_edge(0, 1, 7)
        >>> radix_dijkstra(graph, 0)
        [0, 7]
    """
    return radix_dijkstra_with_prev(graph, source)[0]


def bfs(graph: Graph | CSRGraph, source: Node) -> list[Weight]:
    """
    Return shortest distances from ``source`` in an unweighted graph.

    Every edge is treated as cost ``1``; stored edge weights are ignored.

    Args:
        graph: Adjacency-list or CSR graph whose edges are interpreted as unit cost.
        source: Source vertex.

    Returns:
        list[Weight]: Distance from ``source`` to every vertex.

    Time Complexity:
        O(n + m)

    Space Complexity:
        O(n)

    Examples:
        >>> graph = Graph(3)
        >>> graph.add_edge(0, 1)
        >>> graph.add_edge(1, 2)
        >>> bfs(graph, 0)
        [0, 1, 2]
    """

    return _bfs(graph, source)[0]


def bellman_ford(graph: Graph | CSRGraph, source: Node) -> list[Weight]:
    """
    Return shortest distances from ``source`` using Bellman-Ford.

    Vertices affected by a reachable negative cycle are marked with
    ``-Graph.dst_inf``.

    Args:
        graph: Adjacency-list or CSR graph, possibly with negative edges.
        source: Source vertex.

    Returns:
        list[Weight]: Distance from ``source`` to every vertex.

    Time Complexity:
        O(n + n m)

    Space Complexity:
        O(n)

    Examples:
        >>> graph = Graph(3, is_directed=True)
        >>> graph.add_edge(0, 1, 2)
        >>> graph.add_edge(1, 2, -1)
        >>> bellman_ford(graph, 0)
        [0, 2, 1]
    """
    return _bellman_ford(graph, source)


class ShortestCycleResult(NamedTuple):
    """One minimum-weight cycle through the requested vertex.

    Attributes:
        weight: Sum of the edge weights.
        nodes: Vertices in traversal order, starting at the requested vertex.
        edges: Original edge IDs, including the last edge back to the start.

    Space Complexity:
        O(n)
    """

    weight: Weight
    nodes: list[Node]
    edges: list[EdgeNum]


def shortest_cycle_through(
    graph: Graph, root: Node, *, exclude_edge: EdgeNum | None = None,
) -> ShortestCycleResult | None:
    """Find a minimum-weight simple cycle through root in an undirected graph.

    A loop at root counts as a one-edge cycle. Two distinct parallel edges
    may form a two-edge cycle. Vertices are never repeated in the output.

    Args:
        graph: Undirected graph with nonnegative weights.
        root: Required vertex.
        exclude_edge: Optional edge ID to ignore without changing the graph.

    Returns:
        One optimal cycle or None if no such cycle exists.

    Raises:
        ValueError: If the graph is directed or has a negative edge.
        IndexError: If the vertex or edge ID is out of range.

    Time Complexity:
        O(n + m log(m + 2))

    Space Complexity:
        O(n + m)

    Examples:
        >>> g = Graph(3)
        >>> g.add_edge(0, 1, 2)
        >>> g.add_edge(1, 2, 3)
        >>> g.add_edge(0, 2, 4)
        >>> shortest_cycle_through(g, 1).weight
        9
        >>> shortest_cycle_through(g, 1, exclude_edge=0) is None
        True
    """
    if graph.is_directed or graph.has_negative_edge:
        raise ValueError('expected an undirected graph with nonnegative weights')
    n = graph.n
    if not 0 <= root < n or (exclude_edge is not None and not 0 <= exclude_edge < graph.m):
        raise IndexError('vertex or edge out of range')
    dist = [-1] * n
    dist[root] = 0
    parent = [Node(-1)] * n
    incoming = [EdgeNum(-1)] * n
    branch = [EdgeNum(-1)] * n
    settled = bytearray(n)
    heap: list[tuple[int, Node]] = [(0, root)]
    best: int | None = None
    crossing: tuple[Node, Node, EdgeNum] | None = None
    while heap:
        d, u = heappop(heap)
        if best is not None and d >= best:
            break
        if settled[u]:
            continue
        settled[u] = 1
        for v, e in graph.graph[u]:
            if e == exclude_edge or e == incoming[u]:
                continue
            cost = d + graph.wt[e]
            if settled[v]:
                # Distinct first edges give disjoint tree paths except at root.
                if branch[u] != branch[v] or u == v == root:
                    total = cost + dist[v]
                    if best is None or total < best:
                        best, crossing = total, (u, v, e)
            elif dist[v] < 0 or cost < dist[v]:
                dist[v] = cost
                parent[v], incoming[v] = u, e
                branch[v] = e if u == root else branch[u]
                heappush(heap, (cost, v))
    if crossing is None or best is None:
        return None
    u, v, e = crossing
    nodes = [u]
    edges: list[EdgeNum] = []
    while u != root:
        edges.append(incoming[u])
        u = parent[u]
        nodes.append(u)
    nodes.reverse()
    edges.reverse()
    edges.append(e)
    while v != root:
        nodes.append(v)
        edges.append(incoming[v])
        v = parent[v]
    return ShortestCycleResult(Weight(best), nodes, edges)


class ShortestPathResult(NamedTuple):
    """
    Result of shortest path computation.

    Attributes:
        distance: Shortest distance from the source to the target.
        path: Vertices on one shortest path from source to target.

    The path includes both endpoints.
    It is one realizing shortest path, not necessarily unique.
    Distances use the same ``Weight`` type as the graph.

    Space Complexity:
        - ``O(k)``, where ``k`` is the path length.

    Examples:
        >>> graph = Graph(3)
        >>> graph.add_edge(0, 1, 2)
        >>> graph.add_edge(1, 2, 3)
        >>> graph.add_edge(0, 2, 8)
        >>> result = shortest_path(graph, 0, 2)
        >>> result.distance, result.path
        (5, [0, 1, 2])
    """

    distance: Weight
    path: list[Node]


def shortest_path(graph: Graph | CSRGraph, source: Node, target: Node) -> ShortestPathResult:
    """
    Return one shortest path from ``source`` to ``target``.

    The function automatically chooses BFS, Dijkstra, or Bellman-Ford based on
    the graph flags. BFS stops on discovery of the target. Dijkstra stops
    when the target is settled.

    Args:
        graph: Adjacency-list or CSR graph.
        source: Start vertex.
        target: Goal vertex.

    Returns:
        ShortestPathResult: Shortest distance and one realizing path.

    Raises:
        ValueError: If no path exists or the target is affected by a negative cycle.

    Time Complexity:
        Dominated by the selected single-source shortest-path algorithm
            - O(n + m) for BFS on unweighted graphs
            - O((n + m) log n) for Dijkstra on graphs with non-negative weights
            - O(n m) for Bellman-Ford on graphs with negative weights

    Space Complexity:
        O(n + m) with the binary heap, or O(n) with BFS or Bellman-Ford.

    Examples:
        >>> graph = CSRGraph(3, [(0, 1, 4), (1, 2, 1)], is_directed=True)
        >>> result = shortest_path(graph, 0, 2)
        >>> result.distance, result.path
        (5, [0, 1, 2])
        >>> shortest_path(graph, 2, 0)
        Traceback (most recent call last):
            ...
        ValueError: No path exists from the source to the target
    """

    if not graph.is_weighted:
        dst, par = _bfs(graph, source, target)
    elif graph.has_negative_edge:
        par = [Node(-1)] * graph.n
        dst = _bellman_ford(graph, source, par)
    else:
        dst, par = _dijkstra_with_prev(graph, (source,), target)

    if dst[target] == Graph.dst_inf:
        raise ValueError('No path exists from the source to the target')
    if dst[target] == -Graph.dst_inf:
        raise ValueError('Target is affected by a negative cycle')

    path: list[Node] = []
    cur = target
    while cur != -1:
        path.append(cur)
        cur = par[cur]
    path.reverse()
    return ShortestPathResult(distance=dst[target], path=path)


def warshall_floyd(graph: Graph) -> list[list[Weight]]:
    """
    Return all-pairs shortest-path distances.

    Args:
        graph: Input graph.

    Returns:
        list[list[Weight]]: Matrix ``dist`` where ``dist[u][v]`` is the shortest
        distance from ``u`` to ``v``. Entries affected by a negative cycle are
        ``-Graph.dst_inf``; unreachable pairs are ``Graph.dst_inf``.

    Time Complexity:
        O(n^3)

    Space Complexity:
        O(n^2)

    Examples:
        >>> graph = Graph(3, is_directed=True)
        >>> graph.add_edge(0, 1, 2)
        >>> graph.add_edge(1, 2, 3)
        >>> graph.add_edge(0, 2, 8)
        >>> dist = warshall_floyd(graph)
        >>> dist[0][2], dist[2][0] == Graph.dst_inf
        (5, True)
    """
    n = graph.n
    inf = Graph.dst_inf
    neg_inf = Weight(-inf)
    dist = [[inf] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = Weight(0)
    for e, (u, v) in enumerate(graph.edges):
        w = graph.wt[e]
        if w < dist[u][v]:
            dist[u][v] = w
            if not graph.is_directed:
                dist[v][u] = w

    signed = graph.has_negative_edge
    for k, via in enumerate(dist):
        cycle = via[k] < 0
        for row in dist:
            left = row[k]
            if left == inf:
                continue
            if not signed:
                # Adding a nonnegative distance to inf cannot improve a label.
                for j in range(n):
                    candidate = left + via[j]
                    if candidate < row[j]:
                        row[j] = Weight(candidate)
            elif cycle or left == neg_inf:
                # Every reachable suffix now admits an arbitrarily cheap walk.
                for j in range(n):
                    if via[j] != inf:
                        row[j] = neg_inf
            else:
                for j in range(n):
                    right = via[j]
                    if right == inf:
                        continue
                    if right == neg_inf:
                        row[j] = neg_inf
                    elif left + right < row[j]:
                        row[j] = Weight(left + right)
    return dist


def report_and_run(graph: Graph) -> list[list[Weight]]:
    """Return all-pairs shortest distances using blocked Report-and-Run.

    Unit-weight graphs use repeated BFS. Directed acyclic graphs use
    topological relaxation, including when some edges have negative weights.
    Other graphs use blocked Report-and-Run with reweighting if needed.

    Args:
        graph: Directed or undirected graph with integer weights. Finite output
            distances must lie strictly between -Graph.dst_inf and Graph.dst_inf.

    Returns:
        A matrix indexed by source and destination, with Graph.dst_inf for
        unreachable pairs and zero on the diagonal.

    Raises:
        ValueError: If any component contains a negative-weight cycle.

    Time Complexity:
        O((n + m)^2), or O(n^2) when m = O(n), counting integer operations.
        The blocked phase caps Report edge visits at O(n(n + m)). In the basic
        fallback each source has O(m) successful relaxations and candidate pushes.
        Reporting each push to its incoming edges costs O(m^2) over all sources.

    Space Complexity:
        O(n(n + m)), including the fallback's candidate stacks.

    References:
        Ken-ichi Kawarabayashi and Yu Kohara, "Report-and-Run: A Simple Optimal
        Algorithm for All-Pairs Shortest Paths in Sparse Graphs".
        https://arxiv.org/abs/2612.03886

    Examples:
        >>> graph = Graph(3, is_directed=True)
        >>> graph.add_edge(0, 1, 2)
        >>> graph.add_edge(1, 2, 3)
        >>> graph.add_edge(0, 2, 8)
        >>> dist = report_and_run(graph)
        >>> dist[0][2], dist[2][0] == Graph.dst_inf
        (5, True)
    """

    def basic(outgoing: list[list[tuple[int, int]]], infinity: int, vertex_mask: int) -> list[list[int]]:
        """Return the settled keys for each source using basic Report-and-Run."""
        n = len(outgoing)
        incoming: list[list[tuple[int, int]]] = [[] for _ in range(n)]
        cursor: list[int] = []
        for s, edges in enumerate(outgoing):
            for u, _ in edges:
                incoming[u].append((s, len(cursor)))
                cursor.append(0)

        keys = [[infinity] * n for _ in range(n)]
        order: list[list[int]] = [[] for _ in range(n)]
        seen = [bytearray(n) for _ in range(n)]
        stacks = [[infinity] for _ in range(n)]

        def settle(s: int, v: int) -> None:
            order[s].append(v)
            seen[s][v] = 1
            row = keys[s]
            prefix = row[v] - v
            for u, step in outgoing[v]:
                candidate = prefix + step + u
                if candidate < row[u]:
                    row[u] = candidate
            stack = stacks[s]
            while len(stack) > 1 and seen[s][stack[-1] & vertex_mask]:
                stack.pop()

        for s in range(n):
            keys[s][s] = s
            settle(s, s)
        for _ in range(1, n):
            pending = list(range(n))
            while pending:
                u = pending.pop()
                neighbors = order[u]
                for s, edge in incoming[u]:
                    i = cursor[edge]
                    while i < len(neighbors) and seen[s][neighbors[i]]:
                        i += 1
                    cursor[edge] = i
                    if i < len(neighbors):
                        v = neighbors[i]
                    elif stacks[u][-1] < infinity:
                        v = stacks[u][-1] & vertex_mask
                    else:
                        continue
                    candidate = keys[s][v]
                    if candidate < stacks[s][-1]:
                        stacks[s].append(candidate)
                        pending.append(s)
            for s in range(n):
                if stacks[s][-1] < infinity:
                    settle(s, stacks[s][-1] & vertex_mask)
        for s, vertices in enumerate(order):
            row = keys[s]
            for i, v in enumerate(vertices):
                vertices[i] = row[v]
        return order

    def blocked(outgoing: list[list[tuple[int, int]]], infinity: int, vertex_mask: int) -> list[list[int]]:
        """Settle up to 32 ranks per source, caching each outgoing edge's candidate."""
        n = len(outgoing)
        order = [[s] for s in range(n)]
        seen = [bytearray(n) for _ in range(n)]
        active = [True] * n
        # Until the first branch, every path must follow the same edges. These
        # vertices are already in settlement order, including across zero-cost arcs.
        successor = [-1] * n
        sole_step = [0] * n
        for v, edges in enumerate(outgoing):
            if len(edges) == 1:
                successor[v], sole_step[v] = edges[0]
        for s in range(n):
            visited = seen[s]
            settled = order[s]
            visited[s] = 1
            v = s
            key = s
            while (u := successor[v]) >= 0:
                if visited[u]:
                    active[s] = False
                    break
                key = key - v + sole_step[v] + u
                settled.append(key)
                visited[u] = 1
                v = u
            if not outgoing[v]:
                active[s] = False
        sources = [s for s in range(n) if active[s]]
        if not sources:
            return order
        cursors = [[0] * len(edges) for edges in outgoing]
        cache = [[infinity] * len(edges) for edges in outgoing]
        budget = 4 * n * (n + sum(map(len, outgoing)))

        def scan(s: int, waiting: list[list[tuple[int, int]]] | None) -> tuple[int, int]:
            best = lower = infinity
            visited = seen[s]
            cached = cache[s]
            cursor = cursors[s]
            for i, (u, step) in enumerate(outgoing[s]):
                candidate = cached[i]
                if candidate == infinity or visited[candidate & vertex_mask]:
                    neighbors = order[u]
                    j = cursor[i]
                    while j < len(neighbors) and visited[neighbors[j] & vertex_mask]:
                        j += 1
                    cursor[i] = j
                    if j < len(neighbors):
                        candidate = neighbors[j] + step
                    else:
                        cached[i] = infinity
                        if active[u]:
                            if waiting is None:
                                lower = min(lower, neighbors[-1] + step)
                            else:
                                waiting[u].append((s, step))
                        continue
                    cached[i] = candidate
                if candidate < best:
                    best = candidate
            return best, lower

        waiting: list[list[tuple[int, int]]] = [[] for _ in range(n)]
        best_key = [infinity] * n
        for begin in range(1, n, 32):
            end = min(n, begin + 32)
            stalled: list[int] = []
            for s in sources:
                settled = order[s]
                visited = seen[s]
                while active[s] and len(settled) < end:
                    best, lower = scan(s, None)
                    if lower < best:
                        stalled.append(s)
                        break
                    if best == infinity:
                        active[s] = False
                        break
                    settled.append(best)
                    visited[best & vertex_mask] = 1

            if not stalled:
                continue
            # At each rank an unresolved edge depends on another source at that rank.
            for rank in range(begin, end):
                participants = [s for s in stalled if active[s] and len(order[s]) == rank]
                for s in participants:
                    best_key[s], _ = scan(s, waiting)
                pending = [u for u in participants if waiting[u] and best_key[u] < infinity]
                while pending:
                    u = pending.pop()
                    key = best_key[u]
                    budget -= len(waiting[u])
                    if budget < 0:
                        return basic(outgoing, infinity, vertex_mask)
                    for s, step in waiting[u]:
                        candidate = key + step
                        if candidate < best_key[s]:
                            best_key[s] = candidate
                            if waiting[s]:
                                pending.append(s)
                for s in participants:
                    waiting[s].clear()
                    key = best_key[s]
                    if key == infinity:
                        active[s] = False
                    else:
                        order[s].append(key)
                        seen[s][key & vertex_mask] = 1
        return order

    n = graph.n
    if not n:
        return []
    if not graph.is_weighted:
        return [bfs(graph, Node(s)) for s in range(n)]

    # A nonempty DAG has a vertex of indegree zero. Skip the order check
    # entirely on graphs that cannot be acyclic.
    if graph.is_directed and 0 in graph.deg:
        try:
            order = topological_sort(graph)
        except ValueError:
            pass  # A cycle still permits shortest paths if its cost is nonnegative.
        else:
            inf = Graph.dst_inf
            adj, weights = graph.graph, graph.wt
            matrix = [[inf] * n for _ in range(n)]
            if all(len(edges) <= 1 for edges in adj):
                # With no branches, follow the unique path from each source.
                # Acyclicity guarantees termination even on zero-cost arcs.
                for root, row in enumerate(matrix):
                    cur = Node(root)
                    row[cur] = Weight(0)
                    distance = 0
                    while adj[cur]:
                        cur, e = adj[cur][0]
                        distance += weights[e]
                        row[cur] = Weight(distance)
                return matrix

            for begin, source in enumerate(order):
                row = matrix[source]
                row[source] = Weight(0)
                for i in range(begin, n):
                    v = order[i]
                    d = row[v]
                    if d == inf:
                        continue
                    for dest, e in adj[v]:
                        nd = d + weights[e]
                        if nd < row[dest]:
                            row[dest] = Weight(nd)
            return matrix

    potential = _bellman_ford(graph, None) if graph.has_negative_edge else [Weight(0)] * n

    # Pack (distance, hops, vertex) into bit fields. Counting hops breaks
    # ties strictly even when an arc has zero weight.
    # A Report candidate joins a simple dependency path to a settled simple
    # path and its entering edge, so its hop count is below 2*n+1.
    vertex_bits = (n - 1).bit_length()
    hop_unit = 1 << vertex_bits
    vertex_mask = hop_unit - 1
    distance_shift = vertex_bits + (2 * n).bit_length()
    outgoing: list[list[tuple[int, int]]] = [
        [(u, ((graph.wt[e] + potential[s] - potential[u]) << distance_shift) + hop_unit) for u, e in row]
        for s, row in enumerate(graph.graph)
    ]
    max_step = max((step for row in outgoing for _, step in row), default=0)
    infinity = (2 * n + 1) * max_step + n
    rows = blocked(outgoing, infinity, vertex_mask)
    for s, keys in enumerate(rows):
        distances: list[int] = [int(Graph.dst_inf)] * n
        if graph.has_negative_edge:
            for key in keys:
                u = key & vertex_mask
                distances[u] = (key >> distance_shift) + potential[u] - potential[s]
        else:
            for key in keys:
                distances[key & vertex_mask] = key >> distance_shift
        rows[s] = distances
    return cast(list[list[Weight]], rows)


def update_dist_matrix(dist_matrix: list[list[Weight]], u: Node, v: Node, w: Weight, is_directed: bool = True) -> None:
    """
    Update an all-pairs distance matrix after inserting one edge.

    Args:
        dist_matrix: Exact all-pairs shortest-path matrix of a graph without
            negative cycles. Use ``Graph.dst_inf`` for unreachable pairs.
        u: Start vertex of the new edge.
        v: End vertex of the new edge.
        w: Weight of the new edge, strictly between ``-Graph.dst_inf``
            and ``Graph.dst_inf``.
        is_directed: Whether the inserted edge is directed. The original
            matrix may be asymmetric in either case.

    Returns:
        ``None``. The matrix is updated in place. Finite old and new distances
        must lie strictly between ``-Graph.dst_inf`` and ``Graph.dst_inf``.

    Raises:
        ValueError: If the matrix already contains a negative cycle, the new
            edge creates one, or ``w`` is outside the supported range. The
            matrix is unchanged on these errors.

    Time Complexity:
        O(n + rn), where r counts rows improved at an endpoint across
        the inserted directions. The worst case is O(n^2).

    Space Complexity:
        in-place update of the provided distance matrix, so O(1) additional space

    Examples:
        >>> dist = [[0, 5], [Graph.dst_inf, 0]]
        >>> update_dist_matrix(dist, 0, 1, 2)
        >>> dist[0][1], dist[1][0] == Graph.dst_inf
        (2, True)
    """

    n = len(dist_matrix)
    inf = Graph.dst_inf
    if not -inf < w < inf:
        raise ValueError('edge weight must lie strictly between -Graph.dst_inf and Graph.dst_inf')
    for i, row in enumerate(dist_matrix):
        if row[i] < 0:
            raise ValueError('the distance matrix must not contain a negative cycle')

    # Check both return paths before changing any row. A negative undirected
    # edge also creates a negative cycle by traversing it in both directions.
    if (dist_matrix[v][u] != inf and dist_matrix[v][u] + w < 0) or (
        not is_directed and (w < 0 or (dist_matrix[u][v] != inf and dist_matrix[u][v] + w < 0))
    ):
        raise ValueError('the inserted edge would create a negative cycle')

    # An undirected insertion is two directed insertions, even when the old
    # graph is asymmetric. In each pass the suffix row cannot improve itself.
    for _ in range(1 if is_directed else 2):
        if w < dist_matrix[u][v]:
            suffix = dist_matrix[v]
            for row in dist_matrix:
                if row[u] == inf:
                    continue
                prefix = row[u] + w
                if prefix >= row[v]:
                    continue  # The old route to v dominates every continuation.
                for j in range(n):
                    if suffix[j] != inf and prefix + suffix[j] < row[j]:
                        row[j] = Weight(prefix + suffix[j])
        u, v = v, u
