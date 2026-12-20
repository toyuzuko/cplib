"""Repeat independent local searches within one shared budget."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Generic

from cplib.heuristic.simulated_annealing import AnnealingResult
from cplib.heuristic.time_manager import TimeManager
from cplib.tools.type import StateT


@dataclass(frozen=True)
class MultiStartResult(Generic[StateT]):
    """Best solution and totals from completed starts.

    Attributes:
        best_state: Best solution across all starts.
        best_score: Score of ``best_state``.
        best_seed: Seed of the first run attaining the best score.
        scores: Best score of each completed run in seed order.
        iterations: Total proposals across all starts.
        accepted_moves: Total accepted proposals across all starts.

    Space Complexity:
        O(R) for R completed starts, excluding the solution.
    """

    best_state: StateT
    best_score: float
    best_seed: int
    scores: tuple[float, ...]
    iterations: int
    accepted_moves: int


class MultiStart:
    """Split a total budget among independent local searches.

    Runs use consecutive seeds and, when timed, a fresh timer per start.
    Create a new initial solution and random generator inside the callback.

    Space Complexity:
        O(1)

    Examples:
        >>> from cplib.heuristic import AnnealingSchedule, SimulatedAnnealing
        >>> def solve(seed, iterations, timer):
        ...     solver = SimulatedAnnealing(float, lambda x, r: x+1, AnnealingSchedule(2, 1))
        ...     return solver.run(seed, iterations, timer=timer)
        >>> result = MultiStart(3, seed=10).run(solve, iterations=8)
        >>> result.scores, result.best_seed
        ((13.0, 14.0, 14.0), 11)
    """

    def __init__(self, starts: int, *, seed: int = 0, maximize: bool = True) -> None:
        """Configure the number and order of starts.

        Args:
            starts: Maximum number of independent runs.
            seed: First solver seed.
            maximize: Whether larger scores are preferred.

        Raises:
            ValueError: If starts is not positive.

        Time Complexity:
            O(1)
        """
        if starts <= 0:
            raise ValueError('starts must be positive')
        self.starts = starts
        self.seed = seed
        self.maximize = maximize

    def run(
        self,
        search: Callable[[int, int | None, TimeManager | None], AnnealingResult[StateT]],
        iterations: int | None = None,
        *,
        timer: TimeManager | None = None,
        copy_state: Callable[[StateT], StateT] | None = None,
    ) -> MultiStartResult[StateT] | None:
        """Run the searches sequentially and keep the first winner on ties.

        Divide iterations evenly, assigning the remainder to earlier runs.
        Each start gets an equal share of the time still available. The
        callback must respect both limits. A time overrun can skip later runs.

        Args:
            search: Callback taking a seed, an iteration cap and a phase timer.
                Pass the last two arguments to run or run_moves.
            iterations: Positive total attempt limit across all starts.
                Required without a finite timer.
            timer: Optional shared wall-clock budget.
            copy_state: Copy each winning solution if the callback reuses mutable storage.

        Returns:
            Combined result, or None if the deadline passed before the first start.

        Raises:
            ValueError: If the budget is invalid or a best score is non-finite.

        Time Complexity:
            O(R) plus callback and copy costs for R starts.

        Space Complexity:
            O(R) besides the solutions and callback storage.
        """
        timed = timer is not None and math.isfinite(timer.timeout_seconds)
        if iterations is None:
            if not timed:
                raise ValueError('supply iterations or a finite timer')
            runs = self.starts
            base = extra = 0
        else:
            if iterations <= 0:
                raise ValueError('iterations must be positive')
            runs = min(iterations, self.starts)
            base, extra = divmod(iterations, runs)

        scores: list[float] = []
        winner: tuple[StateT, float, int] | None = None
        attempts = accepted = 0
        for i in range(runs):
            phase = None
            if timer is not None and timed:
                now = timer.clock()
                remaining = timer.timeout_seconds - (now - timer.start_time)
                if remaining <= 0:
                    break
                phase = TimeManager(remaining / (runs - i), start_time=now, clock=timer.clock)
            limit = None if iterations is None else base + (i < extra)
            seed = self.seed + i
            result = search(seed, limit, phase)
            score = result.best_score
            if not math.isfinite(score):
                raise ValueError('best score must be finite')
            scores.append(score)
            attempts += result.iterations
            accepted += result.accepted_moves
            if winner is None or (score > winner[1] if self.maximize else score < winner[1]):
                state = result.best_state if copy_state is None else copy_state(result.best_state)
                winner = state, score, seed
        if winner is None:
            return None
        return MultiStartResult(*winner, tuple(scores), attempts, accepted)
