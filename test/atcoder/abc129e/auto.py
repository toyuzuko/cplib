# verification-helper: PROBLEM https://atcoder.jp/contests/abc129/tasks/abc129_e

from cplib.tools.auto_dp import auto_dp


def naive(total: int) -> int:
    return sum((a ^ (total - a)) == total for a in range(total + 1))


limit = input()

# Addition has no carries. Each new bit of the sum gives one choice
# for 0 and two choices for 1, so a single count suffices.
result = auto_dp(naive, kind='digits', base=2, mod=10**9 + 7, dimension_bound=1)
assert result.status == 'PROVEN', result.report()
print(result.sum_ranges((0, limit), inclusive=True))
