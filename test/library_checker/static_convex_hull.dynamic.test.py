# verification-helper: PROBLEM https://judge.yosupo.jp/problem/static_convex_hull

from cplib.geometry.integer import DynamicConvexHull, Point
from cplib.tools.fastio import FastIO


for _ in range(FastIO.read_int()):
    dynamic = DynamicConvexHull()
    for _ in range(FastIO.read_int()):
        dynamic.add(Point(*FastIO.read_ints(2)))
    hull = dynamic.hull()
    FastIO.writeln(str(len(hull)))
    for p in hull:
        FastIO.writeln(f'{p.x} {p.y}')
