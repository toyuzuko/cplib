"""Grid walk for scripts/compare_heuristic.py. One iteration is one path step."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

from cplib.heuristic import (
    AdaptiveBeamWidth, BeamSearch, ChokudaiSearch, IncrementalBeamSearch, Neighborhood,
    SearchStats, TimeManager, Trace,
)
from scenario import Case

WIDTH = 48


@dataclass(slots=True)
class Board:
    pos: int
    cells: list[int]


@dataclass(slots=True)
class Step:
    origin: int
    target: int
    reward: int

    def apply(self, state: Board) -> None:
        state.pos = self.target
        state.cells[self.target] = 0

    def revert(self, state: Board) -> None:
        state.cells[self.target] = self.reward
        state.pos = self.origin

    def score_delta(self) -> int:
        return self.reward


# Only copy-based searches need a score and a trace stored with each board.
Node = tuple[Board, int, Trace[int] | None]


def solve(
    case: Case,
    variant: str,
    seed: int,
    iterations: int | None,
    timer: TimeManager | None,
    stats: SearchStats,
) -> tuple[list[int], float]:
    """Compare deterministic solvers with the same neighbor order and path limit."""
    depth = 60 if iterations is None else iterations
    board = Board(case.start, list(case.rewards))
    path: list[int]

    def moves(state: Board) -> Iterator[Step]:
        p, n = state.pos, case.side
        for target in (p - n, p + n, p - 1, p + 1):
            if 0 <= target < n * n and (abs(target - p) == n or target // n == p // n):
                yield Step(p, target, state.cells[target])

    def children(node: Node) -> Iterator[Node]:
        parent, score, trace = node
        for step in moves(parent):
            child = Board(parent.pos, parent.cells.copy())
            step.apply(child)
            yield child, score + step.reward, Trace(step.target, trace)

    if variant in ('copy', 'chokudai'):
        initial: list[Node] = [(board, 0, None)]
        if variant == 'copy':
            beam = BeamSearch[Node](children, lambda node: node[1], WIDTH)
            result = beam.search(initial, depth, return_last=True, timer=timer)
        else:
            sweeps = ChokudaiSearch[Node](children, lambda node: node[1], 4, queue_limit=WIDTH)
            result = sweeps.search(initial, depth, passes=WIDTH // 4, timer=timer)
        trace = result.best_state[2]
        path = [] if trace is None else trace.to_list()
        stats.total.attempts = result.nodes_expanded - 1
        score = result.best_score
    elif variant in ('incremental', 'diverse', 'adaptive'):
        solver = IncrementalBeamSearch[Board](
            moves, AdaptiveBeamWidth(WIDTH) if variant == 'adaptive' else WIDTH,
            group_key=(lambda state: state.pos) if variant == 'diverse' else None,
            group_limit=2, precomputed_delta=True,
        )
        selected = solver.search(Neighborhood(board, 0), depth, return_last=True, timer=timer)
        if board.pos != case.start or board.cells != list(case.rewards):
            raise ValueError('board was not restored')
        path = []
        for step in selected.moves:
            step.apply(board)
            path.append(board.pos)
        stats.total.attempts = selected.nodes_expanded - 1
        score = selected.best_score
    else:
        raise ValueError(f'unknown variant: {variant}')
    if timer is None and len(path) != depth:
        raise ValueError('incomplete path')
    return path, score
