# verification-helper: PROBLEM https://atcoder.jp/contests/abc234/tasks/abc234_h

from cplib.geometry.integer import Point, point_pairs_within_distance
from cplib.tools.fastio import FastIO

N, K = FastIO.read_ints(2)
points = [Point(*FastIO.read_ints(2)) for _ in range(N)]
pairs = sorted(point_pairs_within_distance(points, K))
FastIO.writeln(str(len(pairs)))
for i, j in pairs:
    FastIO.writeln(f'{i + 1} {j + 1}')
