"""Repeated sweeps through priority queues at successive depths."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from heapq import heappop, heappush, nsmallest
from math import isfinite, isnan
from typing import Generic

from cplib.heuristic.beam_search import BeamSearchResult
from cplib.heuristic.time_manager import TimeManager
from cplib.tools.type import StateT


class ChokudaiSearch(Generic[StateT]):
    """Revisit promising alternatives with a priority queue at each depth.

    A sweep visits depths in ascending order. At each depth it expands up
    to beam_width parents. Unexpanded candidates remain for later sweeps.
    A queue limit trades some of those alternatives for lower memory use.

    Space Complexity:
        O(D + Q + U) for depth D, queued states Q and stored keys U.
        With a queue limit L, Q is O(D * L).

    Examples:
        >>> edges = {'': ('A', 'B'), 'A': ('AX',), 'B': ('BY',)}
        >>> scores = {'': 0, 'A': 4, 'B': 3, 'AX': 5, 'BY': 9}
        >>> solver = ChokudaiSearch(lambda s: edges[s], scores.__getitem__)
        >>> solver.search([''], 2, passes=1).best_state
        'AX'
        >>> solver.search([''], 2, passes=2).best_state
        'BY'
    """

    def __init__(
        self,
        expand: Callable[[StateT], Iterable[StateT]],
        evaluate: Callable[[StateT], float],
        beam_width: int = 1,
        maximize: bool = True,
        state_key: Callable[[StateT], object] | None = None,
        *,
        queue_limit: int | None = None,
    ) -> None:
        """Configure each sweep and the pending queues.

        Args:
            expand: Enumerate independent next states without changing the parent.
            evaluate: Function returning the score of a state, never NaN.
            beam_width: Maximum parents to expand per depth in each sweep.
            maximize: Whether larger scores are preferred.
            state_key: Keep the first occurrence per depth across all sweeps.
                Keys must identify equivalent states and persist even after pruning.
            queue_limit: Optional cap on pending states per depth between visits.

        Raises:
            ValueError: If the width or queue limit is not positive.

        Time Complexity:
            O(1)
        """
        if beam_width <= 0 or (queue_limit is not None and queue_limit <= 0):
            raise ValueError('beam_width and queue_limit must be positive')
        self.expand = expand
        self.evaluate = evaluate
        self.beam_width = beam_width
        self.maximize = maximize
        self.state_key = state_key
        self.queue_limit = queue_limit

    def search(
        self,
        initial_states: Iterable[StateT],
        max_depth: int,
        is_goal: Callable[[StateT], bool] | None = None,
        *,
        passes: int | None = None,
        return_last: bool = True,
        timer: TimeManager | None = None,
    ) -> BeamSearchResult[StateT]:
        """Search until the queues empty, the sweep limit or the deadline.

        The initial layer is processed before checking the clock. Each
        parent expansion checks the clock and runs to completion if started. Goals are
        terminal and the best goal across all sweeps wins. Ties favor earlier
        discovery. The result has no final frontier.

        Args:
            initial_states: Starting frontier of the search.
            max_depth: Maximum number of expansion steps.
            is_goal: Optional predicate for terminal solutions.
            passes: Positive sweep limit. Required without a finite timer.
            return_last: Without a goal, select the best state in the deepest nonempty layer.
            timer: Optional shared wall-clock budget.

        Returns:
            Selected state and score, deepest evaluated depth and total number scored.

        Raises:
            ValueError: If a limit is invalid, the initial layer is empty or a score is NaN.

        Time Complexity:
            O(D * P + G + S log(Q + 1)) expected for P sweeps, G generated
            states, S evaluations and maximum queue size Q, besides callbacks.
            With queue limit L, allow an extra O(L log(L + 1)) per visit
            to a depth for trimming the pending queue.
        """
        if max_depth < 0:
            raise ValueError('max_depth must be non-negative')
        if passes is None:
            if timer is None or not isfinite(timer.timeout_seconds):
                raise ValueError('supply passes or a finite timer')
        elif passes <= 0:
            raise ValueError('passes must be positive')

        queues: list[list[tuple[float, int, StateT]]] = [[] for _ in range(max_depth)]
        seen: list[set[object]] = [set() for _ in range(max_depth + 1)] if self.state_key is not None else []
        limit = self.queue_limit
        count = deepest = 0
        best: tuple[float, int, StateT] | None = None
        goal: tuple[float, int, StateT] | None = None

        def offer(states: Iterable[StateT], depth: int) -> None:
            nonlocal count, deepest, best, goal
            for state in states:
                if self.state_key is not None:
                    key = self.state_key(state)
                    if key in seen[depth]:
                        continue
                    seen[depth].add(key)
                score = self.evaluate(state)
                if isnan(score):
                    raise ValueError('evaluate must not return NaN')
                count += 1
                deepest = max(deepest, depth)
                priority = -score if self.maximize else score
                if is_goal is not None and is_goal(state):
                    if goal is None or priority < goal[0]:
                        goal = priority, depth, state
                    continue
                if (best is None or (return_last and depth > best[1])
                        or ((not return_last or depth == best[1]) and priority < best[0])):
                    best = priority, depth, state
                if depth == max_depth:
                    continue
                queue = queues[depth]
                heappush(queue, (priority, count, state))
                if limit is not None and len(queue) >= 2 * limit:
                    # A sorted prefix also satisfies the min-heap invariant.
                    queue[:] = nsmallest(limit, queue)

        def finish() -> BeamSearchResult[StateT]:
            selected = goal if goal is not None else best
            assert selected is not None
            rank, depth, state = selected
            return BeamSearchResult(state, -rank if self.maximize else rank, deepest, count, depth, goal is not None)

        offer(initial_states, 0)
        if count == 0:
            raise ValueError('initial_states must not be empty')

        sweep = 0
        while passes is None or sweep < passes:
            expanded = False
            for depth, queue in enumerate(queues):
                if limit is not None and len(queue) > limit:
                    queue[:] = nsmallest(limit, queue)
                for _ in range(min(self.beam_width, len(queue))):
                    if timer is not None and timer.is_timeout():
                        return finish()
                    _, _, parent = heappop(queue)
                    expanded = True
                    offer(self.expand(parent), depth + 1)
            if not expanded:
                break
            sweep += 1
        return finish()
