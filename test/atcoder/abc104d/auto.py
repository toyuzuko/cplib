# verification-helper: PROBLEM https://atcoder.jp/contests/abc104/tasks/abc104_d

from itertools import combinations

from cplib.tools.auto_dp import auto_dp


def naive(s: str) -> int:
    return sum(t == ('A', 'B', 'C') for t in combinations(s, 3))


s = input()

# Active search needs fewer queries. The four counts
# (empty prefix, A, AB, ABC) give a dimension bound for certification.
result = auto_dp(naive, 'ABC', mod=10**9 + 7, dimension_bound=4, strategy='active')
print(result.sum_choices(s, choices={'?': 'ABC'}))
