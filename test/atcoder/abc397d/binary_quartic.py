# verification-helper: PROBLEM https://atcoder.jp/contests/abc397/tasks/abc397_d

from bisect import bisect_left

from cplib.mathematics import BinaryQuartic

n = int(input())
# For d = x-y, 4n = d³ + 3d(x+y)². Set w = 3d(x+y) to clear the denominator.
limit = bisect_left(range(10**6+1), n, key=lambda d: d**3) - 1
curve = BinaryQuartic(a=-3, d=12*n)
for d, w in curve.integer_points(1, limit):
    y, remainder = divmod(w-3*d*d, 6*d)
    if not remainder and y > 0:
        print(y+d, y)
        break
else:
    print(-1)
