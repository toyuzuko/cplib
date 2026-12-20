# verification-helper: PROBLEM https://atcoder.jp/contests/abc293/tasks/abc293_g

from itertools import combinations

from cplib.tools.auto_dp import auto_range
from cplib.tools.fastio import FastIO


def naive(a: tuple[int, ...]) -> int:
    return sum(x == y == z for x, y, z in combinations(a, 3))


n, q = FastIO.read_ints(2)
a = FastIO.read_ints(n)
queries: list[tuple[int, int]] = []
for _ in range(q):
    l, r = FastIO.read_ints(2)
    queries.append((l - 1, r))

# Each value with frequency f contributes C(f, 3).
result = auto_range(naive)
FastIO.writeln('\n'.join(map(str, result.solve(a, queries))))
