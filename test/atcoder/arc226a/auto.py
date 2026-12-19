# verification-helper: PROBLEM https://atcoder.jp/contests/arc226/tasks/arc226_a

from itertools import product

from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO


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


n = FastIO.read_int()
# The 2n distinct endpoints are a permutation of 1..2n.
events = [')'] * (2 * n)
for _ in range(n):
    s, t = FastIO.read_ints(2)
    events[s - 1] = '('

# With d active meetings a start has 2 - d choices and an end is
# forced. Only d = 0, 1, 2 can have nonzero counts.
result = auto_dp(naive, '()', dimension_bound=3, checks=[('(()())()()', 8)])
FastIO.writeln(str(result.evaluate(events)))
