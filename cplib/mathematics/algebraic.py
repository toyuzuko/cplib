"""Certified recurrences for simple branches of algebraic series."""

from collections.abc import Sequence

from cplib.mathematics.guessing import find_polynomial_recurrence
from cplib.mathematics.polynomial import FormalPowerSeriesMod, polynomial_trim


def _polynomials(rows: Sequence[Sequence[int]]) -> list[list[int]]:
    mod = FormalPowerSeriesMod.get_prime_mod()
    polys = [polynomial_trim(row, mod) for row in rows]
    if len(polys) < 2 or polys[-1] == [0]:
        raise ValueError('expected positive order and a nonzero leading polynomial')
    return polys


def algebraic_series_prefix(
    equation: Sequence[Sequence[int]], constant: int, count: int
) -> list[int]:
    """Lift a simple root of P(0,y) to count coefficients of P(x,F)=0.

    Row i contains the coefficients of y**i in ascending powers of x.
    The FPS modulus must be prime. Raise ValueError if the supplied
    constant is not a root or if the y derivative vanishes there.

    Examples:
        >>> algebraic_series_prefix([[1], [-1], [0, 1]], 1, 6)
        [1, 1, 2, 5, 14, 42]

    Time Complexity:
        O(m M(count) + input size) for y-degree m and multiplication cost M.

    Space Complexity:
        O(count + input size).
    """
    if count < 0:
        raise ValueError('negative coefficient count')
    polys = _polynomials(equation)
    mod = FormalPowerSeriesMod.get_prime_mod()
    value = slope = 0
    for row in reversed(polys):
        slope = (slope * constant + value) % mod
        value = (value * constant + row[0]) % mod
    if value or not slope:
        raise ValueError('constant must be a simple root of P(0,y)')

    f = FormalPowerSeriesMod([constant % mod])
    while len(f) < count:
        size = min(count, 2 * len(f))
        # Simultaneous Horner evaluation of P and its y derivative.
        y = FormalPowerSeriesMod(polys[-1][:size])
        dy = FormalPowerSeriesMod([])
        for row in reversed(polys[:-1]):
            dy = (dy * f + y).resize(size)
            y = (y * f + FormalPowerSeriesMod(row[:size])).resize(size)
        f = (f - y * ~dy).resize(size)
    return f.coef[:count]


def _precision(polys: list[list[int]], order: int, degree: int) -> int:
    # Write theta = x d/dx. The coefficients of x^k for k >= order in
    # sum_i x^(order-i) C_i(theta-i) F are the recurrence residuals.
    # Subtract its polynomial part below order. For P of bidegree (h,m),
    # theta^j F for j>=1 has denominator P_y^(2j-1). Each differentiation
    # adds at most (2h, 2(m-1)) to the numerator bidegree, starting at
    # (h,m) for -x P_x. Clearing the common denominator therefore gives
    # R(x,F) with bidegree at most (A,B) below, including the subtracted part.
    #
    # Let Q be the irreducible factor of P for this branch. If Q does not
    # divide R, Res_y(Q,R) is nonzero of x-degree <= m*A+h*B. Its Bezout
    # identity at y=F makes it a series multiple of R(x,F). Vanishing
    # beyond this bound thus certifies *every* residual, even for reducible P.
    m = len(polys) - 1
    h = max(map(len, polys)) - 1
    e = max(0, 2 * degree - 1)
    a, b = order + e*h, 1 + e*(m-1)
    return m*a + h*b + 1


def verify_algebraic_recurrence(
    equation: Sequence[Sequence[int]], constant: int, coef: Sequence[Sequence[int]]
) -> bool:
    """Prove or refute a polynomial recurrence for a specified simple branch.

    Use a resultant degree bound to check `sum_i coef[i](n) a[n + i] = 0`
    for all n >= 0. Invertibility of the leading coefficient and correctness
    of an inferred input equation require separate checks.

    Examples:
        >>> verify_algebraic_recurrence([[1], [-1], [0, 1]], 1, [[-2, -4], [2, 1]])
        True

    Time Complexity:
        O(m M(L) + L U) for y-degree m, U coefficients and certified precision L.

    Space Complexity:
        O(L + input size).
    """
    polys = _polynomials(equation)
    recurrence = _polynomials(coef)
    mod = FormalPowerSeriesMod.get_prime_mod()
    d = len(recurrence) - 1
    length = _precision(polys, d, max(map(len, recurrence)) - 1)
    terms = algebraic_series_prefix(polys, constant, length)
    for n in range(length - d):
        residual = 0
        for i, row in enumerate(recurrence):
            value = 0
            for c in reversed(row):
                value = (n * value + c) % mod
            residual += value * terms[n+i]
        if residual % mod:
            return False
    return True


def algebraic_to_recurrence(
    equation: Sequence[Sequence[int]], constant: int, max_order: int = 4, max_degree: int = 6
) -> list[list[int]] | None:
    """Derive a certified polynomial recurrence for a simple branch, or None within the bounds.

    Use the same equation format as find_algebraic_generating_function.
    Supply enough initial terms to evaluate past any singular rows.

    Examples:
        >>> algebraic_to_recurrence([[1], [-1], [0, 1]], 1, 2, 1)
        [[998244351, 998244349], [2, 1]]

    Time Complexity:
        O(m M(L)) for lifting, then O(L U²) per attempted fit of U unknowns
        at precision L for y-degree m.

    Space Complexity:
        O(L U + input size).
    """
    polys = _polynomials(equation)
    if max_order < 1 or max_degree < 0:
        raise ValueError('invalid recurrence search bounds')
    degree = min(max_degree, FormalPowerSeriesMod.get_prime_mod() - 1)
    # The solver checks every residual on this prefix, so every returned
    # relation meets the certificate bound without a second lifting pass.
    length = max(_precision(polys, max_order, degree),
                 max_order + (max_order + 1) * (degree + 1))
    terms = algebraic_series_prefix(polys, constant, length)
    return find_polynomial_recurrence(terms, max_order, degree)
