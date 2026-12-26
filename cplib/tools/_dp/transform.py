"""Small-input transformations used before polynomial transition inference."""

from collections.abc import Callable, Iterator, Sequence
from functools import cache
from itertools import combinations
from math import comb
from typing import Literal

WeightDomain = Literal['positive', 'nonnegative', 'increasing', 'nondecreasing', 'distinct'] | Callable[[int, int], Sequence[int]]


def domain_probes(domain: WeightDomain, degree: int, length: int) -> Iterator[tuple[int, ...]]:
    gap = degree+2
    yield (gap,)
    for n in range(2, min(length, 4)+1):
        yield tuple(range(1, n+1))
        base = tuple(gap*i+1 for i in range(n))
        for i in range(n):
            yield base[:i]+(base[i]+gap-1,)+base[i+1:]
        if domain not in ('increasing', 'nondecreasing'):
            yield base[::-1]
        if domain not in ('increasing', 'distinct'):
            yield (gap,)*n


def extend_domain(oracle: Callable[[tuple[int, ...]], tuple[int, ...]], domain: WeightDomain,
                  degree: int, mod: int) -> Callable[[tuple[int, ...]], tuple[int, ...]]:
    """Tensor interpolation on a product of legal per-position grids."""
    @cache
    def nodes(i: int) -> tuple[int, ...]:
        if callable(domain):
            xs = tuple(domain(i, degree+1))
        else:
            offset = 0 if domain == 'nonnegative' else 1
            if domain in ('increasing', 'nondecreasing', 'distinct'):
                offset += i*(degree+1)
            elif domain not in ('positive', 'nonnegative'):
                raise ValueError('unknown weight domain')
            xs = tuple(range(offset, offset+degree+1))
        if len(xs) != degree+1 or len({x % mod for x in xs}) != degree+1:
            raise ValueError('expected degree+1 distinct nodes modulo the prime')
        return xs

    @cache
    def coefficients(i: int, a: int) -> tuple[int, ...]:
        out: list[int] = []
        for x in nodes(i):
            z = 1
            for y in nodes(i):
                if x != y:
                    z = z*(a-y)*pow(x-y, -1, mod) % mod
            out.append(z)
        return tuple(out)

    @cache
    def extended(w: tuple[int, ...]) -> tuple[int, ...]:
        for i, a in enumerate(w):
            if a not in nodes(i):
                terms = [(z, extended(w[:i]+(x,)+w[i+1:]))
                         for x, z in zip(nodes(i), coefficients(i, a)) if z]
                return tuple(sum(z*row[j] for z, row in terms) % mod for j in range(len(terms[0][1])))
        return oracle(w)
    return extended


def subset_counts(score: Callable[[tuple[int, ...]], int], word: tuple[int, ...], mod: int) -> list[int]:
    return [sum(score(t) for t in combinations(word, j)) % mod for j in range(len(word)+1)]


def padded_subsets(score: Callable[[tuple[int, ...]], int], size: int, choose: int, mod: int,
                   tick: Callable[[], None]) -> Callable[[tuple[int, ...]], int]:
    # Coefficients of (1+x)^(size-m), evaluated only near degree choose.
    # Adjacent queries use Pascal ratios instead of a table of size size.
    @cache
    def multiplicity(m: int, j: int) -> int:
        n, k = size-m, choose-j
        if k < 0:
            return 0
        if n < 0:
            # Continue the polynomial transition beyond the requested size.
            return (-1)**k * comb(k-n-1, -n-1) % mod
        if k > n:
            return 0
        if m:
            x = k+1 if j else n+1-k
            return multiplicity(m-1, max(j-1, 0))*x*pow(n+1, -1, mod) % mod
        u = v = 1
        for i in range(1, min(k, n-k)+1):
            if i % 1024 == 0:
                tick()
            u, v = u*(n-i+1) % mod, v*i % mod
        return u*pow(v, -1, mod) % mod

    def padded(w: tuple[int, ...]) -> int:
        m = len(w)
        return sum(multiplicity(m, j)*sum(score(t) for t in combinations(w, j))
                   for j in range(min(m, choose)+1) if multiplicity(m, j)) % mod
    return padded
