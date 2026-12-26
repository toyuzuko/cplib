#!/usr/bin/env python3

from __future__ import annotations

from array import array
from math import comb, isqrt, gcd
from heapq import heapify, heappop, heappush, heapreplace
from collections import Counter
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from operator import index

from cplib.mathematics.factorization import PrimeFactor
from cplib.mathematics.rational import sqrt_continued_fraction
from cplib.mathematics.sieve import enumerate_primes
from cplib.mathematics.utility import floor_sum_moments
from cplib.mathematics.modular import (
    chinese_remainder_theorem as chinese_remainder_theorem,
    discrete_logarithm as discrete_logarithm,
    extended_gcd as extended_gcd,
    kth_root_mod as kth_root_mod,
    sqrt_mod as sqrt_mod,
    tonelli_shanks,
)


class GaussianInteger:
    """
    Gaussian integer ``real + imag * i``.

    Args:
        real: Real part.
        imag: Imaginary part.

    Space Complexity:
        O(1)

    Examples:
        >>> (GaussianInteger(1, 2) * GaussianInteger(3, 1)).to_tuple()
        (1, 7)
    """

    __slots__ = ('real', 'imag')

    def __init__(self, real: int, imag: int = 0) -> None:
        """Initialize a Gaussian integer.

        Args:
            real: Integer real coordinate.
            imag: Integer imaginary coordinate, defaulting to zero.

        Returns:
            None.

        Time Complexity:
            O(1) integer operations.
        """
        self.real = real
        self.imag = imag

    def norm(self) -> int:
        """
        Return ``real^2 + imag^2``.

        Returns:
            Norm of this Gaussian integer.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return self.real * self.real + self.imag * self.imag

    def conjugate(self) -> 'GaussianInteger':
        """
        Return the complex conjugate.

        Returns:
            ``real - imag * i``.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return GaussianInteger(self.real, -self.imag)

    def rotate_first_quadrant(self) -> 'GaussianInteger':
        """
        Multiply by a unit until both coordinates are non-negative.

        Returns:
            An associate in the first quadrant.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        real, imag = self.real, self.imag
        while real < 0 or imag < 0:
            real, imag = -imag, real
        return GaussianInteger(real, imag)

    def to_tuple(self) -> tuple[int, int]:
        """
        Convert to ``(real, imag)``.

        Returns:
            Pair of real and imaginary parts.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return self.real, self.imag

    def __mul__(self, other: 'GaussianInteger') -> 'GaussianInteger':
        """Multiply two Gaussian integers.

        Args:
            other: Other factor.

        Returns:
            A new Gaussian integer containing the product.

        Time Complexity:
            O(1) integer operations.
        """
        return GaussianInteger(self.real * other.real - self.imag * other.imag, self.real * other.imag + self.imag * other.real)

    def __pow__(self, n: int) -> 'GaussianInteger':
        """Raise this Gaussian integer to a nonnegative integer power.

        Args:
            n: Nonnegative exponent; exponent zero returns 1, including 0**0.

        Returns:
            A new Gaussian integer containing the power.

        Raises:
            ValueError: If n is negative.

        Time Complexity:
            O(log(n + 1)) integer operations.
        """
        if n < 0:
            raise ValueError('exponent must be nonnegative')
        res = GaussianInteger(1, 0)
        base = self
        while n:
            if n & 1:
                res = res * base
            base = base * base
            n >>= 1
        return res

    @staticmethod
    def _div_round(num: int, den: int) -> int:
        if num >= 0:
            return (2 * num + den) // (2 * den)
        return -((2 * (-num) + den) // (2 * den))

    @classmethod
    def divmod(cls, a: 'GaussianInteger', b: 'GaussianInteger') -> tuple['GaussianInteger', 'GaussianInteger']:
        """
        Divide ``a`` by ``b`` with nearest Gaussian integer quotient.

        Args:
            a: Dividend.
            b: Nonzero divisor.

        Returns:
            Pair ``(q, r)`` such that ``a = b*q + r`` and ``norm(r) < norm(b)``.

        Raises:
            ZeroDivisionError: If b is zero.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        den = b.norm()
        real_num = a.real * b.real + a.imag * b.imag
        imag_num = a.imag * b.real - a.real * b.imag
        q = GaussianInteger(cls._div_round(real_num, den), cls._div_round(imag_num, den))
        r = GaussianInteger(a.real - (b.real * q.real - b.imag * q.imag), a.imag - (b.real * q.imag + b.imag * q.real))
        return q, r

    @classmethod
    def gcd(cls, a: 'GaussianInteger', b: 'GaussianInteger') -> 'GaussianInteger':
        """
        Compute a greatest common divisor in ``Z[i]``.

        Args:
            a: First Gaussian integer.
            b: Second Gaussian integer.

        Returns:
            A greatest common divisor, up to multiplication by a unit.

        Time Complexity:
            O(log(max(norm(a), norm(b))))

        Space Complexity:
            O(1)
        """
        while b.real or b.imag:
            _, r = cls.divmod(a, b)
            a, b = b, r
        return a


class NimProduct64:
    """
    Nim product for unsigned 64-bit integers.

    This uses the bilinearity over xor and precomputes 8-bit block products.

    Space Complexity:
        O(1) per value, plus fixed-size class tables after initialization.

    Examples:
        >>> NimProduct64.multiply(2, 3)
        1
    """

    _pow_table: list[list[int]] = []
    _subtables: list[array[int]] = []

    @classmethod
    def _mul_power(cls, a: int, b: int, memo: dict[tuple[int, int], int]) -> int:
        if a < b:
            a, b = b, a
        key = (a, b)
        if key in memo:
            return memo[key]
        if b == 0:
            res = 1 << a
        else:
            common = a & b
            if common == 0:
                res = 1 << (a | b)
            else:
                h = common & -common
                rest = cls._mul_power(a ^ h, b ^ h, memo)
                res = 0
                x = rest
                while x:
                    lsb = x & -x
                    e = lsb.bit_length() - 1
                    res ^= cls._mul_power(e, h, memo)
                    res ^= cls._mul_power(e, h - 1, memo)
                    x ^= lsb
        memo[key] = res
        return res

    @classmethod
    def _prepare(cls) -> None:
        if cls._subtables:
            return

        memo: dict[tuple[int, int], int] = {}
        cls._pow_table = [[cls._mul_power(i, j, memo) for j in range(64)] for i in range(64)]

        subtables: list[array[int]] = []
        for e in range(8):
            for f in range(8):
                basis = [[0] * 256 for _ in range(8)]
                for p in range(8):
                    row = basis[p]
                    for y in range(1, 256):
                        lsb = y & -y
                        q = lsb.bit_length() - 1
                        row[y] = row[y ^ lsb] ^ cls._pow_table[e * 8 + p][f * 8 + q]

                table = array('Q', [0]) * 65536
                for x in range(1, 256):
                    lsb = x & -x
                    p = lsb.bit_length() - 1
                    prev = (x ^ lsb) << 8
                    cur = x << 8
                    row = basis[p]
                    for y in range(256):
                        table[cur | y] = table[prev | y] ^ row[y]
                subtables.append(table)
        cls._subtables = subtables

    @classmethod
    def multiply(cls, a: int, b: int) -> int:
        """
        Return the nim product ``a ⊗ b``.

        Args:
            a: First unsigned 64-bit integer.
            b: Second unsigned 64-bit integer.

        Returns:
            Nim product of ``a`` and ``b``.

        Raises:
            ValueError: If an operand is outside [0, 2**64).

        Time Complexity:
            ``O(64)`` after precomputation.

        Space Complexity:
            ``O(2^22)`` for the 8-bit block product tables.
        """
        if not 0 <= a < 1 << 64 or not 0 <= b < 1 << 64:
            raise ValueError('operands must be unsigned 64-bit integers')
        cls._prepare()
        res = 0
        for e in range(8):
            x = (a >> (e * 8)) & 255
            for f in range(8):
                y = (b >> (f * 8)) & 255
                res ^= cls._subtables[e * 8 + f][(x << 8) | y]
        return res


def two_square_sum(n: int) -> list[tuple[int, int]]:
    """
    Enumerate representations of ``n`` as a sum of two squares.

    This returns all pairs ``(x, y)`` of non-negative integers satisfying
    ``x^2 + y^2 = n``. If ``x != y`` and both coordinates are nonzero, both
    ``(x, y)`` and ``(y, x)`` are included.

    Args:
        n: Number to represent.

    Returns:
        List of pairs ``(x, y)`` such that ``x^2 + y^2 = n``.

    Time Complexity:
        Factorization time for ``n``, plus output-size polynomial arithmetic.

    Space Complexity:
        O(R + omega(n)) where ``R`` is the number of returned pairs.

    Examples:
        >>> two_square_sum(5)
        [(1, 2), (2, 1)]
    """

    def two_square_sum_prime(p: int) -> GaussianInteger:
        if p == 2:
            return GaussianInteger(1, 1)
        r = tonelli_shanks(-1, p)
        a, b = p, r
        while b * b > p:
            a, b = b, a % b
        c = isqrt(p - b * b)
        return GaussianInteger(b, c)

    if n < 0:
        return []
    if n == 0:
        return [(0, 0)]

    counts = Counter(PrimeFactor.factorize(n))
    res: list[GaussianInteger] = [GaussianInteger(1, 0)]

    for p, c in counts.items():
        next_res: list[GaussianInteger] = []
        if p % 4 == 3:
            if c & 1:
                return []
            mul = p ** (c // 2)
            for z in res:
                next_res.append(GaussianInteger(z.real * mul, z.imag * mul))
        elif p == 2:
            mul = GaussianInteger(1, 1) ** c
            for z in res:
                next_res.append(z * mul)
        else:
            base = two_square_sum_prime(p)
            conj = base.conjugate()
            factors: list[GaussianInteger] = []
            for i in range(c + 1):
                factors.append((base ** i) * (conj ** (c - i)))
            for z in res:
                for mul in factors:
                    next_res.append(z * mul)
        res = next_res

    ans: list[tuple[int, int]] = []
    for z in res:
        real, imag = z.rotate_first_quadrant().to_tuple()
        ans.append((real, imag))
        if real == 0 or imag == 0:
            ans.append((imag, real))
    return sorted(ans)


def linear_indeterminate_equation(a: int, b: int, c: int) -> 'tuple[bool, int, int]':
    """
    Solve the linear Diophantine equation ax + by = c.

    This function finds a particular integer solution (x, y) to the equation ax + by = c if it exists.

    Args:
        a: The coefficient of x.
        b: The coefficient of y.
        c: The constant term.

    Returns:
        (True, x, y) for one solution, or (False, 0, 0) if no solution exists.

    Notes:
    The function uses the extended Euclidean algorithm. If gcd(a, b) divides c, then a solution exists.
    Moreover, if (x, y) is a solution, then all solutions are given by:
    x = x + (b/gcd(a,b))*t
    y = y - (a/gcd(a,b))*t
    where t is any integer.

    Time Complexity:
        O(log(min(abs(a), abs(b)) + 1)) integer operations

    Space Complexity:
        O(1)

    Examples:
        >>> found, x, y = linear_indeterminate_equation(2, 3, 7)
        >>> found and 2*x + 3*y == 7
        True
    """
    if a == 0 and b == 0:
        return c == 0, 0, 0
    if a == 0:
        return (True, 0, c // b) if c % b == 0 else (False, 0, 0)
    if b == 0:
        return (True, c // a, 0) if c % a == 0 else (False, 0, 0)
    gcd_val, x = extended_gcd(a, abs(b))
    if c % gcd_val != 0:
        return False, 0, 0
    multiplier = c // gcd_val
    x *= multiplier
    y = (c - a * x) // b
    return True, x, y


def linear_indeterminate_equation_min_abs_sum(a: int, b: int, c: int) -> 'tuple[bool, int, int]':
    """
    Solve ``a * x + b * y = c`` while minimizing ``abs(x) + abs(y)``.

    Args:
        a: Coefficient of x.
        b: Coefficient of y.
        c: Constant term.

    Returns:
        (True, x, y) for a minimum solution, or (False, 0, 0) if none exists.

    Among solutions with the same minimum ``abs(x) + abs(y)``, a solution with
    ``x <= y`` is preferred when such a solution exists.

    Time Complexity:
        O(log(min(abs(a), abs(b)) + 1)) integer operations

    Space Complexity:
        O(1)

    Examples:
        >>> linear_indeterminate_equation_min_abs_sum(2, 3, 7)
        (True, 2, 1)
    """

    if a == 0 and b == 0:
        return c == 0, 0, 0
    if a == 0:
        if c % b != 0:
            return False, 0, 0
        return True, 0, c // b
    if b == 0:
        if c % a != 0:
            return False, 0, 0
        return True, c // a, 0

    aa = abs(a)
    bb = abs(b)
    old_r, r = aa, bb
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
        old_y, y = y, old_y - q * y
    g = old_r
    if c % g != 0:
        return False, 0, 0

    if a < 0:
        old_x = -old_x
    if b < 0:
        old_y = -old_y
    mul = c // g
    x0 = old_x * mul
    y0 = old_y * mul
    dx = b // g
    dy = a // g

    candidates = {0}
    for num, den in [(-x0, dx), (y0, dy)]:
        if den == 0:
            continue
        t = num // den
        for dt in range(-3, 4):
            candidates.add(t + dt)

    best_x = x0
    best_y = y0
    best_key = (abs(best_x) + abs(best_y), 0 if best_x <= best_y else 1, best_x, best_y)
    for t in candidates:
        nx = x0 + dx * t
        ny = y0 - dy * t
        key = (abs(nx) + abs(ny), 0 if nx <= ny else 1, nx, ny)
        if key < best_key:
            best_key = key
            best_x = nx
            best_y = ny
    return True, best_x, best_y


def linear_indeterminate_equation_with_limits(a: int, b: int, c: int, x_min: int, x_max: int, y_min: int, y_max: int) -> 'tuple[bool, int, int]':
    """
    Solve the linear Diophantine equation ax + by = c with constraints on the solution.

    This function finds a particular integer solution (x, y) to the equation ax + by = c if it exists, subject to the constraints:
    x_min <= x <= x_max
    y_min <= y <= y_max

    Args:
        a: The coefficient of x.
        b: The coefficient of y.
        c: The constant term.
        x_min: The minimum value for x.
        x_max: The maximum value for x.
        y_min: The minimum value for y.
        y_max: The maximum value for y.

    Returns:
        (True, x, y) for one solution, or (False, 0, 0) if no solution exists.

    Notes:
    The function uses the extended Euclidean algorithm. If gcd(a, b) divides c, then a solution exists.
    Moreover, if (x, y) is a solution, then all solutions are given by:
    x = x + (b/gcd(a,b))*t
    y = y - (a/gcd(a,b))*t
    where t is any integer.

    Raises:
        AssertionError: If ``x_min <= x_max and y_min <= y_max`` is false.

    Time Complexity:
        O(log(min(abs(a), abs(b)) + 1)) integer operations

    Space Complexity:
        O(1)

    Examples:
        >>> linear_indeterminate_equation_with_limits(2, 3, 7, 0, 5, 0, 5)
        (True, 2, 1)
    """
    assert x_min <= x_max and y_min <= y_max
    exist, x, y = linear_indeterminate_equation(a, b, c)
    if not exist:
        return False, 0, 0
    if a == 0 and b == 0:
        return True, x_min, y_min
    if a == 0:
        return (True, x_min, y) if y_min <= y <= y_max else (False, 0, 0)
    if b == 0:
        return (True, x, y_min) if x_min <= x <= x_max else (False, 0, 0)
    divisor = gcd(a, b)
    step_x = b // divisor
    step_y = -a // divisor
    if step_x > 0:
        t_min = -((x - x_min) // step_x)
        t_max = (x_max - x) // step_x
    else:
        t_min = -((x_max - x) // -step_x)
        t_max = (x - x_min) // -step_x
    if step_y > 0:
        t_min = max(t_min, -((y - y_min) // step_y))
        t_max = min(t_max, (y_max - y) // step_y)
    else:
        t_min = max(t_min, -((y_max - y) // -step_y))
        t_max = min(t_max, (y - y_min) // -step_y)
    if t_min > t_max:
        return False, 0, 0
    return True, x + step_x * t_min, y + step_y * t_min


def linear_congruence(a: int, b: int, m: int) -> 'tuple[bool, int]':
    """
    Solve the linear congruence equation a * x ≡ b (mod m).

    This function finds a particular integer solution x to the equation a * x ≡ b (mod m) if it exists.

    Args:
        a: Coefficient.
        b: Remainder.
        m: Modulus.

    Returns:
        (True, x) for the smallest nonnegative solution, or (False, 0)
        if no solution exists.

    Notes:
    The function uses the extended Euclidean algorithm. A solution exists if and only if gcd(a, m) divides b.
    Moreover, if x_0 is a solution, then all solutions are given by:
    x = x_0 + (m/gcd(a,m))*t
    where t is any integer.

    Raises:
        AssertionError: If ``m > 0`` is false.

    Time Complexity:
        O(log(min(abs(a), m) + 1)) integer operations

    Space Complexity:
        O(1)

    Examples:
        >>> linear_congruence(4, 2, 6)
        (True, 2)
    """
    assert m > 0
    gcd_val, inv_a = extended_gcd(a, m)
    if b % gcd_val != 0:
        return False, 0
    x = inv_a * b // gcd_val % (m // gcd_val)
    return True, x


class DivisibilityTable:
    """Frequencies of positive integers through limit, defaulting to the maximum.

    Vectors are indexed from 1 with an unused zero. Equal entries at distinct
    positions are separate choices. LCM results above the limit are omitted.

    Space Complexity:
        O(N + M) for N values and limit M.

    Examples:
        >>> t = DivisibilityTable([2, 3, 6])
        >>> t.gcd_pair_counts()
        [0, 1, 1, 1, 0, 0, 0]
        >>> t.max_gcd_with(2)
        [0, 1, 2, 3, 2, 1, 3]
    """

    def __init__(self, values: Sequence[int], limit: int | None = None) -> None:
        self.limit = max(values, default=0) if limit is None else index(limit)
        if self.limit < 0:
            raise ValueError('negative limit')
        self.frequency = [0]*(self.limit+1)
        for x in values:
            if not 1 <= x <= self.limit:
                raise ValueError('values must be in [1, limit]')
            self.frequency[x] += 1
        self.size = len(values)

    @staticmethod
    def transform(values: Sequence[int], multiples: bool, inverse: bool = False,
                   maximum: bool = False, mod: int | None = None) -> list[int]:
        """Transform a vector over divisors or multiples by sum, inverse sum or maximum.

        Time Complexity:
            O(N log log(N + 3)).
        """
        if maximum and (inverse or mod is not None):
            raise ValueError('maxima require exact forward transforms')
        if mod is not None and mod < 1:
            raise ValueError('mod must be positive')
        out = list(values)
        n = len(out)-1
        for p in enumerate_primes(n):
            order = range(1, n//p+1)
            if multiples != inverse:
                order = order[::-1]
            for i in order:
                dst, src = (i, i*p) if multiples else (i*p, i)
                if maximum:
                    if out[dst] < out[src]:
                        out[dst] = out[src]
                elif inverse:
                    out[dst] -= out[src]
                else:
                    out[dst] += out[src]
        return out if mod is None else [v % mod for v in out]

    def max_gcd_with(self, k: int) -> list[int]:
        """For each x, maximize gcd(x, k selected entries including x) when x occurs.

        For every index x the result is its largest divisor dividing at least k entries.

        Time Complexity:
            O(M log log(M + 3)).
        """
        if not 1 <= index(k) <= self.size:
            raise ValueError('expected 1 <= k <= size')
        counts = multiple_sum(self.frequency)
        return divisor_max([d if c >= k else 0 for d, c in enumerate(counts)])

    def gcd_pair_counts(self, *, mod: int | None = None) -> list[int]:
        """Count unordered index pairs i < j by exact gcd.

        Time Complexity:
            O(M log log(M + 3)).
        """
        return self.gcd_subset_counts(2, mod=mod)

    def _subsets(self, multiples: bool, k: int | None, mod: int | None) -> list[int]:
        if k is not None and index(k) < 1:
            raise ValueError('k must be positive')
        if mod is not None and index(mod) < 1:
            raise ValueError('mod must be positive')
        counts = self.transform(self.frequency, multiples)
        for i, c in enumerate(counts):
            if c:
                v = pow(2, c, mod)-1 if k is None else comb(c, k)
                counts[i] = v if mod is None else v % mod
        return self.transform(counts, multiples, inverse=True, mod=mod)

    def gcd_subset_counts(self, k: int | None = None, *, mod: int | None = None) -> list[int]:
        """Count nonempty index subsets by exact gcd, optionally of size k.

        Time Complexity:
            O(M log log(M + 3)) plus M binomial coefficients or powers.
        """
        return self._subsets(True, k, mod)

    def lcm_subset_counts(self, k: int | None = None, *, mod: int | None = None) -> list[int]:
        """Count nonempty index subsets by exact lcm up to limit, optionally of size k.

        Time Complexity:
            O(M log log(M + 3)) plus M binomial coefficients or powers.
        """
        return self._subsets(False, k, mod)


def divisor_sum(values: Sequence[int], *, mod: int | None = None) -> list[int]:
    """Sum the entries at divisors of each positive index, preserving slot zero.

    Time Complexity:
        O(N log log(N + 3)).
    """
    return DivisibilityTable.transform(values, False, mod=mod)


def multiple_sum(values: Sequence[int], *, mod: int | None = None) -> list[int]:
    """Sum the entries at multiples of each positive index, preserving slot zero.

    Time Complexity:
        O(N log log(N + 3)).
    """
    return DivisibilityTable.transform(values, True, mod=mod)


def divisor_max(values: Sequence[int]) -> list[int]:
    """Maximize over divisors of each positive index, preserving slot zero.

    Time Complexity:
        O(N log log(N + 3)).
    """
    return DivisibilityTable.transform(values, False, maximum=True)


def multiple_max(values: Sequence[int]) -> list[int]:
    """Maximize over multiples of each positive index, preserving slot zero.

    Time Complexity:
        O(N log log(N + 3)).
    """
    return DivisibilityTable.transform(values, True, maximum=True)


def coprime_candidates(values: Sequence[int], limit: int) -> list[int]:
    """List positive integers through limit coprime to every input.

    Time Complexity:
        Factorizations plus O(limit log log(limit + 3)).
    """
    if index(limit) < 0:
        raise ValueError('negative limit')
    if 0 in values:
        return [1] if limit else []
    allowed = bytearray([1])*(limit+1)
    for v in set(values):
        for p in PrimeFactor.factorize(abs(index(v))):
            if p <= limit and allowed[p]:
                allowed[p::p] = bytes(limit//p)
    return [i for i in range(1, limit+1) if allowed[i]]



class GcdConvolution:
    """
    A class for computing convolutions based on Greatest Common Divisor (GCD).

    This class provides methods for computing GCD-based convolutions using Möbius inversion.
    The convolution is computed modulo 998244353 (a prime commonly used in competitive programming).

    The GCD convolution of two sequences a and b is defined as:
    c[k] = Σ{gcd(i,j)=k} a[i] * b[j]
    where the sum is taken over all pairs (i,j) whose GCD equals k.

    Methods:
        zeta: Compute the zeta transform of a sequence.
        mobius: Compute the Möbius transform of a sequence.
        convolution: Compute the GCD convolution of two sequences.

    Examples:
        >>> a = [0, 1, 1]  # 1-indexed array
        >>> b = [0, 1, 1]
        >>> # c[1] = 3 because there are 3 pairs with gcd=1:
        >>> #   - gcd(1,1) = 1
        >>> #   - gcd(1,2) = 1
        >>> #   - gcd(2,1) = 1
        >>> # c[2] = 1 because there is 1 pair with gcd=2:
        >>> #   - gcd(2,2) = 2
        >>> GcdConvolution.convolution(a, b)
        [0, 3, 1]

    Raises:
        AssertionError: If convolution operands have different lengths.

    Space Complexity:
        - ``O(N)``

    Complexity Notation:
        ``N`` is the length of the input sequence, including the unused index
        ``0`` in the 1-indexed representation.
    """
    _mod = 998244353

    @classmethod
    def set_mod(cls, mod: int) -> None:
        """
        Set the modulus for this convolution class.

        Args:
            mod: Modulus used for arithmetic.

        Returns:
            None.

        Raises:
            ValueError: If mod is nonpositive; the current modulus is unchanged.

        Time Complexity:
            O(1)
        """
        if mod <= 0:
            raise ValueError('mod must be positive')
        cls._mod = mod

    @classmethod
    def get_mod(cls) -> int:
        """
        Get current modulus.

        Returns:
            Current positive modulus.

        Time Complexity:
            O(1)
        """
        return cls._mod

    @classmethod
    def zeta(cls, arr: list[int]) -> list[int]:
        """
        Compute the zeta transform of a sequence.

        The zeta transform converts a sequence to its multiple-sum representation:
        zeta(f)[n] = Σ{n|m} f[m]
        where the sum is over multiples m of n within the input length.

        Args:
            arr: Input sequence (1-indexed). Slot zero is unused and passed
                through modulo the current modulus; the input is not modified.

        Returns:
            The zeta transform of the input sequence.

        Time Complexity:
            O(N log log N)

        Space Complexity:
            O(N)
        """
        return multiple_sum(arr, mod=cls._mod)

    @classmethod
    def mobius(cls, arr: list[int]) -> list[int]:
        """
        Compute the Möbius transform (inverse of zeta transform) of a sequence.

        This transform inverts the zeta transform using the Möbius inversion formula:
        f[n] = Σ{n|m} μ(m/n) * g[m]
        where g is the zeta transform of f and μ is the Möbius function.

        Args:
            arr: Input sequence (1-indexed). Slot zero is unused and passed
                through modulo the current modulus; the input is not modified.

        Returns:
            The Möbius transform of the input sequence.

        Time Complexity:
            O(N log log N)

        Space Complexity:
            O(N)
        """
        return DivisibilityTable.transform(arr, True, inverse=True, mod=cls._mod)

    @classmethod
    def convolution(cls, a: list[int], b: list[int]) -> list[int]:
        """
        Compute the GCD convolution of two sequences.

        For two sequences a and b, computes sequence c where:
        c[k] = Σ{gcd(i,j)=k} a[i] * b[j]
        The sum is taken over all pairs (i,j) whose GCD equals k.

        Args:
            a: First sequence (1-indexed).
            b: Second sequence (1-indexed).

        Returns:
            The GCD convolution of the input sequences.

        Examples:
            >>> a = [0, 1, 1]  # 1-indexed array
            >>> b = [0, 1, 1]
            >>> # Result explanation:
            >>> # c[1] = 3: from pairs (1,1), (1,2), (2,1) where gcd=1
            >>> # c[2] = 1: from pair (2,2) where gcd=2
            >>> GcdConvolution.convolution(a, b)
            [0, 3, 1]

        Raises:
            AssertionError: If ``len(a) == len(b)`` is false.

        Time Complexity:
            O(N log log N)

        Space Complexity:
            O(N)
        """
        assert len(a) == len(b)
        zeta_a = cls.zeta(a)
        zeta_b = cls.zeta(b)
        res = [0] * len(a)
        for i in range(1, len(a)):
            res[i] = zeta_a[i] * zeta_b[i]
            res[i] %= cls._mod
        return cls.mobius(res)


class LcmConvolution:
    """
    A class for computing convolutions based on Least Common Multiple (LCM).

    This class provides methods for computing LCM-based convolutions using Möbius inversion.
    The convolution is computed modulo 998244353 (a prime commonly used in competitive programming).

    The LCM convolution of two sequences a and b is defined as:
    c[k] = Σ{lcm(i,j)=k} a[i] * b[j]
    where the sum is taken over all pairs (i,j) whose LCM equals k.

    Methods:
        zeta: Compute the zeta transform of a sequence.
        mobius: Compute the Möbius transform of a sequence.
        convolution: Compute the LCM convolution of two sequences.

    Examples:
        >>> a = [0, 1, 1]  # 1-indexed array
        >>> b = [0, 1, 1]
        >>> # c[1] = 1 because there is 1 pair with lcm=1:
        >>> #   - lcm(1,1) = 1
        >>> # c[2] = 3 because there are 3 pairs with lcm=2:
        >>> #   - lcm(1,2) = 2
        >>> #   - lcm(2,1) = 2
        >>> #   - lcm(2,2) = 2
        >>> LcmConvolution.convolution(a, b)
        [0, 1, 3]

    Raises:
        AssertionError: If convolution operands have different lengths.

    Space Complexity:
        - ``O(N)``

    Complexity Notation:
        ``N`` is the length of the input sequence, including the unused index
        ``0`` in the 1-indexed representation.
    """
    _mod = 998244353

    @classmethod
    def set_mod(cls, mod: int) -> None:
        """
        Set the modulus for this convolution class.

        Args:
            mod: Modulus used for arithmetic.

        Returns:
            None.

        Raises:
            ValueError: If mod is nonpositive; the current modulus is unchanged.

        Time Complexity:
            O(1)
        """
        if mod <= 0:
            raise ValueError('mod must be positive')
        cls._mod = mod

    @classmethod
    def get_mod(cls) -> int:
        """
        Get current modulus.

        Returns:
            Current positive modulus.

        Time Complexity:
            O(1)
        """
        return cls._mod

    @classmethod
    def zeta(cls, arr: list[int]) -> list[int]:
        """
        Compute the zeta transform of a sequence.

        The zeta transform converts a sequence to its divisor-sum representation:
        zeta(f)[n] = Σ{d|n} f[d]
        where the sum is over positive divisors d of n.

        Args:
            arr: Input sequence (1-indexed). Slot zero is unused and passed
                through modulo the current modulus; the input is not modified.

        Returns:
            The zeta transform of the input sequence.

        Time Complexity:
            O(N log log N)

        Space Complexity:
            O(N)
        """
        return divisor_sum(arr, mod=cls._mod)

    @classmethod
    def mobius(cls, arr: list[int]) -> list[int]:
        """
        Compute the Möbius transform (inverse of zeta transform) of a sequence.

        This transform inverts the zeta transform using the Möbius inversion formula:
        f[n] = Σ{d|n} μ(n/d) * g[d]
        where g is the zeta transform of f and μ is the Möbius function.

        Args:
            arr: Input sequence (1-indexed). Slot zero is unused and passed
                through modulo the current modulus; the input is not modified.

        Returns:
            The Möbius transform of the input sequence.

        Time Complexity:
            O(N log log N)

        Space Complexity:
            O(N)
        """
        return DivisibilityTable.transform(arr, False, inverse=True, mod=cls._mod)

    @classmethod
    def convolution(cls, a: list[int], b: list[int]) -> list[int]:
        """
        Compute the LCM convolution of two sequences.

        For two sequences a and b, computes sequence c where:
        c[k] = Σ{lcm(i,j)=k} a[i] * b[j]
        The sum is taken over all pairs (i,j) whose LCM equals k.

        Args:
            a: First sequence (1-indexed).
            b: Second sequence (1-indexed).

        Returns:
            The LCM convolution of the input sequences.

        Examples:
            >>> a = [0, 1, 1]  # 1-indexed array
            >>> b = [0, 1, 1]
            >>> # Result explanation:
            >>> # c[1] = 1: from pair (1,1) where lcm=1
            >>> # c[2] = 3: from pairs (1,2), (2,1), (2,2) where lcm=2
            >>> LcmConvolution.convolution(a, b)
            [0, 1, 3]

        Raises:
            AssertionError: If ``len(a) == len(b)`` is false.

        Time Complexity:
            O(N log log N)

        Space Complexity:
            O(N)
        """
        assert len(a) == len(b)
        zeta_a = cls.zeta(a)
        zeta_b = cls.zeta(b)
        res = [0] * len(a)
        for i in range(1, len(a)):
            res[i] = zeta_a[i] * zeta_b[i]
            res[i] %= cls._mod
        return cls.mobius(res)


@dataclass(frozen=True)
class QuadraticInteger:
    """An element a + b sqrt(D) of the order Z[sqrt(D)], also for negative D.

    Space Complexity:
        O(1) integers.

    Examples:
        >>> u = QuadraticInteger(3, 2, D=2)
        >>> (u**2).to_tuple(), u.norm()
        ((17, 12), 1)
    """
    a: int
    b: int
    D: int

    def __post_init__(self) -> None:
        """Check the coefficients after construction.

        Time Complexity:
            O(1) integer operations.
        """
        for n in (self.a, self.b, self.D):
            index(n)
        if self.D >= 0 and isqrt(self.D)**2 == self.D:
            raise ValueError('D must be nonsquare')

    def to_tuple(self) -> tuple[int, int]:
        """Return the two coefficients.

        Time Complexity:
            O(1).
        """
        return self.a, self.b

    def norm(self) -> int:
        """Return a² - D b².

        Time Complexity:
            O(1).
        """
        return self.a*self.a-self.D*self.b*self.b

    def conjugate(self) -> QuadraticInteger:
        """Negate the square-root coefficient.

        Time Complexity:
            O(1).
        """
        return QuadraticInteger(self.a, -self.b, self.D)

    def _check(self, other: QuadraticInteger) -> None:
        if self.D != other.D:
            raise ValueError('different radicands')

    def __add__(self, other: QuadraticInteger) -> QuadraticInteger:
        """Add two values.

        Time Complexity:
            O(1) integer operations.
        """
        self._check(other)
        return QuadraticInteger(self.a+other.a, self.b+other.b, self.D)

    def __sub__(self, other: QuadraticInteger) -> QuadraticInteger:
        """Subtract two values.

        Time Complexity:
            O(1) integer operations.
        """
        self._check(other)
        return QuadraticInteger(self.a-other.a, self.b-other.b, self.D)

    def __mul__(self, other: QuadraticInteger) -> QuadraticInteger:
        """Multiply two values.

        Time Complexity:
            O(1) integer operations.
        """
        self._check(other)
        return QuadraticInteger(self.a*other.a+self.D*self.b*other.b,
                                self.a*other.b+self.b*other.a, self.D)

    def __pow__(self, n: int, mod: int | None = None) -> QuadraticInteger:
        """Raise to a nonnegative power, optionally reducing both coefficients modulo mod.

        Time Complexity:
            O(log(abs(n) + 2)) integer operations.
        """
        n = index(n)
        if n < 0 or (mod is not None and index(mod) < 1):
            raise ValueError('expected nonnegative exponent and positive modulus')
        a, b, x, y = 1, 0, self.a, self.b
        while n:
            if n & 1:
                a, b = a*x+self.D*b*y, a*y+b*x
                if mod is not None:
                    a, b = a % mod, b % mod
            n >>= 1
            if n:
                x, y = x*x+self.D*y*y, 2*x*y
                if mod is not None:
                    x, y = x % mod, y % mod
        if mod is not None:
            a, b = a % mod, b % mod
        return QuadraticInteger(a, b, self.D)


class PellEquation:
    """Positive solutions of x² - D y² = ±1 for positive nonsquare D.

    The period of sqrt(D) determines both minimal solutions. Integer
    operations exclude the cost of storing and multiplying large terms.

    Time Complexity:
        O(L) for period length L.

    Space Complexity:
        O(L) integers.

    Examples:
        >>> p = PellEquation(2)
        >>> p.fundamental_solution(), p.negative_solution(), p.nth_solution(3)
        ((3, 2), (1, 1), (99, 70))
        >>> p.nth_solution(3, mod=11)
        (0, 4)
    """

    def __init__(self, D: int) -> None:
        self.D = index(D)
        a, period = sqrt_continued_fraction(self.D)
        if not period:
            raise ValueError('D must be positive and nonsquare')
        self._initial, self._period = a, period
        # Convergent just before the terminal 2*a has norm (-1)^L.
        x, y, prev_x, prev_y = a, 1, 1, 0
        for term in period[:-1]:
            x, prev_x = term*x+prev_x, x
            y, prev_y = term*y+prev_y, y
        unit = QuadraticInteger(x, y, self.D)
        self._negative = unit if len(period) % 2 else None
        self._unit = unit*unit if self._negative else unit

    def continued_fraction(self) -> tuple[int, list[int]]:
        """Return the integer part and a copy of the period of sqrt(D).

        Time Complexity:
            O(L).
        """
        return self._initial, self._period.copy()

    def fundamental_solution(self) -> tuple[int, int]:
        """Return the least positive solution of norm one.

        Time Complexity:
            O(1).
        """
        return self._unit.to_tuple()

    def negative_solution(self) -> tuple[int, int] | None:
        """Return the least positive solution of norm minus one, or None if impossible.

        Time Complexity:
            O(1).
        """
        return None if self._negative is None else self._negative.to_tuple()

    def nth_solution(self, n: int, *, mod: int | None = None) -> tuple[int, int]:
        """Return the n-th positive norm-one solution, optionally reduced modulo mod.

        Index zero denotes the identity (1, 0).

        Time Complexity:
            O(log(n + 2)) integer operations.
        """
        return pow(self._unit, n, mod).to_tuple()

    def solutions(self, *, negative: bool = False) -> Iterator[tuple[int, int]]:
        """Yield positive solutions of norm one or minus one in increasing x order.

        Time Complexity:
            O(1) integer operations per solution.
        """
        current = self._negative if negative else self._unit
        if current is None:
            return
        while True:
            yield current.to_tuple()
            current = current*self._unit

    def solutions_below(self, limit: int, *, norm: int = 1) -> Iterator[tuple[int, int]]:
        """Yield positive solutions of x² - D y² = norm with x strictly below limit.

        General norms use a finite search in y. For ±1 only solutions are visited.

        Time Complexity:
            O(1) per solution for ±1, otherwise O(1 + sqrt(max(0, limit² - norm) / D)).
        """
        limit, norm = index(limit), index(norm)
        if limit <= 1 or not norm:
            return
        if abs(norm) == 1:
            for x, y in self.solutions(negative=norm < 0):
                if x >= limit:
                    break
                yield x, y
            return
        start = isqrt(max(0, -norm)//self.D)+1
        stop = isqrt(max(0, (limit-1)**2-norm)//self.D)
        for y in range(start, stop+1):
            v = self.D*y*y+norm
            x = isqrt(v)
            if x*x == v:
                yield x, y


class PlaneConic:
    """The conic ax² + bxy + cy² + dx + ey + f = 0 with integral coefficients.

    Rational points are primitive triples (X,Y,Z) with affine coordinates
    (X/Z,Y/Z), or Z = 0 at infinity.

    Space Complexity:
        O(1) integers.

    Examples:
        >>> circle = PlaneConic(1, 0, 1, f=-1)
        >>> circle.parametrize((-1, 0), 2, 1)
        (3, 4, 5)
    """

    def __init__(self, a: int, b: int, c: int, d: int = 0, e: int = 0, f: int = 0) -> None:
        self.a, self.b, self.c, self.d, self.e, self.f = map(index, (a, b, c, d, e, f))
        if not (self.a or self.b or self.c):
            raise ValueError('expected a quadratic equation')
        self.discriminant = self.b**2-4*self.a*self.c

    def evaluate(self, x: int, y: int, z: int = 1) -> int:
        """Evaluate the homogeneous quadratic at (x,y,z).

        Time Complexity:
            O(1).
        """
        x, y, z = map(index, (x, y, z))
        return (self.a*x+self.b*y+self.d*z)*x+(self.c*y+self.e*z)*y+self.f*z*z

    def point(self, x: int, y: int, z: int = 1) -> tuple[int, int, int]:
        """Validate and normalize a point, preferring positive Z.

        Time Complexity:
            O(1) integer operations including gcd.
        """
        x, y, z = map(index, (x, y, z))
        if not (x or y or z) or self.evaluate(x, y, z):
            raise ValueError('invalid conic point')
        g = gcd(x, y, z) * (1 if (z or x or y) > 0 else -1)
        return x//g, y//g, z//g

    def parametrize(self, base: tuple[int, int] | tuple[int, int, int],
                    u: int, v: int) -> tuple[int, int, int]:
        """Return the second intersection of a line through base with the conic.

        Use direction (u,v,0) for a finite base. At infinity replace the
        first nonzero coordinate of the base by zero and fill the two other
        slots of the direction with u and v. A tangent returns base. A line
        contained in the conic or a zero direction raises ValueError.

        Time Complexity:
            O(1) integer operations including gcd.
        """
        x, y, z = self.point(*base)
        u, v = index(u), index(v)
        r, s, t = (u, v, 0) if z else ((0, u, v) if x else (u, 0, v))
        q = self.evaluate(r, s, t)
        cross = self.evaluate(x+r, y+s, z+t)-q
        return self.point(q*x-cross*r, q*y-cross*s, q*z-cross*t)

    @staticmethod
    def _roots(a: int, b: int, c: int, bound: int | None) -> Iterator[int]:
        if not a:
            if b:
                if c % b == 0:
                    yield -c//b
            elif not c:
                if bound is None:
                    raise ValueError('vertical line has infinitely many integer points')
                yield from range(-bound, bound+1)
            return
        delta = b*b-4*a*c
        if delta < 0:
            return
        root = isqrt(delta)
        if root*root == delta:
            if a < 0:
                root = -root
            if (b+root) % (2*a) == 0:
                yield (-b-root)//(2*a)
            if root and (b-root) % (2*a) == 0:
                yield (-b+root)//(2*a)

    def integer_points(self, lo: int, hi: int, *, y_bound: int | None = None) -> Iterator[tuple[int, int]]:
        """Yield integer points in increasing (x,y) order for lo <= x <= hi.

        Vertical line components raise ValueError unless y_bound limits abs(y).

        Time Complexity:
            O(1) integer operations per x plus output size, including isqrt.
        """
        if y_bound is not None and index(y_bound) < 0:
            raise ValueError('y_bound must be nonnegative')
        for x in range(index(lo), index(hi)+1):
            for y in self._roots(self.c, self.b*x+self.e, (self.a*x+self.d)*x+self.f, y_bound):
                if y_bound is None or abs(y) <= y_bound:
                    yield x, y

    def integer_slices(self, *, strict: bool = False, x_min: int | None = None,
                       x_max: int | None = None, y_min: int | None = None,
                       y_max: int | None = None) -> Iterator[tuple[int, int, int]]:
        """Yield nonempty inclusive (x, low_y, high_y) slices of F <= 0 or F < 0.

        The quadratic part must be positive definite. Optional coordinate limits
        are inclusive. Strict inequalities use F <= -1 on the integer lattice.

        Time Complexity:
            O(1 + horizontal span) integer operations including isqrt.
        """
        a, b, c, d, e = self.a, self.b, self.c, self.d, self.e
        A, B, C = 4*a*c-b*b, 4*c*d-2*b*e, 4*c*(self.f+int(strict))-e*e
        if c <= 0 or A <= 0:
            raise ValueError('positive definite quadratic part required')
        # Completing the square gives (2cy+bx+e)^2 <= -(Ax²+Bx+C).
        delta = B*B-4*A*C
        if delta < 0:
            return
        radius = isqrt(delta)
        left, right = -((radius+B)//(2*A)), (radius-B)//(2*A)
        if x_min is not None:
            left = max(left, index(x_min))
        if x_max is not None:
            right = min(right, index(x_max))
        for x in range(left, right+1):
            r = isqrt(-((A*x+B)*x+C))
            offset = b*x+e
            lo, hi = -((r+offset)//(2*c)), (r-offset)//(2*c)
            if y_min is not None and lo < y_min:
                lo = y_min
            if y_max is not None and hi > y_max:
                hi = y_max
            if lo <= hi:
                yield x, lo, hi

    def count_integer_points_inside(self, *, strict: bool = False, x_min: int | None = None,
                                    x_max: int | None = None, y_min: int | None = None,
                                    y_max: int | None = None) -> int:
        """Count points in integer_slices, including the boundary by default.

        Time Complexity:
            O(1 + horizontal span) integer operations including isqrt.

        Examples:
            >>> disk = PlaneConic(1, 0, 1, f=-25)
            >>> disk.count_integer_points_inside(), disk.count_integer_points_inside(strict=True)
            (81, 69)
        """
        slices = self.integer_slices(strict=strict, x_min=x_min, x_max=x_max, y_min=y_min, y_max=y_max)
        return sum(hi-lo+1 for _, lo, hi in slices)

    def rational_points(self, bound: int, *, include_infinity: bool = True) -> Iterator[tuple[int, int, int]]:
        """Yield primitive triples of maximum absolute coordinate at most bound.

        Time Complexity:
            O(bound²) integer operations including gcd and isqrt.
        """
        bound = index(bound)
        if bound < 0:
            raise ValueError('bound must be nonnegative')
        for z in range(0 if include_infinity else 1, bound+1):
            for x in range(-bound if z else 0, bound+1):
                b = self.b*x+self.e*z
                c = (self.a*x+self.d*z)*x+self.f*z*z
                for y in self._roots(self.c, b, c, bound):
                    if abs(y) <= bound and (z or x or y) > 0 and gcd(x, y, z) == 1:
                        yield x, y, z


class BinaryQuadraticForm:
    """The integral form ax² + bxy + cy² with discriminant b² - 4ac.

    Representations count signs and order separately. For negative discriminant
    all representations can be enumerated. For positive discriminant no bound
    is needed when the discriminant is a square and n is nonzero, or when
    the discriminant is nonsquare and n is zero. Otherwise specify a bound.

    Space Complexity:
        O(1) integers before enumeration.

    Examples:
        >>> q = BinaryQuadraticForm(1, 1, 1)
        >>> q.evaluate(2, 3), q.discriminant, q.representation_count(19)
        (19, -3, 12)
    """

    def __init__(self, a: int, b: int, c: int) -> None:
        self.a, self.b, self.c = map(index, (a, b, c))
        if not (self.a or self.b or self.c):
            raise ValueError('expected a nonzero form')
        self.discriminant = self.b**2-4*self.a*self.c

    def evaluate(self, x: int, y: int) -> int:
        """Evaluate the form at integer coordinates.

        Time Complexity:
            O(1).
        """
        x, y = index(x), index(y)
        return (self.a*x+self.b*y)*x+self.c*y*y

    def count_below(self, n: int, *, strict: bool = False) -> int:
        """Count integer pairs with positive definite form value at most n or strictly below n.

        Time Complexity:
            O(1 + horizontal span) integer operations including isqrt.
        """
        return PlaneConic(self.a, self.b, self.c, f=-index(n)).count_integer_points_inside(strict=strict)

    def reduced(self) -> BinaryQuadraticForm:
        """Return the Gauss reduced representative of a positive definite form.

        Time Complexity:
            O(log(2 + a + c)) integer operations.
        """
        a, b, c = self.a, self.b, self.c
        if self.discriminant >= 0 or a <= 0:
            raise ValueError('positive definite form required')
        while True:
            # Substitute x -> x - q*y, followed by a quarter turn if needed.
            q = (b+a-1)//(2*a)
            c, b = c+q*(a*q-b), b-2*a*q
            if a <= c:
                return BinaryQuadraticForm(a, abs(b) if a == c else b, c)
            a, b, c = c, -b, a

    def representations(self, n: int, *, bound: int | None = None) -> Iterator[tuple[int, int]]:
        """Yield all representations, bounding both absolute coordinates if requested.

        Time Complexity:
            O(bound) when bounded, O(1 + sqrt(abs(4cn / discriminant))) for
            definite forms, or divisor enumeration for split forms.
        """
        n = index(n)
        a, b, c = self.a, self.b, self.c
        delta = self.discriminant
        if bound is not None:
            bound = index(bound)
            if bound < 0:
                raise ValueError('bound must be nonnegative')
            yield from PlaneConic(a, b, c, f=-n).integer_points(-bound, bound, y_bound=bound)
            return
        if delta < 0:
            if c*n >= 0:
                limit = isqrt(4*c*n//(-delta))
                yield from PlaneConic(a, b, c, f=-n).integer_points(-limit, limit)
            return
        if not n and isqrt(delta)**2 != delta:
            yield 0, 0
            return
        if not delta or not n or isqrt(delta)**2 != delta:
            raise ValueError('provide bound for a potentially infinite set of representations')
        # Factor (2ax + by)² - delta*y² = 4an, or y(bx + cy) = n.
        target = 4*a*n if a else n
        root = isqrt(delta)
        for divisor in PrimeFactor.divisors(abs(target)):
            for u in (divisor, -divisor):
                v = target//u
                if not a:
                    if (v-c*u) % b == 0:
                        yield (v-c*u)//b, u
                elif (u-v) % (2*root) == 0:
                    y = (u-v)//(2*root)
                    x, rem = divmod(u+v-2*b*y, 4*a)
                    if not rem:
                        yield x, y

    def representation_count(self, n: int, *, bound: int | None = None) -> int:
        """Count representations under the same rules as representations.

        Time Complexity:
            Same as representations.
        """
        return sum(1 for _ in self.representations(n, bound=bound))

    def is_representable(self, n: int, *, bound: int | None = None) -> bool:
        """Test for a representation, stopping at the first match.

        Time Complexity:
            Same worst case as representations.
        """
        return next(self.representations(n, bound=bound), None) is not None


def pythagorean_triples(limit: int, *, primitive: bool = True) -> Iterator[tuple[int, int, int]]:
    """Yield positive Pythagorean triples a < b < c <= limit, optionally including multiples.

    Time Complexity:
        O(limit + output size) integer operations including gcd.

    Examples:
        >>> sorted(pythagorean_triples(15, primitive=False))
        [(3, 4, 5), (5, 12, 13), (6, 8, 10), (9, 12, 15)]
    """
    limit = index(limit)
    for m in range(2, isqrt(limit)+1):
        for n in range(1+(m % 2), m, 2):
            c = m*m+n*n
            if c > limit:
                break
            if gcd(m, n) == 1:
                a, b = sorted((m*m-n*n, 2*m*n))
                for k in range(1, 2 if primitive else limit//c+1):
                    yield k*a, k*b, k*c


class DivisorLattice:
    """Zeta and Möbius transforms on the positive divisors of a fixed integer.

    All vectors follow ascending divisor order. By default zeta sums over
    divisors. Use multiples=True for sums over multiples dividing n.
    All operations are exact unless a positive modulus is supplied.

    Space Complexity:
        O(t) for t divisors.

    Examples:
        >>> lattice = DivisorLattice(12)
        >>> lattice.divisors()
        [1, 2, 3, 4, 6, 12]
        >>> lattice.zeta([1]*6)
        [1, 2, 2, 3, 4, 6]
    """

    def __init__(self, n: int) -> None:
        self.n = index(n)
        self._divisors = PrimeFactor.divisors(self.n)
        self._index = {d: i for i, d in enumerate(self._divisors)}
        # Each prime axis is needed just once, regardless of its exponent.
        remaining = self.n
        self._primes: list[int] = []
        for d in self._divisors[1:]:
            if remaining % d == 0:
                self._primes.append(d)
                while remaining % d == 0:
                    remaining //= d
                if remaining == 1:
                    break

    def divisors(self) -> list[int]:
        """Return a copy of the sorted positive divisors.

        Time Complexity:
            O(t).
        """
        return self._divisors.copy()

    def index(self, divisor: int) -> int:
        """Return the zero-based position of a divisor, raising KeyError otherwise.

        Time Complexity:
            O(1) expected.
        """
        return self._index[index(divisor)]

    def _transform(self, values: Sequence[int], multiples: bool, inverse: bool,
                   mod: int | None) -> list[int]:
        if len(values) != len(self._divisors):
            raise ValueError('expected one entry per divisor')
        if mod is not None and index(mod) <= 0:
            raise ValueError('mod must be positive')
        result = list(values)
        # Along each prime chain, prefix sums run upward and differences downward.
        order = range(len(result))
        if multiples != inverse:
            order = order[::-1]
        sign = -1 if inverse else 1
        for p in self._primes:
            for i in order:
                d = self._divisors[i]
                if d % p == 0:
                    j = self._index[d//p]
                    dest, src = (j, i) if multiples else (i, j)
                    result[dest] += sign*result[src]
        return result if mod is None else [v % mod for v in result]

    def zeta(self, values: Sequence[int], *, multiples: bool = False, mod: int | None = None) -> list[int]:
        """Sum entries over divisors or multiples in the lattice.

        Time Complexity:
            O(t (1 + ω(n))) for ω(n) distinct primes.
        """
        return self._transform(values, multiples, False, mod)

    def mobius(self, values: Sequence[int], *, multiples: bool = False, mod: int | None = None) -> list[int]:
        """Invert the corresponding zeta transform.

        Time Complexity:
            O(t (1 + ω(n))) for ω(n) distinct primes.
        """
        return self._transform(values, multiples, True, mod)

    def _convolution(self, a: Sequence[int], b: Sequence[int], multiples: bool, mod: int | None) -> list[int]:
        x = self.zeta(a, multiples=multiples, mod=mod)
        y = self.zeta(b, multiples=multiples, mod=mod)
        return self.mobius([u*v for u, v in zip(x, y)], multiples=multiples, mod=mod)

    def gcd_convolution(self, a: Sequence[int], b: Sequence[int], *, mod: int | None = None) -> list[int]:
        """Sum pair products by the gcd of their divisor labels.

        Time Complexity:
            O(t (1 + ω(n))) for ω(n) distinct primes.
        """
        return self._convolution(a, b, True, mod)

    def lcm_convolution(self, a: Sequence[int], b: Sequence[int], *, mod: int | None = None) -> list[int]:
        """Sum pair products by the lcm of their divisor labels.

        Time Complexity:
            O(t (1 + ω(n))) for ω(n) distinct primes.
        """
        return self._convolution(a, b, False, mod)


@dataclass(frozen=True)
class EisensteinInteger:
    """An integer a + bω with ω² + ω + 1 = 0.

    Space Complexity:
        O(1) integers.

    Examples:
        >>> w = EisensteinInteger(0, 1)
        >>> w**3
        EisensteinInteger(a=1, b=0)
        >>> EisensteinInteger(3, 1).norm()
        7
    """
    a: int
    b: int

    def __post_init__(self) -> None:
        """Check the coefficients after construction.

        Time Complexity:
            O(1) integer operations.
        """
        index(self.a)
        index(self.b)

    def to_tuple(self) -> tuple[int, int]:
        """Return the two coefficients.

        Time Complexity:
            O(1).
        """
        return self.a, self.b

    def conjugate(self) -> EisensteinInteger:
        """Replace ω by ω².

        Time Complexity:
            O(1).
        """
        return EisensteinInteger(self.a-self.b, -self.b)

    def norm(self) -> int:
        """Return a² - ab + b².

        Time Complexity:
            O(1).
        """
        return self.a*self.a-self.a*self.b+self.b*self.b

    def __add__(self, other: EisensteinInteger) -> EisensteinInteger:
        """Add two values.

        Time Complexity:
            O(1) integer operations.
        """
        return EisensteinInteger(self.a+other.a, self.b+other.b)

    def __sub__(self, other: EisensteinInteger) -> EisensteinInteger:
        """Subtract two values.

        Time Complexity:
            O(1) integer operations.
        """
        return EisensteinInteger(self.a-other.a, self.b-other.b)

    def __mul__(self, other: EisensteinInteger) -> EisensteinInteger:
        """Multiply two values.

        Time Complexity:
            O(1) integer operations.
        """
        return EisensteinInteger(self.a*other.a-self.b*other.b,
                                 self.a*other.b+self.b*(other.a-other.b))

    def __pow__(self, n: int) -> EisensteinInteger:
        """Raise to a nonnegative integer power.

        Time Complexity:
            O(log(abs(n) + 2)) integer operations.
        """
        n = index(n)
        if n < 0:
            raise ValueError('expected a nonnegative exponent')
        x: EisensteinInteger = self
        result = EisensteinInteger(1, 0)
        while n:
            if n & 1:
                result *= x
            n >>= 1
            if n:
                x *= x
        return result

    def divmod(self, other: EisensteinInteger) -> tuple[EisensteinInteger, EisensteinInteger]:
        """Return a quotient and a remainder of strictly smaller norm.

        Time Complexity:
            O(1) integer operations.
        """
        n = other.norm()
        if not n:
            raise ZeroDivisionError('zero Eisenstein divisor')
        t = self*other.conjugate()
        # Rounding both coordinates gives error norm at most 3/4.
        q = EisensteinInteger((t.a+n//2)//n, (t.b+n//2)//n)
        return q, self-q*other

    __divmod__ = divmod

    def gcd(self, other: EisensteinInteger) -> EisensteinInteger:
        """Return the gcd normalized to a > b >= 0, or zero for two zeros.

        Time Complexity:
            O(log(2 + norm(other))) integer operations.
        """
        x: EisensteinInteger = self
        y = other
        while y.norm():
            x, y = y, x.divmod(y)[1]
        while x.norm() and not (x.a > x.b >= 0):
            x = EisensteinInteger(x.a-x.b, x.a)
        return x


class NumericalSemigroup:
    """Nonnegative sums of positive generators, including zero.

    The Apéry table is built lazily after scaling by the common gcd g.
    Here m is the smallest generator divided by g and t the number of generators.
    The first table query runs Dijkstra on residues in O(mt log(mt + 2)) time.

    Space Complexity:
        O(m + t) retained, with up to O(mt) temporary heap entries.

    Examples:
        >>> s = NumericalSemigroup([6, 9, 20])
        >>> s.apery_set(), s.frobenius_number(), s.conductor()
        ([0, 49, 20, 9, 40, 29], 43, 44)
        >>> s.contains(43), s.contains(44)
        (False, True)
    """

    def __init__(self, generators: Sequence[int]) -> None:
        if not generators or min(generators) <= 0:
            raise ValueError('expected positive generators')
        self.generators = tuple(map(index, generators))
        self.gcd = gcd(*self.generators)
        self._coins = [v//self.gcd for v in self.generators]
        self._min = min(self._coins)
        self._dist: list[int] = []
        self._parent: list[int] = []

    def _table(self) -> list[int]:
        if self._dist:
            return self._dist
        m = self._min
        edges: dict[int, int] = {}
        for i, x in enumerate(self._coins):
            r = x % m
            if r and (r not in edges or x < self._coins[edges[r]]):
                edges[r] = i
        dist, parent = [0]+[-1]*(m-1), [-1]*m
        heap = [(0, 0)]
        while heap:
            d, r = heappop(heap)
            if d != dist[r]:
                continue
            for i in edges.values():
                v = d+self._coins[i]
                s = v % m
                if dist[s] < 0 or v < dist[s]:
                    dist[s], parent[s] = v, i
                    heappush(heap, (v, s))
        self._dist, self._parent = dist, parent
        return dist

    def apery_set(self) -> list[int]:
        """Return the least original sum for each residue after dividing by g.

        Time Complexity:
            O(m) after preprocessing.
        """
        return [d*self.gcd for d in self._table()]

    def contains(self, n: int) -> bool:
        """Test membership, including zero.

        Time Complexity:
            O(1) after preprocessing.
        """
        v, r = divmod(index(n), self.gcd)
        return not r and v >= 0 and v >= self._table()[v % self._min]

    def representation(self, n: int) -> list[int] | None:
        """Return generator counts in input order, or None when impossible.

        Time Complexity:
            O(m + t) after preprocessing.
        """
        if not self.contains(n):
            return None
        v, m = n//self.gcd, self._min
        r = v % m
        counts = [0]*len(self._coins)
        counts[self._coins.index(m)] = (v-self._dist[r])//m
        while r:
            i = self._parent[r]
            counts[i] += 1
            r = (r-self._coins[i]) % m
        return counts

    def frobenius_number(self) -> int | None:
        """Return the largest gap, -1 for no gaps, or None for infinitely many.

        Time Complexity:
            O(m) after preprocessing.
        """
        return max(self._table())-self._min if self.gcd == 1 else None

    def conductor(self) -> int | None:
        """Return the first integer from which all sums occur, or None.

        Time Complexity:
            O(m) after preprocessing.
        """
        f = self.frobenius_number()
        return None if f is None else f+1

    def genus(self) -> int | None:
        """Return the number of positive gaps, or None for infinitely many.

        Time Complexity:
            O(m) after preprocessing.
        """
        return sum(d//self._min for d in self._table()) if self.gcd == 1 else None

    def gaps(self) -> Iterator[int]:
        """Yield all positive gaps in increasing order, requiring gcd one.

        Time Complexity:
            O(m + genus) after preprocessing.
        """
        c = self.conductor()
        if c is None:
            raise ValueError('infinitely many gaps')
        for n in range(1, c):
            if n < self._dist[n % self._min]:
                yield n

    def count(self, n: int, *, include_zero: bool = False) -> int:
        """Count distinct positive sums through n, optionally including zero.

        Time Complexity:
            O(m) after preprocessing.
        """
        if index(n) < 0:
            return 0
        v = n//self.gcd
        return sum((v-d)//self._min+1 for d in self._table() if d <= v)-int(not include_zero)

    def positive_sums(self) -> Iterator[int]:
        """Merge translated copies of the sequence, yielding distinct positive sums.

        Time Complexity:
            O(kt log(t + 1)) through k outputs without an Apéry table.
        """
        # Each coin contributes a stream coin + previous sums. Keep only
        # its next unconsumed element in the heap.
        sums = [0]
        heap = [(x, x, 0) for x in set(self.generators)]
        heapify(heap)
        while True:
            value = heap[0][0]
            sums.append(value)
            yield value
            while heap[0][0] == value:
                _, coin, pos = heap[0]
                heapreplace(heap, (coin+sums[pos+1], coin, pos+1))

    def kth(self, k: int) -> int:
        """Return the k-th distinct positive sum, indexed from one.

        Time Complexity:
            Uses positive_sums for k < m without a table, else O(m log(k*m + 1)) after preprocessing.
        """
        if index(k) < 1:
            raise ValueError('k must be positive')
        if not self._dist and k < self._min:
            stream = self.positive_sums()
            for _ in range(k-1):
                next(stream)
            return next(stream)
        lo, hi = 0, k*self._min
        while hi-lo > 1:
            mid = (lo+hi)//2
            if self.count(mid*self.gcd) < k:
                lo = mid
            else:
                hi = mid
        return hi*self.gcd


def reduced_forms(discriminant: int, *, primitive: bool = True) -> Iterator[BinaryQuadraticForm]:
    """Yield reduced positive definite forms of the given negative discriminant.

    Require |b| <= a <= c and b >= 0 on ties. By default gcd(a,b,c) must be one.

    Time Complexity:
        O(abs(discriminant)) integer operations including gcd.

    Examples:
        >>> [(q.a, q.b, q.c) for q in reduced_forms(-23)]
        [(1, 1, 6), (2, -1, 3), (2, 1, 3)]
    """
    D = index(discriminant)
    if D >= 0 or D % 4 not in (0, 1):
        raise ValueError('expected negative discriminant congruent to 0 or 1 modulo 4')
    for a in range(1, isqrt(-D//3)+1):
        for b in range(1-a+((D+a-1) % 2), a+1, 2):
            c, r = divmod(b*b-D, 4*a)
            if r or c < a or (a == c and b < 0):
                continue
            if not primitive or gcd(a, b, c) == 1:
                yield BinaryQuadraticForm(a, b, c)


def linear_lattice_sums(a: int, b: int, c: int) -> tuple[int, int, int]:
    """Return count, sum of x and sum of y for x,y >= 0 and ax+by <= c with a,b positive.

    Time Complexity:
        O(log(b + 1)) integer operations.
    """
    a, b, c = index(a), index(b), index(c)
    if min(a, b) <= 0:
        raise ValueError('expected positive coefficients')
    if c < 0:
        return 0, 0, 0
    n = c//a+1
    table = floor_sum_moments(n, b, -a, c)
    return n+table[0][1], table[1][0]+table[1][1], (table[0][1]+table[0][2])//2


def ramanujan_sum(q: int, n: int) -> int:
    """Evaluate the integer Ramanujan sum c_q(n) over reduced residues modulo q.

    Time Complexity:
        Factorizations of q and q/gcd(q,n).

    Examples:
        >>> [ramanujan_sum(4, i) for i in range(4)]
        [2, 0, -2, 0]
    """
    q, n = index(q), index(n)
    if q < 1:
        raise ValueError('expected a positive modulus')
    d = q//gcd(q, n)
    return PrimeFactor.mobius(d)*PrimeFactor.totient(q)//PrimeFactor.totient(d)


class DirichletCharacter:
    """An exact periodic multiplicative character given by a complete residue table.

    Pass real values in {0,1,-1} or use from_exponents for roots of unity.
    Nonreal values are pairs (a,b) representing exp(2πi a/b) in lowest terms.

    Time Complexity:
        O(q log(q + 1)) integer operations for period q.

    Space Complexity:
        O(q).

    Examples:
        >>> chi = DirichletCharacter([0, 1, 0, -1])
        >>> chi(7), chi(8), chi(9)
        (-1, 0, 1)
        >>> DirichletCharacter.from_exponents([None, 0, 1, 3, 2], 4)(2)
        (1, 4)
    """

    def __init__(self, values: Sequence[int]) -> None:
        if any(index(v) not in (0, 1, -1) for v in values):
            raise ValueError('expected real character values')
        self._init([None if not v else int(v < 0) for v in values], 2)

    def _init(self, exponents: Sequence[int | None], order: int) -> None:
        q = len(exponents)
        if not q or order < 1:
            raise ValueError('expected positive modulus and order')
        phases = tuple(None if x is None else index(x) % order for x in exponents)
        if phases[1 % q] != 0 or any((v is None) != (gcd(i, q) != 1) for i, v in enumerate(phases)):
            raise ValueError('invalid support or identity')
        # Check products by a generating set. Every new generator at least
        # doubles the subgroup on which the product law has been verified.
        known = {1 % q}
        for i, v in enumerate(phases):
            if v is None or i in known:
                continue
            for j, w in enumerate(phases):
                if w is not None and phases[i*j % q] != (v+w) % order:
                    raise ValueError('not multiplicative')
            old = tuple(known)
            r = i
            while r not in known:
                known.update(r*j % q for j in old)
                r = r*i % q
        self.modulus = q
        self.order = order
        self._phases = phases

    @classmethod
    def from_exponents(cls, exponents: Sequence[int | None], order: int) -> DirichletCharacter:
        """Use None for zeros and integer exponents of exp(2πi/order) on units.

        Time Complexity:
            O(q log(q + 1)) integer operations for period q.
        """
        obj = cls.__new__(cls)
        obj._init(exponents, index(order))
        return obj

    @classmethod
    def principal(cls, modulus: int) -> DirichletCharacter:
        """Return the indicator of residues coprime to modulus.

        Time Complexity:
            O(q log(q + 1)) integer operations for period q.
        """
        return cls([int(gcd(i, modulus) == 1) for i in range(index(modulus))])

    def __call__(self, n: int) -> int | tuple[int, int]:
        """Evaluate at an integer, returning 0, ±1 or a reduced phase pair.

        Time Complexity:
            O(1) integer operations including gcd.
        """
        a = self._phases[index(n) % self.modulus]
        if a is None:
            return 0
        if not a:
            return 1
        if 2*a == self.order:
            return -1
        g = gcd(a, self.order)
        return a//g, self.order//g

    def conjugate(self) -> DirichletCharacter:
        """Return the character with negated phases.

        Time Complexity:
            O(q log(q + 1)) integer operations for period q.
        """
        return self.from_exponents([None if v is None else -v for v in self._phases], self.order)
