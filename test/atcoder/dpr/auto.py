# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_r

from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO


def naive(u: int) -> list[int]:
    return edges[u]


n, k = FastIO.read_ints(2)
edges = [[v for v, flag in enumerate(FastIO.read_ints(n)) if flag] for _ in range(n)]
# One extra step chooses the initial vertex. The last vertex is free.
edges.append(list(range(n)))

result = auto_dp(naive, kind='states', initial=n, mod=10**9 + 7)
FastIO.writeln(str(result.evaluate(k + 1)))
