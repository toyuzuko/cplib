# verification-helper: PROBLEM https://atcoder.jp/contests/abc138/tasks/abc138_f

from cplib.tools.auto_dp import auto_dp


def naive(x: int, y: int) -> int:
    return int(0 < x <= y and y % x == (y ^ x))


l, r = map(int, input().split())

# x and y must share their leading one. Below it every set bit of
# x must also occur in y. Only "started" needs to be remembered.
result = auto_dp(naive, kind='digits', arity=2, dimension_bound=2, mod=10**9 + 7)
print(result.sum_ranges((l, r), (l, r), inclusive=True))
