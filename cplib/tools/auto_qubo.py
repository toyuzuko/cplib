"""Solve quadratic unconstrained binary optimization (QUBO) problems from local scores."""

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from operator import index
from typing import Literal

from cplib.graph.treewidth import tree_decomposition
from cplib.optimization.elimination import EliminationResult, variable_elimination
from cplib.optimization.project_selection import minimize_binary_quadratic
from cplib.optimization.quadratic import BinaryQuadraticReduction, reduce_binary_quadratic
from cplib.optimization.sat import MaxSatSolver

_Method = Literal['elimination_dp', 'min_cut', 'treewidth_dp', 'max_sat']


@dataclass(frozen=True)
class BinaryOptimizationResult:
    """Optimal score and original bits, or FAILED when no enabled solver applies.

    Space Complexity:
        O(n)
    """

    status: Literal['PROVEN', 'FAILED']
    value: int | None
    assignment: list[int] | None
    method: _Method | None
    remaining: int
    width: int | None = None
    states: int = 0

    def report(self) -> str:
        """Explain the selected solver or the remaining obstacle."""
        if self.method is None:
            return (f'FAILED remaining={self.remaining} inconsistent flip parity, no decomposition '
                    'within the DP limits and Max-SAT limit exceeded. This does not imply infeasibility.')
        detail = f' width={self.width} states={self.states}' if self.width is not None else ''
        return f'PROVEN method={self.method} remaining={self.remaining} after degree-two elimination{detail}'


def auto_qubo(
    n: int, *, fixed: Mapping[int, int] | None = None,
    unary: Iterable[tuple[int, Callable[[int], int]]] = (),
    pairwise: Iterable[tuple[int, int, Callable[[int, int], int]]] = (),
    objective: Literal['max', 'min'] = 'max', max_width: int = 12,
    max_states: int = 1 << 22, max_sat_variables: int = 16,
) -> BinaryOptimizationResult:
    """Optimize additive integer scores on n bits with optional fixed values.

    Supply (i, score) and (i, j, score) terms on zero-based variables.
    Callbacks must be deterministic. Reversed pairs and repeated terms add.

    First eliminate variables with at most two neighbors. On the remaining
    r bits try a minimum cut with bit flips, then variable elimination on a
    tree decomposition. Limit its width and total bag assignments with
    max_width and max_states. The result records the width found for this
    remainder and the state count when treewidth_dp succeeds.

    If the DP does not fit, try exact weighted Max-SAT for r <= max_sat_variables.
    Set max_states and max_sat_variables to zero to disable both exponential
    steps. FAILED means no enabled solver succeeded within these limits.

    Time Complexity:
        Expected O(n+m) for elimination, then O((r+2)^2 (r+m)) for a cut
        for m terms. On cut failure, decomposition takes expected
        O(m+r (w+1) (w+log(r+1))) for width bound w. The DP takes
        O((r+m) 2^w) expected time, or the Max-SAT fallback takes
        O(2^r (r+m)) bitset operations.

    Space Complexity:
        O(n+m+r w+max_states) for the DP or O(n+m) plus O(r (r+m)) bits for Max-SAT.

    Examples:
        >>> auto_qubo(2, fixed={0: 1}, pairwise=[(0, 1, lambda x, y: x != y)]).assignment
        [1, 0]
    """

    def _treewidth_dp(model: BinaryQuadraticReduction, max_width: int, max_states: int) -> EliminationResult | None:
        n = len(model.linear)
        # Every surviving vertex has at least three neighbors. Decompose first
        # so a wide core never needs a copy of all the local score tables.
        if max_width < 3 or 2*n > max_states:
            return None
        edges = ((i, j) for i, j, _ in model.quadratic)
        tree = tree_decomposition(n, edges, max_width=max_width)
        if tree is None:
            return None

        def factors() -> Iterable[tuple[tuple[int, ...], tuple[int, ...]]]:
            for i, a in enumerate(model.linear):
                if a:
                    yield (i,), (0, a)
            for i, j, w in model.quadratic:
                yield (i, j), (0, 0, 0, w)

        return variable_elimination([2]*n, factors(), decomposition=tree,
                                    max_width=max_width, max_states=max_states)

    def _max_sat(model: BinaryQuadraticReduction) -> tuple[int, list[int]]:
        solver = MaxSatSolver(len(model.linear))
        linear = model.linear.copy()
        offset = 0
        for i, j, w in model.quadratic:
            # A positive cost penalizes (1,1). For w < 0, rewrite
            # w*x*y as w*x + (-w)*x*(1-y), penalizing (1,0) instead.
            if w < 0:
                linear[i] += w
            solver.add_soft_clause([(i, False), (j, w < 0)], abs(w))
            offset += abs(w)
        for i, a in enumerate(linear):
            if a:
                solver.add_soft_clause([(i, a < 0)], abs(a))
                offset += max(0, a)
        result = solver.solve()
        assert result.value is not None and result.assignment is not None
        return offset - result.value, list(map(int, result.assignment))

    if min(max_width, max_states, max_sat_variables) < 0:
        raise ValueError('negative solver limit')
    if n < 0 or objective not in ('min', 'max'):
        raise ValueError('expected n >= 0 and objective min or max')
    sign = -1 if objective == 'max' else 1
    pins = {} if fixed is None else {index(i): index(x) for i, x in fixed.items()}

    def check(i: int) -> None:
        if not 0 <= i < n:
            raise IndexError('variable outside [0,n)')

    for i, bit in pins.items():
        check(i)
        if bit not in (0, 1):
            raise ValueError('expected fixed bits')
    linear = [0] * n
    quadratic: list[tuple[int, int, int]] = []
    constant = 0

    def add(i: int, a: int, b: int) -> None:
        nonlocal constant
        constant += sign * index(a)
        linear[i] += sign * (index(b) - index(a))

    for i, f in unary:
        check(i)
        if i in pins:
            constant += sign * index(f(pins[i]))
        else:
            add(i, f(0), f(1))
    for i, j, score in pairwise:
        check(i)
        check(j)
        if i in pins and j in pins:
            constant += sign * index(score(pins[i], pins[j]))
        elif i in pins:
            add(j, score(pins[i], 0), score(pins[i], 1))
        elif j in pins:
            add(i, score(0, pins[j]), score(1, pins[j]))
        elif i == j:
            add(i, score(0, 0), score(1, 1))
        else:
            a, b = index(score(0, 0)), index(score(0, 1))
            c, d = index(score(1, 0)), index(score(1, 1))
            add(i, a, c)
            linear[j] += sign * (b - a)
            quadratic.append((i, j, sign * (a + d - b - c)))
    model = reduce_binary_quadratic(linear, quadratic)
    remaining = len(model.variables)
    method: _Method
    width, states = None, 0
    if not remaining:
        cost, assignment = 0, []
        method = 'elimination_dp'
    else:
        cut = minimize_binary_quadratic(model.linear, model.quadratic)
        if cut is not None:
            cost, assignment = cut
            method = 'min_cut'
        elif (dp := _treewidth_dp(model, max_width, max_states)) is not None:
            cost, assignment = dp.value, dp.assignment
            width, states = dp.decomposition.width, dp.states
            method = 'treewidth_dp'
        elif remaining <= max_sat_variables:
            cost, assignment = _max_sat(model)
            method = 'max_sat'
        else:
            return BinaryOptimizationResult('FAILED', None, None, None, remaining)
    bits = model.restore(assignment)
    for i, bit in pins.items():
        bits[i] = bit
    value = sign * (constant + model.constant + cost)
    return BinaryOptimizationResult('PROVEN', value, bits, method, remaining, width, states)
