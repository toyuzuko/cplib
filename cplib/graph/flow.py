#!/usr/bin/env python3

from __future__ import annotations  # for library checker

from cplib.graph.base import Node, EdgeNum, Capacity, Cost
from cplib.graph.matching import MatchingSuccess

from collections import deque
from typing import NamedTuple


class MaximumFlowEdge(NamedTuple):
    """
    Edge information in maximum flow result.

    Attributes:
        source: Source vertex of the edge.
        target: Target vertex of the edge.
        capacity: Capacity of the original directed edge.
        flow: Flow currently sent through that edge.

    This record corresponds to one original edge added to the network.
    Reverse residual edges are not exposed here.
    It is intended for reporting, not for mutation.

    Space Complexity:
        O(1)

    Examples:
        >>> flow = MaximumFlow(2)
        >>> flow.add_edge(0, 1, 5)
        >>> edge = flow.solve(0, 1).edges[0]
        >>> edge.capacity, edge.flow
        (5, 5)
    """
    source: Node
    target: Node
    capacity: Capacity
    flow: Capacity


class MaximumFlowResult(NamedTuple):
    """
    Result of maximum flow computation.

    Attributes:
        flow: Additional flow sent by this call to ``solve``.
        edges: All original edges together with their cumulative flow values.

    The ``edges`` list preserves the edge insertion order.
    It can be used to reconstruct the final flow assignment.
    Repeated calls retain the previous flow; ``flow`` counts only the increase.

    Space Complexity:
        O(m), where m is the number of reported edges

    Examples:
        >>> flow = MaximumFlow(2)
        >>> flow.add_edge(0, 1, 5)
        >>> result = flow.solve(0, 1, flow_limit=3)
        >>> result.flow, result.edges[0].flow
        (3, 3)
    """
    flow: Capacity
    edges: list[MaximumFlowEdge]


class MinimumCostBFlowEdge(NamedTuple):
    """
    Edge information in minimum cost b-flow result.

    Attributes:
        source: Source vertex of the edge.
        target: Target vertex of the edge.
        lower: Lower flow bound.
        upper: Upper flow bound.
        cost: Cost per unit flow.
        flow: Flow currently assigned to the edge.

    This record corresponds to one original edge added to the network.

    Space Complexity:
        O(1)

    Examples:
        >>> flow = MinimumCostBFlow(2)
        >>> flow.add_excess(0, 2)
        >>> flow.add_excess(1, -2)
        >>> flow.add_edge(0, 1, 0, 5, 3)
        >>> edge = flow.solve().edges[0]
        >>> edge.flow, edge.cost
        (2, 3)
    """
    source: Node
    target: Node
    lower: Capacity
    upper: Capacity
    cost: Cost
    flow: Capacity


class MinimumCostBFlowResult(NamedTuple):
    """
    Result of minimum cost b-flow computation.

    Attributes:
        feasible: Whether a feasible flow satisfying all constraints exists.
        cost: Minimum total cost, or ``0`` if infeasible.
        edges: All original edges together with their realized flow values.

    The ``edges`` list preserves the edge insertion order.
    Edge flows are meaningful only when ``feasible`` is true.
    The reported cost is already minimized among feasible solutions.

    Space Complexity:
        O(m), where m is the number of reported edges

    Examples:
        >>> flow = MinimumCostBFlow(2)
        >>> flow.add_excess(0, 2)
        >>> flow.add_excess(1, -2)
        >>> flow.add_edge(0, 1, 0, 5, 3)
        >>> result = flow.solve()
        >>> result.feasible, result.cost
        (True, 6)
    """
    feasible: bool
    cost: Cost
    edges: list[MinimumCostBFlowEdge]


