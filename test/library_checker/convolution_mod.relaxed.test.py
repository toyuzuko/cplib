# verification-helper: PROBLEM https://judge.yosupo.jp/problem/convolution_mod

from cplib.mathematics.convolution import RelaxedConvolutionMod
from cplib.tools.fastio import FastIO

N, M = FastIO.read_ints(2)
A = FastIO.read_ints(N) + [0] * (M - 1)
B = FastIO.read_ints(M) + [0] * (N - 1)

rc = RelaxedConvolutionMod()
FastIO.writeln(' '.join(str(rc.append(a, b)) for a, b in zip(A, B)))
