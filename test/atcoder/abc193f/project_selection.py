# verification-helper: PROBLEM https://atcoder.jp/contests/abc193/tasks/abc193_f

from cplib.optimization.project_selection import ProjectSelection
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
edges = 2 * n * (n - 1)
model = ProjectSelection(n * n)
# Flip colors on alternating cells. A disagreement then loses one point.
# Matching any fixed color is worth more than all edge penalties together.
bonus = edges + 1
baseline = 0
for i in range(n):
    for j, color in enumerate(FastIO.read()):
        cell = i * n + j
        if color != '?':
            selected = (color == 'B') ^ bool((i + j) % 2)
            model.add_profit(cell, bonus if selected else -bonus)
            if selected:
                baseline += bonus
        if j:
            model.add_disagreement_cost(cell - 1, cell, 1)
        if i:
            model.add_disagreement_cost(cell - n, cell, 1)

FastIO.writeln(str(edges + model.solve().value - baseline))
