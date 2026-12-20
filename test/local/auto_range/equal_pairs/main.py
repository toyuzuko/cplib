import sys
from itertools import combinations

from cplib.tools.auto_dp import auto_range


def naive(a: tuple[int, ...]) -> int:
    return sum(x == y for x, y in combinations(a, 2))


def solve(inp: str) -> str:
    _, *queries = inp.splitlines()
    # A value appearing f times contributes f*(f-1)//2 pairs.
    result = auto_range(naive, kind='multiset', checks=[([1] * 20, 190)])
    assert result.status == 'VALIDATED', result.report()
    tracker = result.tracker()
    answers: list[str] = []
    for line in queries:
        op, x = line.split()
        ans = tracker.add(int(x)) if op == '+' else tracker.remove(int(x))
        answers.append(str(ans))
    return '\n'.join(answers) + '\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
