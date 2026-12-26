# verification-helper: PROBLEM https://judge.yosupo.jp/problem/inv_of_formal_power_series

from cplib.mathematics.convolution import RelaxedConvolutionMod
from cplib.tools.fastio import FastIO

MOD = 998244353
N = FastIO.read_int()
A = FastIO.read_ints(N)

# A * B = 1. At degree n > 0, append returns the sum excluding A[0] * B[n].
rc = RelaxedConvolutionMod()
inv = pow(A[0], -1, MOD)
B = [inv]
for i in range(1, N):
    B.append(-inv * rc.append(A[i], B[-1]) % MOD)
FastIO.writeln(' '.join(map(str, B)))
