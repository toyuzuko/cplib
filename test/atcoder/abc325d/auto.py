# verification-helper: PROBLEM https://atcoder.jp/contests/abc325/tasks/abc325_d

from collections.abc import Sequence
from itertools import permutations, product

from cplib.tools.auto_greedy import GreedyPriority, auto_greedy


def naive(jobs: Sequence[tuple[int, int]]) -> int:
    best = 0
    for order in permutations(jobs):
        time = count = 0
        for start, duration in order:
            time = max(time, start)
            if time <= start + duration:
                count += 1
                time += 1
        best = max(best, count)
    return best


def simulate(jobs: Sequence[tuple[int, int]], priority: GreedyPriority[tuple[int, int]]) -> int:
    arrivals = sorted(jobs, key=lambda job: job[0])
    ready = priority.queue()
    i = time = count = 0
    while i < len(arrivals) or ready:
        if not ready:
            time = max(time, arrivals[i][0])
        while i < len(arrivals) and arrivals[i][0] <= time:
            ready.push(arrivals[i])
            i += 1
        start, duration = ready.pop()
        if time <= start + duration:
            count += 1
            time += 1
    return count


n = int(input())
jobs: list[tuple[int, int]] = []
for _ in range(n):
    t, d = map(int, input().split())
    jobs.append((t, d))

small = product((1, 3), (1, 2))
result = auto_greedy(naive, product(small, repeat=4), simulate=simulate)

# Among ready jobs, move the earliest deadline to the current slot.
# The displaced job can use its later slot since it is already available.
assert result.method == 'x[0]+x[1] min', result.report()
print(result.evaluate(jobs))
