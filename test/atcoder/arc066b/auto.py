# verification-helper: PROBLEM https://atcoder.jp/contests/arc066/tasks/arc066_b

from cplib.tools.auto_dp import auto_dp


def naive(total: int) -> int:
    return len({a ^ (total - a) for a in range(total + 1)})


n = int(input())

# Each distinct (XOR, sum) determines disjoint XOR and AND masks.
# In sum = XOR + 2 * AND each bit contributes 0, 1 or 2 units.
# Thus f(2n) = f(n) + f(n - 1), f(2n + 1) = f(n), with f(-1) = 0.
result = auto_dp(naive, kind='digits', dimension_bound=2, mod=10**9 + 7)
print(result.sum_ranges((0, n), inclusive=True))
