# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_fibonacci

from collections.abc import Iterator

from cplib.tools.auto_dp import auto_dp

MOD = 10**9 + 7


def naive(k: int) -> Iterator[int]:
    a = [1] * k
    yield from a
    while True:
        a.append(sum(a[-k:]) % MOD)
        yield a[-1]


k, n = map(int, input().split())

# Index zero denotes a_1. The given K-term rule certifies the bound.
result = auto_dp(naive(k), mod=MOD, order_bound=k, max_n=n - 1)
print(result.evaluate(n - 1))
