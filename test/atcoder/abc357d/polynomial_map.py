# verification-helper: PROBLEM https://atcoder.jp/contests/abc357/tasks/abc357_d

from cplib.mathematics import PolynomialMap

n = int(input())
base = 10**len(str(n))


def step(x: int) -> int:
    return base*x+n


append = PolynomialMap(1, step)
print(append.linearize().pow_vec(n, [0])[0])
