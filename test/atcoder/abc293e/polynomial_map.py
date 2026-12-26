# verification-helper: PROBLEM https://atcoder.jp/contests/abc293/tasks/abc293_e

from cplib.mathematics import PolynomialMap

a, x, m = map(int, input().split())


def multiply(t: int) -> int:
    return a*t


if m == 1:
    print(0)
else:
    # State i is a**i. Summing the first x states needs no division.
    plan = PolynomialMap(1, multiply, m).linearize()
    print(plan.sum_vec(x, [1])[0])
