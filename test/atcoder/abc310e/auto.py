# verification-helper: PROBLEM https://atcoder.jp/contests/abc310/tasks/abc310_e

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(word: str) -> int:
    total = 0
    for i, c in enumerate(word):
        v = int(c)
        total += v
        for d in word[i + 1 :]:
            v = 1 - v * int(d)
            total += v
    return total


def fit() -> DPSearchResult:
    # Track the constant 1, counts of suffixes evaluating to 0 and 1,
    # and the running sum. Choose a prime above N * (N + 1) / 2 for exact output.
    return auto_dp(naive, '01', mod=2**61 - 1, dimension_bound=4)


if __name__ == '__main__':
    n = int(input())
    print(fit().evaluate(input()))
