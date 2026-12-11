# verification-helper: PROBLEM https://atcoder.jp/contests/abc292/tasks/abc292_f
# verification-helper: ERROR 1e-9

from math import cos, pi, sin

from cplib.optimization.convex import golden_section_search
from cplib.tools.fastio import FastIO


height, width = FastIO.read_ints(2)


def side_length(angle: float) -> float:
    # By symmetry 0 <= angle <= pi/6. The width limit increases with
    # angle and the height limit decreases, so their minimum is unimodal.
    return min(width / cos(angle), height / sin(pi / 3 + angle))


angle = golden_section_search(side_length, 0, pi / 6, maximize=True)
FastIO.writeln(str(side_length(angle)))
