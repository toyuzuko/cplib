from collections.abc import Sequence
from itertools import product
import sys

from cplib.tools.auto_greedy import GreedyPriority, auto_greedy


def naive(loads: Sequence[int]) -> int:
    n = len(loads)
    return min(sum((x + plan.count(i))**2 for i, x in enumerate(loads))
               for plan in product(range(n), repeat=n))


def simulate(loads: Sequence[int], priority: GreedyPriority[int]) -> int:
    a = list(loads)
    for _ in range(len(a)):
        i = priority.choose(range(len(a)), features=a.__getitem__)
        a[i] += 1
    return sum(x*x for x in a)


def solve(inp: str) -> str:
    _, *loads = map(int, inp.split())
    result = auto_greedy(naive, product(range(3), repeat=3), simulate=simulate)
    # The next ball increases the sum by 2*a[i]+1, increasing with each use.
    assert result.method == 'value min', result.report()
    return f'{result.evaluate(loads)}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
