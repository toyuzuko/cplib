"""Compare a greedy walk and beam search with the same depth cap."""

from __future__ import annotations

from cplib.heuristic import SearchStats, TimeManager
from main import SIZE, output, parse, search


def solve(
    case: str,
    variant: str,
    seed: int,
    iterations: int | None,
    timer: TimeManager | None,
    stats: SearchStats,
    *,
    width: int = 64,
) -> str:
    board = parse(case)
    depth = SIZE * SIZE - 1 if iterations is None else iterations
    if variant == 'greedy':
        state = board.start
        for _ in range(depth):
            if timer is not None and timer.is_timeout():
                break
            choices = list(board.expand(state))
            if not choices:
                break
            stats.total.attempts += len(choices)
            state = max(choices, key=lambda child: child.score)
        return output(state)
    if variant != 'beam':
        raise ValueError(f'unknown variant: {variant}')
    result = search(board, width=width, max_depth=depth, timer=timer)
    stats.total.attempts = result.nodes_expanded - 1
    return output(result.best_state)
