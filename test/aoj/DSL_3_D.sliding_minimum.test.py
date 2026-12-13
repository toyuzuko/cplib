# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/library/3/DSL/3/DSL_3_D

from cplib.sequence import sliding_minimum
from cplib.tools.fastio import FastIO


n, k = FastIO.read_ints(2)
FastIO.writeln(' '.join(map(str, sliding_minimum(FastIO.read_ints(n), k))))
