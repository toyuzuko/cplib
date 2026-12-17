# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_d

import sys

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(n: int) -> int:
    # Ten equal notes can be replaced by one larger note. Enumerate
    # paying the units digit and receiving the complementary change.
    if n < 10:
        return min(n, 11 - n)
    q, d = divmod(n, 10)
    return min(naive(q) + d, naive(q + 1) + 10 - d)


def fit() -> DPSearchResult:
    # One extra 1-yen note changes the optimum by at most one.
    # Store f(n) and three indicators for f(n + 1) - f(n) in {-1, 0, 1}.
    # Appending a digit updates these four coordinates linearly.
    return auto_dp(naive, kind='digits', base=10, dimension_bound=4)


if __name__ == '__main__':
    t = int(input())
    rule = fit()
    for _ in range(t):
        print(rule.evaluate(sys.stdin.readline().strip()))
