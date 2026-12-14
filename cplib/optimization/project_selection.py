"""Project selection by a minimum s-t cut."""

from operator import index
from typing import NamedTuple

from cplib.graph.base import Capacity, Node
from cplib.graph.flow import MaximumFlow


class ProjectSelectionResult(NamedTuple):
    """Maximum net profit and a Boolean selection indexed by project ID.

    Space Complexity:
        O(n) for n projects.

    Examples:
        >>> model = ProjectSelection(2)
        >>> model.add_profit(0, 8)
        >>> model.add_profit(1, -3)
        >>> model.imply(0, 1)
        >>> result = model.solve()
        >>> result.value, result.selected
        (5, [True, True])
    """
    value: int
    selected: list[bool]


class ProjectSelection:
    """Maximize signed project profits subject to prerequisites and disagreement costs.

    Project IDs run from 0 through n-1. Terms are additive and the empty
    selection is feasible. Each solve starts a fresh flow computation, so
    more terms can be added between calls.

    Space Complexity:
        O(n + m) for n projects and m pairwise terms.

    Examples:
        >>> model = ProjectSelection(3)
        >>> model.add_profit(0, 10)
        >>> model.add_profit(1, -4)
        >>> model.add_profit(2, -3)
        >>> model.imply(0, 1)
        >>> model.add_disagreement_cost(0, 2, 2)
        >>> model.solve()
        ProjectSelectionResult(value=4, selected=[True, True, False])
    """

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError('number of projects must be nonnegative')
        self._profits = [0] * n
        self._implications: list[tuple[int, int]] = []
        self._disagreements: list[tuple[int, int, int]] = []

    def _check_project(self, i: int) -> None:
        if not 0 <= i < len(self._profits):
            raise IndexError(i)

    def add_profit(self, i: int, value: int) -> None:
        """Add value to the objective when i is selected. Negative values are costs."""
        self._check_project(i)
        self._profits[i] += index(value)

    def imply(self, i: int, j: int) -> None:
        """Require project j whenever project i is selected."""
        self._check_project(i)
        self._check_project(j)
        if i != j:
            self._implications.append((i, j))

    def add_disagreement_cost(self, i: int, j: int, cost: int) -> None:
        """Charge a nonnegative cost whenever exactly one of i and j is selected."""
        self._check_project(i)
        self._check_project(j)
        cost = index(cost)
        if cost < 0:
            raise ValueError('disagreement cost must be nonnegative')
        if i != j and cost:
            self._disagreements.append((i, j, cost))

    def solve(self) -> ProjectSelectionResult:
        """Return the optimal profit and the inclusion-minimal optimal selection.

        Time Complexity:
            O(V^2 E + V) using Dinic, where V = n+2 and E is the number
            of network edges. Restoring the selection takes O(V + E).
        """
        n = len(self._profits)
        source, sink = Node(n), Node(n + 1)
        network = MaximumFlow(n + 2)
        total_profit = 0
        for i, profit in enumerate(self._profits):
            if profit > 0:
                network.add_edge(source, Node(i), Capacity(profit))
                total_profit += profit
            elif profit < 0:
                network.add_edge(Node(i), sink, Capacity(-profit))

        # Selecting nothing cuts exactly total_profit. No minimum cut can
        # therefore sever an implication, even with arbitrary-size integers.
        for i, j in self._implications:
            network.add_edge(Node(i), Node(j), Capacity(total_profit + 1))
        for i, j, cost in self._disagreements:
            network.add_edge(Node(i), Node(j), Capacity(cost))
            network.add_edge(Node(j), Node(i), Capacity(cost))

        flow = network.solve(source, sink, Capacity(total_profit))
        residual: list[list[int]] = [[] for _ in range(n + 2)]
        for u, v, capacity, sent in flow.edges:
            if sent < capacity:
                residual[u].append(v)
            if sent:
                residual[v].append(u)
        # Source-reachable vertices belong to the source side of every min cut.
        reachable = [False] * (n + 2)
        reachable[source] = True
        stack: list[int] = [source]
        while stack:
            u = stack.pop()
            for v in residual[u]:
                if not reachable[v]:
                    reachable[v] = True
                    stack.append(v)
        return ProjectSelectionResult(total_profit - flow.flow, reachable[:n])
