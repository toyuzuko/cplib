# verification-helper: PROBLEM https://atcoder.jp/contests/arc145/tasks/arc145_c

from cplib.mathematics import (
    evaluate_polynomial_recurrence,
    find_hypergeometric_ratio,
    verify_hypergeometric_recurrence,
)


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
ratio = find_hypergeometric_ratio(samples, max_degree=2)
assert ratio is not None
p, q = ratio
coef = [[-x for x in p], q]

# Each Dyck path contributes 2^i i!, so a[i] = 2^i (2i)!/(i+1)!.
# Hence the true ratio is 4(i+1)(2i+1)/(i+2). Check the fitted recurrence
# symbolically against that ratio. The denominator never vanishes here.
assert verify_hypergeometric_recurrence([4, 12, 8], [2, 1], coef)
print(evaluate_polynomial_recurrence(coef, samples, n))
