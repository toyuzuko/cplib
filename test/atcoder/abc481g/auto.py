# verification-helper: PROBLEM https://atcoder.jp/contests/abc481/tasks/abc481_g

from itertools import product
import sys

from cplib.tools.auto_dp import auto_dp


def naive(rows: list[tuple[int, ...]]) -> list[int]:
    columns = zip(*(sorted(values) for values in product(*rows)))
    return [sum(column) % 998244353 for column in columns]


if __name__ == '__main__':
    sample = [(1000, 3000), (5000, 8000), (2000, 9000)]
    result = auto_dp(naive, choices=2, checks=[(sample, [14000, 36000, 62000])])
    n = int(input())
    rows = [tuple(map(int, sys.stdin.readline().split())) for _ in range(n)]
    answer = result.evaluate(rows)
    assert isinstance(answer, list)
    print(*answer, sep='\n')
