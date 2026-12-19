# verification-helper: PROBLEM https://atcoder.jp/contests/arc156/tasks/arc156_a

from functools import cache

from cplib.tools.auto_dp import DPSearchOptions, auto_dp
from cplib.tools.fastio import FastIO


@cache
def distances(n: int) -> list[int | None]:
    # Flips are reversible. One BFS from zero answers every query of length n.
    moves = [(1 << i) | (1 << j) for j in range(n) for i in range(j - 1)]
    dist: list[int | None] = [None] * (1 << n)
    dist[0] = 0
    queue = [0]
    for x in queue:
        d = dist[x]
        assert d is not None
        for move in moves:
            y = x ^ move
            if dist[y] is None:
                dist[y] = d + 1
                queue.append(y)
    return dist


def naive(word: str) -> int | None:
    return distances(len(word))[int(word or '0', 2)]


t = FastIO.read_int()

# None denotes unreachable configurations during inference.
result = auto_dp(
    naive,
    '01',
    objective='min',
    options=DPSearchOptions(max_length=10),
    checks=[('011', None), ('0110', 3), ('111011100110101100101000000111', 8)],
)
for _ in range(t):
    n = FastIO.read_int()
    answer = result.evaluate(FastIO.read())
    FastIO.writeln('-1' if answer is None else str(answer))
