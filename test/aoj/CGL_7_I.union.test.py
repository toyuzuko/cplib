# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/library/4/CGL/7/CGL_7_I
# verification-helper: ERROR 1e-6

from math import pi

from cplib.geometry.floating import Circle, Point, circle_union_area
from cplib.tools.fastio import FastIO


disks = [Circle(Point(*FastIO.read_ints(2)), FastIO.read_int()) for _ in range(2)]
area = pi * sum(c.radius**2 for c in disks) - circle_union_area(disks)
FastIO.writeln(f'{area:.20f}')
