"""Simulated annealing and hill climbing for complete solutions.

SimulatedAnnealing scores independently generated candidates. Annealer
and HillClimbing accept reversible moves on a mutable Neighborhood.
Both support custom loops through accept() and automated runs through
run_moves().

Examples:
    >>> import random
    >>> from cplib.heuristic.simulated_annealing import (
    ...     AnnealingSchedule,
    ...     SimulatedAnnealing,
    ... )
    >>> solver = SimulatedAnnealing[int](
    ...     evaluate=lambda x: -float((x - 7) ** 2),
    ...     generate_neighbor=lambda x, rng: min(10, max(0, x + rng.choice((-1, 1)))),
    ...     schedule=AnnealingSchedule(start_temp=5.0, end_temp=0.1),
    ...     rng=random.Random(0),
    ... )
    >>> result = solver.run(initial_state=0, iterations=200)
    >>> result.best_state
    7
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from itertools import repeat
from sys import float_info
from typing import Generic

from cplib.heuristic.neighborhood import Move, Neighborhood
from cplib.heuristic.search import AnnealingRng as AnnealingRng, NeighborhoodSelector, SearchStats
from cplib.heuristic.time_manager import TimeManager
from cplib.tools.type import StateT

@dataclass(frozen=True)
class AnnealingSchedule:
    """
    Cooling schedule for simulated annealing.

    Uses exponential interpolation between the start and end temperatures.

    Attributes:
        start_temp: Temperature at progress zero.
        end_temp: Temperature at progress one.

    Examples:
        >>> schedule = AnnealingSchedule(start_temp=10.0, end_temp=0.1)
        >>> round(schedule.temperature(0.0), 1)
        10.0
        >>> round(schedule.temperature(1.0), 1)
        0.1

    Raises:
        ValueError: If either temperature is non-positive or non-finite.

    Space Complexity:
        O(1)
    """

    start_temp: float
    end_temp: float

    def __post_init__(self) -> None:
        if not (math.isfinite(self.start_temp) and math.isfinite(self.end_temp)) or self.start_temp <= 0.0 or self.end_temp <= 0.0:
            raise ValueError('temperatures must be finite and positive')

    def temperature(self, progress: float) -> float:
        """
        Return the temperature at a normalized progress value in [0, 1].

        Args:
            progress: Search progress. Values outside [0, 1] are clamped.

        Returns:
            Finite positive temperature at the specified progress. The
            endpoints return the configured temperatures exactly.

        Raises:
            ValueError: If progress is NaN. Infinities are clamped.

        Time Complexity:
            - ``O(1)``

        Space Complexity:
            - ``O(1)``
        """
        if math.isnan(progress):
            raise ValueError('progress must not be NaN')
        if progress <= 0.0 or self.start_temp == self.end_temp:
            return self.start_temp
        if progress >= 1.0:
            return self.end_temp
        if self.start_temp > self.end_temp:
            upper, lower, exponent = self.start_temp, self.end_temp, progress
        else:
            upper, lower, exponent = self.end_temp, self.start_temp, 1.0 - progress
        ratio = lower / upper
        if ratio >= float_info.min:
            # Scale down the larger endpoint so intermediate rounding cannot
            # overflow even when it is the largest representable float.
            return max(lower, upper * (ratio ** exponent))
        # A ratio may underflow or lose precision before interpolation even
        # though both temperatures and every interpolated value are finite.
        temperature = math.exp((1.0 - progress) * math.log(self.start_temp) + progress * math.log(self.end_temp))
        return min(max(temperature, lower), upper)


@dataclass(frozen=True)
class AnnealingResult(Generic[StateT]):
    """
    Result of a simulated annealing run.

    Attributes:
        best_state: Best state found during the run.
        best_score: Score of ``best_state``.
        current_state: State at the end of the run.
        current_score: Score of ``current_state``.
        accepted_moves: Number of accepted neighbor transitions.
        iterations: Number of attempted transitions.

    The best state and the final state may differ because the annealer can
    accept worsening moves temporarily.

    Space Complexity:
        O(1)

    Examples:
        >>> solver = SimulatedAnnealing(float, lambda x, rng: x + 1, AnnealingSchedule(2, 1))
        >>> result = solver.run(initial_state=0, iterations=3)
        >>> result.best_state, result.accepted_moves
        (3, 3)
    """

    best_state: StateT
    best_score: float
    current_state: StateT
    current_score: float
    accepted_moves: int
    iterations: int


def _progress(iterations: int | None, timer: TimeManager | None, check_interval: int) -> Iterator[float]:
    """Read the clock once per batch, or use the original iteration schedule."""

    def timed_progress(iterations: int | None, timer: TimeManager, check_interval: int) -> Iterator[float]:
        step = 0
        while iterations is None or step < iterations:
            progress = timer.progress()
            if progress >= 1.0:
                return
            batch = check_interval if iterations is None else min(check_interval, iterations - step)
            yield from repeat(progress, batch)
            step += batch

    if iterations is not None and iterations <= 0:
        raise ValueError('iterations must be positive')
    if check_interval <= 0:
        raise ValueError('check_interval must be positive')
    if timer is None or timer.timeout_seconds == math.inf:
        if iterations is None:
            raise ValueError('supply iterations or a finite timer')
        denominator = max(1, iterations - 1)
        return (step / denominator for step in range(iterations))
    return timed_progress(iterations, timer, check_interval)


def _accept(gain: float, temperature: float, rng: AnnealingRng) -> bool:
    return gain >= 0.0 or rng.random() < math.exp(gain / temperature)


class _MoveSearch:
    """Shared loop for acceptance rules operating on reversible moves."""

    maximize: bool
    rng: AnnealingRng

    def accept(self, delta: float, progress: float) -> bool:
        raise NotImplementedError

    def run_moves(
        self,
        current: Neighborhood[StateT],
        generate_move: Callable[[StateT, AnnealingRng], Move[StateT]] | NeighborhoodSelector[StateT],
        iterations: int | None = None,
        *,
        copy_state: Callable[[StateT], StateT],
        timer: TimeManager | None = None,
        check_interval: int = 1,
        stats: SearchStats | None = None,
    ) -> AnnealingResult[StateT]:
        """Search in place with reversible moves and incremental scoring.

        Save a copy only at the start and on strict improvements. Rejected
        moves restore the exact previous score. A finite timer controls
        progress, with iterations as an optional cap.

        Args:
            current: Mutable state and initial score. Updated in place.
            generate_move: A proposal function or a weighted neighborhood selector.
            iterations: Positive attempt limit. Required without a finite timer.
            copy_state: Create an independent snapshot of the solution.
            timer: Optional clock budget. An expired timer allows zero attempts.
            check_interval: Positive number of moves between clock checks.
                One batch can run past the deadline.
            stats: Optional counters that accumulate across calls.

        Returns:
            Best snapshot and final state. The final state aliases current.state.

        Raises:
            ValueError: If the budget is invalid or a score or delta is non-finite.

        Time Complexity:
            O(I * C_move + (1 + B) * C_copy) for I attempts and B improvements.
            Include selection and adaptation costs in C_move.

        Space Complexity:
            O(size of state) besides user-managed callback state.
        """
        steps = _progress(iterations, timer, check_interval)
        if not math.isfinite(current.score):
            raise ValueError('initial score must be finite')
        best_state = copy_state(current.state)
        best_score = current.score
        attempted = accepted = 0
        for progress in steps:
            if callable(generate_move):
                name = None
                move = generate_move(current.state, self.rng)
            else:
                name, move = generate_move.propose(current.state, self.rng)
            previous = current.score
            delta = current.apply_delta(move)
            if not math.isfinite(current.score):
                current.revert(move, previous_score=previous)
                raise ValueError('score must be finite')
            attempted += 1
            accept = self.accept(delta, progress)
            new_best = accept and (current.score > best_score if self.maximize else current.score < best_score)
            if stats is not None:
                stats.record(delta, accept, maximize=self.maximize, name=name, new_best=new_best)
            if not callable(generate_move):
                assert name is not None
                generate_move.observe(name, accept and (delta > 0 if self.maximize else delta < 0))
            if not accept:
                current.revert(move, previous_score=previous)
                continue
            accepted += 1
            if new_best:
                best_state = copy_state(current.state)
                best_score = current.score
        return AnnealingResult(best_state, best_score, current.state, current.score, accepted, attempted)


class Annealer(_MoveSearch):
    """Accept or reject individual moves in a custom annealing loop.

    Pass the raw score change for either direction. Only worsening moves draw
    a random number. Use the same RNG for proposals to reproduce a run.

    Space Complexity:
        O(1)

    Examples:
        >>> from cplib.heuristic.random import SplitMix64
        >>> annealer = Annealer(10.0, 0.1, maximize=False, rng=SplitMix64(0))
        >>> annealer.accept(-5.0, 0.5)
        True
    """

    def __init__(
        self,
        start_temp: float,
        end_temp: float,
        *,
        maximize: bool = True,
        rng: AnnealingRng | None = None,
    ) -> None:
        """Configure exponential cooling and the direction of improvement.

        Args:
            start_temp: Temperature at progress zero.
            end_temp: Temperature at progress one.
            maximize: Whether larger scores are preferred.
            rng: Random generator; defaults to a new random.Random instance.

        Raises:
            ValueError: If either temperature is non-positive or non-finite.

        Time Complexity:
            O(1)
        """
        self.schedule = AnnealingSchedule(start_temp, end_temp)
        self.maximize = maximize
        self.rng = random.Random() if rng is None else rng

    def accept(self, delta: float, progress: float) -> bool:
        """Decide whether to accept a proposed score change.

        Args:
            delta: Candidate score minus current score, even for minimization.
            progress: Search progress. Values outside [0, 1] are clamped.

        Returns:
            True for improvements and ties. A loss of d is accepted with probability exp(-d/T).

        Raises:
            ValueError: If delta is non-finite or progress is NaN.

        Time Complexity:
            O(1)
        """
        if not math.isfinite(delta) or math.isnan(progress):
            raise ValueError('delta must be finite and progress must not be NaN')
        gain = delta if self.maximize else -delta
        if gain >= 0.0:
            return True
        return _accept(gain, self.schedule.temperature(progress), self.rng)


class HillClimbing(_MoveSearch):
    """Improve a solution with reversible moves, optionally allowing ties.

    Use run_moves with the same arguments as Annealer to compare both methods.

    Space Complexity:
        O(1)

    Examples:
        >>> solver = HillClimbing(maximize=False)
        >>> solver.accept(-1.0), solver.accept(0.0), solver.accept(1.0)
        (True, False, False)
    """

    def __init__(
        self,
        *,
        maximize: bool = True,
        accept_equal: bool = False,
        rng: AnnealingRng | None = None,
    ) -> None:
        """Configure hill climbing.

        Args:
            maximize: Whether larger scores are preferred.
            accept_equal: Allow moves that leave the score unchanged.
            rng: Random generator; defaults to a new random.Random instance.

        Time Complexity:
            O(1)
        """
        self.maximize = maximize
        self.accept_equal = accept_equal
        self.rng = random.Random() if rng is None else rng

    def accept(self, delta: float, progress: float = 0.0) -> bool:
        """Accept improvements and optionally ties.

        Args:
            delta: Candidate score minus current score, even for minimization.
            progress: Ignored by hill climbing.

        Raises:
            ValueError: If delta is non-finite.

        Time Complexity:
            O(1)
        """
        if not math.isfinite(delta):
            raise ValueError('delta must be finite')
        if delta == 0:
            return self.accept_equal
        return delta > 0 if self.maximize else delta < 0


class SimulatedAnnealing(Generic[StateT]):
    """
    Reusable simulated annealing solver.

    The solver keeps only the current state and best state, so it can be used with
    arbitrary immutable or mutable state objects. Without copy_state, the
    neighbor generator must return an independent candidate without modifying
    its input or previously returned states. With copy_state, it may mutate
    the provided copy in place.

    Args:
        evaluate: Function returning a finite score of a state.
        generate_neighbor: Function generating a neighboring state.
        schedule: Temperature schedule used during the run.
        maximize: If True, larger scores are better. If False, smaller scores are better.
        rng: Optional random.Random, SplitMix64, XorShift, or XorShift32 instance.
        copy_state: Optional copier used when states are mutable. If provided,
            it must return an independent copy of all data mutated by the
            neighbor generator. It isolates initial, candidate, and best states.

    Raises:
        ValueError: Raised by ``AnnealingSchedule`` if its temperatures are not
            finite and positive.

    Space Complexity:
        - ``O(size of state)`` besides any storage used by user callbacks.

    Examples:
        >>> import random
        >>> solver = SimulatedAnnealing[int](
        ...     evaluate=lambda x: -float((x - 3) ** 2),
        ...     generate_neighbor=lambda x, rng: max(0, min(6, x + rng.choice((-1, 1)))),
        ...     schedule=AnnealingSchedule(start_temp=3.0, end_temp=0.1),
        ...     rng=random.Random(1),
        ... )
        >>> result = solver.run(initial_state=0, iterations=100)
        >>> result.best_state
        3
    """

    def __init__(
        self,
        evaluate: Callable[[StateT], float],
        generate_neighbor: Callable[[StateT, AnnealingRng], StateT],
        schedule: AnnealingSchedule,
        maximize: bool = True,
        rng: AnnealingRng | None = None,
        copy_state: Callable[[StateT], StateT] | None = None,
    ) -> None:
        """Configure the solver without running a search.

        Args:
            evaluate: Function returning a finite score for a state.
            generate_neighbor: Candidate generator receiving the current state
                (or its copy) and the selected RNG. See the class's copying contract.
            schedule: Positive finite temperature schedule.
            maximize: Whether larger scores are preferred.
            rng: Random generator; defaults to a new random.Random instance.
            copy_state: Optional independent state copier for mutable states.

        Returns:
            None.

        Time Complexity:
            O(1).

        Space Complexity:
            O(1), excluding referenced callback and RNG objects.
        """
        self.evaluate = evaluate
        self.generate_neighbor = generate_neighbor
        self.schedule = schedule
        self.maximize = maximize
        self.rng = random.Random() if rng is None else rng
        self.copy_state = copy_state

    def _snapshot(self, state: StateT) -> StateT:
        copier = self.copy_state
        return state if copier is None else copier(state)

    def run(
        self,
        initial_state: StateT,
        iterations: int | None = None,
        *,
        timer: TimeManager | None = None,
        check_interval: int = 1,
        stats: SearchStats | None = None,
    ) -> AnnealingResult[StateT]:
        """Run simulated annealing from an initial state.

        A finite timer controls cooling, with iterations as an optional cap.
        Otherwise the first and last attempts use progress zero and one.
        A single attempt uses progress zero.

        Args:
            initial_state: Starting solution.
            iterations: Positive attempt limit. Required without a finite timer.
            timer: Optional clock budget. An expired timer allows zero attempts.
            check_interval: Positive number of moves between clock checks.
                One batch can run past the deadline.
            stats: Optional counters that accumulate across calls.

        Returns:
            Summary of the search, including the best state found.

        Raises:
            ValueError: If the budget is invalid or evaluate returns a non-finite score.

        Time Complexity:
            - ``O(iterations * (C_eval + C_neighbor + C_copy))``, where
              ``C_eval`` is the cost of ``evaluate``, ``C_neighbor`` is the
              cost of ``generate_neighbor``, and ``C_copy`` is the cost of
              ``copy_state`` when provided.

        Space Complexity:
            - ``O(size of state)`` besides user-managed callback state.

        Examples:
            >>> import random
            >>> solver = SimulatedAnnealing[int](
            ...     evaluate=lambda x: -float((x - 2) ** 2),
            ...     generate_neighbor=lambda x, rng: max(0, min(4, x + rng.choice((-1, 1)))),
            ...     schedule=AnnealingSchedule(start_temp=2.0, end_temp=0.1),
            ...     rng=random.Random(0),
            ... )
            >>> solver.run(initial_state=0, iterations=80).best_state
            2
        """
        steps = _progress(iterations, timer, check_interval)
        current_state = self._snapshot(initial_state)
        current_score = self.evaluate(current_state)
        if not math.isfinite(current_score):
            raise ValueError('evaluate must return finite scores')
        best_state = self._snapshot(current_state)
        best_score = current_score
        attempted = accepted_moves = 0
        for progress in steps:
            attempted += 1
            temperature = self.schedule.temperature(progress)
            candidate_state = self.generate_neighbor(self._snapshot(current_state), self.rng)
            candidate_score = self.evaluate(candidate_state)
            if not math.isfinite(candidate_score):
                raise ValueError('evaluate must return finite scores')
            delta = candidate_score - current_score if self.maximize else current_score - candidate_score

            if delta == -math.inf:
                # Subtraction overflowed even though both scores are finite.
                delta = candidate_score / temperature - current_score / temperature
                if not self.maximize:
                    delta = -delta
                temperature = 1.0

            accept = _accept(delta, temperature, self.rng)
            new_best = accept and (candidate_score > best_score if self.maximize else candidate_score < best_score)
            if stats is not None:
                stats.record(candidate_score - current_score, accept, maximize=self.maximize, new_best=new_best)
            if accept:
                current_state = candidate_state
                current_score = candidate_score
                accepted_moves += 1
                if new_best:
                    best_state = self._snapshot(current_state)
                    best_score = current_score

        return AnnealingResult(
            best_state=best_state,
            best_score=best_score,
            current_state=current_state,
            current_score=current_score,
            accepted_moves=accepted_moves,
            iterations=attempted,
        )


__all__ = ['Annealer', 'AnnealingRng', 'AnnealingResult', 'AnnealingSchedule', 'HillClimbing', 'SimulatedAnnealing']
