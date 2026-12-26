"""Infer relations from finite samples. A fit alone does not prove an identity."""

from collections.abc import Iterable, Sequence
from typing import NamedTuple

from cplib.mathematics.matrix import LinearAlgebraFp
from cplib.mathematics.polynomial import FormalPowerSeriesMod, polynomial_trim


class _RelationMatrix(LinearAlgebraFp):
    """Isolate the FPS modulus from the public matrix classes."""

    @classmethod
    def solve(
        cls, columns: list[list[int]], degree: int, *, series: bool = False, require_last: bool = False
    ) -> list[list[int]] | None:
        """Solve one homogeneous system, requiring at least one surplus equation."""
        mod = FormalPowerSeriesMod.get_prime_mod()
        size = len(columns[0])
        width = degree + 1
        unknowns = len(columns) * width
        if size < unknowns:
            return None

        def row(n: int) -> list[int]:
            if series:
                # [x^n] x^j F(x)^i
                return [col[n - j] if j <= n else 0 for col in columns for j in range(width)]
            powers = [1]
            for _ in range(degree):
                powers.append(powers[-1] * n % mod)
            return [col[n] * power % mod for col in columns for power in powers]

        # Additional rows can only shrink the kernel. Usually the first square
        # system already rules out a fit or leaves one candidate to check.
        cls.set_mod(mod, primality_check=False)
        rows = [row(n) for n in range(unknowns)]
        basis = cls(unknowns, unknowns, rows).null_space()
        if size > unknowns and len(basis) > 1:
            rows.extend(row(n) for n in range(unknowns, size))
            basis = cls(size, unknowns, rows).null_space()
        for vector in basis:
            if require_last and not any(vector[-width:]):
                continue
            if series:
                # A factor x can hide an error in the last coefficient. For a
                # nonconstant F, a factor y-F(0) can similarly hide several.
                # Neither can occur in a minimal relation over formal series.
                if not any(vector[::width]):
                    continue
                if len(columns) > 2 and not any(
                    sum(c * col[0] for c, col in zip(vector[j::width], columns)) % mod
                    for j in range(width)
                ):
                    continue
            if any(sum(x * y for x, y in zip(row(n), vector)) % mod for n in range(len(rows), size)):
                continue
            scale = pow(next(x for x in reversed(vector) if x), -1, mod)
            return [polynomial_trim([x * scale for x in vector[i:i + width]], mod)
                    for i in range(0, unknowns, width)]
        return None


