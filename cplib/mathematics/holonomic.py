"""Polynomial matrix factorials and evaluation of P-recursive sequences."""

from collections.abc import Sequence

from cplib.mathematics.polynomial import (
    FormalPowerSeriesMod,
    polynomial_shift_sampling,
    polynomial_trim,
)
from cplib.mathematics.recurrence import evaluate_linear_recurrence


def polynomial_matrix_product(
    matrix: Sequence[Sequence[Sequence[int]]], n: int, *, start: int = 0
) -> list[list[int]]:
    """Return A(start+n-1) ... A(start) over the prime FPS field.

    Args:
        matrix: Nonempty square A with low-to-high coefficient lists as entries.
        n: Number of consecutive factors. Zero gives the identity.
        start: First argument, corresponding to the rightmost factor.

    Returns:
        A dense matrix of residues, acting on column vectors.

    Raises:
        ValueError: For a negative length, invalid shape or nonprime modulus.

    Notes:
        Double the block size using interpolation on an arithmetic progression.
        Complete periods of length p are handled by binary powering.

    Examples:
        >>> polynomial_matrix_product([[[1, 1]]], 5)
        [[120]]
        >>> polynomial_matrix_product([[[0, 1], [1]], [[1], [0]]], 2)
        [[1, 1], [0, 1]]

    Time Complexity:
        For fixed dimension and degree, O(M(sqrt(t)) + log(n+2)) with
        t = min(n, p) and polynomial multiplication cost M.

    Space Complexity:
        O(sqrt(t)+1) for fixed dimension and degree.
    """

    def horner(poly: list[int], x: int, mod: int) -> int:
        value = 0
        for c in reversed(poly):
            value = (value * x + c) % mod
        return value

    mod = FormalPowerSeriesMod.get_prime_mod()
    r = len(matrix)
    if n < 0 or not r or any(len(row) != r for row in matrix):
        raise ValueError('expected a nonempty square matrix and n >= 0')
    polys = [polynomial_trim(poly, mod) for row in matrix for poly in row]
    degree = max(map(len, polys)) - 1
    identity = [int(i == j) for i in range(r) for j in range(r)]

    # Keep samples flat in row-major order for entrywise interpolation.
    def mul(a: list[int], b: list[int]) -> list[int]:
        if r == 1:
            return [a[0] * b[0] % mod]
        c = [0] * (r * r)
        for i in range(0, r * r, r):
            for k in range(r):
                x = a[i + k]
                for j in range(r):
                    c[i + j] += x * b[k * r + j]
        return [x % mod for x in c]

    def at(i: int) -> list[int]:
        return [horner(poly, (start + i) % mod, mod) for poly in polys]

    def extend(samples: list[list[int]], count: int) -> None:
        size = len(samples)
        if count > size:
            # A constant column on a full interpolation grid stays constant.
            # This includes the structural zeros of triangular products.
            columns = [
                [col[0]] * (count - size) if col.count(col[0]) == size
                else polynomial_shift_sampling(size, count - size, list(col), size)
                for col in zip(*samples)
            ]
            samples.extend(map(list, zip(*columns)))

    def product(length: int) -> list[int]:
        result = identity
        offset = 0
        if degree and length > max(16, degree):
            # samples[i] is the product of width factors starting at i*width.
            # Its entries have degree at most width*degree in i.
            width = 1
            samples = [at(i) for i in range(degree + 1)]
            while 4 * width * width * degree <= length:
                width *= 2
                extend(samples, 2 * (width * degree + 1))
                samples = [mul(samples[i + 1], samples[i]) for i in range(0, len(samples), 2)]
            blocks = length // width
            extend(samples, blocks)
            for i in range(blocks):
                result = mul(samples[i], result)
            offset = blocks * width
        for i in range(offset, length):
            result = mul(at(i), result)
        return result

    periods, tail = divmod(n, mod if degree else 1)
    result = product(tail)
    if periods:
        power = product(mod) if degree else at(0)
        while periods:
            if periods & 1:
                result = mul(result, power)
            periods >>= 1
            if periods:
                power = mul(power, power)
    return [result[i:i + r] for i in range(0, r * r, r)]


def evaluate_polynomial_recurrence(
    coef: Sequence[Sequence[int]], init: Sequence[int], k: int
) -> int:
    """Evaluate sum(P_i(n) a[n+i]) = 0 at target index k.

    Args:
        coef: P_0 through P_d, each in ascending degree order, as returned
            by find_polynomial_recurrence. P_d must be nonzero.
        init: Known prefix starting at zero, of length at least d. Supply
            extra terms to restart past singular indices.
        k: Nonnegative zero-based target.

    Returns:
        The requested term modulo the prime FPS modulus.

    Raises:
        ValueError: For invalid inputs, a nonprime modulus or any required
            division by zero. The supplied prefix is trusted.

    Examples:
        >>> evaluate_polynomial_recurrence([[-2, -4], [2, 1]], [1], 10)
        16796

    Time Complexity:
        For fixed order and degree, O(M(sqrt(min(k,p))) + log(k+2))
        with polynomial multiplication cost M and modulus p.

    Space Complexity:
        O(sqrt(min(k,p))+1) for fixed order and degree.
    """
    mod = FormalPowerSeriesMod.get_prime_mod()
    d = len(coef) - 1
    if d < 1 or len(init) < d or k < 0:
        raise ValueError('require positive order, enough initial terms and k >= 0')
    polys = [polynomial_trim(poly, mod) for poly in coef]
    lead = polys[-1]
    if lead == [0]:
        raise ValueError('leading polynomial must be nonzero')
    if k < len(init):
        return init[k] % mod
    start = len(init) - d
    steps = k - len(init) + 1
    if all(len(poly) == 1 for poly in polys):
        inv = pow(lead[0], -1, mod)
        weights = [-poly[0] * inv % mod for poly in reversed(polys[:-1])]
        return evaluate_linear_recurrence(weights, list(init[start:]), k - start)

    # A linear leading coefficient has one root per period. Report it
    # before constructing the block product, even for very distant targets.
    if len(lead) == 2:
        root = -lead[0] * pow(lead[1], -1, mod) % mod
        first = start + (root - start) % mod
        if first < start + steps:
            raise ValueError(f'singular recurrence at n={first}: supply terms through index {first + d}')

    # Clear the common denominator of the companion matrix before multiplying.
    denominator = polynomial_matrix_product([[lead]], steps, start=start)[0][0]
    if not denominator:
        raise ValueError('singular recurrence: supply initial terms past the zero of P_d')
    matrix = [[lead if j == i + 1 else [0] for j in range(d)] for i in range(d - 1)]
    matrix.append([[-x for x in poly] for poly in polys[:-1]])
    row = polynomial_matrix_product(matrix, steps, start=start)[-1]
    return sum(x * (init[start + i] % mod) for i, x in enumerate(row)) * pow(denominator, -1, mod) % mod
