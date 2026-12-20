"""Exact variable elimination for binary quadratic objectives."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from operator import index


@dataclass(frozen=True)
class BinaryQuadraticReduction:
    """A reduced objective and the decisions needed to recover the original bits.

    The minimum equals constant plus the minimum on the remaining variables.
    Linear and quadratic terms use compact indices into variables.

    Space Complexity:
        O(n+m) for n variables and m pairwise terms.
    """

    constant: int
    variables: list[int]
    linear: list[int]
    quadratic: list[tuple[int, int, int]]
    _steps: list[tuple[int, int, int, int, int, int]]

    def restore(self, assignment: Sequence[int]) -> list[int]:
        """Extend remaining bits to an optimal completion in O(n) time."""
        if len(assignment) != len(self.variables):
            raise ValueError('expected one bit per remaining variable')
        bits = [0] * (len(self.variables) + len(self._steps))
        for i, x in zip(self.variables, assignment):
            bit = index(x)
            if bit not in (0, 1):
                raise ValueError('expected binary assignment')
            bits[i] = bit
        for v, a, i, w, j, z in reversed(self._steps):
            bits[v] = int(a + w*bits[i] + z*bits[j] < 0)
        return bits


def reduce_binary_quadratic(
    linear: Sequence[int], quadratic: Iterable[tuple[int, int, int]],
) -> BinaryQuadraticReduction:
    """Minimize out bits with at most two neighbors in a binary quadratic cost.

    Each triple (i,j,w) adds w*x[i]*x[j]. Combine repeated pairs and treat
    diagonal terms as linear. Elimination solves forests and cycles completely.
    For a nonempty remainder, solve the smaller objective before calling restore.

    Time Complexity:
        O(n+m) expected for n variables and m pairwise terms.

    Space Complexity:
        O(n+m).

    Examples:
        >>> r = reduce_binary_quadratic([-2, -2, -2], [(0, 1, 2), (1, 2, 2), (2, 0, 2)])
        >>> r.constant, r.variables
        (-2, [])
        >>> sum(r.restore([])) in (1, 2)
        True
    """
    costs = list(map(index, linear))
    n = len(costs)
    graph: list[dict[int, int]] = [{} for _ in range(n)]

    def add_edge(i: int, j: int, w: int) -> None:
        if not w:
            return
        weight = graph[i].get(j, 0) + w
        if weight:
            graph[i][j] = graph[j][i] = weight
        else:
            del graph[i][j]
            del graph[j][i]

    for i, j, w in quadratic:
        if not (0 <= i < n and 0 <= j < n):
            raise IndexError('variable outside [0,n)')
        if i == j:
            costs[i] += index(w)
        else:
            add_edge(i, j, index(w))

    # Removing v can only decrease its neighbors' degrees. A new edge
    # between them replaces at most the one they just lost.
    pending = [i for i, row in enumerate(graph) if len(row) <= 2]
    constant = 0
    steps: list[tuple[int, int, int, int, int, int]] = []
    while pending:
        v = pending.pop()
        row = graph[v]
        a = costs[v]
        i, w = row.popitem() if row else (v, 0)
        j, z = row.popitem() if row else (v, 0)
        steps.append((v, a, i, w, j, z))
        # For fixed neighbors the optimum contribution is min(0, a+w*x_i+z*x_j).
        # Expand this four-entry table into constant, linear and quadratic terms.
        f00 = min(0, a)
        constant += f00
        if not w:
            continue
        f10 = min(0, a+w)
        costs[i] += f10 - f00
        di = len(graph[i])
        del graph[i][v]
        if z:
            f01 = min(0, a+z)
            costs[j] += f01 - f00
            dj = len(graph[j])
            del graph[j][v]
            add_edge(i, j, min(0, a+w+z) - f01 - f10 + f00)
            if dj > 2 and len(graph[j]) <= 2:
                pending.append(j)
        if di > 2 and len(graph[i]) <= 2:
            pending.append(i)

    variables = [i for i, row in enumerate(graph) if row]
    ids = {v: i for i, v in enumerate(variables)}
    pairs = [(ids[i], ids[j], w) for i in variables for j, w in graph[i].items() if i < j]
    return BinaryQuadraticReduction(constant, variables, [costs[i] for i in variables], pairs, steps)
