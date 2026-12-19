# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_contest

from itertools import product

from cplib.mathematics import FPSAutomaton
from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp


def naive(s: str) -> list[int]:
    # Each completed run of dots is a problem. A trailing run is pending.
    points = [len(run) for run in s.split('|')[:-1]]
    counts = [0] * (sum(points) + 1)
    for scores in product(*[(0, x) for x in points]):
        counts[sum(scores)] += 1
    return counts


def solve(result: DPSearchResult, points: list[int]) -> int:
    m = result.automaton
    assert isinstance(m, FPSAutomaton), result.report()
    # The learned dot transition satisfies D² = (1 + x)D - xI. At a bar,
    # the state resets with multiplier 2 (empty run) or 1 + x (one dot).
    # Induction gives 1 + x^p for every run length p.
    assert m.final == ((1,), (1,))
    assert m.matrices['.'] == (((), (1,)), ((0, 998244352), (1, 1)))
    assert m.matrices['|'] == (((2,), ()), ((1, 1), ()))
    possible = 1
    for i in range(0, len(points), 29):
        poly = m.evaluate(''.join('.' * x + '|' for x in points[i : i + 29]))
        updated = 0
        for j, count in enumerate(poly):
            if count:
                updated |= possible << j
        possible = updated
    return possible.bit_count()


n = int(input())
points = list(map(int, input().split()))

# Count subsets in groups of at most 29. No coefficient reaches the
# modulus. Between groups combine supports, not modular multiplicities.
result = auto_dp(
    naive,
    '.|',
    output='fps',
    mod=998244353,
    options=DPSearchOptions(max_degree=1, max_length=6),
)
print(solve(result, points))
