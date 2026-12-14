# verification-helper: PROBLEM https://atcoder.jp/contests/abc222/tasks/abc222_h

from cplib.mathematics import evaluate_polynomial_recurrence, find_polynomial_recurrence


def tree_counts() -> list[int]:
    # Each move must merge two positive labels. The root and leaves are
    # ones, and a zero must have a one as parent. A child slot can be
    # empty, a one-rooted tree, or a zero with one or two one-rooted children.
    a = [0]
    slot = [1]
    for i in range(1, 24):
        a.append(sum(slot[j] * slot[i - 1 - j] for j in range(i)))
        slot.append(3 * a[i] + sum(a[j] * a[i - j] for j in range(1, i)))
    return a


n = int(input())
samples = tree_counts()
coef = find_polynomial_recurrence(samples, max_order=3, max_degree=3)
assert coef is not None

# Why 24 terms certify the fit: put t = A(x) = sum a[i] x^i, H = 1+3t+t^2.
# The DP gives x = t/H^2, so theta = x d/dx = (t H/J) d/dt, J = 1-3t-3t^2.
# In sum_i x^(3-i) P_i(theta-i) A, every coefficient from x^3 on is a
# recurrence residual. Subtract the terms below x^3, then clear H^6 J^5.
# For k=1,2,3, theta^k A has denominator J^(2k-1) and numerator degree
# <= 4k-1 in t. Thus the cleared polynomial has degree <= 12+11 = 23.
# It vanishes to order 24 since t = x + O(x^2), so it is identically zero.
# The fitted P_3 = (i+3)(3i+8)(3i+10)/9 never vanishes here (N <= 10^7).
print(evaluate_polynomial_recurrence(coef, samples, n))
