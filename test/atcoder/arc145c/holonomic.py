# verification-helper: PROBLEM https://atcoder.jp/contests/arc145/tasks/arc145_c

from cplib.mathematics import evaluate_polynomial_recurrence, find_polynomial_recurrence


def count_optimal(size: int) -> int:
    # Exchanging partners shows that the optimal pairs are (1,2), (3,4), ...
    # The first and second occurrences must have the same pair order, since
    # each of the two subsequences is increasing in position. Conversely
    # those two lists of occurrences themselves give a valid split.
    dp = [[0] * (size + 1) for _ in range(size + 1)]
    dp[0][0] = 1
    for opened in range(size + 1):
        for closed in range(opened + 1):
            ways = dp[opened][closed]
            if opened < size:
                # Pick an unused pair and its orientation.
                dp[opened + 1][closed] += ways * 2 * (size - opened)
            if closed < opened:
                dp[opened][closed + 1] += ways  # close the oldest open pair
    return dp[size][size]


n = int(input())
samples = [count_optimal(i) for i in range(7)]
coef = find_polynomial_recurrence(samples, max_order=1, max_degree=2)
assert coef is not None

# Each Dyck path contributes 2^i i!, so a[i] = 2^i (2i)!/(i+1)!.
# Hence a[i+1]/a[i] = 4(i+1)(2i+1)/(i+2). Cross-multiplication with
# the fit gives a polynomial of degree <= 4 with six distinct roots.
# The fitted monic denominator i+2 is nonzero throughout the input range.
print(evaluate_polynomial_recurrence(coef, samples, n))
