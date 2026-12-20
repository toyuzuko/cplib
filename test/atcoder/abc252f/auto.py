# verification-helper: PROBLEM https://atcoder.jp/contests/abc252/tasks/abc252_f

from collections.abc import Sequence
from itertools import combinations, combinations_with_replacement

from cplib.tools.auto_greedy import GreedyPriority, auto_greedy


def naive(pieces: Sequence[int]) -> int:
    if len(pieces) <= 1:
        return 0
    best = sum(pieces) * len(pieces)
    for i, j in combinations(range(len(pieces)), 2):
        merged = pieces[i] + pieces[j]
        rest = [x for k, x in enumerate(pieces) if k != i and k != j]
        best = min(best, merged + naive(rest + [merged]))
    return best


def simulate(pieces: Sequence[int], priority: GreedyPriority[int]) -> int:
    q = priority.queue(pieces)
    cost = 0
    while len(q) > 1:
        merged = q.pop() + q.pop()
        cost += merged
        q.push(merged)
    return cost


n, length = map(int, input().split())
pieces = list(map(int, input().split()))
extra = length - sum(pieces)
if extra:
    pieces.append(extra)

result = auto_greedy(naive, combinations_with_replacement(range(1, 5), 4), simulate=simulate)

# Reverse the cuts. An optimal tree can place the two smallest pieces
# at deepest sibling leaves, so we can contract them and repeat.
assert result.method == 'value min', result.report()
print(result.evaluate(pieces))
