# verification-helper: PROBLEM https://atcoder.jp/contests/abc397/tasks/abc397_d

from cplib.mathematics import FermatCubic

cubic = FermatCubic(int(input()), difference=True)
for x, y in cubic.integer_solutions():
    if x > 0 and y > 0:
        print(x, y)
        break
else:
    print(-1)
