# verification-helper: PROBLEM https://judge.yosupo.jp/problem/convolution_mod

from cplib.mathematics.convolution import ConvolutionMod
from cplib.tools.fastio import FastIO

N, M = FastIO.read_ints(2)
A = FastIO.read_ints(N)
B = FastIO.read_ints(M)

conv = ConvolutionMod.convolution(A, B)

FastIO.writeln(' '.join(map(str, conv)))
