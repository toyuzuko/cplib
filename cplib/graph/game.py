"""Optimal play on finite directed game graphs."""

from collections import deque
from collections.abc import Iterator, Mapping, Sequence
from heapq import heappop, heappush
from typing import NamedTuple

from cplib.graph.base import Node
from cplib.graph.core import CSRGraph, Graph


class RetrogradeResult(NamedTuple):
    """Optimal play at every vertex, from the perspective of the player to move.

    Attributes:
        outcome: Win (1), draw (0) or loss (-1).
        distance: Plies until termination under fastest wins and slowest losses, or -1 for draws.
        next_vertex: First optimal successor in edge order, or -1 at a terminal.

    Space Complexity:
        O(n)
    """

    outcome: list[int]
    distance: list[int]
    next_vertex: list[int]


def retrograde_analysis(
    graph: Graph | CSRGraph,
    *,
    terminal: Mapping[int, int] | None = None,
) -> RetrogradeResult:
    """Solve a game with alternating turns and draws on infinite plays.

    Args:
        graph: Directed graph with one move per arc. Weights are ignored.
        terminal: Outcomes in {-1, 0, 1} overriding all moves at those vertices.
            Other sinks lose.

    Returns:
        Outcomes, distances and optimal successors for all vertices.

    Raises:
        ValueError: If the graph is undirected or an outcome is invalid.
        IndexError: If a terminal vertex is out of range.

    Time Complexity:
        O(n + m)

    Space Complexity:
        O(n + m)

    Examples:
        >>> g = CSRGraph(4, [(1, 0), (2, 1), (3, 3)], is_directed=True)
        >>> result = retrograde_analysis(g)
        >>> result.outcome, result.distance, result.next_vertex
        ([-1, 1, -1, 0], [0, 1, 2, -1], [-1, 0, 1, 3])
    """
    if not graph.is_directed:
        raise ValueError('expected a directed game graph')
    n = graph.n
    ends = {} if terminal is None else dict(terminal)
    for v, value in ends.items():
        if not 0 <= v < n:
            raise IndexError('terminal vertex out of range')
        if value not in (-1, 0, 1):
            raise ValueError('terminal outcome must be -1, 0 or 1')

    parents: list[list[int]] = [[] for _ in range(n)]
    remaining = [0] * n
    for u, v in graph.edges:
        if u not in ends:
            parents[v].append(u)
            remaining[u] += 1

    outcome = [0] * n
    distance = [-1] * n
    queue: deque[int] = deque()
    for v in range(n):
        if not remaining[v]:
            outcome[v] = ends.get(v, -1)
            if outcome[v]:
                distance[v] = 0
                queue.append(v)

    # FIFO visits children in distance order. The first losing child gives
    # the shortest win, the last winning child gives the longest loss.
    while queue:
        v = queue.popleft()
        for u in parents[v]:
            if outcome[u]:
                continue
            remaining[u] -= 1
            if outcome[v] == -1 or remaining[u] == 0:
                outcome[u] = -outcome[v]
                distance[u] = distance[v] + 1
                queue.append(u)

    next_vertex = [-1] * n
    for u, v in graph.edges:
        if u not in ends and next_vertex[u] == -1 and outcome[u] == -outcome[v]:
            if not outcome[u] or distance[u] == distance[v] + 1:
                next_vertex[u] = v
    return RetrogradeResult(outcome, distance, next_vertex)


class WeightedRetrogradeResult(NamedTuple):
    """Costs and optimal moves for both possible players to move.

    Attributes:
        min_cost: Value with the minimizer to move, or None for infinite play.
        max_cost: Value with the maximizer to move, or None for infinite play.
        min_edge: Optimal outgoing edge ID for the minimizer, or -1 at a sink.
        max_edge: Optimal outgoing edge ID for the maximizer, or -1 at a sink.

    Space Complexity:
        O(n)
    """

    min_cost: list[int | None]
    max_cost: list[int | None]
    min_edge: list[int]
    max_edge: list[int]


