# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_h

from cplib.mathematics import WeightedAutomaton
from cplib.tools.auto_dp import auto_dp

MOD = 10**9 + 7


def naive(row: str) -> int:
    # 1 starts a path from above, 0 is open, # blocks passage.
    # Enumerate the possible starting columns for a path to the right end.
    return sum(c == '1' and '#' not in row[j:] for j, c in enumerate(row))


def solve(grid: list[str]) -> int:
    # Only a constant and the number of paths to the current cell are needed.
    r = auto_dp(naive, '01#', kind='word', dimension_bound=2, mod=MOD)
    m = r.automaton
    assert isinstance(m, WeightedAutomaton), r.report()
    dp = [1] + [0] * (len(grid[0]) - 1)
    for row in grid:
        state = list(m.initial)
        for j, cell in enumerate(row):
            if cell == '#':
                state = m.step(state, '#')
            else:
                # Each incoming path contributes independently, so interpolate
                # the learned updates for zero and one incoming path.
                a, b = m.step(state, '0'), m.step(state, '1')
                state = [(x + dp[j] * (y - x)) % MOD for x, y in zip(a, b)]
            dp[j] = m.output(state)
    return dp[-1]


if __name__ == '__main__':
    h, w = map(int, input().split())
    print(solve([input().strip() for _ in range(h)]))
