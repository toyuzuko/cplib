# verification-helper: PROBLEM https://atcoder.jp/contests/abc473/tasks/abc473_f

from functools import cache
import sys

from cplib.tools.auto_dp import DPSearchResult, auto_dp


@cache
def valid(s: str) -> bool:
    return not s or any(
        valid(s[:i] + s[i + len(t) :])
        for i in range(len(s))
        for t in ('A', 'AB')
        if s.startswith(t, i)
    )


def naive(s: str) -> int:
    # Minimum prefix padding equals the largest excess of B over A
    # in any prefix, including the empty prefix.
    return next(i for i in range(len(s) + 1) if valid('A' * i + s))


def fit() -> DPSearchResult:
    return auto_dp(naive, 'AB', kind='max_plus', checks=[('BBBBBB', 6), ('BAAABBBB', 2)])


if __name__ == '__main__':
    n = int(input())
    tree = fit().segment_tree(input())
    for _ in range(int(input())):
        op, i, x = sys.stdin.readline().split()
        if op == '1':
            tree.set(int(i) - 1, x)
        else:
            print('Yes' if tree.evaluate(int(i) - 1, int(x)) == 0 else 'No')
