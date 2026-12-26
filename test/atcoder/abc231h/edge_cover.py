# verification-helper: PROBLEM https://atcoder.jp/contests/abc231/tasks/abc231_h

from cplib.graph import minimum_weight_bipartite_edge_cover
from cplib.tools.fastio import FastIO

H, W, N = FastIO.read_ints(3)
edges: list[tuple[int, int, int]] = []
for _ in range(N):
    a, b, c = FastIO.read_ints(3)
    edges.append((a - 1, b - 1, c))

cover = minimum_weight_bipartite_edge_cover(H, W, edges)
assert cover is not None
FastIO.writeln(str(cover.weight))
