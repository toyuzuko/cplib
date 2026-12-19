# verification-helper: PROBLEM https://atcoder.jp/contests/arc116/tasks/arc116_b

from itertools import combinations

from cplib.tools.auto_dp import auto_dp


def naive(values: tuple[int, ...]) -> int:
    return sum(min(s) * max(s) for k in range(1, len(values) + 1) for s in combinations(values, k))


n = int(input())
values = sorted(map(int, input().split()))

# In sorted order, track 1, the sum F of subset minima and the answer S.
# Appending x gives F' = 2F + x and S' = S + xF + x².
result = auto_dp(naive, domain='nondecreasing', degree_bound=2, dimension_bound=3)
print(result.evaluate(values))
