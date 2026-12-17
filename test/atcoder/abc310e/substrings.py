# verification-helper: PROBLEM https://atcoder.jp/contests/abc310/tasks/abc310_e

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(word: str) -> int:
    if not word:
        return 0
    value = int(word[0])
    for c in word[1:]:
        value = 1 - value * int(c)
    return value


def fit() -> DPSearchResult:
    # Three states: empty, zero and one. The sum is smaller than this prime.
    return auto_dp(naive, '01', kind='word', mod=2**61 - 1, dimension_bound=3)


if __name__ == '__main__':
    n = int(input())
    print(fit().sum_substrings(input()))