def weighted_retrograde_analysis(graph: Graph | CSRGraph) -> WeightedRetrogradeResult:
    """Solve an alternating game that minimizes or maximizes total travel cost.

    Players must follow an outgoing edge until they reach a sink. Infinite
    play is worse for the minimizer than every finite cost, even on a
    zero-cost cycle. The player changes after every edge.

    Args:
        graph: Directed graph with nonnegative edge weights.

    Returns:
        Costs and optimal edge IDs for both turns at each vertex.

    Raises:
        ValueError: If the graph is undirected or has a negative edge.

    Time Complexity:
        O(n + m log(n + m + 2))

    Space Complexity:
        O(n + m)

    Examples:
        >>> g = CSRGraph(3, [(0, 1, 4), (0, 2, 1), (2, 2, 0)], is_directed=True)
        >>> result = weighted_retrograde_analysis(g)
        >>> result.min_cost, result.max_cost
        ([4, 0, None], [None, 0, None])
    """
    if not graph.is_directed or graph.has_negative_edge:
        raise ValueError('expected a directed graph with nonnegative weights')
    n = graph.n
    weights = graph.wt if isinstance(graph, Graph) else graph.edge_weight
    parents: list[list[int]] = [[] for _ in range(n)]
    remaining = [0] * n
    for e, (u, v) in enumerate(graph.edges):
        parents[v].append(e)
        remaining[u] += 1

    # State v is a minimizing turn and n + v a maximizing turn.
    value: list[int | None] = [None] * (2 * n)
    move = [-1] * (2 * n)
    largest = [-1] * n
    heap: list[tuple[int, int, int]] = []
    for x in range(n):
        if remaining[x] == 0:
            if parents[x]:
                heappush(heap, (0, x, -1))
                heappush(heap, (0, n + x, -1))
            else:
                value[x] = value[n + x] = 0
    while heap:
        cost, state, edge = heappop(heap)
        if value[state] is not None:
            continue
        value[state], move[state] = cost, edge
        if state >= n:
            # Each finite successor gives a candidate for a minimizing turn.
            for e in parents[state - n]:
                u = graph.edges[e][0]
                if value[u] is None:
                    heappush(heap, (cost + weights[e], u, e))
        else:
            # A maximizing turn is finite only when every successor is finite.
            for e in parents[state]:
                u = graph.edges[e][0]
                candidate = cost + weights[e]
                if candidate > largest[u]:
                    largest[u], move[n + u] = candidate, e
                remaining[u] -= 1
                if remaining[u] == 0:
                    heappush(heap, (largest[u], n + u, move[n + u]))
    # Unsettled states permit infinite play. Keep a move in that region.
    for e, (u, v) in enumerate(graph.edges):
        if value[u] is None and value[n + v] is None:
            move[u] = e
        if value[n + u] is None and value[v] is None:
            move[n + u] = e
    return WeightedRetrogradeResult(value[:n], value[n:], move[:n], move[n:])


def grundy_numbers(graph: Graph | CSRGraph) -> list[int]:
    """Compute normal-play Grundy numbers for every vertex of a DAG.

    Args:
        graph: Directed acyclic graph of impartial moves. Weights are ignored.

    Returns:
        The smallest missing successor value at each vertex, zero at sinks.

    Raises:
        ValueError: If the graph is undirected or cyclic.

    Time Complexity:
        O(n + m)

    Space Complexity:
        O(n)

    Examples:
        >>> g = CSRGraph(3, [(1, 0), (2, 0), (2, 1)], is_directed=True)
        >>> grundy_numbers(g)
        [0, 1, 2]
    """
    if not graph.is_directed:
        raise ValueError('expected a directed game graph')

    def children(v: int) -> Iterator[Node]:
        if isinstance(graph, CSRGraph):
            yield from graph.neighbors(Node(v))
        else:
            for w, _ in graph.graph[v]:
                yield w

    n = graph.n
    degree = [0] * n
    for _, w in graph.edges:
        degree[w] += 1
    order = [v for v in range(n) if not degree[v]]
    for v in order:
        for w in children(v):
            degree[w] -= 1
            if not degree[w]:
                order.append(w)
    if len(order) != n:
        raise ValueError('Grundy numbers require an acyclic graph')

    values = [0] * n
    # A vertex ID timestamps all child values without clearing the array.
    seen = [-1] * n
    for v in reversed(order):
        for w in children(v):
            seen[values[w]] = v
        mex = 0
        while seen[mex] == v:
            mex += 1
        values[v] = mex
    return values


def winning_move(
    graph: Graph | CSRGraph,
    grundy: Sequence[int],
    positions: Sequence[int],
) -> tuple[int, int] | None:
    """Find a move making the xor of independent games zero.

    Args:
        graph: Directed acyclic graph of impartial moves.
        grundy: Values from ``grundy_numbers(graph)``.
        positions: Current vertices in component order. Repetitions are allowed.

    Returns:
        A (component index, target vertex) reducing one Grundy number, or None for zero xor.

    Raises:
        IndexError: If a position is out of range.
        ValueError: If the graph is undirected, or the values have the wrong length or lack a required move.

    Time Complexity:
        O(k + d) for k components and d moves in the chosen component.

    Examples:
        >>> g = CSRGraph(3, [(1, 0), (2, 0), (2, 1)], is_directed=True)
        >>> winning_move(g, grundy_numbers(g), [2, 1])
        (0, 1)
    """
    if not graph.is_directed or len(grundy) != graph.n:
        raise ValueError('expected a directed graph and one Grundy number per vertex')
    xor = 0
    for v in positions:
        if not 0 <= v < graph.n:
            raise IndexError('position out of range')
        xor ^= grundy[v]
    if not xor:
        return None
    for i, v in enumerate(positions):
        target = xor ^ grundy[v]
        if target < grundy[v]:
            children = graph.neighbors(Node(v)) if isinstance(graph, CSRGraph) else (w for w, _ in graph.graph[v])
            for w in children:
                if grundy[w] == target:
                    return i, w
            break
    raise ValueError('inconsistent Grundy numbers')