class MaximumFlow:
    """
    Maximum flow solver using Dinic's algorithm with current-edge optimization.

    Dinic's algorithm finds the maximum flow from a source to a target in a flow network.
    Use `augment` to get just the additional flow, `solve` to also get a
    snapshot of every edge, and `reachable` to inspect the residual graph.
    Add edges through `add_edge` and treat `edges` and `flow` as read-only.

    Attributes:
        flow_inf: Default limit on additional flow per call (2^60)
        n: Number of vertices in the flow network
        m: Number of edges added to the network
        edges: List of edge tuples (from, to, capacity)
        flow: Current flow values for each edge

    Examples:
        >>> # Simple flow network: source -> a -> b -> target
        >>> mf = MaximumFlow(4)
        >>> source, a, b, target = 0, 1, 2, 3
        >>> mf.add_edge(source, a, 10)
        >>> mf.add_edge(a, b, 5)
        >>> mf.add_edge(b, target, 7)
        >>> mf.add_edge(a, target, 3)  # Direct path
        >>> result = mf.solve(source, target)
        >>> assert result.flow == 8  # 5 through a->b->target, 3 through a->target

        >>> # Get flow on each edge
        >>> for u, v, cap, flow in result.edges:
        ...     if flow > 0:
        ...         print(f"Edge {u}->{v}: {flow}/{cap}")
        Edge 0->1: 8/10
        Edge 1->2: 5/5
        Edge 2->3: 5/7
        Edge 1->3: 3/3

    Args:
        n: Number of elements, vertices, or rows handled by the structure.

    Complexity Notation:
        n: Number of vertices.
        m: Number of directed edges added with ``add_edge``.

    Space Complexity:
        O(n + m)
    """
    flow_inf = Capacity(1 << 60)

    def __init__(self, n: int) -> None:
        """Initialize a flow network with n vertices.

        Args:
            n: Number of vertices in the flow network (0-indexed)

        Returns:
            None.

        Raises:
            ValueError: If ``n`` is negative.

        Time Complexity:
            O(n)
        """
        if n < 0:
            raise ValueError('n must be non-negative')
        self.n = n
        self.m = 0
        self.edges: list[tuple[Node, Node, Capacity]] = []
        self.flow: list[Capacity] = []
        self._start: list[int] = [0] * (n + 1)
        self._to: list[Node] = []
        self._rev: list[int] = []
        self._cap: list[int] = []
        self._forward_arc: list[int] = []

    def add_edge(self, u: Node, v: Node, cap: Capacity) -> None:
        """
        Add a directed edge with given capacity to the flow network.

        Args:
            u: Source vertex of the edge (0-indexed)
            v: Target vertex of the edge (0-indexed)
            cap: Capacity of the edge (non-negative)

        Raises:
            IndexError: If an endpoint is outside ``[0, n)``.
            ValueError: If ``cap`` is negative.

        Returns:
            ``None``.

        Notes:
            - Creates residual edges automatically
            - Edges are stored with their index for efficient updates

        Time Complexity:
            O(1)
        """
        if not 0 <= u < self.n or not 0 <= v < self.n:
            raise IndexError('edge endpoint must be within [0, n)')
        if cap < 0:
            raise ValueError('capacity must be non-negative')
        self.edges.append((u, v, cap))
        self.flow.append(Capacity(0))
        self.m += 1

    def get_edge(self, e: EdgeNum) -> tuple[Node, Node, Capacity, Capacity]:
        """
        Get information about a specific edge.

        Args:
            e: Edge index (order in which edges were added)

        Returns:
            Tuple of (from_vertex, to_vertex, capacity, flow)

        Raises:
            IndexError: If ``e`` is outside ``[0, m)``.

        Time Complexity:
            O(1)
        """
        if not 0 <= e < self.m:
            raise IndexError('edge id must be within [0, m)')
        u, v, cap = self.edges[e]
        return (u, v, cap, self.flow[e])

    def get_edges(self) -> list[tuple[Node, Node, Capacity, Capacity]]:
        """
        Get information about all edges in the network.

        Returns:
            List of tuples (from_vertex, to_vertex, capacity, flow) for each edge

        Time Complexity:
            O(m)
        """
        return [self.get_edge(EdgeNum(e)) for e in range(self.m)]

    def _ensure_graph(self) -> None:
        # Only add_edge changes the topology. Rebuild from cumulative flows
        # after insertions, otherwise the residual capacities are current.
        if len(self._forward_arc) == self.m:
            return
        degree = [0] * self.n
        for u, v, _ in self.edges:
            degree[u] += 1
            degree[v] += 1

        start = [0] * (self.n + 1)
        for i in range(self.n):
            start[i + 1] = start[i] + degree[i]

        arc_count = start[self.n]
        to = [Node(0)] * arc_count
        rev = [0] * arc_count
        cap = [0] * arc_count
        forward_arc = [0] * self.m
        cursor = start[:]

        for e, (u, v, c) in enumerate(self.edges):
            f = self.flow[e]
            p = cursor[u]
            cursor[u] += 1
            q = cursor[v]
            cursor[v] += 1

            to[p] = v
            rev[p] = q
            cap[p] = int(c - f)
            forward_arc[e] = p

            to[q] = u
            rev[q] = p
            cap[q] = int(f)

        self._start = start
        self._to = to
        self._rev = rev
        self._cap = cap
        self._forward_arc = forward_arc

    def _sync_flow(self) -> None:
        cap = self._cap
        forward_arc = self._forward_arc
        for e, (_, _, c) in enumerate(self.edges):
            self.flow[e] = Capacity(c - cap[forward_arc[e]])

    def _bfs(self, source: Node, target: Node | None = None) -> list[int]:
        start = self._start
        to = self._to
        cap = self._cap
        que = deque([source])
        level = [-1] * self.n
        level[source] = 0
        while que:
            v = que.popleft()
            for i in range(start[v], start[v + 1]):
                c = to[i]
                if cap[i] == 0 or level[c] >= 0:
                    continue
                level[c] = level[v] + 1
                if c == target:
                    return level
                que.append(c)
        return level

    def _blocking_flow(self, source: Node, target: Node, limit: int, level: list[int]) -> int:
        """Send up to limit units by traversing the level graph backwards."""
        start = self._start
        to = self._to
        rev = self._rev
        cap = self._cap
        work = start[:-1]
        # Each active vertex is one level closer to the source than its
        # parent. Store the DFS frames by level, even on very deep paths.
        height = level[target]
        requested = [0] * (height + 1)
        remaining = [0] * (height + 1)
        requested[height] = remaining[height] = limit
        parents: list[Node] = []
        v = target
        while True:
            depth = level[v]
            if v == source:
                pushed = requested[depth]
            else:
                if remaining[depth]:
                    i = work[v]
                    end = start[v + 1]
                    while i < end:
                        if level[to[i]] == depth - 1 and cap[rev[i]]:
                            break
                        i += 1
                    work[v] = i
                    if i < end:
                        amount = min(remaining[depth], cap[rev[i]])
                        requested[depth - 1] = remaining[depth - 1] = amount
                        parents.append(v)
                        v = to[i]
                        continue
                    level[v] = self.n  # No more flow can reach v in this phase.
                pushed = requested[depth] - remaining[depth]

            # Commit the sum from all branches once on the shared edge.
            if not parents:
                return pushed
            v = parents.pop()
            e = work[v]
            cap[e] += pushed
            cap[rev[e]] -= pushed
            remaining[depth + 1] -= pushed
            if remaining[depth + 1]:
                # Either the edge is saturated or the child is exhausted.
                work[v] += 1

    def augment(self, source: Node, target: Node, flow_limit: Capacity | None = None) -> Capacity:
        """
        Send additional flow without constructing an edge snapshot.

        Args:
            source: Source vertex (0-indexed)
            target: Target vertex (0-indexed)
            flow_limit: Upper bound on additional flow in this call. Defaults
                to ``flow_inf`` (``2**60``).

        Returns:
            The additional flow sent in this call.

        Raises:
            IndexError: If ``source`` or ``target`` is outside ``[0, n)``.
            ValueError: If the endpoints are equal or ``flow_limit`` is negative.

        Notes:
            - Calls to `augment` and `solve` share the same residual graph.
              Keep the same endpoints while a nonzero flow is retained.
            - Edges may be added between calls. Use `get_edge` to inspect cumulative flow.

        Time Complexity:
            O(n^2 m)

        Examples:
            >>> mf = MaximumFlow(2)
            >>> mf.add_edge(0, 1, 5)
            >>> mf.augment(0, 1, flow_limit=3)
            3
            >>> mf.solve(0, 1).flow
            2
        """
        if not 0 <= source < self.n or not 0 <= target < self.n:
            raise IndexError('vertex must be within [0, n)')
        if source == target:
            raise ValueError('source and target must be different')
        if flow_limit is not None and flow_limit < 0:
            raise ValueError('flow_limit must be non-negative')
        if flow_limit is None:
            flow_limit = self.flow_inf
        if not flow_limit:
            return Capacity(0)

        self._ensure_graph()
        sent = 0
        while sent < flow_limit:
            level = self._bfs(source, target)
            if level[target] < 0:
                break
            sent += self._blocking_flow(source, target, flow_limit - sent, level)
        if sent:
            self._sync_flow()
        return Capacity(sent)

    def reachable(self, source: Node) -> list[bool]:
        """
        Find the vertices reachable from source in the current residual graph.

        Args:
            source: Source vertex (0-indexed)

        Returns:
            A Boolean list indexed by vertex, including the source itself.

        Raises:
            IndexError: If `source` is outside `[0, n)`.

        Notes:
            The reachable set gives the source side of a minimum cut once
            the target is unreachable. A limited flow may leave a path to the target.

        Time Complexity:
            O(n + m)

        Examples:
            >>> mf = MaximumFlow(3)
            >>> mf.add_edge(0, 1, 5)
            >>> mf.add_edge(1, 2, 3)
            >>> mf.augment(0, 2)
            3
            >>> mf.reachable(0)
            [True, True, False]
        """
        if not 0 <= source < self.n:
            raise IndexError('vertex must be within [0, n)')
        self._ensure_graph()
        return [d >= 0 for d in self._bfs(source)]

    def solve(self, source: Node, target: Node, flow_limit: Capacity | None = None) -> MaximumFlowResult:
        """
        Find the maximum flow from source to target using Dinic's algorithm.

        Args:
            source: Source vertex (0-indexed)
            target: Target vertex (0-indexed)
            flow_limit: Upper bound on additional flow in this call. Defaults
                to ``flow_inf`` (``2**60``).

        Returns:
            MaximumFlowResult containing:
            - flow: Additional flow sent in this call
            - edges: List of all edges with their cumulative flow values

        Raises:
            IndexError: If ``source`` or ``target`` is outside ``[0, n)``.
            ValueError: If the endpoints are equal or ``flow_limit`` is negative.

        Notes:
            - Repeated calls continue from the current residual network. Keep
              the same source and target while a nonzero flow is retained.
            - Adding edges between calls is supported. A saturated network
              returns zero additional flow until more flow becomes possible.
            - The algorithm builds level graphs using BFS and finds blocking flows using DFS
            - Current-edge optimization is used to avoid revisiting saturated edges

        Time Complexity:
            O(n^2 m)
        """
        sent = self.augment(source, target, flow_limit)
        edges = [
            MaximumFlowEdge(u, v, cap, self.flow[i])
            for i, (u, v, cap) in enumerate(self.edges)
        ]
        return MaximumFlowResult(sent, edges)


