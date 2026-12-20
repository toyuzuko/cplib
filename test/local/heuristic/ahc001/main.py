"""AHC001. Start with one cell per ad and move one side at a time.

https://atcoder.jp/contests/ahc001/tasks/ahc001_a
"""

from __future__ import annotations

from dataclasses import dataclass
import sys

from cplib.heuristic import (
    Annealer, AnnealingRng, HillClimbing, Neighborhood, SearchStats, TimeManager, XorShift,
)

Ad = tuple[int, int, int]
Rect = tuple[int, int, int, int]


def parse(text: str) -> list[Ad]:
    data = iter(map(int, text.split()))
    return [(next(data), next(data), next(data)) for _ in range(next(data))]


def initial(ads: list[Ad]) -> list[Rect]:
    return [(x, y, x + 1, y + 1) for x, y, _ in ads]


def satisfaction(rect: Rect, target: int) -> float:
    # All moves retain the requested point.
    a, b, c, d = rect
    area = (c - a) * (d - b)
    return 1 - (1 - min(area, target) / max(area, target)) ** 2


@dataclass(slots=True)
class Resize:
    index: int
    before: Rect
    after: Rect
    delta: float

    def apply(self, state: list[Rect]) -> None:
        state[self.index] = self.after

    def revert(self, state: list[Rect]) -> None:
        state[self.index] = self.before

    def score_delta(self) -> float:
        return self.delta


def propose(ads: list[Ad], state: list[Rect], rng: AnnealingRng, step: int) -> Resize:
    i = rng.randrange(len(state))
    x, y, target = ads[i]
    old = state[i]
    sides = list(old)
    sides[rng.randrange(4)] += rng.randint(-step, step)
    a, b, c, d = sides

    # Count an infeasible draw as one attempt, even on a completely packed board.
    if not (0 <= a <= x < c <= 10000 and 0 <= b <= y < d <= 10000):
        return Resize(i, old, old, 0)
    for j, (l, t, r, u) in enumerate(state):
        if i != j and a < r and l < c and b < u and t < d:
            return Resize(i, old, old, 0)
    new = (a, b, c, d)
    return Resize(i, old, new, satisfaction(new, target) - satisfaction(old, target))


def optimize(
    ads: list[Ad],
    solver: Annealer | HillClimbing,
    *,
    step: int = 128,
    iterations: int | None = None,
    timer: TimeManager | None = None,
    stats: SearchStats | None = None,
) -> list[Rect]:
    rects = initial(ads)
    score = sum(satisfaction(rect, ad[2]) for rect, ad in zip(rects, ads))
    result = solver.run_moves(
        Neighborhood(rects, score),
        lambda state, rng: propose(ads, state, rng, step),
        iterations, timer=timer, check_interval=32,
        copy_state=lambda state: state.copy(), stats=stats,
    )
    return result.best_state


def output(rects: list[Rect]) -> str:
    return ''.join(f'{a} {b} {c} {d}\n' for a, b, c, d in rects)


if __name__ == '__main__':
    timer = TimeManager(4.5)
    ads = parse(sys.stdin.read())
    solver = Annealer(0.03, 0.0001, rng=XorShift(42))
    sys.stdout.write(output(optimize(ads, solver, timer=timer)))
