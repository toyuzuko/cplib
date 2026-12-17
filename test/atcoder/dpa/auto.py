# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_a

from cplib.tools.auto_dp import auto_dp


def naive(plan: str) -> int | None:
    # For each interior stone, 0 means land and 1 means skip.
    return None if '11' in plan else 0


def solve(h: list[int]) -> int:
    rule = auto_dp(naive, '01', kind='max_plus')
    # Skipping y replaces the two jumps through y by one jump from x to z.
    # Legal skips never replace the same edge twice.
    savings = ([0, abs(x - y) + abs(y - z) - abs(x - z)] for x, y, z in zip(h, h[1:], h[2:]))
    best = rule.best_choices(savings)
    assert best is not None
    return sum(abs(x - y) for x, y in zip(h, h[1:])) - best


if __name__ == '__main__':
    n = int(input())
    print(solve(list(map(int, input().split()))))
