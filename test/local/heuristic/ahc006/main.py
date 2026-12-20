"""AHC006. Pick up all 50 orders first, then visit their destinations.

https://atcoder.jp/contests/ahc006/tasks/ahc006_a
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
import sys

from cplib.heuristic import (
    Annealer, AnnealingRng, BeamSearch, Neighborhood, NeighborhoodSelector,
    SearchStats, TimeManager, XorShift, hybrid_search,
)

Point = tuple[int, int]
N = 1000
K = 50


def parse(text: str) -> list[Point]:
    # Node 0 is the office. Order i uses nodes i and N + i.
    rows = [tuple(map(int, line.split())) for line in text.splitlines()]
    return [(400, 400)] + [(a, b) for a, b, _, _ in rows] + [(c, d) for _, _, c, d in rows]


def distance(a: Point, b: Point) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def length(points: list[Point], route: list[int]) -> int:
    return sum(distance(points[a], points[b]) for a, b in zip(route, route[1:]))


def initial() -> list[int]:
    return [0, *range(1, K + 1), *range(N + 1, N + K + 1), 0]


def construct(points: list[Point], width: int, timer: TimeManager | None) -> Neighborhood[list[int]]:
    route = initial()
    if width:
        # Reorder each half independently. Append any unvisited stops on timeout.
        for first in (1, K + 1):
            stops = route[first:first + K]

            def expand(state: tuple[int, list[int]]) -> Iterator[tuple[int, list[int]]]:
                cost, path = state
                for stop in stops:
                    if stop not in path:
                        yield cost + distance(points[path[-1]], points[stop]), path + [stop]

            beam = BeamSearch[tuple[int, list[int]]](expand, lambda s: s[0], width, maximize=False)
            result = beam.search([(0, [route[first - 1]])], K, return_last=True, timer=timer)
            prefix = result.best_state[1][1:]
            route[first:first + K] = prefix + [v for v in stops if v not in prefix]
    return Neighborhood(route, length(points, route))


@dataclass(slots=True)
class Reverse:
    left: int
    right: int
    delta: int

    def apply(self, state: list[int]) -> None:
        state[self.left:self.right + 1] = state[self.right:self.left - 1:-1]

    def revert(self, state: list[int]) -> None:
        self.apply(state)

    def score_delta(self) -> int:
        return self.delta


@dataclass(slots=True)
class Replace:
    pickup: int
    drop: int
    before: int
    after: int
    points: list[Point]
    delta: int = 0

    def apply(self, state: list[int]) -> None:
        # Sequential updates also handle two adjacent stops sharing an edge.
        self.delta = 0
        p = self.points
        for i, node in ((self.pickup, self.after), (self.drop, N + self.after)):
            a, b = p[state[i - 1]], p[state[i + 1]]
            old = p[state[i]]
            self.delta += distance(a, p[node]) + distance(p[node], b) - distance(a, old) - distance(old, b)
            state[i] = node

    def revert(self, state: list[int]) -> None:
        state[self.pickup] = self.before
        state[self.drop] = N + self.before

    def score_delta(self) -> int:
        return self.delta


def optimize(
    points: list[Point],
    iterations: int | None,
    *,
    width: int = 0,
    seed: int = 42,
    timer: TimeManager | None = None,
    stats: SearchStats | None = None,
) -> list[int]:
    def reverse(state: list[int], rng: AnnealingRng) -> Reverse:
        start = 1 + K * rng.randrange(2)
        i = rng.randrange(K)
        j = rng.randrange(K - 1)
        j += j >= i
        left, right = start + min(i, j), start + max(i, j)
        a, b = points[state[left - 1]], points[state[left]]
        c, d = points[state[right]], points[state[right + 1]]
        return Reverse(left, right, distance(a, c) + distance(b, d) - distance(a, b) - distance(c, d))

    def replace(state: list[int], rng: AnnealingRng) -> Replace:
        i = 1 + rng.randrange(K)
        new = 1 + rng.randrange(N)
        if new in state:
            new = state[i]
        return Replace(i, state.index(N + state[i]), state[i], new, points)

    moves = NeighborhoodSelector[list[int]]({'reverse': (1, reverse), 'replace': (1, replace)})
    result = hybrid_search(
        lambda phase: construct(points, width, phase),
        Annealer(80.0, 0.5, maximize=False, rng=XorShift(seed)),
        moves, iterations, copy_state=lambda state: state.copy(), timer=timer, stats=stats,
    )
    return result.best_state


def output(points: list[Point], route: list[int]) -> str:
    orders = ' '.join(map(str, route[1:K + 1]))
    path = ' '.join(f'{points[i][0]} {points[i][1]}' for i in route)
    return f'{K} {orders}\n{len(route)} {path}\n'


if __name__ == '__main__':
    points = parse(sys.stdin.read())
    sys.stdout.write(output(points, optimize(points, 250_000)))
