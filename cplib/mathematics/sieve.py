#!/usr/bin/env python3

from collections.abc import Callable, Iterator
from math import isqrt
from operator import index


def enumerate_primes(n: int) -> list[int]:
    """
    Enumerate primes up to ``n`` using a segmented sieve.

    Args:
        n: Inclusive upper bound; values below 2 give no primes.

    Returns:
        Primes ``p`` with ``p <= n``.

    Time Complexity:
        ``O(n log log n)``

    Space Complexity:
        ``O(sqrt(n) + S + pi(n))`` where ``S`` is the segment size.

    Complexity Notation:
        ``n`` is the inclusive upper bound.

    Examples:
        >>> enumerate_primes(10)
        [2, 3, 5, 7]
    """
    _, primes = enumerate_primes_by_index(n, 1, 0)
    return primes


def enumerate_primes_by_index(n: int, a: int, b: int) -> tuple[int, list[int]]:
    """
    Count primes up to ``n`` and enumerate primes at selected indices.

    The returned list contains the primes ``p_i`` whose zero-based index ``i``
    in the increasing prime sequence satisfies ``i % a == b``. This matches
    Library Checker's ``enumerate_primes`` output format without storing every
    prime up to ``n``.

    Args:
        n: Inclusive upper bound; values below 2 give no primes.
        a: Positive modulus for selected prime indices.
        b: Remainder with 0 <= b < a.

    Returns:
        ``(count, primes)`` where ``count`` is the number of primes up to
        ``n`` and ``primes`` is the selected subsequence.

    Raises:
        ValueError: If a <= 0 or b is outside [0, a), even when n < 2.

    Time Complexity:
        ``O(n log log n)``

    Space Complexity:
        ``O(sqrt(n) + S + M)`` where ``S`` is the segment size and ``M`` is the
        number of selected primes.

    Complexity Notation:
        ``n`` is the inclusive upper bound.

    Examples:
        >>> enumerate_primes_by_index(10, 2, 0)
        (4, [2, 5])
    """
    if a <= 0 or not 0 <= b < a:
        raise ValueError('indices must satisfy a > 0 and 0 <= b < a')
    if n < 2:
        return 0, []

    selected: list[int] = []
    total = 1
    next_index = b
    if next_index == 0:
        selected.append(2)
        next_index += a

    limit = isqrt(n)
    is_small_prime = bytearray(b'\x01') * (limit + 1)
    is_small_prime[0] = 0
    is_small_prime[1] = 0
    for p in range(2, isqrt(limit) + 1):
        if is_small_prime[p]:
            is_small_prime[p * p::p] = b'\x00' * ((limit - p * p) // p + 1)
    odd_base_primes = [p for p in range(3, limit + 1, 2) if is_small_prime[p]]
    segment_size = 1 << 22

    low = 3
    while low <= n:
        high = min(n + 1, low + segment_size * 2)
        size = (high - low + 1) // 2
        is_prime = bytearray(b'\x01') * size

        for p in odd_base_primes:
            p2 = p * p
            if p2 >= high:
                break
            start = max(p2, ((low + p - 1) // p) * p)
            if start % 2 == 0:
                start += p
            idx = (start - low) // 2
            is_prime[idx::p] = b'\x00' * ((size - 1 - idx) // p + 1)

        count = is_prime.count(1)
        if next_index < total + count:
            rank = -1
            pos = -1
            while next_index < total + count:
                target_rank = next_index - total
                while rank < target_rank:
                    pos = is_prime.find(1, pos + 1)
                    rank += 1
                selected.append(low + pos * 2)
                next_index += a
        total += count
        low = high | 1

    return total, selected


def enumerate_primes_range(start: int, stop: int) -> list[int]:
    """List primes in the half-open interval [start, stop).

    Time Complexity:
        O((sqrt(R) + W) log log(R + 3)) for upper bound R and width W.

    Examples:
        >>> enumerate_primes_range(100, 111)
        [101, 103, 107, 109]
    """
    start, stop = max(2, index(start)), index(stop)
    if start >= stop:
        return []
    lo = start | 1
    size = (stop-lo+1)//2
    flags = bytearray([1])*size
    for p in enumerate_primes(isqrt(stop-1)):
        if p == 2:
            continue
        first = max(p*p, lo+(-lo) % p)
        if first % 2 == 0:
            first += p
        at = (first-lo)//2
        if at < size:
            flags[at::p] = bytes((size-1-at)//p+1)
    primes = [2] if start == 2 else []
    at = flags.find(1)
    while at != -1:
        primes.append(lo+2*at)
        at = flags.find(1, at+1)
    return primes


def enumerate_prime_powers(start: int, stop: int | None = None) -> list[int]:
    """List prime powers including primes in [start, stop), or through a single bound.

    Time Complexity:
        Interval sieve plus O(sqrt(R) + K log(K + 1)) for K outputs.

    Examples:
        >>> enumerate_prime_powers(12)
        [2, 3, 4, 5, 7, 8, 9, 11]
    """
    if stop is None:
        start, stop = 2, index(start)+1
    start, stop = max(2, index(start)), index(stop)
    if start >= stop:
        return []
    powers = enumerate_primes_range(start, stop)
    for p in enumerate_primes(isqrt(stop-1)):
        q = p*p
        while q < stop:
            if q >= start:
                powers.append(q)
            q *= p
    powers.sort()
    return powers


def smallest_prime_factors(n: int) -> list[int]:
    """Return smallest prime factors through n with entries 0 and 1 unchanged.

    Time Complexity:
        O(n).
    """
    return LinearSieve(n).spf


class SegmentedSieve:
    """Compute tables on demand over positive integers in [start, stop).

    Results are indexed by x - start. Each call builds only the requested table.

    Space Complexity:
        O(sqrt(R) + W) for upper bound R and width W, excluding output.

    Examples:
        >>> s = SegmentedSieve(10, 14)
        >>> s.totient(), s.mobius(), s.sigma()
        ([4, 10, 4, 12], [1, -1, 0, -1], [18, 12, 28, 14])
    """

    def __init__(self, start: int, stop: int) -> None:
        self.start, self.stop = index(start), index(stop)
        if not 1 <= self.start <= self.stop:
            raise ValueError('expected 1 <= start <= stop')
        self.primes = enumerate_primes(isqrt(stop-1)) if start < stop else []

    def _factors(self) -> Iterator[tuple[int, int, int]]:
        lo, hi = self.start, self.stop
        rest = list(range(lo, hi))
        for p in self.primes:
            for i in range((-lo) % p, hi-lo, p):
                v, e = rest[i]//p, 1
                while v % p == 0:
                    v //= p
                    e += 1
                rest[i] = v
                yield i, p, e
        for i, v in enumerate(rest):
            if v > 1:
                yield i, v, 1

    def factorizations(self) -> list[dict[int, int]]:
        """Return a prime exponent dictionary per entry.

        Time Complexity:
            O((sqrt(R) + W) log log(R + 3)) for upper bound R and width W.
        """
        out: list[dict[int, int]] = [{} for _ in range(self.stop-self.start)]
        for i, p, e in self._factors():
            out[i][p] = e
        return out

    def multiplicative(self, prime_power: Callable[[int, int], int]) -> list[int]:
        """Tabulate f with f(1) = 1 and f(p**e) = prime_power(p, e).

        Time Complexity:
            Same as factorizations plus one callback per distinct prime per entry.
        """
        out = [1]*(self.stop-self.start)
        for i, p, e in self._factors():
            out[i] *= prime_power(p, e)
        return out

    def totient(self) -> list[int]:
        """Tabulate Euler's totient.

        Time Complexity:
            Same as multiplicative.
        """
        return self.jordan_totient(1)

    def jordan_totient(self, k: int) -> list[int]:
        """Tabulate Jordan's totient of positive order k.

        Time Complexity:
            Same as multiplicative with integer powers.
        """
        if index(k) < 1:
            raise ValueError('expected k >= 1')
        return self.multiplicative(lambda p, e: (p**k-1)*p**(k*(e-1)))

    def mobius(self) -> list[int]:
        """Tabulate the Möbius function.

        Time Complexity:
            Same as multiplicative.
        """
        return self.multiplicative(lambda p, e: -1 if e == 1 else 0)

    def tau(self) -> list[int]:
        """Tabulate the number of positive divisors.

        Time Complexity:
            Same as multiplicative.
        """
        return self.multiplicative(lambda p, e: e+1)

    def sigma(self, k: int = 1) -> list[int]:
        """Tabulate sums of k-th powers of positive divisors.

        Time Complexity:
            Same as multiplicative with integer powers.
        """
        if index(k) < 0:
            raise ValueError('negative exponent')
        if not k:
            return self.tau()
        return self.multiplicative(lambda p, e: (p**(k*(e+1))-1)//(p**k-1))

    def omega(self, *, multiplicity: bool = False) -> list[int]:
        """Count prime factors per entry, optionally with multiplicity.

        Time Complexity:
            Same as factorizations.
        """
        out = [0]*(self.stop-self.start)
        for i, _, e in self._factors():
            out[i] += e if multiplicity else 1
        return out

    def liouville(self) -> list[int]:
        """Tabulate (-1) raised to the number of prime factors with multiplicity.

        Time Complexity:
            Same as multiplicative.
        """
        return self.multiplicative(lambda p, e: -1 if e & 1 else 1)


class LinearSieve(SegmentedSieve):
    """Linear sieve through n with primes and smallest prime factors spf.

    Tables use direct indices 1 through n with a zero sentinel in slot 0.
    Factorization dictionaries use an empty dictionary in slot 0.

    Time Complexity:
        O(n) construction and O(n) per multiplicative table for constant cost callbacks.

    Space Complexity:
        O(n).

    Examples:
        >>> LinearSieve(6).totient()
        [0, 1, 1, 2, 2, 4, 2]
    """

    def __init__(self, n: int) -> None:
        if index(n) < 0:
            raise ValueError('negative upper bound')
        self.start, self.stop = 0, n+1
        self.primes: list[int] = []
        spf = self.spf = [0]*(n+1)
        if n:
            spf[1] = 1
        for x in range(2, n+1):
            if not spf[x]:
                spf[x] = x
                self.primes.append(x)
            for p in self.primes:
                if p*x > n:
                    break
                spf[p*x] = p
                if p == spf[x]:
                    break

    def _factors(self) -> Iterator[tuple[int, int, int]]:
        for i in range(2, self.stop):
            v = i
            while v > 1:
                p, e = self.spf[v], 0
                while self.spf[v] == p:
                    v //= p
                    e += 1
                yield i, p, e

    def multiplicative(self, prime_power: Callable[[int, int], int]) -> list[int]:
        """Tabulate a multiplicative function using cached smallest prime powers.

        Time Complexity:
            O(n) plus one callback per prime power.
        """
        values = [0]+[1]*(self.stop-1)
        power = [0]*self.stop
        for i in range(2, self.stop):
            p = self.spf[i]
            j = i//p
            q = power[i] = p*power[j] if self.spf[j] == p else p
            if q == i:
                e, t = 1, j
                while t > 1:
                    t //= p
                    e += 1
                values[i] = prime_power(p, e)
            else:
                values[i] = values[q]*values[i//q]
        return values

    def omega(self, *, multiplicity: bool = False) -> list[int]:
        """Count prime factors per entry, optionally with multiplicity.

        Time Complexity:
            O(n).
        """
        out = [0]*self.stop
        for i in range(2, self.stop):
            p = self.spf[i]
            out[i] = out[i//p] + (multiplicity or self.spf[i//p] != p)
        return out
