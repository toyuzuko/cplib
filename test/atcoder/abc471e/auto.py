# verification-helper: PROBLEM https://atcoder.jp/contests/abc471/tasks/abc471_e

from cplib.tools.auto_dp import auto_dp


def naive(selected: tuple[int, ...]) -> int:
    return sum(selected) ** 2


n, k = map(int, input().split())
values = list(map(int, input().split()))

# Each square and each pair have fixed multiplicities. The padded
# score, prefix sum and constant 1 suffice even when k is large.
result = auto_dp(naive, size=n, choose=k, dimension_bound=3, degree_bound=2)
print(result.evaluate(values))