class BipartiteMatching:
    """
    Bipartite matching solver using maximum flow.

    Solves the maximum bipartite matching problem by reducing it to a maximum flow problem.
    Given a bipartite graph with two sets of vertices (left and right), finds the maximum
    number of edges such that no two edges share a vertex.

    For just the pair count and matched pairs, `BipartiteMaximumMatching`
    in `cplib.graph.matching` avoids constructing a flow network.

    Attributes:
        n1: Number of vertices in the left partition
        n2: Number of vertices in the right partition
        mf: Internal MaximumFlow instance
        source: Super source vertex
        target: Super sink vertex

    Examples:
        >>> # Job assignment problem: assign workers to jobs
        >>> bm = BipartiteMatching(3, 3)  # 3 workers, 3 jobs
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

    Args:
        n1: Integer parameter ``n1``.
        n2: Integer parameter ``n2``.

    Complexity Notation:
        n1: Number of vertices in the left partition.
        n2: Number of vertices in the right partition.
        m: Number of bipartite edges added with ``add_edge``.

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
            O(n1 + n2)
        """
        if n1 < 0 or n2 < 0:
            raise ValueError('partition sizes must be non-negative')
        self.n1 = n1
        self.n2 = n2
        self.mf = MaximumFlow(n1 + n2 + 2)
        self.source = Node(n1 + n2)
        self.target = Node(n1 + n2 + 1)
        for i in range(n1):
            self.mf.add_edge(self.source, Node(i), Capacity(1))
        for i in range(n2):
            self.mf.add_edge(Node(n1 + i), self.target, Capacity(1))

    def add_edge(self, u: Node, v: Node) -> None:
        """
        Add an edge from left vertex u to right vertex v.

        Args:
            u: Vertex in the left partition (0 ≤ u < n1)
            v: Vertex in the right partition (0 ≤ v < n2)

        Raises:
            IndexError: If an endpoint is outside its partition.

        Returns:
            ``None``.

        Notes:
            - All edges have implicit capacity 1 for matching
            - Multiple edges between the same vertices are allowed but only one will be used

        Time Complexity:
            O(1)
        """
        if not 0 <= u < self.n1 or not 0 <= v < self.n2:
            raise IndexError('vertex must be within its partition')
        self.mf.add_edge(u, Node(self.n1 + v), Capacity(1))

    def solve(self) -> MatchingSuccess:
        """
        Find the maximum bipartite matching.

        Returns:
            MatchingSuccess containing:
            - weight: Number of edges in the maximum matching
            - edges: List of (left_vertex, right_vertex) pairs in the matching
            - success: Always True (bipartite matching always has a valid result)

        Notes:
            - The matching has maximum cardinality.
            - Each vertex appears in at most one edge in the matching
            - The algorithm uses Dinic's maximum-flow algorithm.
            - Edges are ``(left_vertex, right_vertex)`` pairs in separate index spaces.
            - Repeated calls return the full matching. Edges may be added between calls.

        Time Complexity:
            O((n1 + n2)^2 (n1 + n2 + m))
        """
        mf = self.mf
        mf.augment(self.source, self.target)
        # The first n1 + n2 edges connect the partitions to the terminals.
        matching = [
            (int(mf.edges[i][0]), mf.edges[i][1] - self.n1)
            for i in range(self.n1 + self.n2, mf.m) if mf.flow[i]
        ]
        return MatchingSuccess(weight=len(matching), edges=matching, success=True)


