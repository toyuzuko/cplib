"""Weighted local moves and optional counters for search experiments."""

from __future__ import annotations

import math
import random
from bisect import bisect_right
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from itertools import accumulate
from typing import Generic

from cplib.heuristic.neighborhood import Move
from cplib.heuristic.random import SplitMix64, XorShift, XorShift32
from cplib.tools.type import StateT

AnnealingRng = random.Random | SplitMix64 | XorShift | XorShift32


@dataclass(slots=True)
class MoveStats:
    """Counts for one move type or an entire search.

    Attributes:
        attempts: Number of proposals.
        accepted: Number of accepted proposals, including ties.
        improvements: Accepted strict improvements over the preceding state.
        gain: Sum of those improvement magnitudes, excluding losses.
        worsening: Number of proposals that would worsen the score.
        accepted_worse: Number of accepted worsening proposals.
        best_updates: Strict improvements over the best score of each run.

    Space Complexity:
        O(1)

    Examples:
        >>> MoveStats(attempts=4, accepted=3).acceptance_rate
        0.75
    """

    attempts: int = 0
    accepted: int = 0
    improvements: int = 0
    gain: float = 0.0
    worsening: int = 0
    accepted_worse: int = 0
    best_updates: int = 0

    @property
    def acceptance_rate(self) -> float:
        """Fraction of accepted proposals, or zero without proposals.

        Time Complexity:
            O(1)
        """
        return self.accepted / self.attempts if self.attempts else 0.0

    @property
    def worse_acceptance_rate(self) -> float:
        """Fraction of worsening proposals accepted, or zero without losses.

        Time Complexity:
            O(1)
        """
        return self.accepted_worse / self.worsening if self.worsening else 0.0


@dataclass(slots=True)
class SearchStats:
    """Accumulate optional counters across local search runs.

    Attributes:
        total: Counters for all proposals.
        by_name: Counters for each named neighborhood that was tried.

    Space Complexity:
        O(K) for K distinct names.

    Examples:
        >>> stats = SearchStats()
        >>> stats.record(-3, True, maximize=False, name='swap', new_best=True)
        >>> stats.total.gain, stats.by_name['swap'].best_updates
        (3.0, 1)
    """

    total: MoveStats
    by_name: dict[str, MoveStats]

    def __init__(self) -> None:
        self.total = MoveStats()
        self.by_name = {}

    @staticmethod
    def _record(stats: MoveStats, gain: float, accepted: bool, new_best: bool) -> None:
        stats.attempts += 1
        if gain < 0:
            stats.worsening += 1
            stats.accepted_worse += accepted
        if accepted:
            stats.accepted += 1
            if gain > 0:
                stats.improvements += 1
                stats.gain += gain
            stats.best_updates += new_best

    def record(
        self,
        delta: float,
        accepted: bool,
        *,
        maximize: bool = True,
        name: str | None = None,
        new_best: bool = False,
    ) -> None:
        """Record a proposal from a custom loop.

        Args:
            delta: Candidate score minus current score, even for minimization.
            accepted: Whether the proposal was accepted.
            maximize: Whether larger scores are preferred.
            name: Optional name for the proposed move type.
            new_best: Whether the proposal set a new best score.

        Time Complexity:
            O(1) expected.
        """
        gain = delta if maximize else -delta
        self._record(self.total, gain, accepted, new_best)
        if name is not None:
            if name not in self.by_name:
                self.by_name[name] = MoveStats()
            self._record(self.by_name[name], gain, accepted, new_best)


class NeighborhoodSelector(Generic[StateT]):
    """Choose a named move generator by weight for run_moves.

    With adaptation enabled, each window multiplies the original weights
    by one plus the fraction of attempts that improved the current score.
    Untried moves retain their original weights. Reuse the selector to
    continue learning or construct a new one for an independent restart.

    Space Complexity:
        O(K) for K move types.
    """

    def __init__(
        self,
        moves: Mapping[str, tuple[float, Callable[[StateT, AnnealingRng], Move[StateT]]]],
        *,
        adapt_interval: int = 0,
    ) -> None:
        """Set the move generators and their initial weights.

        Args:
            moves: Map each name to a nonnegative weight and a proposal function.
                At least one weight must be positive. Zero disables a move.
            adapt_interval: Update after this many proposals. Zero keeps fixed weights.

        Raises:
            ValueError: If the weights are invalid or the interval is negative.

        Time Complexity:
            O(K) for K move types.
        """
        if adapt_interval < 0:
            raise ValueError('adapt_interval must be non-negative')
        weights = [weight for weight, _ in moves.values()]
        if not weights or not all(math.isfinite(w) and w >= 0 for w in weights) or max(weights) == 0:
            raise ValueError('expected finite nonnegative weights with positive total')
        scale = max(weights)
        self._base = [weight / scale for weight in weights]
        self._names = tuple(moves)
        self._generators = tuple(generator for _, generator in moves.values())
        self._indices = {name: i for i, name in enumerate(moves)}
        self._interval = adapt_interval
        self._reset_window(self._base)

    def _reset_window(self, weights: list[float]) -> None:
        cumulative = list(accumulate(weights))
        self._cdf = [x / cumulative[-1] for x in cumulative]
        self._attempts = [0] * len(weights)
        self._improved = [0] * len(weights)
        self._count = 0

    @property
    def probabilities(self) -> dict[str, float]:
        """Return the current sampling probabilities by name.

        Time Complexity:
            O(K) for K move types.
        """
        return {name: self._cdf[i] - (self._cdf[i - 1] if i else 0.0)
                for i, name in enumerate(self._names)}

    def propose(self, state: StateT, rng: AnnealingRng) -> tuple[str, Move[StateT]]:
        """Draw a move type and return its name and proposed move.

        Args:
            state: Current solution, left unchanged by the generator.
            rng: Random generator for selection and proposal.

        Time Complexity:
            O(log(K + 1)) plus proposal cost.
        """
        i = bisect_right(self._cdf, rng.random())
        return self._names[i], self._generators[i](state, rng)

    def observe(self, name: str, improved: bool) -> None:
        """Report one proposal outcome. The solver does this automatically.

        Args:
            name: Name returned by propose.
            improved: Whether the accepted move strictly improved the current score.

        Time Complexity:
            O(K) at window boundaries and O(1) otherwise.
        """
        if not self._interval:
            return
        i = self._indices[name]
        self._attempts[i] += 1
        self._improved[i] += improved
        self._count += 1
        if self._count == self._interval:
            self._reset_window([
                w * (1 + wins / attempts) if attempts else w
                for w, wins, attempts in zip(self._base, self._improved, self._attempts)
            ])
