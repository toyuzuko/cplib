# verification-helper: PROBLEM https://atcoder.jp/contests/abc397/tasks/abc397_d

from bisect import bisect_left

from cplib.mathematics import PlaneCubic

n = int(input())
# d = x-y gives d³ + 3d²y + 3dy² = n. Positive y implies d³ < n.
limit = bisect_left(range(10**6+1), n, key=lambda d: d**3) - 1
curve = PlaneCubic(a=1, b=3, c=3, j=-n)
for d, y in curve.integer_points(1, limit):
    if y > 0:
        print(y+d, y)
        break
else:
    print(-1)
