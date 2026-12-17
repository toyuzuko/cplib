# verification-helper: PROBLEM https://atcoder.jp/contests/agc075/tasks/agc075_d

from functools import cache

from cplib.tools.auto_dp import DPSearchResult, auto_dp

MOD = 998244353


def fit(a: int, b: int, c: int) -> DPSearchResult:
    def naive(t: int) -> int:
        # Split t free positions among the three gaps.
        return (
            sum(a**i * b**j * c ** (t - i - j) for i in range(t + 1) for j in range(t - i + 1))
            % MOD
        )

    # The generating function has denominator (1 - az)(1 - bz)(1 - cz).
    return auto_dp(naive, order_bound=3)


def solve(n: int, m: int, k: int) -> int:
    @cache
    def count(a: int, b: int, c: int) -> int:
        value = fit(a, b, c).evaluate(n - 3)
        assert isinstance(value, int)
        return value

    # Fix the two largest entries of the first n - 1 positions in order
    # of appearance, breaking ties by earlier position. After the second
    # one, every entry must be <= k - x * y. The last need not be <= min(x, y).
    ans = 0
    for x in range(1, min(m, k - 1) + 1):
        for y in range(1, min(m, (k - 1) // x) + 1):
            # Before x both bounds are strict. Between x and y, x can
            # repeat if it is smaller than y. Only O(sqrt(k)) gap triples
            # occur since k - x * y < min(x, y) fixes the larger entry.
            a = min(x, y) - 1
            b = min(x, y - 1)
            c = min(x, y, k - x * y)
            ans += min(m, k - x * y) * count(a, b, c)
    return ans % MOD


if __name__ == '__main__':
    print(solve(*map(int, input().split())))
