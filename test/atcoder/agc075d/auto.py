# verification-helper: PROBLEM https://atcoder.jp/contests/agc075/tasks/agc075_d

from collections.abc import Iterator
from itertools import count

from cplib.tools.auto_dp import auto_dp

MOD = 998244353


def naive(a: int, b: int, c: int) -> Iterator[int]:
    # Split t free positions among the three gaps.
    for t in count():
        yield sum(
            a**i * b**j * c ** (t - i - j) for i in range(t + 1) for j in range(t - i + 1)
        ) % MOD


n, m, k = map(int, input().split())

# Fix the two largest entries of the first n - 1 positions in order
# of appearance, breaking ties by earlier position. After the second
# one, every entry must be <= k - x * y. The last need not be <= min(x, y).
ways: dict[tuple[int, int, int], int] = {}
ans = 0
for x in range(1, min(m, k - 1) + 1):
    for y in range(1, min(m, (k - 1) // x) + 1):
        # Before x both bounds are strict. Between x and y, x can
        # repeat if it is smaller than y. Only O(sqrt(k)) gap triples
        # occur since k - x * y < min(x, y) fixes the larger entry.
        a = min(x, y) - 1
        b = min(x, y - 1)
        c = min(x, y, k - x * y)
        gaps = (a, b, c)
        if gaps not in ways:
            # The generating function has denominator (1 - az)(1 - bz)(1 - cz).
            result = auto_dp(naive(a, b, c), order_bound=3)
            value = result.evaluate(n - 3)
            assert isinstance(value, int)
            ways[gaps] = value
        ans += min(m, k - x * y) * ways[gaps]
print(ans % MOD)
