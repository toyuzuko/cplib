"""Sparse all-pairs shortest paths."""

from typing import cast

from cplib.graph.base import Weight
from cplib.graph.core import Graph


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
    for s in range(n):
        visited = seen[s]
        visited[s] = 1
        v = s
        key = s
        while len(outgoing[v]) == 1:
            u, step = outgoing[v][0]
            if visited[u]:
                active[s] = False
                break
            key = key - v + step + u
            order[s].append(key)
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
        for i, (u, step) in enumerate(outgoing[s]):
            candidate = cache[s][i]
            if candidate == infinity or visited[candidate & vertex_mask]:
                neighbors = order[u]
                j = cursors[s][i]
                while j < len(neighbors) and visited[neighbors[j] & vertex_mask]:
                    j += 1
                cursors[s][i] = j
                if j < len(neighbors):
                    candidate = neighbors[j] + step
                else:
                    cache[s][i] = infinity
                    if active[u]:
                        if waiting is None:
                            lower = min(lower, neighbors[-1] + step)
                        else:
                            waiting[u].append((s, step))
                    continue
                cache[s][i] = candidate
            if candidate < best:
                best = candidate
        return best, lower

    waiting: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    best_key = [infinity] * n
    for begin in range(1, n, 32):
        end = min(n, begin + 32)
        stalled: list[int] = []
        for s in sources:
            while active[s] and len(order[s]) < end:
                best, lower = scan(s, None)
                if lower < best:
                    stalled.append(s)
                    break
                if best == infinity:
                    active[s] = False
                    break
                order[s].append(best)
                seen[s][best & vertex_mask] = 1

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
