"""Rational term ratios and rational multiples of familiar sequences."""

from collections.abc import Sequence
from typing import NamedTuple

from cplib.mathematics.guessing import find_polynomial_recurrence, find_sequence_relation
from cplib.mathematics.holonomic import evaluate_polynomial_recurrence
from cplib.mathematics.polynomial import FormalPowerSeriesMod, polynomial_roots, polynomial_shift
from cplib.mathematics.recurrence import evaluate_linear_recurrence


def _value(poly: Sequence[int], n: int, mod: int) -> int:
    result = 0
    for c in reversed(poly):
        result = (result * n + c) % mod
    return result


def find_hypergeometric_ratio(
    sequence: Sequence[int], max_degree: int = 3
) -> tuple[list[int], list[int]] | None:
    """Fit a[n+1] = P(n) a[n] / Q(n) and return (P,Q) in ascending coefficient order.

    Require a nonzero denominator at every observed step. Future steps
    may be singular. Pass [-P,Q] to evaluate_polynomial_recurrence, with
    the negation applied coefficient by coefficient.

    Examples:
        >>> find_hypergeometric_ratio([1, 1, 2, 6, 24, 120])
        ([1, 1], [1])

    Time Complexity:
        O(L (h+1)³) for L terms and degree bound h.

    Space Complexity:
        O(L (h+1)).
    """
    mod = FormalPowerSeriesMod.get_prime_mod()
    fit = find_polynomial_recurrence(sequence, 1, max_degree)
    if fit is None or any(_value(fit[1], n, mod) == 0 for n in range(len(sequence)-1)):
        return None
    return [-x % mod for x in fit[0]], fit[1]


def verify_hypergeometric_recurrence(
    numerator: Sequence[int], denominator: Sequence[int], coef: Sequence[Sequence[int]]
) -> bool:
    """Check a recurrence symbolically given the forward ratio P(n)/Q(n).

    Substitute shifted ratios and clear denominators. The identity proves
    the recurrence wherever the supplied ratio holds and all divisions exist.

    Examples:
        >>> verify_hypergeometric_recurrence([1, 1], [1], [[-2, -3, -1], [0], [1]])
        True

    Time Complexity:
        O(d M((d+1)(h+1))) plus d Taylor shifts for order d and degree bound h.

    Space Complexity:
        O((d+1)(h+1)).
    """
    FormalPowerSeriesMod.get_prime_mod()
    a, b = FormalPowerSeriesMod(list(numerator)), FormalPowerSeriesMod(list(denominator))
    if b.is_zero() or len(coef) < 2 or FormalPowerSeriesMod(list(coef[-1])).is_zero():
        raise ValueError('expected nonzero denominator and nonzero leading polynomial')
    # Horner expansion C_0 + r_0(C_1 + r_1(...)), r_i = P(n+i)/Q(n+i).
    top = FormalPowerSeriesMod(list(coef[-1]))
    bottom = FormalPowerSeriesMod([1])
    for i in reversed(range(len(coef) - 1)):
        bottom = bottom * polynomial_shift(b, i)
        top = top * polynomial_shift(a, i) + bottom * FormalPowerSeriesMod(list(coef[i]))
    return top.is_zero()


# Each entry is the numerator and denominator of the forward ratio.
_RATIOS = {
    'one': ([1], [1]),
    'factorial': ([1, 1], [1]),
    'inverse_factorial': ([1], [1, 1]),
    'central_binomial': ([2, 4], [1, 1]),
    'catalan': ([2, 4], [2, 1]),
    'pow2': ([2], [1]),
    'pow3': ([3], [1]),
}


class KnownSequenceRelation(NamedTuple):
    """A rational multiplier P(n)/Q(n) applied to a named reference sequence in the active FPS field.

    Space Complexity:
        O(h+1) for polynomial degree h.
    """

    name: str
    numerator: list[int]
    denominator: list[int]

    def _reference(self, n: int, mod: int) -> int:
        name = self.name
        if name == 'fibonacci':
            return evaluate_linear_recurrence([1, 1], [0, 1], n)
        if name not in _RATIOS:
            raise ValueError(f'unknown reference sequence: {name}')
        a, b = _RATIOS[name]
        if len(a) == len(b) == 1:
            return pow(a[0], n, mod)
        return evaluate_polynomial_recurrence([[-x for x in a], b], [1], n)

    def evaluate(self, n: int) -> int:
        """Evaluate at n >= 0, raising ValueError for a singular denominator or reference."""
        if n < 0:
            raise ValueError('negative index')
        mod = FormalPowerSeriesMod.get_prime_mod()
        inv = pow(_value(self.denominator, n, mod), -1, mod)
        return self._reference(n, mod) * _value(self.numerator, n, mod) * inv % mod

    def first_singularity(self) -> int | None:
        """Return the first undefined index for this formula, or None."""
        FormalPowerSeriesMod.get_prime_mod()
        roots = polynomial_roots(FormalPowerSeriesMod(self.denominator))
        if self.name in _RATIOS:
            roots.extend(r + 1 for r in polynomial_roots(FormalPowerSeriesMod(_RATIOS[self.name][1])))
        return min(roots, default=None)


def find_known_sequence_relation(
    sequence: Sequence[int], name: str, max_degree: int = 3
) -> KnownSequenceRelation | None:
    """Fit a rational multiple of a known sequence or return None.

    Supported names are one, factorial, inverse_factorial, central_binomial,
    catalan, fibonacci, pow2 and pow3. Both polynomials have degree at most
    max_degree. Only nonsingular fits on the supplied prefix are returned.

    Examples:
        >>> fit = find_known_sequence_relation([0, 2, 3, 8, 15, 30], 'fibonacci')
        >>> fit.evaluate(10)
        605

    Time Complexity:
        O(L (h+1)³) field operations for L terms and degree bound h.

    Space Complexity:
        O(L (h+1)).
    """

    def reference_prefix(name: str, length: int, mod: int) -> list[int] | None:
        if name == 'fibonacci':
            values = [0, 1]
            while len(values) < length:
                values.append((values[-2] + values[-1]) % mod)
            return values[:length]
        if name not in _RATIOS:
            raise ValueError(f'unknown reference sequence: {name}')
        a, b = _RATIOS[name]
        values = [1]
        for n in range(length - 1):
            den = _value(b, n, mod)
            if not den:
                return None
            values.append(values[-1] * _value(a, n, mod) * pow(den, -1, mod) % mod)
        return values[:length]

    mod = FormalPowerSeriesMod.get_prime_mod()
    if not 0 <= max_degree < mod:
        raise ValueError('invalid degree bound')
    ref = reference_prefix(name, len(sequence), mod)
    if ref is None:
        return None
    fit = find_sequence_relation([ref, sequence], max_degree)
    if fit is None or any(_value(fit[1], i, mod) == 0 for i in range(len(sequence))):
        return None
    return KnownSequenceRelation(name, [-x % mod for x in fit[0]], fit[1])
