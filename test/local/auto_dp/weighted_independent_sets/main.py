import sys
from math import prod

from cplib.tools.auto_dp import auto_dp


def naive(values: tuple[int, ...]) -> int:
    total = 0
    for mask in range(1 << len(values)):
        if mask & (mask >> 1):
            continue
        total += prod(x for i, x in enumerate(values) if mask >> i & 1)
    return total


def solve(inp: str) -> str:
    _, *values = map(int, inp.split())
    # Track sums with and without the last position. Choosing a new
    # position multiplies its contribution by the new weight exactly once.
    r = auto_dp(naive, kind='weights', dimension_bound=2, degree_bound=1)
    assert r.status == 'PROVEN', r.report()
    return f'{r.evaluate(values)}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
