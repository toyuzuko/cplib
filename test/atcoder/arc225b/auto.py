# verification-helper: PROBLEM https://atcoder.jp/contests/arc225/tasks/arc225_b

from functools import cache
import sys

from cplib.tools.auto_dp import DPSearchResult, auto_dp


@cache
def lose(mask: int) -> int:
    # Enumerate nonempty submasks with no adjacent bits.
    move = mask
    while move:
        if not (move & (move >> 1)) and lose(mask ^ move):
            return 0
        move = (move - 1) & mask
    return 1


def fit() -> DPSearchResult:
    def naive(s: str) -> int:
        return lose(int(s or '0', 2))

    # A losing position has only runs of exactly two ones. Track trailing
    # lengths 0, 1, 2, using the zero vector for an impossible prefix.
    return auto_dp(naive, '01', dimension_bound=3, checks=[('11101111011111', 0)])


if __name__ == '__main__':
    result = fit()
    for _ in range(int(input())):
        n = int(sys.stdin.readline())
        word = ''.join(sys.stdin.readline().split())
        print('Bob' if result.evaluate(word) else 'Alice')
