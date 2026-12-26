# verification-helper: PROBLEM https://atcoder.jp/contests/abc191/tasks/abc191_d

from cplib.mathematics import PlaneConic, Rational

# Each input has at most four digits after the decimal point.
scale = 10**4
x, y, r = ((Rational.from_string(s) * scale).as_integer_ratio()[0] for s in input().split())
disk = PlaneConic(scale**2, 0, scale**2, -2*x*scale, -2*y*scale, x*x + y*y - r*r)
print(disk.count_integer_points_inside())
