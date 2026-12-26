# verification-helper: PROBLEM https://atcoder.jp/contests/abc315/tasks/abc315_h

from cplib.mathematics import RelaxedConvolutionMod
from cplib.tools.fastio import FastIO

MOD = 998244353
N = FastIO.read_int()
A = FastIO.read_ints(N)

rc = RelaxedConvolutionMod()
f = 1
total = 0
answer: list[int] = []
for a in A:
    total = (total + rc.append(f, f)) % MOD
    f = a * total % MOD
    answer.append(f)
FastIO.writeln(' '.join(map(str, answer)))
