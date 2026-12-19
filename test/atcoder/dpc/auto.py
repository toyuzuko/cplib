# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_c

from itertools import product

from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO


def naive(days: list[list[int]]) -> int:
    return max(
        sum(day[a] for day, a in zip(days, plan))
        for plan in product(range(3), repeat=len(days))
        if all(a != b for a, b in zip(plan, plan[1:]))
    )


n = FastIO.read_int()
days = [FastIO.read_ints(3) for _ in range(n)]

# The learner probes short schedules with 1 and 2 points per action.
result = auto_dp(naive, 'ABC', objective='max', choice_scores=(1, 2))
answer = result.best_choices(days)
assert answer is not None
FastIO.writeln(str(answer))
