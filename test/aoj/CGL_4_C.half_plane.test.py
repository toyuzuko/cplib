# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/library/4/CGL/4/CGL_4_C
# verification-helper: ERROR 1e-7

from cplib.geometry.integer import Line, Point, half_plane_intersection
from cplib.geometry.rational import polygon_area
from cplib.tools.fastio import FastIO


vertices = [Point(*FastIO.read_ints(2)) for _ in range(FastIO.read_int())]
sides = [Line(vertices[i - 1], p) for i, p in enumerate(vertices)]
for _ in range(FastIO.read_int()):
    cut = Line(Point(*FastIO.read_ints(2)), Point(*FastIO.read_ints(2)))
    result = half_plane_intersection(sides + [cut])
    assert result is not None
    FastIO.writeln(f'{float(polygon_area(result)):.12f}')
