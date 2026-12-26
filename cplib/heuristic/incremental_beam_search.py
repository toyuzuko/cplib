"""Beam search on one mutable board using reversible moves."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from typing import Generic, Literal

from cplib.heuristic.beam_search import AdaptiveBeamWidth, BeamSearch, Trace
from cplib.heuristic.neighborhood import Move, Neighborhood
from cplib.heuristic.time_manager import TimeManager
from cplib.tools.type import StateT, ValueT


@dataclass(frozen=True)
class IncrementalBeamResult(Generic[StateT]):
    """A selected path that can be replayed on the original board.

    Attributes:
        moves: Reversible moves in chronological order.
        best_score: Score after applying the selected moves.
        depth_reached: Deepest nonempty layer processed.
        nodes_expanded: Number of scores considered by BeamSearch. With first-occurrence
            deduplication, duplicate moves may still require trial updates.
        goal_found: Whether the selected state satisfied the goal predicate.

    Space Complexity:
        O(D) for a path of length D.
    """

    moves: tuple[Move[StateT], ...]
    best_score: float
    depth_reached: int
    nodes_expanded: int
    goal_found: bool

    @property
    def best_depth(self) -> int:
        """Depth of the selected state.

        Time Complexity:
            O(1)
        """
        return len(self.moves)


class IncrementalBeamSearch(Generic[StateT]):
    """Explore a beam by applying and undoing moves on one board.

    Each surviving path shares its prefix with its siblings. Moving between
    parents undoes only the suffix after the common ancestor. The candidate
    ranking, quotas and time allocation follow BeamSearch.

    Space Complexity:
        O(B * D) shared path nodes for width B and depth D, plus one board
        and the temporary candidates and keys retained by BeamSearch.

    Examples:
        >>> class Push:
        ...     def __init__(self, value):
        ...         self.value = value
        ...     def apply(self, state):
        ...         state.append(self.value)
        ...     def revert(self, state):
        ...         state.pop()
        ...     def score_delta(self):
        ...         return self.value
        >>> current = Neighborhood([], 0)
        >>> solver = IncrementalBeamSearch(lambda s: (Push(1), Push(2)), beam_width=2)
        >>> result = solver.search(current, 3, return_last=True)
        >>> current.state, result.best_score
        ([], 6)
        >>> for move in result.moves:
        ...     _ = current.apply(move)
        >>> current.state
        [2, 2, 2]
    """

    @dataclass(slots=True)
    class _Branch(Generic[ValueT]):
        path: Trace[Move[ValueT]] | None
        score: float
        key: object
        group: object
        goal: bool

    class _Cursor(Generic[ValueT]):
        """Move the board between two paths, leaving their common prefix intact."""

        def __init__(self, board: ValueT) -> None:
            self.board = board
            self.path: Trace[Move[ValueT]] | None = None

        def seek(self, target: Trace[Move[ValueT]] | None) -> None:
            pending: list[Trace[Move[ValueT]]] = []
            while self.path is not target:
                if target is not None and (self.path is None or target.depth >= self.path.depth):
                    pending.append(target)
                    target = target.parent
                else:
                    assert self.path is not None
                    self.path.action.revert(self.board)
                    self.path = self.path.parent
            for node in reversed(pending):
                node.action.apply(self.board)
                self.path = node

    def __init__(
        self,
        expand: Callable[[StateT], Iterable[Move[StateT]]],
        beam_width: int | Callable[[int], int] | AdaptiveBeamWidth,
        maximize: bool = True,
        state_key: Callable[[StateT], object] | None = None,
        *,
        dedup: Literal['first', 'best'] = 'first',
        group_key: Callable[[StateT], object] | None = None,
        group_limit: int = 1,
        precomputed_delta: bool = False,
    ) -> None:
        """Configure the search on reversible moves.

        Args:
            expand: Enumerate independent moves without mutating the board.
                Each move must support repeated apply and revert cycles.
            beam_width: Positive width, a function of depth starting at zero,
                or a time-based policy requiring a finite timer.
            maximize: Whether larger scores are preferred.
            state_key: Optional immutable key computed on the changed board.
            dedup: Keep the first or best representative of each state key.
            group_key: Optional hashable group for diversity after deduplication.
            group_limit: Hard cap per group. The beam may have unused slots.
            precomputed_delta: When no key or goal needs the child board,
                read score_delta before apply and skip trial mutations.

        Time Complexity:
            O(1)
        """
        self.expand = expand
        self.beam_width = beam_width
        self.maximize = maximize
        self.state_key = state_key
        self.dedup: Literal['first', 'best'] = dedup
        self.group_key = group_key
        self.group_limit = group_limit
        self.precomputed_delta = precomputed_delta

    def search(
        self,
        current: Neighborhood[StateT],
        max_depth: int,
        is_goal: Callable[[StateT], bool] | None = None,
        *,
        return_last: bool = False,
        timer: TimeManager | None = None,
    ) -> IncrementalBeamResult[StateT]:
        """Search from the current board and restore it before returning.

        Each score is the parent score plus the move delta. Keys and goal
        flags are captured while the child is applied. They must not retain
        references to mutable board data. A failed apply must leave the
        board unchanged and revert must always succeed.

        Args:
            current: Initial mutable board and score.
            max_depth: Maximum number of expansion steps.
            is_goal: Optional predicate for early stopping.
            return_last: Without a goal, select the best state in the deepest nonempty layer.
            timer: Check the deadline before expanding each layer. The initial
                layer is always scored and a started layer runs to completion.

        Returns:
            A path relative to the input board. Replay its moves to obtain the selected state.

        Raises:
            ValueError: If a search parameter is invalid or a score is NaN.

        Time Complexity:
            BeamSearch selection costs plus callback costs, including each
            trial move and each edge traversed between parent paths.
        """
        board = current.state
        cursor = IncrementalBeamSearch._Cursor(board)
        state_key, group_key = self.state_key, self.group_key
        preview = self.precomputed_delta and state_key is None and group_key is None and is_goal is None

        def capture(path: Trace[Move[StateT]] | None, score: float) -> IncrementalBeamSearch._Branch[StateT]:
            return IncrementalBeamSearch._Branch(
                path, score,
                state_key(board) if state_key is not None else None,
                group_key(board) if group_key is not None else None,
                is_goal(board) if is_goal is not None else False,
            )

        def children(parent: IncrementalBeamSearch._Branch[StateT]) -> Iterator[IncrementalBeamSearch._Branch[StateT]]:
            cursor.seek(parent.path)
            for move in self.expand(board):
                path = Trace(move, parent.path)
                if preview:
                    yield IncrementalBeamSearch._Branch(path, parent.score + move.score_delta(), None, None, False)
                    continue
                move.apply(board)
                try:
                    child = capture(path, parent.score + move.score_delta())
                finally:
                    move.revert(board)
                yield child

        solver = BeamSearch[IncrementalBeamSearch._Branch[StateT]](
            children, lambda node: node.score, self.beam_width, self.maximize,
            state_key=None if state_key is None else lambda node: node.key,
            dedup=self.dedup,
            group_key=None if group_key is None else lambda node: node.group,
            group_limit=self.group_limit,
        )
        try:
            result = solver.search(
                [capture(None, current.score)], max_depth,
                is_goal=None if is_goal is None else lambda node: node.goal,
                return_last=return_last, timer=timer,
            )
        finally:
            cursor.seek(None)
        path = result.best_state.path
        return IncrementalBeamResult(
            () if path is None else tuple(path.to_list()), result.best_score,
            result.depth_reached, result.nodes_expanded, result.goal_found,
        )
