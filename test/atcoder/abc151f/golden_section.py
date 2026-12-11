# verification-helper: PROBLEM https://atcoder.jp/contests/abc151/tasks/abc151_f
# verification-helper: ERROR 1e-6

from math import sqrt

from cplib.optimization.convex import golden_section_search
from cplib.tools.fastio import FastIO


points = [FastIO.read_ints(2) for _ in range(FastIO.read_int())]


def best_squared_radius(x: float) -> float:
    def radius_squared(y: float) -> float:
        return max((x - a) ** 2 + (y - b) ** 2 for a, b in points)

    y = golden_section_search(radius_squared, 0, 1000)
    return radius_squared(y)


# The maximum squared distance is jointly convex. Minimizing over y
# preserves convexity in x. The input bounding box contains an optimum.
x = golden_section_search(best_squared_radius, 0, 1000)
FastIO.writeln(str(sqrt(best_squared_radius(x))))
