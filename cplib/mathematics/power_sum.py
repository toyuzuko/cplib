"""Add products of fixed polynomial bases along a sequence of exponent vectors."""

from collections.abc import Callable, Iterable, Iterator, Sequence
from operator import index

from cplib.mathematics.polynomial import FormalPowerSeriesMod as FPS


def sum_polynomial_powers(
    bases: Sequence[Sequence[int]], terms: Iterable[tuple[int, Sequence[int]]], *,
    precision: int | None = None,
) -> list[int]:
    """Sum c times the product of bases[j] ** e[j] over pairs (c, e).

    Use ascending coefficient lists and the current FPS modulus. Exponents
    must be nonnegative. The result omits trailing zeros and optionally
    discards degrees at least precision. Zero is []. The empty product is one.

    Order terms so neighbouring exponent vectors differ little. Each block
    factors out the componentwise minimum exponents before expanding its sum.
    No polynomial division is required, even for bases with zero constant term.

    Examples:
        >>> sum_polynomial_powers([[0, 1], [1, 1]], [(3, [1, 2]), (2, [2, 0])])
        [0, 3, 8, 3]

    Time Complexity:
        O(M(n) log(n+2)) for n terms with fixed base count, degrees and
        adjacent exponent changes, O(n) initial exponents and quasi-linear
        multiplication cost M. Large jumps can increase intermediate degrees.

    Space Complexity:
        O(n log(n+2)) including cached powers under the same assumptions.
    """
    if precision is not None and precision < 0:
        raise ValueError('negative precision')
    mod = FPS.get_mod()
    polys = [FPS([x % mod for x in b[:precision]]).trimmed().coef for b in bases]
    monomial = [not any(b[:-1]) for b in polys]
    width = len(polys)
    data: list[tuple[int, tuple[int, ...]]] = []
    for c, exponents in terms:
        powers = tuple(map(index, exponents))
        if len(powers) != width or any(e < 0 for e in powers):
            raise ValueError('expected one nonnegative exponent per base')
        data.append((c % mod, powers))
    if not data or precision == 0:
        return []

    def multiply(a: list[int], b: list[int]) -> list[int]:
        if not a or not b:
            return []
        if len(a) > len(b):
            a, b = b, a
        if len(a) <= 8 or len(a)*len(b) <= 1024:
            size = len(a)+len(b)-1
            if precision is not None:
                size = min(size, precision)
            result = [0]*size
            for i, x in enumerate(a):
                if x:
                    for j in range(min(len(b), size-i)):
                        result[i+j] = (result[i+j] + x*b[j]) % mod
            return result
        return (FPS(a)*FPS(b)).coef[:precision]

    cache = [{1: base} for base in polys]

    def power(j: int, e: int) -> list[int]:
        powers = cache[j]
        missing: list[int] = []
        while e not in powers:
            missing.append(e)
            e //= 2
        value = powers[e]
        for k in reversed(missing):
            value = multiply(value, value)
            if k & 1:
                value = multiply(value, polys[j])
            powers[k] = value
        return value

    def expand(a: list[int], exps: tuple[int, ...], common: tuple[int, ...]) -> list[int]:
        if not a:
            return []
        # A monomial factor only shifts and scales the result.
        shift, scale = 0, 1
        for j in range(width):
            e = exps[j] - common[j]
            if not e:
                continue
            base = polys[j]
            if not base:
                return []
            if monomial[j]:
                shift += e*(len(base)-1)
                if base[-1] != 1:
                    scale = scale * pow(base[-1], e, mod) % mod
            else:
                a = multiply(a, power(j, e))
        if not a or (precision is not None and shift >= precision):
            return []
        if precision is not None and len(a)+shift > precision:
            a = a[:precision-shift]
        if scale != 1:
            a = [x*scale % mod for x in a]
        return [0]*shift + a if shift else a

    def block(l: int, r: int) -> tuple[tuple[int, ...], list[int]]:
        if r-l == 1:
            c, exps = data[l]
            return exps, [c] if c else []
        mid = (l+r)//2
        u, a = block(l, mid)
        v, b = block(mid, r)
        common = tuple(min(x, y) for x, y in zip(u, v))
        a = expand(a, u, common)
        b = expand(b, v, common)
        if len(a) < len(b):
            a, b = b, a
        for i, x in enumerate(b):
            a[i] = (a[i]+x) % mod
        return common, a

    exps, total = block(0, len(data))
    return FPS(expand(total, exps, (0,)*width)).trimmed().coef


