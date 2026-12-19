# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_p

from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO


def naive(edges: list[tuple[int, int]]) -> int:
    n = len(edges) + 1
    return sum(all(not (mask >> u & mask >> v & 1) for u, v in edges) for mask in range(1 << n))


n = FastIO.read_int()
edges = [(FastIO.read_int() - 1, FastIO.read_int() - 1) for _ in range(n - 1)]

# Counts conditioned on the root color combine bilinearly when
# attaching a child. The two colors give the dimension bound.
result = auto_dp(naive, tree_format='edges', mod=10**9 + 7, dimension_bound=2)
FastIO.writeln(str(result.evaluate(edges)))
