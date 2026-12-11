# verification-helper: PROBLEM https://atcoder.jp/contests/abc314/tasks/abc314_h
# verification-helper: ERROR 1e-5

from cplib.geometry.floating import Point, Segment, distance_sp
from cplib.optimization.convex import golden_section_search
from cplib.tools.fastio import FastIO


segments: list[Segment] = []
for _ in range(FastIO.read_int()):
    a, b, c, d = FastIO.read_ints(4)
    segments.append(Segment(Point(a, b), Point(c, d)))


def best_radius(x: float) -> float:
    def radius(y: float) -> float:
        center = Point(x, y)
        return max(distance_sp(segment, center) for segment in segments)

    # Distance to a segment is convex, as is the maximum over all segments.
    y = golden_section_search(radius, 0, 1000)
    return radius(y)


x = golden_section_search(best_radius, 0, 1000)
FastIO.writeln(str(best_radius(x)))
