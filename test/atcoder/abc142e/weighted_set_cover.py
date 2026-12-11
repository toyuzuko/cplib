# verification-helper: PROBLEM https://atcoder.jp/contests/abc142/tasks/abc142_e

from cplib.optimization.setcover import WeightedSetCover
from cplib.tools.fastio import FastIO


n, m = FastIO.read_ints(2)
cover = WeightedSetCover(n)
for _ in range(m):
    price, count = FastIO.read_ints(2)
    cover.add_set((chest - 1 for chest in FastIO.read_ints(count)), price)

result = cover.solve()
FastIO.writeln(str(-1 if result is None else result.cost))
