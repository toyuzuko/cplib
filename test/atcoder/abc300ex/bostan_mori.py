# verification-helper: PROBLEM https://atcoder.jp/contests/abc300/tasks/abc300_h

from cplib.mathematics import FormalPowerSeriesMod as FPS, coefficient_of_rational_polynomial
from cplib.tools.fastio import FastIO

K, N = FastIO.read_ints(2)
# Coefficients of Q(x) * (1 + x + ... + x^(K-1)) below degree K.
p = FPS([1 - i for i in range(K)])
q = FPS([1] + [-1] * K)
FastIO.writeln(str(coefficient_of_rational_polynomial(p, q, N, free_bits=N)))
