#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Callable, Sequence
from math import comb, isqrt
from operator import index
from typing import TYPE_CHECKING

from cplib.mathematics.sieve import enumerate_primes
from cplib.mathematics.utility import floor_sum, generate_quotient, integer_nth_root

if TYPE_CHECKING:
    from cplib.mathematics.rational import QuadraticSurd


def count_primes(n: int) -> int:
    """
    Count the number of primes up to n using Lucy DP algorithm.

    The Lucy DP algorithm (also known as Lucy_Hedgehog algorithm) efficiently counts
    primes by computing S(v, p), the count of primes <= p and integers > p in
    [2, v] with no prime factor <= p. Primes themselves are retained when
    sieving their composite multiples. The key insight is that we only need
    to compute S for O(sqrt(n)) values: {n/1, n/2, ..., n/sqrt(n)} and
    {1, 2, ..., sqrt(n)-1}.

    The algorithm works in two phases:
    1. Initialize S(v) = v - 1 for all required values (count of integers >= 2)
    2. For each prime p up to sqrt(n), update S(v) by removing composites divisible by p
       using the formula: S(v) -= S(v/p) - S(p-1)

    Args:
        n: Upper bound (inclusive) for counting primes

    Returns:
        Number of primes <= n; zero if n < 2.

    Examples:
        >>> count_primes(10)
        4

    Time Complexity:
        ``O(n^(3/4) / log n)``

    Space Complexity:
        ``O(sqrt(n))``

    Complexity Notation:
        ``n`` is the upper bound of the counted range.
    """
    if n < 2: return 0
    sqn = isqrt(n)
    vs = [n // i for i in range(1, sqn + 1)] + [i for i in range(1, n // sqn)[::-1]]
    s = {v: v - 1 for v in vs}
    is_prime = [True] * (sqn + 1)
    is_prime[0] = is_prime[1] = False
    for p in range(2, sqn + 1):
        if is_prime[p]:
            for j in range(p * p, sqn + 1, p):
                is_prime[j] = False
            p2 = p * p
            for v in vs:
                if v < p2:
                    break
                s[v] -= s[v // p] - s[p - 1]
    return s[n]


def count_squarefrees(n: int) -> int:
    """
    Count square-free integers up to n.

    Counts the integers ``x`` with ``1 <= x <= n`` such that no perfect square
    greater than ``1`` divides ``x``.

    Args:
        n: Upper bound (inclusive).

    Returns:
        Number of square-free integers in ``[1, n]``; zero if n <= 0.

    Examples:
        >>> count_squarefrees(10)
        7

    Time Complexity:
        Roughly ``O(n^(2/5))`` with a precomputation of the Möbius function up to
        ``sqrt(n / n^(1/5))``.

    Notes:
        Uses the identity
        ``Q(n) = sum_{i>=1} mu(i) * floor(n / i^2)``
        together with a decomposition that evaluates large values of the Mertens
        function ``M(x) = sum_{i<=x} mu(i)`` in batches.

    Space Complexity:
        ``O(n^(2/5))``

    Complexity Notation:
        ``n`` is the upper bound of the counted range.
    """
    if n <= 0:
        return 0
    if n <= 33:
        sqn = isqrt(n)
        mobius = [1] * (sqn + 1)
        is_prime = [True] * (sqn + 1)
        is_prime[0] = is_prime[1] = False
        for p in range(2, sqn + 1):
            if not is_prime[p]:
                continue
            mobius[p] = -1
            for q in range(p * 2, sqn + 1, p):
                is_prime[q] = False
                mobius[q] *= -1
            p2 = p * p
            for q in range(p2, sqn + 1, p2):
                mobius[q] = 0
        return sum(mobius[i] * (n // (i * i)) for i in range(1, sqn + 1))

    split = integer_nth_root(n, 5)
    limit = isqrt(n // split)
    mobius = [1] * (limit + 1)
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False
    for p in range(2, limit + 1):
        if not is_prime[p]:
            continue
        mobius[p] = -1
        for q in range(p * 2, limit + 1, p):
            is_prime[q] = False
            mobius[q] *= -1
        p2 = p * p
        for q in range(p2, limit + 1, p2):
            mobius[q] = 0

    small = 0
    for i in range(1, limit + 1):
        small += mobius[i] * (n // (i * i))

    mertens_prefix = [0]
    total = 0
    for i in range(1, limit + 1):
        total += mobius[i]
        mertens_prefix.append(total)

    large_mertens: list[int] = []
    large_sum = 0
    for i in range(split - 1, 0, -1):
        x = isqrt(n // i)
        sqx = isqrt(x)
        mx = 1
        upto = x // (sqx + 1)
        for j in range(1, upto + 1):
            mx -= (x // j - x // (j + 1)) * mertens_prefix[j]
        for j in range(2, sqx + 1):
            y = x // j
            if y <= limit:
                mx -= mertens_prefix[y]
            else:
                mx -= large_mertens[split - j * j * i - 1]
        large_mertens.append(mx)
        large_sum += mx

    return small + large_sum - (split - 1) * mertens_prefix[-1]


def sum_of_primes(n: int) -> int:
    """
    Calculate the sum of all primes up to n using Lucy DP algorithm.

    Similar to count_primes, but instead of counting primes, we sum them.
    The algorithm maintains S(v, p), the sum of primes <= p and integers > p
    in [2, v] with no prime factor <= p. Primes themselves remain in the sum
    when their composite multiples are removed.

    The algorithm works in two phases:
    1. Initialize S(v) = v*(v+1)//2 - 1 for all required values (sum of integers 2 to v)
    2. For each prime p up to sqrt(n), update S(v) by removing sum of composites
       divisible by p using: S(v) -= p * (S(v/p) - S(p-1))

    Args:
        n: Upper bound (inclusive) for summing primes

    Returns:
        Sum of all primes <= n; zero if n < 2.

    Examples:
        >>> sum_of_primes(10)
        17

    Time Complexity:
        ``O(n^(3/4) / log n)``

    Space Complexity:
        ``O(sqrt(n))``

    Complexity Notation:
        ``n`` is the upper bound of the summed range.
    """
    if n < 2: return 0
    sqn = isqrt(n)
    vs = [n // i for i in range(1, sqn + 1)] + [i for i in range(1, n // sqn)[::-1]]
    s = {v: v * (v + 1) // 2 - 1 for v in vs}
    is_prime = [True] * (sqn + 1)
    is_prime[0] = is_prime[1] = False
    for p in range(2, sqn + 1):
        if is_prime[p]:
            for j in range(p * p, sqn + 1, p):
                is_prime[j] = False
            p2 = p * p
            for v in vs:
                if v < p2:
                    break
                s[v] -= p * (s[v // p] - s[p - 1])
    return s[n]


def sum_over_quotients(n: int, weight: Callable[[int], int]) -> int:
    """Sum weight(n // i) for 1 <= i <= n, calling weight once per quotient.

    Time Complexity:
        O(sqrt(n)) calls and arithmetic operations.

    Space Complexity:
        O(1)

    Examples:
        >>> sum_over_quotients(5, lambda q: q * q)
        32
    """
    return sum((r - l) * weight(q) for q, l, r in generate_quotient(n))


def sum_over_divisors(n: int, weight: Callable[[int], int]) -> int:
    """Sum weight(d) over positive divisors d of n, defining the empty sum at zero.

    Time Complexity:
        O(sqrt(n)) arithmetic operations for constant-time weights.

    Space Complexity:
        O(1)

    Examples:
        >>> sum_over_divisors(12, lambda d: d)
        28
    """
    total = 0
    for i in range(1, isqrt(n) + 1):
        if n % i == 0:
            total += weight(i)
            if i * i != n:
                total += weight(n // i)
    return total


class DirichletSeries:
    """Truncated arithmetic functions with multiplication by Dirichlet convolution.

    Supply [0, f(1), ..., f(n)]. Slot zero is unused. Operations preserve
    the cutoff and optional modulus. The identity function maps i to i,
    whereas unit is the multiplicative identity supported at one.

    Space Complexity:
        O(n) integers.

    Examples:
        >>> one = DirichletSeries.ones(6)
        >>> (one**2).coefficients
        (0, 1, 2, 2, 3, 2, 4)
        >>> phi = DirichletSeries.identity(6) * one.inverse()
        >>> phi[6], phi.prefix_sums()[-1]
        (2, 12)
    """

    def __init__(self, coefficients: Sequence[int], *, mod: int | None = None) -> None:
        if not coefficients or coefficients[0] != 0:
            raise ValueError('supply a zero at index zero')
        if mod is not None and index(mod) < 1:
            raise ValueError('mod must be positive')
        self.mod = mod
        self.n = len(coefficients)-1
        self.coefficients = tuple(index(v) if mod is None else index(v) % mod for v in coefficients)

    def __getitem__(self, i: int) -> int:
        """Read one coefficient.

        Time Complexity:
            O(1) integer operations.
        """
        return self.coefficients[i]

    @staticmethod
    def _size(n: int) -> int:
        if index(n) < 0:
            raise ValueError('n must be nonnegative')
        return n

    @classmethod
    def ones(cls, n: int, *, mod: int | None = None) -> DirichletSeries:
        """Return the constant arithmetic function one through index n.

        Time Complexity:
            O(n).
        """
        return cls([0]+[1]*cls._size(n), mod=mod)

    @classmethod
    def identity(cls, n: int, *, mod: int | None = None) -> DirichletSeries:
        """Return the arithmetic function f(i) = i through index n.

        Time Complexity:
            O(n).
        """
        return cls(range(cls._size(n)+1), mod=mod)

    @classmethod
    def unit(cls, n: int, *, mod: int | None = None) -> DirichletSeries:
        """Return the convolution identity through index n.

        Time Complexity:
            O(n).
        """
        n = cls._size(n)
        return cls([0, 1]+[0]*(n-1) if n else [0], mod=mod)

    @classmethod
    def multiplicative(cls, n: int, prime_power: Callable[[int, int], int], *,
                       mod: int | None = None) -> DirichletSeries:
        """Build a multiplicative function with f(p**e) = prime_power(p, e).

        Time Complexity:
            O(n log log(n + 3)) plus one callback per prime power.
        """
        n = cls._size(n)
        if mod is not None and mod <= 0:
            raise ValueError('mod must be positive')
        values = [0]+[1]*n
        for p in enumerate_primes(n):
            q, e = p, 1
            while q <= n:
                value = prime_power(p, e)
                for j in range(q, n+1, q):
                    if j % (q*p):
                        v = values[j]*value
                        values[j] = v if mod is None else v % mod
                e += 1
                q *= p
        return cls(values, mod=mod)

    @classmethod
    def mobius(cls, n: int, *, mod: int | None = None) -> DirichletSeries:
        """Return the Möbius function through index n.

        Time Complexity:
            O(n log log(n + 3)).
        """
        return cls.multiplicative(n, lambda p, e: -1 if e == 1 else 0, mod=mod)

    def prefix_sums(self) -> list[int]:
        """Return inclusive partial sums with a leading zero.

        Time Complexity:
            O(n).
        """
        result = [0]
        for v in self.coefficients[1:]:
            s = result[-1]+v
            result.append(s if self.mod is None else s % self.mod)
        return result

    def __mul__(self, other: DirichletSeries) -> DirichletSeries:
        """Convolve two series with the same cutoff and modulus.

        Time Complexity:
            O(n log(n + 1)).
        """
        if self.n != other.n or self.mod != other.mod:
            raise ValueError('different cutoffs or moduli')
        out = [0]*(self.n+1)
        for i in range(1, self.n+1):
            if (v := self[i]):
                for j in range(1, self.n//i+1):
                    out[i*j] += v*other[j]
        return DirichletSeries(out, mod=self.mod)

    def inverse(self) -> DirichletSeries:
        """Invert for Dirichlet convolution when f(1) is a unit.

        Time Complexity:
            O(n log(n + 1)).
        """
        if not self.n:
            return self
        if self.mod is None:
            if abs(self[1]) != 1:
                raise ValueError('integer inversion requires f(1) = ±1')
            inv = self[1]
        else:
            inv = pow(self[1], -1, self.mod)
        result = [0, 1]+[0]*(self.n-1)
        for i in range(1, self.n+1):
            v = result[i]*inv
            if self.mod is not None:
                v %= self.mod
            result[i] = v
            if v:
                for j in range(2, self.n//i+1):
                    result[i*j] -= v*self[j]
        return DirichletSeries(result, mod=self.mod)

    def __pow__(self, exponent: int) -> DirichletSeries:
        """Take a signed convolution power using the inverse for negative exponents.

        Time Complexity:
            O(n log(n + 1) log(abs(exponent) + 2)).
        """
        exponent = index(exponent)
        x = self.inverse() if exponent < 0 else self
        k = abs(exponent)
        result = self.unit(self.n, mod=self.mod)
        while k:
            if k & 1:
                result *= x
            k >>= 1
            if k:
                x *= x
        return result


class Summatory:
    """Reusable summatory functions by quotient grouping and the Du Jiao sieve.

    The limit sets the default sieve cutoff B = min(limit^(2/3), 2000000).
    Queries may exceed the limit. Each function builds its own small table
    on first use and caches larger quotient values.

    Space Complexity:
        O(B + n/B) integers per function for a single query n.

    Examples:
        >>> sums = Summatory(100)
        >>> sums.totient(10), sums.mertens(10)
        (32, -1)
        >>> sums.gcd_sum(3, 3), sums.lcm_sum(3, 3)
        (12, 28)
    """

    def __init__(self, limit: int, *, cutoff: int | None = None) -> None:
        limit = index(limit)
        if limit < 0:
            raise ValueError('limit must be nonnegative')
        if cutoff is None:
            cutoff = max(1, min(2_000_000, integer_nth_root(limit*limit, 3)))
        self.cutoff = index(cutoff)
        if self.cutoff < 1:
            raise ValueError('cutoff must be positive')
        self._tables: dict[str, list[int]] = {}
        self._cache: dict[str, dict[int, int]] = {}

    def _table(self, kind: str) -> list[int]:
        # f * g = h. For the LCM sum, f(d) = d product_{p|d}(1-p),
        # g(d) = d², h(d) = d. The two other cases have g(d) = 1.
        n = self.cutoff
        table = [0]+[1]*n if kind == 'mu' else list(range(n+1))
        for p in enumerate_primes(n):
            if kind == 'phi':
                for j in range(p, n+1, p):
                    table[j] -= table[j]//p
            elif kind == 'mu':
                for j in range(p, n+1, p):
                    table[j] = -table[j]
                for j in range(p*p, n+1, p*p):
                    table[j] = 0
            else:
                for j in range(p, n+1, p):
                    table[j] *= 1-p
        for i in range(1, n+1):
            table[i] += table[i-1]
        self._tables[kind] = table
        self._cache[kind] = {}
        return table

    def _prefix(self, n: int, kind: str) -> int:
        if n <= 0:
            return 0
        table = self._tables.get(kind) or self._table(kind)
        if n <= self.cutoff:
            return table[n]
        cache = self._cache[kind]
        if n in cache:
            return cache[n]
        result = 1 if kind == 'mu' else n*(n+1)//2
        left = 2
        while left <= n:
            q = n//left
            right = n//q
            weight = right-left+1
            if kind == 'lcm':
                weight = (right*(right+1)*(2*right+1)-(left-1)*left*(2*left-1))//6
            result -= weight*(table[q] if q <= self.cutoff else self._prefix(q, kind))
            left = right+1
        cache[n] = result
        return result

    def totient(self, n: int) -> int:
        """Sum Euler's totient over positive integers up to n.

        Time Complexity:
            O(B log log(B + 3) + n/sqrt(B)) for the first query.
        """
        return self._prefix(index(n), 'phi')

    def mertens(self, n: int) -> int:
        """Sum the Möbius function over positive integers up to n.

        Time Complexity:
            Same as totient.
        """
        return self._prefix(index(n), 'mu')

    def _pairs(self, n: int, m: int, kind: str) -> int:
        n, m = index(n), index(m)
        total = prev = 0
        left = 1
        while left <= min(n, m):
            a, b = n//left, m//left
            right = min(n//a, m//b)
            current = self._prefix(right, kind)
            if kind == 'lcm':
                a, b = a*(a+1)//2, b*(b+1)//2
            total += (current-prev)*a*b
            left = right+1
            prev = current
        return total

    def coprime_pairs(self, n: int, m: int) -> int:
        """Count ordered coprime pairs in [1,n] times [1,m].

        Time Complexity:
            O(sqrt(n) + sqrt(m)) cached prefix queries.
        """
        return self._pairs(n, m, 'mu')

    def gcd_sum(self, n: int, m: int) -> int:
        """Sum gcd over ordered pairs in [1,n] times [1,m].

        Time Complexity:
            O(sqrt(n) + sqrt(m)) cached prefix queries.
        """
        return self._pairs(n, m, 'phi')

    def lcm_sum(self, n: int, m: int) -> int:
        """Sum lcm over ordered pairs in [1,n] times [1,m].

        Time Complexity:
            O(sqrt(n) + sqrt(m)) cached prefix queries.
        """
        return self._pairs(n, m, 'lcm')


def sum_of_totients(n: int) -> int:
    """Return the sum of Euler's totient through n.

    Time Complexity:
        One Summatory.totient query including initialization.
    """
    return Summatory(max(0, n)).totient(n)


def mertens(n: int) -> int:
    """Return the sum of the Möbius function through n.

    Time Complexity:
        One Summatory.mertens query including initialization.
    """
    return Summatory(max(0, n)).mertens(n)


def sum_of_divisor_counts(n: int) -> int:
    """Return the total number of positive divisors for integers from 1 to n.

    Time Complexity:
        O(sqrt(n)).
    """
    return sum_over_quotients(n, lambda q: q) if n > 0 else 0


def sum_of_divisor_sums(n: int) -> int:
    """Sum all positive divisors of all integers from 1 to n.

    Time Complexity:
        O(sqrt(n)).
    """
    return sum_over_quotients(n, lambda q: q*(q+1)//2) if n > 0 else 0


def count_coprime_pairs(n: int, m: int, *, lo: int = 1, other_lo: int = 1) -> int:
    """Count ordered coprime pairs in [lo,n] times [other_lo,m] with positive lower bounds.

    Time Complexity:
        Up to four Summatory.coprime_pairs queries with shared tables.
    """
    n, m, lo, other_lo = map(index, (n, m, lo, other_lo))
    if min(lo, other_lo) < 1:
        raise ValueError('lower bounds must be positive')
    if lo > n or other_lo > m:
        return 0
    count = Summatory(min(n, m)).coprime_pairs
    return count(n, m)-count(lo-1, m)-count(n, other_lo-1)+count(lo-1, other_lo-1)


def sum_of_gcd(n: int, m: int) -> int:
    """Sum gcd over ordered pairs in [1,n] times [1,m].

    Time Complexity:
        One Summatory.gcd_sum query including initialization.
    """
    return Summatory(max(0, min(n, m))).gcd_sum(n, m)


def sum_of_lcm(n: int, m: int) -> int:
    """Sum lcm over ordered pairs in [1,n] times [1,m].

    Time Complexity:
        One Summatory.lcm_sum query including initialization.
    """
    return Summatory(max(0, min(n, m))).lcm_sum(n, m)


def count_k_free(n: int, k: int) -> int:
    """Count positive integers through n divisible by no prime k-th power, for k >= 2.

    Time Complexity:
        Uses count_squarefrees for k = 2, otherwise O(r log log(r + 3))
        for r = floor(n^(1/k)).
    """
    n, k = index(n), index(k)
    if k < 2:
        raise ValueError('k must be at least two')
    if n < 1:
        return 0
    if k == 2:
        return count_squarefrees(n)
    r = integer_nth_root(n, k)
    mu = DirichletSeries.mobius(r)
    return sum(mu[i]*(n//(i**k)) for i in range(1, r+1) if mu[i])


def sum_multiplicative(n: int, prime_coefficients: Sequence[int],
                       prime_power: Callable[[int, int], int], *, mod: int | None = None) -> int:
    """Sum a multiplicative function through n by a Min_25 sieve.

    The low-to-high polynomial prime_coefficients gives f(p) at primes.
    Supply f(p**e) for e >= 2 via prime_power(p, e). Assume f(1) = 1.

    Time Complexity:
        For fixed degree, O(n^(3/4)) sieve operations plus the visits
        to products of increasing prime powers in the summation.

    Space Complexity:
        O((degree + 1) sqrt(n)) integers.

    Examples:
        >>> sum_multiplicative(10, [-1, 1], lambda p, e: (p-1)*p**(e-1))
        32
        >>> sum_multiplicative(10, [2], lambda p, e: e+1)
        27
    """
    n = index(n)
    if not prime_coefficients or (mod is not None and index(mod) < 1):
        raise ValueError('expected coefficients and a positive optional modulus')
    if n < 1:
        return 0
    primes = enumerate_primes(isqrt(n))
    values = [q for q, _, _ in generate_quotient(n)]
    sums = dict.fromkeys(values, 0)
    # Before sieving, compute sum_{i=2}^v i^j for each requested power j.
    # Keep one table per monomial since only monomials are completely multiplicative.
    for j, coeff in enumerate(prime_coefficients):
        if not coeff:
            continue
        row: dict[int, int] = {}
        for v in values:
            powers = [v]
            for k in range(1, j+1):
                powers.append(((v+1)**(k+1)-1-sum(comb(k+1, h)*powers[h] for h in range(k)))//(k+1))
            row[v] = powers[j]-1
        for p in primes:
            weight, before = p**j, row[p-1]
            for v in reversed(values):
                if v < p*p:
                    break
                row[v] -= weight*(row[v//p]-before)
        for v in values:
            sums[v] += coeff*row[v]

    def visit(x: int, first: int) -> int:
        # Count primes directly. Group composites by their least prime
        # factor p and its exact exponent, including pure powers separately.
        total = sums[x]-(sums[primes[first-1]] if first else 0)
        for i in range(first, len(primes)):
            p = primes[i]
            if p*p > x:
                break
            value = sums[p]-sums[p-1]
            rem, e = x//p, 1
            while rem >= p:
                total += value*visit(rem, i+1)
                e += 1
                value = prime_power(p, e)
                total += value
                rem //= p
        return total if mod is None else total % mod

    result = 1+visit(n, 0)
    return result if mod is None else result % mod


def beatty_sum(n: int, alpha: QuadraticSurd) -> int:
    """Sum floor(i*alpha) for i from 1 through n by swapping lattice axes.

    Time Complexity:
        O(log(n + 1)) continued fraction steps.
    """
    n = index(n)
    if n < 0:
        raise ValueError('negative length')
    if not alpha.b:
        return floor_sum(n, alpha.c, alpha.a, alpha.a)
    result, sign = 0, 1
    while n:
        a = alpha.floor()
        frac = alpha-a
        h = (n*frac).floor()
        # No boundary ties for irrational slopes.
        result += sign*(a*n*(n+1)//2+n*h)
        n, alpha, sign = h, frac.reciprocal(), -sign
    return result
