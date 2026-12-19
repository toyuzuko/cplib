# verification-helper: PROBLEM https://atcoder.jp/contests/arc225/tasks/arc225_b

from functools import cache

from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO


@cache
def lose(mask: int) -> int:
    # Enumerate nonempty submasks with no adjacent bits.
    move = mask
    while move:
        if not (move & (move >> 1)) and lose(mask ^ move):
            return 0
        move = (move - 1) & mask
    return 1


def naive(s: str) -> int:
    return lose(int(s or '0', 2))


t = FastIO.read_int()

# A losing position has only runs of exactly two ones. Track trailing
# lengths 0, 1, 2, using the zero vector for an impossible prefix.
result = auto_dp(naive, '01', dimension_bound=3, checks=[('11101111011111', 0)])
for _ in range(t):
    n = FastIO.read_int()
    word = ''.join(FastIO.read() for _ in range(n))
    FastIO.writeln('Bob' if result.evaluate(word) else 'Alice')
