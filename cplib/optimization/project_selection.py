"""Project selection by a minimum s-t cut."""

from collections.abc import Iterable, Sequence
from operator import index
from typing import NamedTuple

from cplib.datastructure.dsu import DSUWithPotential
from cplib.graph.base import Capacity, Node
from cplib.graph.flow import MaximumFlow, MaximumFlowResult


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
        return ProjectSelectionResult(total_profit - flow.flow, _source_side(flow, n, source))


def _source_side(flow: MaximumFlowResult, n: int, source: Node) -> list[bool]:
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
    return reachable[:n]


class BinarySubmodularResult(NamedTuple):
    '''Minimum cost and one attaining assignment of bits.

    Attributes:
        cost: Minimum total cost (possibly negative).
        assignment: Bits (0 or 1) in variable-index order. Ties are unspecified.

    Space Complexity:
        O(n)
    '''
    cost: int
    assignment: list[int]


class BinarySubmodularMinimizer:
    '''Minimize a sum of finite signed integer costs over binary variables.

    Unary costs are unrestricted. Each pairwise table on distinct variables
    must satisfy ``c00 + c11 <= c01 + c10`` in the chosen bit labeling.
    If the condition fails, a problem-specific relabeling may help; this
    class does not search for one. Terms on the same variables are additive.
    For hard implications and integer profits, see ``ProjectSelection``.

    Args:
        n: Number of binary variables, indexed from zero.

    Space Complexity:
        O(n + m), where m is the number of pairwise terms.

    Examples:
        >>> solver = BinarySubmodularMinimizer(2)
        >>> solver.add_unary(Node(0), 0, -4)
        >>> solver.add_unary(Node(1), 0, 2)
        >>> solver.add_pairwise(Node(0), Node(1), 0, 0, 5, 0)
        >>> solver.solve()
        BinarySubmodularResult(cost=-2, assignment=[1, 1])
    '''

    def __init__(self, n: int) -> None:
        '''Create a model with no cost terms.

        Args:
            n: Number of variables.

        Raises:
            ValueError: If n is negative.

        Time Complexity:
            O(n)
        '''
        if n < 0:
            raise ValueError('n must be non-negative')
        self._linear = [0] * n
        self._constant = 0
        self._edges: list[tuple[Node, Node, Capacity]] = []

    def _check_index(self, v: Node) -> None:
        if not 0 <= v < len(self._linear):
            raise IndexError('variable index must be within [0, n)')

    def add_unary(self, v: Node, c0: int, c1: int) -> None:
        '''Add a cost depending on one bit.

        Args:
            v: Variable index.
            c0: Cost for bit zero.
            c1: Cost for bit one.

        Raises:
            IndexError: If v is outside the variable range.

        Time Complexity:
            O(1)
        '''
        self._check_index(v)
        self._constant += c0
        self._linear[v] += c1 - c0

    def add_pairwise(
        self, u: Node, v: Node, c00: int, c01: int, c10: int, c11: int,
    ) -> None:
        '''Add a submodular cost table in (u, v) order.

        Args:
            u: Index of the first variable (row).
            v: Index of the second variable (column).
            c00: Cost for bits (0, 0).
            c01: Cost for bits (0, 1).
            c10: Cost for bits (1, 0).
            c11: Cost for bits (1, 1).

        Raises:
            IndexError: If either variable is outside the variable range.
            ValueError: If distinct variables have c00 + c11 > c01 + c10.

        Notes:
            If u equals v, only c00 and c11 can occur, so the term is unary
            and the unused off-diagonal entries are ignored.

        Time Complexity:
            O(1) amortized.
        '''
        self._check_index(u)
        self._check_index(v)
        if u == v:
            self.add_unary(u, c00, c11)
            return
        capacity = c01 + c10 - c00 - c11
        if capacity < 0:
            raise ValueError('pairwise term must satisfy c00 + c11 <= c01 + c10')
        # c00 + (c10 - c00)*x + (c11 - c10)*y + capacity*[x == 0 and y == 1].
        self._constant += c00
        self._linear[u] += c10 - c00
        self._linear[v] += c11 - c10
        if capacity:
            self._edges.append((u, v, Capacity(capacity)))

    def solve(self) -> BinarySubmodularResult:
        '''Return a minimum cost and an attaining bit assignment.

        Returns:
            Minimum total cost and the assignment in index order.

        Notes:
            Each solve builds a fresh network. Adding terms and solving again
            is supported, and previously returned assignments are independent.
            Integer costs are unbounded; no fixed infinity is used.

        Time Complexity:
            O((n + 2)**2 * (n + m) + n), using Dinic maximum flow.
        '''
        n = len(self._linear)
        source, sink = Node(n), Node(n + 1)
        network = MaximumFlow(n + 2)
        for u, v, cap in self._edges:
            network.add_edge(u, v, cap)
        offset = self._constant
        source_capacity = 0
        for v, d in enumerate(self._linear):
            if d > 0:
                network.add_edge(source, Node(v), Capacity(d))
                source_capacity += d
            elif d < 0:
                network.add_edge(Node(v), sink, Capacity(-d))
                offset += d
        result = network.solve(source, sink, Capacity(source_capacity))

        assignment = [int(not reachable) for reachable in _source_side(result, n, source)]
        return BinarySubmodularResult(offset + result.flow, assignment)


def minimize_binary_quadratic(
    linear: Sequence[int], quadratic: Iterable[tuple[int, int, int]],
) -> BinarySubmodularResult | None:
    """Minimize linear terms plus w*x[i]*x[j] for each triple (i,j,w) by bit flips and a cut.

    Return None if no relabeling makes all combined terms submodular.
    This says nothing about feasibility. Bits use the original labels.

    Time Complexity:
        O((n+2)^2 (n+m)) for n bits and m terms.

    Space Complexity:
        O(n+m)

    Examples:
        >>> minimize_binary_quadratic([-2, -2], [(0, 1, 4)]).cost
        -2
    """
    n = len(linear)
    weights: dict[tuple[int, int], int] = {}
    for i, j, w in quadratic:
        if not (0 <= i < n and 0 <= j < n):
            raise IndexError('variable outside [0,n)')
        key = (i, j) if i <= j else (j, i)
        weights[key] = weights.get(key, 0) + index(w)
    parity = DSUWithPotential[int](n, lambda x, y: x ^ y, lambda x: x, 0)
    for (i, j), w in weights.items():
        if i != j and w:
            # Flipping exactly one endpoint changes the sign of w.
            try:
                parity.merge(i, j, int(w > 0))
            except ValueError:
                return None
    flip = [parity.diff(i, parity.leader(i)) for i in range(n)]
    solver = BinarySubmodularMinimizer(n)
    for i, a in enumerate(linear):
        solver.add_unary(Node(i), index(a) * flip[i], index(a) * (1 - flip[i]))
    for (i, j), w in weights.items():
        if w:
            costs = [0] * 4
            costs[3 ^ (2 * flip[i] + flip[j])] = w
            solver.add_pairwise(Node(i), Node(j), *costs)
    cost, bits = solver.solve()
    return BinarySubmodularResult(cost, [x ^ f for x, f in zip(bits, flip)])
