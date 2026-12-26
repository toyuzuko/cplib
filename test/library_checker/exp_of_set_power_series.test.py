# verification-helper: PROBLEM https://judge.yosupo.jp/problem/exp_of_set_power_series

from cplib.mathematics.subset import SubsetConvolution
from cplib.tools.fastio import FastIO

N = FastIO.read_int()
A = FastIO.read_ints(1 << N)
FastIO.writeln(' '.join(map(str, SubsetConvolution.exp(N, A))))
