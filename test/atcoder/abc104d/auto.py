# verification-helper: PROBLEM https://atcoder.jp/contests/abc104/tasks/abc104_d

from itertools import combinations

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(s: str) -> int:
    return sum(t == ('A', 'B', 'C') for t in combinations(s, 3))


def fit() -> DPSearchResult:
    # The four prefix counts of ABC (including the empty prefix) suffice.
    return auto_dp(naive, 'ABC', mod=10**9+7, dimension_bound=4, strategy='active')


if __name__ == '__main__':
    print(fit().sum_choices(input(), choices={'?': 'ABC'}))
