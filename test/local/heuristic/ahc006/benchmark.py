"""Compare a fixed route, construction, annealing and their combination."""

from __future__ import annotations

from cplib.heuristic import SearchStats, TimeManager
from main import construct, initial, optimize, output, parse


def solve(
    case: str,
    variant: str,
    seed: int,
    iterations: int | None,
    timer: TimeManager | None,
    stats: SearchStats,
    *,
    width: int = 4,
) -> str:
    points = parse(case)
    if variant == 'initial':
        route = initial()
    elif variant == 'beam':
        route = construct(points, width, timer).state
    elif variant in ('anneal', 'hybrid'):
        route = optimize(points, iterations, width=0 if variant == 'anneal' else width,
                         seed=seed, timer=timer, stats=stats)
    else:
        raise ValueError(f'unknown variant: {variant}')
    return output(points, route)
