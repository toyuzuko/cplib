# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_i

from collections import Counter
from itertools import combinations
from math import comb, factorial

from cplib.tools.auto_dp import DPSearchResult, auto_dp

MOD = 998244353


def naive(word: str) -> list[int]:
    # Interleave k old entries and c copies of a new minimum. The first
    # and last positions decide which record counts increase.
    k = word.count('H') + 1
    c = word.count('L') + 1
    counts = [0] * 4
    for slots in combinations(range(k + c), c):
        counts[2 * (slots[0] == 0) + (slots[-1] == k + c - 1)] += 1
    # Label all entries and divide out the arrangements of the interior.
    return [x * factorial(k) * factorial(c) // factorial(k + c - 2) for x in counts]


def fit() -> DPSearchResult:
    # Each normalized count chooses two distinct labeled endpoints.
    # Polynomials in k and c of total degree at most two span six dimensions.
    return auto_dp(naive, 'HL', kind='vector', mod=MOD, dimension_bound=6)


def solve(a: list[int], left: int, right: int) -> int:
    if left + right > len(a) + 1:
        return 0
    model = fit()
    groups = sorted(Counter(a).items(), reverse=True)
    # The maximum contributes one record on each side, even if repeated.
    k = groups[0][1]
    dp = [[0] * right for _ in range(left)]
    dp[0][0] = 1
    scale = 1
    for step, (_, c) in enumerate(groups[1:], 1):
        weights = model.evaluate('H' * (k - 1) + 'L' * (c - 1))
        assert isinstance(weights, list)
        same, r, l, both = weights
        # Undo the normalization once per group, independently of the endpoints.
        scale = scale * comb(k + c, c) * pow((k + c) * (k + c - 1), -1, MOD) % MOD
        k += c
        for i in range(min(step, left - 1), -1, -1):
            row = dp[i]
            for j in range(min(step, right - 1), -1, -1):
                value = same * row[j]
                if j:
                    value += r * row[j - 1]
                if i:
                    value += l * dp[i - 1][j]
                    if j:
                        value += both * dp[i - 1][j - 1]
                row[j] = value % MOD
    return scale * dp[-1][-1] % MOD


if __name__ == '__main__':
    n, left, right = map(int, input().split())
    print(solve(list(map(int, input().split())), left, right))