def sum_shifted_binomials(
    terms: Iterable[tuple[int, int, int]], *, precision: int | None = None,
) -> list[int]:
    """Return the trimmed sum of c x**p (1+x)**q over triples (c, p, q).

    Use the current FPS modulus and optionally keep degrees below precision.
    See sum_polynomial_powers for the effect of term order.

    Examples:
        >>> sum_shifted_binomials([(3, 1, 2), (2, 2, 0)])
        [0, 3, 8, 3]

    Time Complexity:
        O(M(n) log(n+2)) for n terms with O(n) exponents, bounded adjacent
        differences and quasi-linear multiplication cost M.

    Space Complexity:
        O(n log(n+2)) under the same assumptions.
    """
    return sum_polynomial_powers([[0, 1], [1, 1]], ((c, (p, q)) for c, p, q in terms),
                                 precision=precision)


def order_statistic_terms(
    rows: Iterable[Iterable[int]], choices: int = 2, *,
    score: Callable[[int], int] | None = None,
) -> Iterator[tuple[int, tuple[int, ...]]]:
    """Sweep candidate values to obtain scales and rank-factor multiplicities.

    Choose one entry per row of width k = choices. At each candidate,
    emit its score (default identity) and k+1 counts. Count j records
    other rows with exactly j earlier entries. Rows may be unsorted and
    equal entries are separate choices. Ties follow column then row order
    after sorting each row. Adjacent count vectors differ by at most two
    in L1 distance.

    Examples:
        >>> list(order_statistic_terms([(1, 4), (2, 3)]))
        [(1, (1, 0, 0)), (2, (0, 1, 0)), (3, (0, 1, 0)), (4, (0, 0, 1))]

    Time Complexity:
        O(n k log(n k + 1) + n k²) for n rows and constant-time scores.

    Space Complexity:
        O(n k + k) excluding the output.
    """
    if choices < 1:
        raise ValueError('expected a positive number of choices')
    events: list[tuple[int, int]] = []
    for row in rows:
        values = sorted(row)
        if len(values) != choices:
            raise ValueError('expected exactly choices entries per row')
        events.extend((x, j) for j, x in enumerate(values))
    events.sort()
    counts = [len(events)//choices] + [0]*choices
    for x, j in events:
        # This row has seen exactly j entries. Remove it while it supplies
        # the candidate, then put it back in bucket j+1.
        counts[j] -= 1
        yield (x if score is None else score(x)), tuple(counts)
        counts[j+1] += 1


def sum_order_statistics(
    rows: Iterable[Iterable[int]], choices: int = 2, *,
    score: Callable[[int], int] | Sequence[int] = (0, 1),
    factors: Sequence[Sequence[int]] | None = None,
) -> list[int]:
    """Sum scores by sorted rank over all independent choices of one entry per row.

    Use the current FPS modulus. Return one entry per row, including zeros.
    Supply a function or ascending coefficients of a score polynomial.
    For k choices the default rank factors are (k-j) + j x for 0 <= j <= k.
    Custom factors must have degree at most one and follow the same order
    as order_statistic_terms. Each candidate contributes its score times
    the product of the other rows' factors.

    Examples:
        >>> sum_order_statistics([(1, 4), (2, 3)])
        [7, 13]
        >>> sum_order_statistics([(3, 1, 1)], 3, score=lambda x: x*x)
        [11]

    Time Complexity:
        O(M(n) log(n+2)) for n rows, fixed choices, constant-time scores
        and quasi-linear multiplication cost M.

    Space Complexity:
        O(n log(n+2)) under the same assumptions.
    """
    if choices < 1:
        raise ValueError('expected a positive number of choices')
    if factors is None:
        factors = [(choices-j, j) for j in range(choices+1)]
    if len(factors) != choices+1 or any(len(f) > 2 for f in factors):
        raise ValueError('expected choices+1 linear rank factors')
    if callable(score):
        fn = score
    else:
        coefficients = tuple(reversed(score))
        mod = FPS.get_mod()

        def fn(x: int, /) -> int:
            v = 0
            for c in coefficients:
                v = (v*x+c) % mod
            return v

    data = list(rows)
    terms = order_statistic_terms(data, choices, score=fn)
    out = sum_polynomial_powers(factors, terms)
    return out + [0]*(len(data)-len(out))