class MinimumCostBFlow:
    """
    Minimum cost b-flow solver using cost-scaling algorithm.

    Reference:
        yosupo, https://judge.yosupo.jp/submission/32518.

    Solves the minimum cost flow problem with lower and upper bounds on edge capacities
    and supply/demand constraints at vertices (b-flow problem). The b-flow problem finds
    a flow that satisfies all capacity and balance constraints while minimizing total cost.

    Given:
    - A directed graph with n vertices
    - Edges with lower/upper capacity bounds and costs
    - Supply/demand values b[v] for each vertex (excess values)

    Find a flow f that:
    - Satisfies capacity constraints: lower[e] ≤ f[e] ≤ upper[e]
    - Satisfies flow conservation: ∑(out-flow) - ∑(in-flow) = b[v] for each vertex
    - Minimizes total cost: ∑(f[e] * cost[e]) over all edges

    Attributes:
        n: Number of vertices in the flow network
        m: Number of edges added to the network
        edges: List of edge tuples (from, to, lower, upper, cost)
        excess: Supply/demand at each vertex (positive = supply, negative = demand)
        dual: Dual variables (potentials) for vertices
        flow: Current flow values for each edge
        cost: Cost per unit flow for each edge
        maxcost: Maximum absolute cost among all edges
        eps: Current epsilon value for epsilon-optimality

    Examples:
        >>> # Transportation problem: minimize shipping cost
        >>> mcf = MinimumCostBFlow(4)
        >>> # Two factories (0, 1) and two warehouses (2, 3)
        >>> mcf.add_excess(0, 10)  # Factory 0 produces 10 units
        >>> mcf.add_excess(1, 15)  # Factory 1 produces 15 units
        >>> mcf.add_excess(2, -12) # Warehouse 2 needs 12 units
        >>> mcf.add_excess(3, -13) # Warehouse 3 needs 13 units
        >>> # Shipping routes with min/max capacity and cost per unit
        >>> mcf.add_edge(0, 2, 0, 20, 3)  # Factory 0 to Warehouse 2
        >>> mcf.add_edge(0, 3, 0, 20, 5)  # Factory 0 to Warehouse 3
        >>> mcf.add_edge(1, 2, 0, 20, 2)  # Factory 1 to Warehouse 2
        >>> mcf.add_edge(1, 3, 0, 20, 4)  # Factory 1 to Warehouse 3
        >>> result = mcf.solve()
        >>> result.feasible
        True
        >>> result.cost
        86

    Args:
        n: Number of elements, vertices, or rows handled by the structure.

    Complexity Notation:
        n: Number of vertices.
        m: Number of edges added with ``add_edge``.

    Space Complexity:
        O(n + m)
    """
    def __init__(self, n: int) -> None:
        """Initialize a minimum cost b-flow solver.

        Args:
            n: Number of vertices in the flow network (0-indexed)

        Returns:
            None.

        Raises:
            ValueError: If n is negative.

        Time Complexity:
            O(n)
        """
        if n < 0:
            raise ValueError('n must be non-negative')
        self.n = n
        self.m = 0
        self.edges: list[tuple[Node, Node, Capacity, Capacity, Cost]] = []
        self.excess: list[Capacity] = [Capacity(0)] * n
        self.dual: list[Cost] = [Cost(0)] * n
        self.flow: list[Capacity] = []
        self.cost: list[Cost] = []
        self.maxcost = Cost(0)
        self.eps = 0

    def add_edge(self, fr: Node, to: Node, lower: Capacity, upper: Capacity, cost: Cost) -> None:
        """
        Add a directed edge with capacity bounds and cost to the flow network.

        Args:
            fr: Source vertex of the edge (0-indexed)
            to: Target vertex of the edge (0-indexed)
            lower: Lower bound on flow through this edge (can be negative)
            upper: Upper bound on flow through this edge (can be negative)
            cost: Cost per unit of flow through this edge

        Returns:
            None.

        Notes:
            - Both lower and upper bounds can be negative
            - The edge allows flow in range [lower, upper] with cost per unit
            - A self-loop takes its upper bound for a negative cost and its lower bound otherwise.

        Time Complexity:
            O(1)
        """
        self.maxcost = Cost(max(self.maxcost, abs(cost)))
        self.edges.append((fr, to, lower, upper, cost))
        self.m += 1

    def add_excess(self, v: Node, x: Capacity) -> None:
        """
        Add supply/demand to a vertex.

        Args:
            v: Vertex index (0-indexed)
            x: Amount to add to vertex's excess (positive = supply, negative = demand)

        Returns:
            None.

        Notes:
            - Positive excess represents supply (source of flow)
            - Negative excess represents demand (sink of flow)
            - Multiple calls accumulate (add to existing excess)
            - The sum of all excesses must be zero for a feasible solution

        Time Complexity:
            O(1)
        """
        self.excess[v] = Capacity(self.excess[v] + x)

    def solve(self) -> MinimumCostBFlowResult:
        """
        Solve the minimum cost b-flow problem.

        Returns:
            MinimumCostBFlowResult containing:
            - feasible: True if a feasible flow exists, False otherwise
            - cost: Minimum cost of the flow if feasible, 0 otherwise
            - edges: List of all edges with their flow values

        Algorithm:
            1. Apply the lower bounds and use maximum flow for any remaining imbalance.
            2. Refine the flow by cost scaling if a residual edge has negative cost.
            3. Recover integer vertex potentials in O(n) time.

        Notes:
            - Returns infeasible if:
              - Sum of excesses is not zero
              - No flow satisfying all constraints exists
              - Any edge has upper < lower
            - Each call solves from scratch using the currently registered edges
              and excesses. Further edges or excesses may be added between calls.
            - Registered excesses are not changed by solving.
            - On success, every residual edge from u to v with signed cost c
              satisfies `c + dual[u] - dual[v] >= 0`.

        Time Complexity:
            Dominated by feasibility max-flow computation and repeated
            refinement phases.
        """
        self.flow = []
        self.cost = []
        self.dual = [Cost(0)] * self.n
        self.eps = 0
        initial = self._initial_flow()
        if initial is None:
            edges = [
                MinimumCostBFlowEdge(u, v, lo, hi, c, Capacity(0))
                for u, v, lo, hi, c in self.edges
            ]
            return MinimumCostBFlowResult(False, Cost(0), edges)

        flow, active = initial
        if self.maxcost:
            self._optimize(flow, active)
        self.flow = flow
        self.cost = [edge[4] for edge in self.edges]
        total = sum(f * c for f, c in zip(flow, self.cost))
        edges = [
            MinimumCostBFlowEdge(u, v, lo, hi, c, flow[i])
            for i, (u, v, lo, hi, c) in enumerate(self.edges)
        ]
        return MinimumCostBFlowResult(True, Cost(total), edges)

    def _initial_flow(self) -> tuple[list[Capacity], list[int]] | None:
        """Find a feasible flow and the indices of edges still free to change."""
        if sum(self.excess):
            return None
        balance: list[int] = list(self.excess)
        flow = [Capacity(0)] * self.m
        active: list[int] = []
        for i, (u, v, lo, hi, c) in enumerate(self.edges):
            if hi < lo:
                return None
            if not 0 <= u < self.n or not 0 <= v < self.n:
                raise IndexError('edge endpoint must be within [0, n)')
            if u == v:
                flow[i] = hi if c < 0 else lo
                continue
            balance[u] -= lo
            balance[v] += lo
            flow[i] = lo
            if lo < hi:
                active.append(i)

        demand = sum(b for b in balance if b > 0)
        if not demand:
            return flow, active

        source, target = Node(self.n), Node(self.n + 1)
        mf = MaximumFlow(self.n + 2)
        for i in active:
            u, v, lo, hi, _ = self.edges[i]
            mf.add_edge(u, v, Capacity(hi - lo))
        for vertex, b in enumerate(balance):
            if b > 0:
                mf.add_edge(source, Node(vertex), Capacity(b))
            elif b < 0:
                mf.add_edge(Node(vertex), target, Capacity(-b))
        # The required amount can exceed MaximumFlow.flow_inf.
        if mf.augment(source, target, Capacity(demand)) != demand:
            return None
        for k, i in enumerate(active):
            flow[i] = Capacity(flow[i] + mf.flow[k])
        return flow, active

    def _optimize(self, flow: list[Capacity], active: list[int]) -> None:
        """Improve a feasible flow, starting with zero vertex potentials."""
        violation = 0
        for i in active:
            _, _, lo, hi, c = self.edges[i]
            if flow[i] < hi and -c > violation:
                violation = -c
            if flow[i] > lo and c > violation:
                violation = c
        if not violation:
            return

        # Arc e and its reverse e ^ 1 store signed, scaled costs. Only the
        # residual capacities change during the refinement phases.
        scale = self.n + 1
        adj: list[list[int]] = [[] for _ in range(self.n)]
        to: list[Node] = []
        cap: list[int] = []
        cost: list[int] = []
        for i in active:
            u, v, lo, hi, c = self.edges[i]
            e = len(to)
            adj[u].append(e)
            adj[v].append(e + 1)
            to.append(v)
            to.append(u)
            cap.append(hi - flow[i])
            cap.append(flow[i] - lo)
            scaled = c * scale
            cost.append(scaled)
            cost.append(-scaled)

        eps = violation * scale
        while eps > 1:
            eps = self._refine(max(eps >> 2, 1), adj, to, cap, cost)
        self.eps = eps
        self._restore_dual()
        for k, i in enumerate(active):
            flow[i] = Capacity(self.edges[i][3] - cap[2 * k])

    def _refine(
        self, eps: int, adj: list[list[int]], to: list[Node], cap: list[int], cost: list[int],
    ) -> int:
        """Restore feasibility at this epsilon and return the maximum violation."""
        price = self.dual
        excess = [0] * self.n
        # Saturate negative reduced-cost arcs. At most one direction of
        # each pair can have negative reduced cost.
        for e in range(0, len(to), 2):
            u, v = to[e + 1], to[e]
            reduced = cost[e] + price[u] - price[v]
            if reduced < 0:
                f = cap[e]
            elif reduced > 0:
                f = -cap[e + 1]
            else:
                continue
            if f:
                excess[u] -= f
                excess[v] += f
                cap[e] -= f
                cap[e + 1] += f

        queue = deque(i for i, b in enumerate(excess) if b > 0)
        work = [0] * self.n
        while queue:
            vertex = queue.popleft()
            row = adj[vertex]
            p = price[vertex]
            for k in range(work[vertex], len(row)):
                e = row[k]
                v = to[e]
                if cap[e] and cost[e] + p < price[v]:
                    f = min(cap[e], excess[vertex])
                    cap[e] -= f
                    cap[e ^ 1] += f
                    excess[vertex] -= f
                    # Positive excess vertices are already in the queue.
                    if excess[v] <= 0 < excess[v] + f:
                        queue.append(v)
                    excess[v] += f
                    if not excess[vertex]:
                        work[vertex] = k
                        break
            if excess[vertex]:
                # Relabel so that the best residual arc has reduced cost
                # -eps. Earlier arcs can also become admissible, so scan
                # from the start before relabeling this vertex again.
                best = None
                for e in row:
                    if cap[e]:
                        candidate = price[to[e]] - cost[e]
                        if best is None or candidate > best:
                            best = candidate
                assert best is not None
                price[vertex] = Cost(best - eps)
                work[vertex] = 0
                queue.append(vertex)

        violation = 0
        for e in range(0, len(to), 2):
            reduced = cost[e] + price[to[e + 1]] - price[to[e]]
            if cap[e] and -reduced > violation:
                violation = -reduced
            if cap[e + 1] and reduced > violation:
                violation = reduced
        return violation

    def _restore_dual(self) -> None:
        """Round the final scaled potentials to exact integer potentials."""
        # On each residual arc, p[v] <= p[u] + scale * c + 1.
        # With n potentials and n+1 residues, shift an unused residue to
        # scale-1. Then the +1 can never carry into the quotient.
        scale = self.n + 1
        seen = bytearray(scale)
        for p in self.dual:
            seen[p % scale] = 1
        shift = scale - 1 - seen.index(0)
        self.dual = [Cost((p + shift) // scale) for p in self.dual]
