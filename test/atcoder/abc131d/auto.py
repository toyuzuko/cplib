# verification-helper: PROBLEM https://atcoder.jp/contests/abc131/tasks/abc131_d

from collections.abc import Sequence
from itertools import permutations, product

from cplib.tools.auto_greedy import auto_greedy
from cplib.tools.misc import yneos


def score(jobs: Sequence[tuple[int, int]]) -> int:
    time = 0
    for duration, deadline in jobs:
        time += duration
        if time > deadline:
            return 0
    return 1


def naive(jobs: Sequence[tuple[int, int]]) -> int:
    return int(any(score(order) for order in permutations(jobs)))


n = int(input())
jobs: list[tuple[int, int]] = []
for _ in range(n):
    a, b = map(int, input().split())
    jobs.append((a, b))
small = product(range(1, 4), range(1, 7))
result = auto_greedy(naive, product(small, repeat=2), score=score)

# Swapping adjacent jobs with inverted deadlines preserves feasibility.
# Both finish by the earlier deadline, and later jobs are unaffected.
assert result.method == 'x[1] asc', result.report()
print(yneos(bool(result.evaluate(jobs))))
