# verification-helper: PROBLEM https://atcoder.jp/contests/abc277/tasks/abc277_h

from cplib.optimization import BoundedIntegerTwoSatSolver
from cplib.tools.fastio import FastIO

N, M, Q = FastIO.read_ints(3)
solver = BoundedIntegerTwoSatSolver(N, M)
for _ in range(Q):
    a, b, lower, upper = FastIO.read_ints(4)
    solver.add_sum(a - 1, b - 1, lower, upper)
answer = solver.solve()
FastIO.writeln('-1' if answer is None else ' '.join(map(str, answer)))
