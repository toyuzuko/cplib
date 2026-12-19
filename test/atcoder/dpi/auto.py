# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_i

from itertools import product
from math import prod

from cplib.mathematics import FPSAutomaton
from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp

MOD = 998244353


def naive(coins: tuple[tuple[str, int], ...]) -> list[int]:
    # Count equiprobable outcomes of 100-sided dice by number of heads.
    counts = [0] * (len(coins) + 1)
    for bits in product((0, 1), repeat=len(coins)):
        counts[sum(bits)] += prod(p if bit else 100 - p for bit, (_, p) in zip(bits, coins))
    return [x % MOD for x in counts]


def solve(result: DPSearchResult, points: list[int]) -> float:
    m = result.automaton
    assert isinstance(m, FPSAutomaton), result.report()
    # Verify the learned product on all possible individual inputs.
    assert m.dimension == 1 and result.evaluate([]) == [1]
    assert all(result.evaluate([('C', x)]) == [100 - x, x] for x in range(1, 100))
    # Four coins have 100^4 < MOD outcomes. Convert before the next block
    # to keep the correct real probability instead of a modular residue.
    dp = [1.0]
    for i in range(0, len(points), 4):
        block = points[i : i + 4]
        counts = m.evaluate(('C', p) for p in block)
        nxt = [0.0] * (len(dp) + len(block))
        for hits, count in enumerate(counts):
            prob = count / 100 ** len(block)
            for j, value in enumerate(dp):
                nxt[j + hits] += prob * value
        dp = nxt
    return sum(dp[len(points) // 2 + 1 :])


n = int(input())
points = [round(float(x) * 100) for x in input().split()]

result = auto_dp(
    naive,
    'C',
    weights=[1, 50, 99],
    output='fps',
    mod=MOD,
    options=DPSearchOptions(max_length=3, max_degree=1, max_weight_degree=1),
)
print(solve(result, points))
