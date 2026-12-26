# verification-helper: PROBLEM https://judge.yosupo.jp/problem/assignment

from cplib.graph.matching import linear_sum_assignment
from cplib.tools.fastio import FastIO


N = FastIO.read_int()
A = [FastIO.read_ints(N) for _ in range(N)]

result = linear_sum_assignment(A)

FastIO.writeln(f'{result.weight}')

FastIO.writeln(' '.join(str(v) for _, v in result.edges))
