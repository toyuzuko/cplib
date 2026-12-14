# verification-helper: PROBLEM https://atcoder.jp/contests/abc222/tasks/abc222_h

from cplib.mathematics import evaluate_polynomial_recurrence, find_algebraic_generating_function


MOD = 998244353


def tree_prefix() -> list[int]:
    # There must be N-1 merges of positive labels. The root and leaves are
    # ones and no two zeros are adjacent. Conversely, merge each non-root
    # one into its nearest one ancestor, working from the bottom up.
    trees = [0]
    slots = [1]  # empty, a one-rooted tree, or a zero with nonempty offspring
    for size in range(1, 10):
        trees.append(sum(slots[i] * slots[size - 1 - i] for i in range(size)))
        zero = 2 * trees[size] + sum(trees[i] * trees[size - i] for i in range(1, size))
        slots.append(trees[size] + zero)
    return trees


def power_coefficient(phi: list[int], n: int) -> int:
    # U = phi^n satisfies phi U' = n phi' U. Thus for k >= 1,
    # sum_j phi[j] * (k - (n+1)j) * U[k-j] = 0.
    # Prepend d-1 zeros so that row i computes U[i+1] from the last d terms.
    d = len(phi) - 1
    coef = [[c * (1 - (n + 1) * j), c] for j, c in reversed(list(enumerate(phi)))]
    return evaluate_polynomial_recurrence(coef, [0] * (d - 1) + [1], n + d - 2)


n = int(input())
# Write the fit as R(t) + x S(t) for t = T(x). The two child slots give
# t = x H(t) with deg H <= 4 and H(0) = 1. Substituting x = t/H(t)
# leaves H R + t S of degree <= 8, zero to order 10 since t = x + O(x^2).
# Hence the fit is exact. Its normalization gives R = -t and S = H.
fit = find_algebraic_generating_function(tree_prefix(), max_power=4, max_degree=1)
assert fit is not None
assert [p[0] for p in fit] == [0, MOD - 1, 0, 0, 0]
phi = [p[1] if len(p) > 1 else 0 for p in fit]
# Lagrange inversion: [x^n] T(x) = [t^(n-1)] phi(t)^n / n.
# The divisions by 1 through n are valid because n <= 10^7 < MOD.
print(power_coefficient(phi, n) * pow(n, -1, MOD) % MOD)
