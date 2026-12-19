#!/usr/bin/env python3

"""Shortest paths with integer distance sentinels.

Finite distances and intermediate finite path sums must lie strictly between
``-Graph.dst_inf`` and ``Graph.dst_inf``. The endpoints of this range are
reserved for negative-cycle influence and unreachable vertices, respectively.
``simplify_graph`` only transforms edges and has no such weight restriction.
"""

from __future__ import annotations

from collections import deque
from heapq import heappop, heappush
from typing import NamedTuple, cast

from cplib.datastructure.queue import RadixHeap
from cplib.graph.base import Node, Weight
from cplib.graph.core import CSRGraph, Graph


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
    return _dijkstra_with_prev(graph, source, None)


def _dijkstra_with_prev(graph: Graph | CSRGraph, source: Node, target: Node | None) -> tuple[list[Weight], list[Node]]:
    if graph.has_negative_edge:
        raise ValueError('Dijkstra does not work with negative edge weights')
    n = graph.n
    dst = [Graph.dst_inf] * n
    prev = [Node(-1)] * n
    dst[source] = Weight(0)
    heap: list[int] = [int(source)]
    while heap:
        d, vertex = divmod(heappop(heap), n)
        u = Node(vertex)
        if d > dst[u]:
            continue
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

    Edge weights must be non-negative integers. Compared with the binary heap
    version, this can be faster when shortest path distances stay within a
    practical integer range.

    Args:
        graph: Weighted graph with non-negative integer edge weights.
        source: Source vertex.

    Returns:
        tuple[list[Weight], list[Node]]: Distances and predecessor tree.

    Raises:
        ValueError: If ``graph`` contains a negative edge.

    Time Complexity:
        O((n + m) log C), where ``C`` is the maximum shortest-path distance.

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
    dst = [Graph.dst_inf] * graph.n
    prev = [Node(-1)] * graph.n
    dst[source] = Weight(0)
    heap = RadixHeap[Node]()
    heap.push(0, source)
    while heap:
        d, u = heap.pop()
        if d > dst[u]:
            continue
        for v, i in graph.graph[u]:
            nd = d + graph.wt[i]
            if nd < dst[v]:
                dst[v] = Weight(nd)
                prev[v] = u
                heap.push(nd, v)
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


def _bfs(graph: Graph | CSRGraph, source: Node, target: Node | None = None) -> tuple[list[Weight], list[Node]]:
    """
    Run BFS treating every edge as cost ``1``.

    Edge weights are ignored even when ``graph`` stores weighted edges.

    Args:
        graph: Input graph.
        source: Source vertex.
        target: Stop when this vertex is dequeued, or exhaust the queue if omitted.

    Returns:
        Distances in number of edges and predecessor tree up to the stopping point.

    Time Complexity:
        - ``O(n + m)``
    """
    dst = [Graph.dst_inf] * graph.n
    prev = [Node(-1)] * graph.n
    dst[source] = Weight(0)
    q = deque([source])
    neighbors = graph.neighbor_edges if isinstance(graph, CSRGraph) else graph.graph.__getitem__
    while q:
        u = q.popleft()
        if u == target:
            break
        for v, _ in neighbors(u):
            if dst[u] + 1 < dst[v]:
                dst[v] = Weight(dst[u] + 1)
                prev[v] = u
                q.append(v)
    return dst, prev


def _bellman_ford(graph: Graph | CSRGraph, source: Node) -> tuple[list[Weight], list[Node]]:
    dst = [Graph.dst_inf] * graph.n
    prev = [Node(-1)] * graph.n
    dst[source] = Weight(0)
    if isinstance(graph, CSRGraph):
        neighbors, weights = graph.neighbor_edges, graph.edge_weight
    else:
        neighbors, weights = graph.graph.__getitem__, graph.wt

    for _ in range(graph.n - 1):
        updated = False
        for u in range(graph.n):
            if dst[u] == Graph.dst_inf:
                continue
            for v, i in neighbors(Node(u)):
                if dst[u] + weights[i] < dst[v]:
                    dst[v] = Weight(dst[u] + weights[i])
                    prev[v] = Node(u)
                    updated = True
        if not updated:
            break

    for u in range(graph.n):
        if dst[u] == Graph.dst_inf:
            continue
        for v, i in neighbors(Node(u)):
            if dst[u] + weights[i] < dst[v]:
                visited = [False] * graph.n
                q = deque([v])
                while q:
                    w = q.popleft()
                    if visited[w]:
                        continue
                    visited[w] = True
                    dst[w] = Weight(-Graph.dst_inf)
                    for x, _ in neighbors(w):
                        if not visited[x]:
                            q.append(x)

    return dst, prev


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
        O((n + m) log C), where ``C`` is the maximum shortest-path distance.

    Space Complexity:
        O(n + m)

    Examples:
        >>> graph = Graph(2)
        >>> graph.add_edge(0, 1, 7)
        >>> radix_dijkstra(graph, 0)
        [0, 7]
    """
    return radix_dijkstra_with_prev(graph, source)[0]


def bfs(graph: Graph, source: Node) -> list[Weight]:
    """
    Return shortest distances from ``source`` in an unweighted graph.

    Every edge is treated as cost ``1``; stored edge weights are ignored.

    Args:
        graph: Graph whose edges are interpreted as unit cost.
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


