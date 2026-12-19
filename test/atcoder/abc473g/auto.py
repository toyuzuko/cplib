# verification-helper: PROBLEM https://atcoder.jp/contests/abc473/tasks/abc473_g

from math import prod

from cplib.tools.auto_dp import auto_dp

MOD = 998244353


def naive(misses: tuple[int, ...]) -> int:
    return prod(misses)


n, k = map(int, input().split())
extra = k - n
if not 0 <= extra < n:
    print(0)
else:
    # Flip a known target immediately. With i + 1 unseen cards, the next
    # reveal has one hit and i possible misses. Each miss adds one flip.
    result = auto_dp(naive, subsets=True, checks=[([3, 6], [1, 9, 18])])
    # The final card always hits. The counts sum to the n! permutations.
    counts = result.evaluate(range(1, n))
    assert isinstance(counts, list)
    print(counts[extra] * pow(sum(counts), -1, MOD) % MOD)
