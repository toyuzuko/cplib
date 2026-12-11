# verification-helper: PROBLEM https://atcoder.jp/contests/abc326/tasks/abc326_g

from cplib.optimization.project_selection import ProjectSelection
from cplib.tools.fastio import FastIO


n, m = FastIO.read_ints(2)
costs = FastIO.read_ints(n)
rewards = FastIO.read_ints(m)
model = ProjectSelection(4 * n + m)


def upgrade(skill: int, level: int) -> int:
    # Every skill starts at level 1. Only levels 2 through 5 need projects.
    return 4 * skill + level - 2


for skill, cost in enumerate(costs):
    for level in range(2, 6):
        model.add_profit(upgrade(skill, level), -cost)
        if level > 2:
            model.imply(upgrade(skill, level), upgrade(skill, level - 1))

for i, reward in enumerate(rewards):
    achievement = 4 * n + i
    model.add_profit(achievement, reward)
    for skill, level in enumerate(FastIO.read_ints(n)):
        if level > 1:
            model.imply(achievement, upgrade(skill, level))

FastIO.writeln(str(model.solve().value))
