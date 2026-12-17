# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_c

from itertools import product
import sys

from cplib.tools.auto_dp import auto_dp


def naive(days: list[list[int]]) -> int:
    return max(
        sum(day[a] for day, a in zip(days, plan))
        for plan in product(range(3), repeat=len(days))
        if all(a != b for a, b in zip(plan, plan[1:]))
    )


def solve(days: list[list[int]]) -> int:
    # The learner probes short schedules with 1 and 2 points per action.
    rule = auto_dp(naive, 'ABC', kind='max_plus', choice_scores=(1, 2))
    answer = rule.best_choices(days)
    assert answer is not None
    return answer


if __name__ == '__main__':
    n = int(input())
    print(solve([list(map(int, sys.stdin.readline().split())) for _ in range(n)]))
