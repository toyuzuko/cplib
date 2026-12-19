# verification-helper: PROBLEM https://atcoder.jp/contests/abc222/tasks/abc222_h

from cplib.mathematics import (
    algebraic_series_prefix,
    algebraic_to_recurrence,
    evaluate_polynomial_recurrence,
)

# Let t count trees rooted at a one. A child slot is empty, a one, or a
# zero with one or two nonempty one-rooted children. Thus t=x(1+3t+t²)².
# Its constant term 0 is a simple root. Use the equation to certify a
# recurrence. The leading factor (n+3)(3n+8)(3n+10)/9 cannot vanish here.
equation = [[0, 1], [-1, 6], [0, 11], [0, 6], [0, 1]]
coef = algebraic_to_recurrence(equation, 0, max_order=3, max_degree=3)
assert coef is not None
init = algebraic_series_prefix(equation, 0, len(coef) - 1)
print(evaluate_polynomial_recurrence(coef, init, int(input())))
