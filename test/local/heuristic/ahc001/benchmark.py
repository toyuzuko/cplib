"""Compare one-cell ads, hill climbing and annealing on identical inputs."""

from __future__ import annotations

from cplib.heuristic import Annealer, HillClimbing, SearchStats, TimeManager, XorShift
from main import initial, optimize, output, parse


def solve(
    case: str,
    variant: str,
    seed: int,
    iterations: int | None,
    timer: TimeManager | None,
    stats: SearchStats,
    *,
    step: int = 128,
    start_temp: float = 0.03,
    end_temp: float = 0.0001,
) -> str:
    ads = parse(case)
    if variant == 'initial':
        return output(initial(ads))
    if variant == 'hill':
        solver = HillClimbing(rng=XorShift(seed))
    elif variant == 'anneal':
        solver = Annealer(start_temp, end_temp, rng=XorShift(seed))
    else:
        raise ValueError(f'unknown variant: {variant}')
    return output(optimize(ads, solver, step=step, iterations=iterations, timer=timer, stats=stats))
