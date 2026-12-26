# verification-helper: PROBLEM https://atcoder.jp/contests/abc216/tasks/abc216_h

from cplib.mathematics import FactorialMod, LinearAlgebraFp
from cplib.tools.fastio import FastIO

MOD = 998244353
K, N = FastIO.read_ints(2)
starts = FastIO.read_ints(K)
width = starts[-1] - starts[0] + N + 1
paths = LinearAlgebraFp(K, width)
factorials = FactorialMod(N)
for i, x in enumerate(starts):
    for step in range(N + 1):
        paths[i, x - starts[0] + step] = factorials.comb(N, step)

# Robots cannot exchange their order without first meeting.
answer = paths.lgv() * pow(2, -N * K, MOD) % MOD
FastIO.writeln(str(answer))
