# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/library/3/DSL/3/DSL_3_A

from cplib.sequence.window import shortest_sum_at_least
from cplib.tools.fastio import FastIO


N, S = FastIO.read_ints(2)
A = FastIO.read_ints(N)

FastIO.writeln(f'{shortest_sum_at_least(A, S)}')
