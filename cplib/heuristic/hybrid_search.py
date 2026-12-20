"""Construct a solution and refine it under a shared deadline."""

from __future__ import annotations

import math
from collections.abc import Callable

from cplib.heuristic.neighborhood import Move, Neighborhood
from cplib.heuristic.search import AnnealingRng, NeighborhoodSelector, SearchStats
from cplib.heuristic.simulated_annealing import Annealer, AnnealingResult, HillClimbing
from cplib.heuristic.time_manager import TimeManager
from cplib.tools.type import StateT


def hybrid_search(
    construct: Callable[[TimeManager | None], Neighborhood[StateT]],
    solver: Annealer | HillClimbing,
    generate_move: Callable[[StateT, AnnealingRng], Move[StateT]] | NeighborhoodSelector[StateT],
    iterations: int | None = None,
    *,
    copy_state: Callable[[StateT], StateT],
    timer: TimeManager | None = None,
    construction_ratio: float = 0.3,
    reserve: float = 0.0,
    check_interval: int = 1,
    stats: SearchStats | None = None,
) -> AnnealingResult[StateT]:
    """Build a complete solution, then improve it with reversible moves.

    Construction runs once, even with an expired deadline. Complete any
    partial path and compute its true objective before returning it. Local
    search starts a fresh schedule using all remaining time except reserve.
    Each phase must check its timer. A layer or batch can overrun the limit.

    Args:
        construct: Take a phase timer or None and return a feasible state and score.
        solver: Local search rule with the desired optimization direction.
        generate_move: A proposal function or a weighted neighborhood selector.
        iterations: Positive local attempt limit. Required without a finite timer.
        copy_state: Create an independent snapshot of the solution.
        timer: Optional shared wall-clock budget.
        construction_ratio: Fraction of usable time for construction, from zero to one.
        reserve: Seconds set aside for final processing and output.
        check_interval: Positive number of local moves between clock checks.
        stats: Optional counters for the local search only.

    Returns:
        Local search result including the initial solution among the candidates.
        With no time for moves, the initial solution wins.

    Raises:
        ValueError: If the budget is invalid or a score or delta is non-finite.

    Time Complexity:
        O(1) plus construction and run_moves.

    Space Complexity:
        O(1) besides the two search phases and solution snapshots.

    Examples:
        >>> from cplib.heuristic import BeamSearch
        >>> class Add:
        ...     def apply(self, state):
        ...         state[0] += 1
        ...     def revert(self, state):
        ...         state[0] -= 1
        ...     def score_delta(self):
        ...         return 1
        >>> def build(phase):
        ...     beam = BeamSearch(lambda x: (x + 1, x + 2), float, 2)
        ...     result = beam.search([0], 3, return_last=True, timer=phase)
        ...     return Neighborhood([result.best_state], result.best_score)
        >>> result = hybrid_search(build, HillClimbing(), lambda s, r: Add(), 4, copy_state=list.copy)
        >>> result.best_state, result.iterations
        ([10], 4)
    """
    timed = timer is not None and math.isfinite(timer.timeout_seconds)
    if iterations is None and not timed:
        raise ValueError('supply iterations or a finite timer')
    if (iterations is not None and iterations <= 0) or check_interval <= 0:
        raise ValueError('iterations and check_interval must be positive')
    if not 0 <= construction_ratio <= 1 or not math.isfinite(reserve) or reserve < 0:
        raise ValueError('expected construction_ratio in [0, 1] and a finite nonnegative reserve')

    budget = phase = None
    if timer is not None and timed:
        now = timer.clock()
        usable = max(0.0, timer.timeout_seconds - (now - timer.start_time) - reserve)
        budget = TimeManager(usable, start_time=now, clock=timer.clock)
        phase = TimeManager(usable * construction_ratio, start_time=now, clock=timer.clock)
    current = construct(phase)
    local = None if budget is None else budget.subtimer(math.inf)
    return solver.run_moves(
        current, generate_move, iterations, copy_state=copy_state, timer=local,
        check_interval=check_interval, stats=stats,
    )
