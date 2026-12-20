"""Thin abstractions for reversible local-search moves.

This module provides a small protocol for moves that can be applied to a
mutable state, reverted later, and report their score delta. It is intended for
contest code that keeps a current solution and explores its neighborhood with
minimal wrapper overhead.

Examples:
    >>> from dataclasses import dataclass
    >>> @dataclass(slots=True)
    ... class Flip:
    ...     index: int
    ...     delta: float
    ...     def apply(self, state: list[int]) -> None:
    ...         state[self.index] ^= 1
    ...     def revert(self, state: list[int]) -> None:
    ...         state[self.index] ^= 1
    ...     def score_delta(self) -> float:
    ...         return self.delta
    >>> neighborhood = Neighborhood([0, 1, 0], 1.5)
    >>> move = Flip(1, 0.5)
    >>> neighborhood.apply(move)
    2.0
    >>> neighborhood.revert(move)
    1.5
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Protocol, runtime_checkable

from cplib.tools.type import StateT, StateT_contra


@runtime_checkable
class Move(Protocol[StateT_contra]):
    """
    Protocol for a reversible local-search move.

    A move must be able to mutate the current state, undo the same mutation, and
    report the score delta caused by applying it. The score delta is expected to
    be the amount added to the current score when the move is applied, and the
    same value is subtracted when the move is reverted.
    Unless a saved score is supplied, Neighborhood reads the same delta after
    apply and after revert. Undo overlapping moves in reverse order.

    Space Complexity:
        Depends on the concrete move implementation.

    Examples:
        >>> class Increment:
        ...     def apply(self, state):
        ...         state[0] += 1
        ...     def revert(self, state):
        ...         state[0] -= 1
        ...     def score_delta(self):
        ...         return 1.0
        >>> state, move = [4], Increment()
        >>> move.apply(state)
        >>> state, move.score_delta()
        ([5], 1.0)
        >>> move.revert(state)
        >>> state
        [4]
    """

    def apply(self, state: StateT_contra) -> None:
        """
        Apply the move to ``state``.

        Args:
            state: Mutable state operated on by the move or search.

        Returns:
            None; state is modified in place.

        Time Complexity:
            Depends on the concrete move implementation.

        Space Complexity:
            Depends on the concrete move implementation.
        """
        ...

    def revert(self, state: StateT_contra) -> None:
        """
        Undo the move from ``state``.

        Args:
            state: Mutable state operated on by the move or search.

        Returns:
            None; state is restored in place.

        Time Complexity:
            Depends on the concrete move implementation.

        Space Complexity:
            Depends on the concrete move implementation.
        """
        ...

    def score_delta(self) -> float:
        """
        Return the score delta of applying the move.

        Returns:
            The same signed score change after applying or reverting the move.

        Time Complexity:
            Depends on the concrete move implementation.

        Space Complexity:
            Depends on the concrete move implementation.
        """
        ...


@dataclass(slots=True)
class Neighborhood(Generic[StateT]):
    """
    Pair a mutable state with its current score.

    The class is intentionally small: it only stores the current state and the
    current score, then updates both using a ``Move`` instance.

    Attributes:
        state: Mutable solution state.
        score: Current score of the solution.

    Space Complexity:
        - ``O(1)``

    Examples:
        >>> class Push:
        ...     def apply(self, state):
        ...         state.append(3)
        ...     def revert(self, state):
        ...         state.pop()
        ...     def score_delta(self):
        ...         return 3.0
        >>> current = Neighborhood([1, 2], 3.0)
        >>> move = Push()
        >>> current.apply(move), current.state
        (6.0, [1, 2, 3])
        >>> current.revert(move), current.state
        (3.0, [1, 2])
    """

    state: StateT
    score: float

    def apply(self, move: Move[StateT]) -> float:
        """
        Apply ``move`` and update the cached score.

        Args:
            move: Reversible move to apply.

        Returns:
            Updated score after the move.

        Time Complexity:
            - ``O(cost(move))``

        Space Complexity:
            O(1) auxiliary space besides storage used by move callbacks.
        """

        self.apply_delta(move)
        return self.score

    def apply_delta(self, move: Move[StateT]) -> float:
        """Apply a move, update the score and return the original signed delta.

        Args:
            move: Reversible move to apply.

        Returns:
            The delta reported by the move before rounding in the score sum.

        Time Complexity:
            O(cost(move))

        Space Complexity:
            O(1) auxiliary space besides storage used by move callbacks.
        """
        move.apply(self.state)
        delta = move.score_delta()
        self.score += delta
        return delta

    def revert(self, move: Move[StateT], *, previous_score: float | None = None) -> float:
        """
        Revert ``move`` and update the cached score.

        Args:
            move: Reversible move to undo.
            previous_score: Score saved before applying the move. Supply it to
                restore the exact value without subtracting the delta.

        Returns:
            Updated score after reverting the move.

        Time Complexity:
            - ``O(cost(move))``

        Space Complexity:
            O(1) auxiliary space besides storage used by move callbacks.
        """

        move.revert(self.state)
        if previous_score is None:
            self.score -= move.score_delta()
        else:
            self.score = previous_score
        return self.score


__all__ = ["Move", "Neighborhood"]