def find_sequence_relation(
    sequences: Sequence[Sequence[int]], max_degree: int = 0
) -> list[list[int]] | None:
    """Find polynomials P_i such that sum(P_i(n) sequences[i][n]) vanishes.

    Args:
        sequences: Equal-length columns with indices starting at zero.
        max_degree: Maximum degree in n, below the prime FPS modulus.

    Returns:
        A fit of least tested degree, or None. Coefficients are low to high.
        The last nonzero polynomial is monic. Each fit needs at least as
        many equations as unknowns. This only checks the supplied data.

    Raises:
        ValueError: For no columns, unequal lengths, invalid degree or nonprime modulus.

    Examples:
        >>> find_sequence_relation([[1, 2, 3], [2, 4, 6]])  # -2*a[n] + b[n] = 0
        [[998244351], [1]]

    Time Complexity:
        O(L U**2) per degree with L rows and U unknowns.

    Space Complexity:
        O(L U) per fit.
    """
    mod = FormalPowerSeriesMod.get_prime_mod()
    if not sequences or any(len(s) != len(sequences[0]) for s in sequences):
        raise ValueError('expected one or more equal-length sequences')
    if not 0 <= max_degree < mod:
        raise ValueError('require 0 <= max_degree < modulus')
    columns = [[x % mod for x in s] for s in sequences]
    for degree in range(min(max_degree + 1, len(columns[0]) // len(columns))):
        fit = _RelationMatrix.solve(columns, degree)
        if fit is not None:
            return fit
    return None


def find_polynomial_recurrence(
    sequence: Sequence[int], max_order: int, max_degree: int
) -> list[list[int]] | None:
    """Guess a P-recursive relation sum(P_i(n) a[n+i]) = 0.

    Args:
        sequence: Initial terms over the prime FPS field.
        max_order: Maximum positive shift d.
        max_degree: Maximum polynomial degree h, below the modulus.

    Returns:
        Low-to-high coefficients of P_0 through monic P_d, or None.
        Tries increasing order, then increasing degree, requiring at least
        (d+1)(h+1) rows after shifting. A fit may have singular indices
        and is only a conjecture beyond the input.

    Raises:
        ValueError: For invalid bounds or nonprime modulus.

    Examples:
        The Catalan numbers satisfy (n + 2) C[n+1] = (4n + 2) C[n].

        >>> from cplib.mathematics import evaluate_polynomial_recurrence
        >>> coef = find_polynomial_recurrence([1, 1, 2, 5, 14, 42, 132], 2, 1)
        >>> coef
        [[998244351, 998244349], [2, 1]]
        >>> evaluate_polynomial_recurrence(coef, [1], 10)
        16796

    Time Complexity:
        O(L U**2) per fit with L samples and U = (d+1)(h+1).

    Space Complexity:
        O(L U) per fit.
    """
    mod = FormalPowerSeriesMod.get_prime_mod()
    if max_order < 1 or not 0 <= max_degree < mod:
        raise ValueError('require positive max_order and 0 <= max_degree < modulus')
    values = [x % mod for x in sequence]
    for d in range(1, min(max_order, (len(values) - 1) // 2) + 1):
        size = len(values) - d
        columns = [values[i:i + size] for i in range(d + 1)]
        for degree in range(min(max_degree + 1, size // (d + 1))):
            fit = _RelationMatrix.solve(columns, degree, require_last=True)
            if fit is not None:
                return fit
    return None


def find_algebraic_generating_function(
    sequence: Sequence[int], max_power: int, max_degree: int
) -> list[list[int]] | None:
    """Guess a polynomial equation sum(P_i(x) F(x)**i) = 0 for an ordinary series.

    Args:
        sequence: Coefficients of F starting at x**0, over the prime FPS field.
        max_power: Maximum positive power d of F.
        max_degree: Maximum degree h in x.

    Returns:
        Low-to-high coefficients of P_0 through monic P_d, or None.
        Tries increasing power, then increasing degree. Requires at least
        (d+1)(h+1) samples. Ignore fits divisible by x or, for nonconstant
        F, by y-F(0) in the equation P(x,y). These factors can mask errors
        at the end of a truncated series. The fit still only guarantees
        equality modulo x**len(sequence).

    Raises:
        ValueError: For invalid bounds or nonprime modulus.

    Examples:
        The returned coefficients encode 1 - F(x) + x F(x)**2 = 0.

        >>> find_algebraic_generating_function([1, 1, 2, 5, 14, 42, 132, 429], 2, 1)
        [[1], [998244352], [0, 1]]

    Time Complexity:
        O(L U**2) per fit plus one series multiplication per power,
        with L samples and U = (d+1)(h+1).

    Space Complexity:
        O(L U) per fit.
    """
    mod = FormalPowerSeriesMod.get_prime_mod()
    if max_power < 1 or max_degree < 0:
        raise ValueError('require positive max_power and nonnegative max_degree')
    size = len(sequence)
    f = FormalPowerSeriesMod([x % mod for x in sequence])
    power = f
    columns = [[1] + [0] * (size - 1)]
    for d in range(1, min(max_power + 1, size)):
        if d > 1:
            power = (power * f).resize(size)
        columns.append(power.coef)
        for degree in range(min(max_degree + 1, size // (d + 1))):
            fit = _RelationMatrix.solve(columns, degree, series=True, require_last=True)
            if fit is not None:
                return fit
    return None


def forward_differences(values: Sequence[int]) -> tuple[int, ...]:
    """Return the first entry of each difference row, dropping trailing zeros.

    The resulting coefficients c interpolate values at i as sum(c[k]*comb(i,k)).

    Time Complexity:
        O(n^2)

    Space Complexity:
        O(n)

    Examples:
        >>> forward_differences([0, 1, 4, 9])
        (0, 1, 2)
    """
    row = list(values)
    result: list[int] = []
    while any(row):
        result.append(row[0])
        row = [y - x for x, y in zip(row, row[1:])]
    return tuple(result)


def evaluate_newton(coefficients: Sequence[int], n: int) -> int:
    """Evaluate the integer Newton series sum(c[k]*comb(n,k)) at n >= 0.

    Time Complexity:
        O(d+1) arithmetic operations for degree d.

    Examples:
        >>> evaluate_newton(forward_differences([0, 1, 4]), 101)
        10201
    """
    if n < 0:
        raise ValueError('negative index')
    if len(coefficients) == 2:
        return coefficients[0] + coefficients[1] * n
    value, choose = 0, 1
    for k, c in enumerate(coefficients):
        value += c * choose
        if k >= n:
            break
        choose = choose * (n - k) // (k + 1)
    return value


class Quasipolynomial(NamedTuple):
    """Newton coefficients of a polynomial in the quotient for each residue.

    The period is len(differences). A zero modulus selects exact integer arithmetic.

    Examples:
        >>> Quasipolynomial([[1, 2], [3]], 17).evaluate(6)
        7

    Space Complexity:
        O(period * (degree+1)).
    """
    differences: list[list[int]]
    mod: int

    def evaluate(self, k: int) -> int:
        """Evaluate the fitted quasipolynomial at nonnegative index k.

        Examples:
            >>> Quasipolynomial([[0, 1]], 17).evaluate(20)
            3

        Time Complexity:
            O(degree+1) arithmetic operations, plus one inversion in modular mode.
        """
        if k < 0:
            raise ValueError('k must be nonnegative')
        q, r = divmod(k, len(self.differences))
        coef = self.differences[r]
        if not self.mod:
            return evaluate_newton(coef, q)
        q %= self.mod
        # Sum coef[j] * binom(q,j) with one common denominator.
        numerator, denominator = coef[-1], 1
        for j in range(len(coef) - 2, -1, -1):
            denominator = denominator * (j + 1) % self.mod
            numerator = (numerator * (q - j) + denominator * coef[j]) % self.mod
        return numerator * pow(denominator, -1, self.mod) % self.mod


def find_quasipolynomial(
    sequence: Sequence[int], max_period: int, max_degree: int, *, exact: bool = False
) -> Quasipolynomial | None:
    """Fit the shortest tested period using forward differences in each residue.

    Args:
        sequence: Initial terms in index order.
        exact: Fit over the integers instead of the prime FPS field.
        max_period: Largest positive period to try.
        max_degree: Maximum degree in the quotient, below the modulus in modular mode.

    Returns:
        A fit or None. Each residue must have at least degree+2 samples
        for its fitted degree. Predictions need independent justification.

    Raises:
        ValueError: For invalid bounds or nonprime modulus.

    Examples:
        >>> fit = find_quasipolynomial([0, 0, 1, 1, 2, 2, 3, 3], 2, 1)
        >>> fit.evaluate(101)
        50

    Time Complexity:
        O(L * max_period * (max_degree+1)) for L samples.

    Space Complexity:
        O(L).
    """
    mod = 0 if exact else FormalPowerSeriesMod.get_prime_mod()
    if max_period < 1 or max_degree < 0 or (mod and max_degree >= mod):
        raise ValueError('require positive max_period and nonnegative degree below any modulus')
    values = list(sequence) if exact else [x % mod for x in sequence]
    for period in range(1, min(max_period, len(values) // 2) + 1):
        differences: list[list[int]] = []
        for r in range(period):
            part = values[r::period]
            coef: list[int] = []
            while len(part) > 1 and len(coef) <= max_degree:
                coef.append(part[0])
                part = [(b - a) % mod if mod else b - a for a, b in zip(part, part[1:])]
                if not any(part):
                    break
            else:
                break
            differences.append(coef)
        else:
            return Quasipolynomial(differences, mod)
    return None


class AffineCycle(NamedTuple):
    """A repeated state up to a uniform additive shift.

    Examples:
        >>> AffineCycle(1, 2, 5).reduce(8)
        (2, 15)

    Space Complexity:
        O(1).
    """
    start: int
    period: int
    gain: int

    def reduce(self, k: int) -> tuple[int, int]:
        """Return the stored index and offset to add to every coordinate.

        Examples:
            >>> AffineCycle(0, 3, -2).reduce(10)
            (1, -6)

        Time Complexity:
            O(1).
        """
        if k < 0:
            raise ValueError('k must be nonnegative')
        if k < self.start:
            return k, 0
        cycles, remainder = divmod(k - self.start, self.period)
        return self.start + remainder, cycles * self.gain


def find_affine_cycle(states: Iterable[Sequence[int]]) -> AffineCycle | None:
    """Find the first repeated integer state up to a common additive shift.

    Args:
        states: Nonempty vectors of fixed dimension in time order. Bound
            the iterable if a repeat is not guaranteed.

    Returns:
        Start, period and gain, or None at exhaustion. Extrapolation is valid
        for a fixed deterministic transition T with T(v+c) = T(v)+c.
        Include the full state. One output coordinate alone is insufficient.

    Raises:
        ValueError: For an empty vector or inconsistent dimensions.

    Examples:
        >>> states = [[3, 1], [1, 2], [2, 1], [5, 6]]
        >>> cycle = find_affine_cycle(states)
        >>> cycle
        AffineCycle(start=1, period=2, gain=4)
        >>> index, shift = cycle.reduce(7)
        >>> [x + shift for x in states[index]]
        [13, 14]

    Time Complexity:
        Expected O(L D) for L visited states of dimension D.

    Space Complexity:
        O(L D).
    """
    seen: dict[tuple[int, ...], tuple[int, int]] = {}
    dimension = None
    for i, state in enumerate(states):
        if dimension is None:
            dimension = len(state)
        if not state or len(state) != dimension:
            raise ValueError('expected nonempty states of fixed dimension')
        offset = state[0]
        key = tuple(x - offset for x in state)
        if key in seen:
            j, previous = seen[key]
            return AffineCycle(j, i - j, offset - previous)
        seen[key] = i, offset
    return None
