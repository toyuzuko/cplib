# verification-helper: PROBLEM https://atcoder.jp/contests/arc156/tasks/arc156_a

from functools import cache
import sys

from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp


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


def fit() -> DPSearchResult:
    # None denotes unreachable configurations during inference.
    return auto_dp(
        naive,
        '01',
        kind='min_plus',
        options=DPSearchOptions(max_length=10),
        checks=[('011', None), ('0110', 3), ('111011100110101100101000000111', 8)],
    )


if __name__ == '__main__':
    result = fit()
    for _ in range(int(input())):
        n = int(sys.stdin.readline())
        answer = result.evaluate(sys.stdin.readline().strip())
        print(-1 if answer is None else answer)
