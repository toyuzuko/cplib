# verification-helper: PROBLEM https://atcoder.jp/contests/abc389/tasks/abc389_d

from cplib.mathematics import PlaneConic

r = int(input())
# For i,j >= 0 the farthest corner is (i+1/2, j+1/2).
disk = PlaneConic(4, 0, 4, 4, 4, 2 - 4*r*r)
quarter = disk.count_integer_points_inside(x_min=0, y_min=0)
# Each positive half-axis has r-1 centers. Count the origin once.
print(4 * (quarter - r) + 1)
