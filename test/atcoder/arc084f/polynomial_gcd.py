# verification-helper: PROBLEM https://atcoder.jp/contests/arc084/tasks/arc084_d

from cplib.mathematics import BinaryExtensionField, FormalPowerSeriesBinaryField


gf2 = BinaryExtensionField(1, 0b11)


def polynomial(bits: str) -> FormalPowerSeriesBinaryField:
    return FormalPowerSeriesBinaryField(map(int, reversed(bits)), field=gf2)


n, bits = input().split()
# A left shift multiplies by X, so the obtainable polynomials are exactly
# the multiples of the gcd, including zero.
g = polynomial(input())
for _ in range(int(n)-1):
    g = g.gcd(polynomial(input()))

# Each prefix above the low d bits has exactly one completion divisible
# by g. Clearing the remainder gives the completion for the prefix of x.
d = len(g)-1
x = int(bits, 2)
rem = polynomial(bits) % g
r = sum(b << i for i, b in enumerate(rem.coef))
print(((x >> d) + ((x ^ r) <= x)) % 998244353)
