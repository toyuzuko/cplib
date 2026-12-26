# verification-helper: PROBLEM https://atcoder.jp/contests/abc296/tasks/abc296_h

from cplib.graph import connected_grid_dp
from cplib.tools.fastio import FastIO


def paint(cost: int, cell: str, selected: bool) -> int | None:
    if cell == '#':
        return cost if selected else None
    return cost + int(selected)


N, M = FastIO.read_ints(2)
grid = [FastIO.read() for _ in range(N)]
answer = connected_grid_dp(grid, 0, paint, min)
assert answer is not None
FastIO.writeln(str(answer))
