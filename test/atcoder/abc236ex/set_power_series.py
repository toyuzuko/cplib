# verification-helper: PROBLEM https://atcoder.jp/contests/abc236/tasks/abc236_h

from math import lcm

from cplib.mathematics import SubsetConvolution
from cplib.tools.fastio import FastIO

N, M = FastIO.read_ints(2)
D = FastIO.read_ints(N)
mod = SubsetConvolution.get_mod()

# A block of k equal entries contributes (-1)^(k-1) (k-1)! by inclusion-exclusion.
sign = [0, 1]
for k in range(2, N + 1):
    sign.append(-(k - 1) * sign[-1] % mod)
multiples = [1] * (1 << N)
weights = [0] * (1 << N)
for mask in range(1, 1 << N):
    bit = mask & -mask
    step = lcm(multiples[mask ^ bit], D[bit.bit_length() - 1])
    multiples[mask] = min(step, M + 1)
    weights[mask] = sign[mask.bit_count()] * (M // step) % mod

FastIO.writeln(str(SubsetConvolution.exp(N, weights)[-1]))
