"""Beam search helper library.

This module provides a reusable beam search implementation that keeps only the
best ``beam_width`` candidates at each depth. It is suited to constructive
search problems where a solution is built level by level.

Examples:
    >>> solver = BeamSearch[str](
    ...     expand=lambda s: (s + '0', s + '1'),
    ...     evaluate=lambda s: float(sum(c == t for c, t in zip(s, '101'))),
    ...     beam_width=2,
    ...     state_key=lambda s: s,
    ... )
    >>> result = solver.search(initial_states=[''], max_depth=3)
    >>> result.best_state
    '101'
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from heapq import heappush, heapreplace, nlargest, nsmallest
from itertools import chain
from math import isfinite, isnan
from typing import Generic, Literal

from cplib.heuristic.time_manager import TimeManager
from cplib.tools.type import ActionT, StateT


class Trace(Generic[ActionT]):
    """Link an action to a shared prefix for iterative path reconstruction.

    Use None for an empty path. Treat each node as immutable after creation.

    Space Complexity:
        O(1) per action

    Examples:
        >>> prefix = Trace('A')
        >>> Trace('B', prefix).to_list()
        ['A', 'B']
        >>> Trace('C', prefix).to_list()
        ['A', 'C']
    """

    __slots__ = ('action', 'parent', 'depth')

    def __init__(self, action: ActionT, parent: Trace[ActionT] | None = None) -> None:
        """Append an action without copying the prefix.

        Args:
            action: Last action on this path.
            parent: Previous node, or None for the first action.

        Time Complexity:
            O(1)
        """
        self.action = action
        self.parent = parent
        self.depth = 1 if parent is None else parent.depth + 1

    def to_list(self) -> list[ActionT]:
        """Return all actions in chronological order.

        Time Complexity:
            O(depth)

        Space Complexity:
            O(depth)
        """
        actions: list[ActionT] = []
        node: Trace[ActionT] | None = self
        while node is not None:
            actions.append(node.action)
            node = node.parent
        actions.reverse()
        return actions


@dataclass(frozen=True)
class AdaptiveBeamWidth:
    """Budget the remaining time equally across the remaining expansion layers.

    Estimate the cost per parent from the last completed expansion. The first
    expansion uses max_width. Costs can change, so allow time for an overrun.

    Attributes:
        max_width: Upper bound on retained candidates.
        min_width: Minimum expansion width when enough candidates exist.
        reserve: Seconds to leave for final processing and output.

    Raises:
        ValueError: If the width range is invalid or reserve is negative or non-finite.

    Space Complexity:
        O(1)

    Examples:
        >>> policy = AdaptiveBeamWidth(100, min_width=2)
        >>> policy.estimate(1.0, 4, 0.01)
        25
    """

    max_width: int
    min_width: int = 1
    reserve: float = 0.0

    def __post_init__(self) -> None:
        if not 1 <= self.min_width <= self.max_width:
            raise ValueError('expected 1 <= min_width <= max_width')
        if not isfinite(self.reserve) or self.reserve < 0:
            raise ValueError('reserve must be finite and non-negative')

    def estimate(self, remaining: float, layers_left: int, seconds_per_parent: float) -> int:
        """Return an expansion width, or zero when the budget is exhausted.

        Args:
            remaining: Remaining seconds including the reserve.
            layers_left: Number of expansion layers still needed.
            seconds_per_parent: Measured cost, or zero before the first measurement.

        Time Complexity:
            O(1)
        """
        if remaining <= self.reserve or layers_left <= 0:
            return 0
        if seconds_per_parent <= 0:
            return self.max_width
        budget = (remaining - self.reserve) / layers_left
        return max(self.min_width, int(min(self.max_width, budget / seconds_per_parent)))


@dataclass(frozen=True)
class BeamSearchResult(Generic[StateT]):
    """
    Summary of a beam search run.

    Attributes:
        best_state: Selected state, with goals taking priority.
        best_score: Score of ``best_state``.
        depth_reached: Deepest depth at which a state was scored.
        nodes_expanded: Number of states scored during the search.
        best_depth: Depth of the selected state.
        goal_found: Whether the selected state satisfied the goal predicate.
        frontier: Final beam in score order as (score, state) pairs if requested.

    Space Complexity:
        O(B) with the final beam, otherwise O(1).

    Examples:
        >>> BeamSearchResult('101', 3.0, 3, 7, best_depth=3).best_state
        '101'
    """

    best_state: StateT
    best_score: float
    depth_reached: int
    nodes_expanded: int
    best_depth: int = 0
    goal_found: bool = False
    frontier: tuple[tuple[float, StateT], ...] = ()


class BeamSearch(Generic[StateT]):
    """
    Reusable beam search solver.

    The evaluator returns a score for each state. Higher scores are preferred by
    default, but minimization is also supported.

    Space Complexity:
        O(B) plus O(U) for U distinct deduplication keys and O(H * L)
        for H groups with a quota of L each.

    Examples:
        >>> solver = BeamSearch[int](
        ...     expand=lambda x: (x + 1, x + 2),
        ...     evaluate=lambda x: -abs(10 - x),
        ...     beam_width=3,
        ...     state_key=lambda x: x,
        ... )
        >>> solver.search(initial_states=[0], max_depth=6).best_state
        10
    """

    def __init__(
        self,
        expand: Callable[[StateT], Iterable[StateT]],
        evaluate: Callable[[StateT], float],
        beam_width: int | Callable[[int], int] | AdaptiveBeamWidth,
        maximize: bool = True,
        state_key: Callable[[StateT], object] | None = None,
        *,
        dedup: Literal['first', 'best'] = 'first',
        group_key: Callable[[StateT], object] | None = None,
        group_limit: int = 1,
    ) -> None:
        """
        Initialize a beam search solver.

        Args:
            expand: Function enumerating independent next states, without
                mutating the input or previously yielded states.
            evaluate: Function returning the score of a state, never NaN.
            beam_width: Positive width, a function of depth starting at zero,
                or a time-based policy requiring a finite timer.
            maximize: If True, larger scores are preferred.
            state_key: Optional hashable deduplication key within each depth,
                including the initial states. Equal keys must have the same
                goal status and future options.
            dedup: With a key, 'first' scores only the first occurrence and
                assumes equal scores. 'best' scores all occurrences and keeps
                the best one per key, breaking ties by encounter order.
            group_key: Optional hashable group for diversity after deduplication.
            group_limit: Hard cap per group. The beam may have unused slots.

        Returns:
            None.

        Raises:
            ValueError: If a width or quota is not positive or dedup is invalid.

        Time Complexity:
            - ``O(1)``

        Space Complexity:
            - ``O(1)``

        Examples:
            >>> solver = BeamSearch[int](expand=lambda x: (x + 1,), evaluate=float, beam_width=1)
            >>> solver.beam_width
            1
        """
        if isinstance(beam_width, int) and beam_width <= 0:
            raise ValueError('beam_width must be positive')
        if dedup not in ('first', 'best'):
            raise ValueError("dedup must be 'first' or 'best'")
        if group_limit <= 0:
            raise ValueError('group_limit must be positive')
        self.group_key = group_key
        self.group_limit = group_limit
        self.dedup = dedup
        self.expand = expand
        self.evaluate = evaluate
        self.beam_width = beam_width
        self.maximize = maximize
        self.state_key = state_key

    def _is_better(self, lhs: float, rhs: float) -> bool:
        return lhs > rhs if self.maximize else lhs < rhs

    def _width(self, depth: int) -> int:
        width = self.beam_width
        if isinstance(width, AdaptiveBeamWidth):
            return width.max_width
        value = width(depth) if callable(width) else width
        if value <= 0:
            raise ValueError('beam width must be a positive integer')
        return value

    def _diverse(
        self,
        candidates: Iterator[tuple[float, StateT]],
        width: int,
        group_key: Callable[[StateT], object],
    ) -> list[tuple[float, StateT]]:
        # The global encounter index breaks ties even across different heaps.
        groups: dict[object, list[tuple[float, int, StateT]]] = {}
        limit = min(width, self.group_limit)
        for i, (score, state) in enumerate(candidates):
            heap = groups.setdefault(group_key(state), [])
            entry = (score if self.maximize else -score, -i, state)
            if len(heap) < limit:
                heappush(heap, entry)
            elif entry > heap[0]:
                heapreplace(heap, entry)
        kept = nlargest(width, chain.from_iterable(groups.values()))
        return [(rank if self.maximize else -rank, state) for rank, _, state in kept]

    def _layer(
        self,
        states: Iterable[StateT],
        is_goal: Callable[[StateT], bool] | None,
        depth: int,
    ) -> tuple[list[tuple[float, StateT]], tuple[float, StateT] | None, int]:
        count = 0
        goal: tuple[float, StateT] | None = None

        def scored() -> Iterator[tuple[float, StateT]]:
            nonlocal count
            state_key = self.state_key
            seen: set[object] = set()
            by_key: dict[object, tuple[float, StateT]] = {}
            for state in states:
                key = state_key(state) if state_key is not None else None
                if state_key is not None and self.dedup == 'first':
                    if key in seen:
                        continue
                    seen.add(key)
                score = self.evaluate(state)
                if isnan(score):
                    raise ValueError('evaluate must not return NaN')
                count += 1
                if state_key is None or self.dedup == 'first':
                    yield score, state
                else:
                    previous = by_key.get(key)
                    if previous is not None:
                        if not self._is_better(score, previous[0]):
                            continue
                        # Reinsert at the winning occurrence for stable ties across keys.
                        del by_key[key]
                    by_key[key] = (score, state)
            yield from by_key.values()

        def checked() -> Iterator[tuple[float, StateT]]:
            nonlocal goal
            for score, state in scored():
                if is_goal is not None and is_goal(state):
                    if goal is None or self._is_better(score, goal[0]):
                        goal = (score, state)
                yield score, state

        width = self._width(depth)
        candidates = scored() if is_goal is None else checked()
        if self.group_key is None:
            select = nlargest if self.maximize else nsmallest
            beam = select(width, candidates, key=lambda item: item[0])
        else:
            beam = self._diverse(candidates, width, self.group_key)
        return beam, goal, count

    def search(
        self,
        initial_states: Iterable[StateT],
        max_depth: int,
        is_goal: Callable[[StateT], bool] | None = None,
        *,
        return_last: bool = False,
        keep_frontier: bool = False,
        timer: TimeManager | None = None,
    ) -> BeamSearchResult[StateT]:
        """Run beam search from one or more initial states.

        Args:
            initial_states: Starting frontier of the search.
            max_depth: Maximum number of expansion steps.
            is_goal: Optional predicate for early stopping.
            return_last: Without a goal, select the best state in the deepest nonempty layer.
            keep_frontier: Include the final pruned beam in the result.
            timer: Check the deadline before expanding each layer. The initial
                layer is always scored and a started layer runs to completion.

        Returns:
            Summary of the search, including the best state found. If
            ``is_goal`` is provided and one or more goal states appear, the
            returned state is the best goal among the first depth where goals
            are found, after deduplication but before beam-width pruning.
            Equal scores retain encounter order. Without a goal, the best
            state may come from an earlier depth unless return_last is set. States are not copied.

        Raises:
            ValueError: If max_depth is negative, initial_states is empty,
                a width is invalid, an adaptive policy lacks a finite timer,
                or evaluate returns NaN.
            TypeError: If a state or group key is not hashable.

        Time Complexity:
            O(G + S log(B + 1)) expected, excluding callback costs, where G
            is the number of generated states including duplicates, S is the
            number evaluated, and B is the maximum beam width. Hashing assumes expected
            constant-time set operations. Add all callback execution costs.

        Space Complexity:
            O(B) plus O(U) for U distinct deduplication keys and O(H * L)
            for H groups with a quota of L each.

        Examples:
            >>> solver = BeamSearch[str](
            ...     expand=lambda s: (s + 'A', s + 'B'),
            ...     evaluate=lambda s: float(s.count('A')),
            ...     beam_width=2,
            ... )
            >>> solver.search(initial_states=[''], max_depth=3).best_state
            'AAA'
        """
        if max_depth < 0:
            raise ValueError('max_depth must be non-negative')

        policy = self.beam_width if isinstance(self.beam_width, AdaptiveBeamWidth) else None
        if policy is not None and (timer is None or not isfinite(timer.timeout_seconds)):
            raise ValueError('adaptive width requires a finite timer')

        beam, goal, nodes_expanded = self._layer(initial_states, is_goal, 0)
        if not beam:
            raise ValueError('initial_states must not be empty')

        depth = best_depth = 0
        best_score, best_state = beam[0]
        previous_time = 0.0
        previous_parents = 0
        while goal is None and depth < max_depth:
            if policy is not None:
                assert timer is not None
                elapsed = timer.elapsed()
                cost = (elapsed - previous_time) / previous_parents if previous_parents else 0.0
                width = policy.estimate(timer.timeout_seconds - elapsed, max_depth - depth, cost)
                if not width:
                    break
                if width < len(beam):
                    beam = beam[:width]
                previous_time, previous_parents = elapsed, len(beam)
            elif timer is not None and timer.is_timeout():
                break
            children = (child for _, state in beam for child in self.expand(state))
            next_beam, goal, count = self._layer(children, is_goal, depth + 1)
            nodes_expanded += count
            if not next_beam:
                break
            beam = next_beam
            depth += 1
            if return_last or self._is_better(beam[0][0], best_score):
                best_score, best_state = beam[0]
                best_depth = depth

        if goal is not None:
            best_score, best_state = goal
            best_depth = depth
        return BeamSearchResult(
            best_state, best_score, depth, nodes_expanded, best_depth,
            goal is not None, tuple(beam) if keep_frontier else (),
        )
