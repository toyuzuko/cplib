# verification-helper: PROBLEM https://atcoder.jp/contests/arc226/tasks/arc226_a

from itertools import product
import sys

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(word: str) -> int:
    # Any pairing of starts and ends gives the same count. Close the
    # oldest meeting first and enumerate assignments for this pairing.
    active: list[int] = []
    conflicts: list[tuple[int, int]] = []
    n = 0
    for c in word:
        if c == '(':
            conflicts.extend((i, n) for i in active)
            active.append(n)
            n += 1
        elif active:
            active.pop(0)
        else:
            return 0
    if active:
        return 0
    return sum(all(w[i] != w[j] for i, j in conflicts) for w in product(range(2), repeat=n))


def fit() -> DPSearchResult:
    # With d active meetings a start has 2 - d choices and an end is
    # forced. Only d = 0, 1, 2 can have nonzero counts.
    return auto_dp(naive, '()', dimension_bound=3, checks=[('(()())()()', 8)])


if __name__ == '__main__':
    n = int(input())
    # The 2n distinct endpoints are a permutation of 1..2n.
    events = [')'] * (2 * n)
    for _ in range(n):
        s, t = map(int, sys.stdin.readline().split())
        events[s - 1] = '('
    print(fit().evaluate(events))
