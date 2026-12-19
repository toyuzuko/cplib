# verification-helper: PROBLEM https://atcoder.jp/contests/abc231/tasks/abc231_g

from math import prod

from cplib.tools.auto_dp import auto_dp

MOD = 998244353


def naive(counts: tuple[int, ...]) -> int:
    return prod(counts)


n, k = map(int, input().split())
balls = list(map(int, input().split()))

# Group products of initial ball counts by the number of boxes chosen.
result = auto_dp(naive, subsets=True, checks=[([2, 7], [1, 9, 14])])
products = result.evaluate(balls)
assert isinstance(products, list)

# A product term uses added balls in j boxes and initial counts in
# the other n - j. The j distinct boxes need j distinct throws.
inv = pow(n, -1, MOD)
ans, term = 0, 1
for j, value in enumerate(reversed(products)):
    ans = (ans + value * term) % MOD
    term = term * (k - j) * inv % MOD
print(ans)
