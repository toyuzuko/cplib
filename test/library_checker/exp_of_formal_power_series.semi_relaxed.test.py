# verification-helper: PROBLEM https://judge.yosupo.jp/problem/exp_of_formal_power_series

from cplib.mathematics.convolution import SemiRelaxedConvolutionMod
from cplib.tools.fastio import FastIO

MOD = 998244353
N = FastIO.read_int()
A = FastIO.read_ints(N)

# B = exp(A) satisfies B' = A' * B. The coefficient at i - 1 is i * B[i].
rc = SemiRelaxedConvolutionMod([i * A[i] for i in range(1, N)])
B = [1]
for i in range(1, N):
    B.append(rc.append(B[-1]) * pow(i, -1, MOD) % MOD)
FastIO.writeln(' '.join(map(str, B)))
