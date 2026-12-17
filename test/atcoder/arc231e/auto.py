# verification-helper: PROBLEM https://atcoder.jp/contests/arc231/tasks/arc231_e

from itertools import combinations, product
import sys

from cplib.tools.auto_dp import DPSearchResult, auto_dp

MOD = 998244353


def naive(bounds: tuple[int, ...]) -> int:
    return sum(
        (-1) ** sum(x > y for x, y in combinations(word, 2))
        for word in product(*(range(a) for a in bounds))
    )


def fit() -> DPSearchResult:
    # X = even - odd. For the last two entries, unequal pairs within
    # the previous bound b cancel by swapping. Equal pairs contribute
    # b * X_prev. Thus X' = a * X + Y, Y' = a * (X - X'), where Y = b * (X_prev - X).
    return auto_dp(naive, kind='weights', domain='nondecreasing', dimension_bound=2, degree_bound=2)


def solve(result: DPSearchResult, bounds: list[int]) -> int:
    total = 1
    for a in bounds:
        total = total * a % MOD
    signed = result.evaluate(bounds)
    assert isinstance(signed, int)
    return (total - signed) * ((MOD + 1) // 2) % MOD


if __name__ == '__main__':
    result = fit()
    for _ in range(int(input())):
        n = int(sys.stdin.readline())
        print(solve(result, list(map(int, sys.stdin.readline().split()))))
