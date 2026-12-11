# verification-helper: PROBLEM https://atcoder.jp/contests/abc193/tasks/abc193_f
"""Max-SAT formulation for small boards. See min_cut.py for the full constraints."""

from cplib.optimization.maxsat import MaxSatSolver
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
solver = MaxSatSolver(n * n)


def score_edge(u: int, v: int) -> None:
    # One clause always holds. Both hold exactly when the colors differ.
    solver.add_soft_clause([(u, True), (v, True)])
    solver.add_soft_clause([(u, False), (v, False)])


for i in range(n):
    for j, color in enumerate(FastIO.read()):
        cell = i * n + j
        if color != '?':
            solver.add_hard_clause([(cell, color == 'B')])
        if j:
            score_edge(cell - 1, cell)
        if i:
            score_edge(cell - n, cell)

score = solver.solve().value
assert score is not None
FastIO.writeln(str(score - 2 * n * (n - 1)))