def bellman_ford(graph: Graph, source: Node) -> list[Weight]:
    """
    Return shortest distances from ``source`` using Bellman-Ford.

    Vertices affected by a reachable negative cycle are marked with
    ``-Graph.dst_inf``.

    Args:
        graph: Input graph.
        source: Source vertex.

    Returns:
        list[Weight]: Distance from ``source`` to every vertex.

    Time Complexity:
        O(n m)

    Space Complexity:
        O(n)

    Examples:
        >>> graph = Graph(3, is_directed=True)
        >>> graph.add_edge(0, 1, 2)
        >>> graph.add_edge(1, 2, -1)
        >>> bellman_ford(graph, 0)
        [0, 2, 1]
    """
    return _bellman_ford(graph, source)[0]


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
    the graph flags. BFS and Dijkstra stop when the target is settled.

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
        dst, par = _bellman_ford(graph, source)
    else:
        dst, par = _dijkstra_with_prev(graph, source, target)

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

    dist = [[Graph.dst_inf] * graph.n for _ in range(graph.n)]
    for i in range(graph.n):
        dist[i][i] = Weight(0)
    for i, (u, v) in enumerate(graph.edges):
        if dist[u][v] > graph.wt[i]:
            dist[u][v] = graph.wt[i]
        if not graph.is_directed and dist[v][u] > graph.wt[i]:
            dist[v][u] = graph.wt[i]

    for k in range(graph.n):
        for i in range(graph.n):
            for j in range(graph.n):
                if dist[i][k] != Graph.dst_inf and dist[k][j] != Graph.dst_inf:
                    if dist[i][j] > dist[i][k] + dist[k][j]:
                        dist[i][j] = Weight(dist[i][k] + dist[k][j])

    if graph.has_negative_edge:
        negative_vertices = [k for k in range(graph.n) if dist[k][k] < 0]
        for k in negative_vertices:
            for i in range(graph.n):
                if dist[i][k] == Graph.dst_inf:
                    continue
                for j in range(graph.n):
                    if dist[k][j] != Graph.dst_inf:
                        dist[i][j] = Weight(-Graph.dst_inf)

    return dist


def _rr_basic(outgoing: list[list[tuple[int, int]]], infinity: int, vertex_mask: int) -> list[list[int]]:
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


def _rr_blocked(outgoing: list[list[tuple[int, int]]], infinity: int, vertex_mask: int) -> list[list[int]]:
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
                    return _rr_basic(outgoing, infinity, vertex_mask)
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


def report_and_run(graph: Graph) -> list[list[Weight]]:
    """Return all-pairs shortest distances using blocked Report-and-Run.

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
    n = graph.n
    if not n:
        return []
    potential = [0] * n
    if graph.has_negative_edge:
        # Bellman-Ford from an implicit zero-weight source reaching every vertex.
        for _ in range(n):
            changed = False
            for s, row in enumerate(graph.graph):
                for u, edge in row:
                    candidate = potential[s] + graph.wt[edge]
                    if candidate < potential[u]:
                        potential[u] = candidate
                        changed = True
            if not changed:
                break
        else:
            raise ValueError('graph contains a negative cycle')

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
    rows = _rr_blocked(outgoing, infinity, vertex_mask)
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
        is_directed: Whether the inserted edge is directed.

    Returns:
        ``None``. The matrix is updated in place. Finite old and new distances
        must lie strictly between ``-Graph.dst_inf`` and ``Graph.dst_inf``.

    Raises:
        ValueError: If the matrix already contains a negative cycle, the new
            edge creates one, or ``w`` is outside the supported range. The
            matrix is unchanged on these errors.

    Time Complexity:
        O(n^2) in the size of the processed input or stored data

    Space Complexity:
        in-place update of the provided distance matrix, so O(1) additional space

    Examples:
        >>> dist = [[0, 5], [Graph.dst_inf, 0]]
        >>> update_dist_matrix(dist, 0, 1, 2)
        >>> dist[0][1], dist[1][0] == Graph.dst_inf
        (2, True)
    """

    n = len(dist_matrix)
    if not -Graph.dst_inf < w < Graph.dst_inf:
        raise ValueError('edge weight must lie strictly between -Graph.dst_inf and Graph.dst_inf')
    if any(dist_matrix[i][i] < 0 for i in range(n)):
        raise ValueError('the distance matrix must not contain a negative cycle')
    if (is_directed and dist_matrix[v][u] != Graph.dst_inf and dist_matrix[v][u] + w < 0) or (not is_directed and w < 0):
        raise ValueError('the inserted edge would create a negative cycle')

    if is_directed:
        if dist_matrix[u][v] <= w:
            return
        dist_matrix[u][v] = w
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                if dist_matrix[i][u] != Graph.dst_inf and dist_matrix[v][j] != Graph.dst_inf:
                    new_dist = Weight(dist_matrix[i][u] + w + dist_matrix[v][j])
                    if new_dist < dist_matrix[i][j]:
                        dist_matrix[i][j] = new_dist
    else:
        if dist_matrix[u][v] <= w:
            return
        dist_matrix[u][v] = w
        dist_matrix[v][u] = w
        for i in range(n):
            for j in range(i + 1, n):
                if dist_matrix[i][u] != Graph.dst_inf and dist_matrix[v][j] != Graph.dst_inf:
                    new_dist = Weight(dist_matrix[i][u] + w + dist_matrix[v][j])
                    if new_dist < dist_matrix[i][j]:
                        dist_matrix[i][j] = new_dist
                        dist_matrix[j][i] = new_dist
                if dist_matrix[i][v] != Graph.dst_inf and dist_matrix[u][j] != Graph.dst_inf:
                    new_dist = Weight(dist_matrix[i][v] + w + dist_matrix[u][j])
                    if new_dist < dist_matrix[i][j]:
                        dist_matrix[i][j] = new_dist
                        dist_matrix[j][i] = new_dist
