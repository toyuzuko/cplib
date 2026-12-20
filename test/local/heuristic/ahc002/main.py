"""AHC002. Rank paths by the sum of visited cell scores.

https://atcoder.jp/contests/ahc002/tasks/ahc002_a
"""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
import sys

from cplib.heuristic import BeamSearch, BeamSearchResult, TimeManager, Trace

SIZE = 50
DIRECTIONS = (('U', -1, 0), ('D', 1, 0), ('L', 0, -1), ('R', 0, 1))


@dataclass(slots=True)
class State:
    row: int
    col: int
    seen: int
    score: int
    path: Trace[str] | None = None


@dataclass(slots=True)
class Board:
    tiles: list[list[int]]
    points: list[list[int]]
    start: State

    def expand(self, state: State) -> Iterator[State]:
        for action, dr, dc in DIRECTIONS:
            r, c = state.row + dr, state.col + dc
            if not (0 <= r < SIZE and 0 <= c < SIZE):
                continue
            bit = 1 << self.tiles[r][c]
            if state.seen & bit:
                continue
            yield State(r, c, state.seen | bit, state.score + self.points[r][c], Trace(action, state.path))


def parse(text: str) -> Board:
    lines = iter(text.splitlines())
    r, c = map(int, next(lines).split())
    tiles = [list(map(int, next(lines).split())) for _ in range(SIZE)]
    points = [list(map(int, next(lines).split())) for _ in range(SIZE)]
    start = State(r, c, 1 << tiles[r][c], points[r][c])
    return Board(tiles, points, start)


def search(
    board: Board,
    *,
    width: int = 64,
    max_depth: int = SIZE * SIZE - 1,
    timer: TimeManager | None = None,
) -> BeamSearchResult[State]:
    beam = BeamSearch[State](board.expand, lambda state: state.score, width)
    # A high-scoring dead end can beat a longer path.
    return beam.search([board.start], max_depth, timer=timer)


def output(state: State) -> str:
    return ('' if state.path is None else ''.join(state.path.to_list())) + '\n'


if __name__ == '__main__':
    timer = TimeManager(1.75)
    board = parse(sys.stdin.read())
    sys.stdout.write(output(search(board, timer=timer).best_state))
