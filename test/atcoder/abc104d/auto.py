# verification-helper: PROBLEM https://atcoder.jp/contests/abc104/tasks/abc104_d

from itertools import combinations

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(s: str) -> int:
    return sum(t == ('A', 'B', 'C') for t in combinations(s, 3))


def fit() -> DPSearchResult:
    # Optional hints: active search needs fewer queries, and the four counts
    # (empty prefix, A, AB, ABC) give a dimension bound for certification.
    return auto_dp(naive, 'ABC', mod=10**9 + 7, dimension_bound=4, strategy='active')


if __name__ == '__main__':
    print(fit().sum_choices(input(), choices={'?': 'ABC'}))
