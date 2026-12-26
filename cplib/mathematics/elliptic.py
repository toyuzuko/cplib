"""Integral and finite-field elliptic curves and exact integer q-series."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterator, Sequence
from math import gcd, isqrt, lcm
from operator import index
from typing import TypeAlias

from cplib.mathematics.convolution import ConvolutionLargeIntegers
from cplib.mathematics.factorization import PrimeFactor
from cplib.mathematics.finite_field import FiniteField, PrimeField
from cplib.mathematics.modular import tonelli_shanks
from cplib.mathematics.sieve import enumerate_primes

EllipticPoint: TypeAlias = tuple[int, int] | None
RationalEllipticPoint: TypeAlias = tuple[int, int, int] | None


class EllipticCurve:
    """A nonsingular Weierstrass curve over a prime or binary extension field.

    The equation is y² + a1*x*y + a3*y = x³ + a2*x² + a4*x + a6.
    The two positional coefficients are a4 and a6. Points are pairs of
    canonical field elements, with None for the point at infinity.

    Space Complexity:
        O(1) field elements apart from enumeration.

    Examples:
        >>> from cplib.mathematics import BinaryExtensionField
        >>> e = EllipticCurve(BinaryExtensionField(1, 3), 1, 1, a3=1)
        >>> [e.count_points(d) for d in range(1, 5)]
        [1, 5, 13, 25]
        >>> e.zeta_function()
        ([1, -2, 2], [1, -3, 2])
    """

    def __init__(self, field: FiniteField, a4: int = 0, a6: int = 0, *,
                 a1: int = 0, a2: int = 0, a3: int = 0) -> None:
        self.field = field
        self._coefficients = tuple(field.add(index(x), 0) for x in (a1, a2, a3, a4, a6))
        self.a1, self.a2, self.a3, self.a4, self.a6 = self._coefficients
        a1, a2, a3, a4, a6 = self._coefficients
        add, sub, mul, sq = field.add, field.subtract, field.multiply, field.square

        def scale(k: int, x: int) -> int:
            # Integers embed via the prime subfield, including in characteristic 2.
            return mul(k % field.characteristic, x)

        b2 = add(sq(a1), scale(4, a2))
        b4 = add(mul(a1, a3), scale(2, a4))
        b6 = add(sq(a3), scale(4, a6))
        b8 = sub(add(mul(b2, a6), mul(a2, sq(a3))), mul(a4, add(a4, mul(a1, a3))))
        delta = sub(scale(9, mul(mul(b2, b4), b6)), mul(sq(b2), b8))
        delta = sub(sub(delta, scale(8, mul(sq(b4), b4))), scale(27, sq(b6)))
        if not delta:
            raise ValueError('singular Weierstrass equation')
        self.discriminant = delta
        self.j_invariant = field.divide(field.pow(sub(sq(b2), scale(24, b4)), 3), delta)

    def _linear(self, x: int) -> int:
        return self.field.add(self.field.multiply(self.a1, x), self.a3)

    def _rhs(self, x: int) -> int:
        add, mul = self.field.add, self.field.multiply
        return add(mul(add(mul(add(x, self.a2), x), self.a4), x), self.a6)

    def contains(self, point: EllipticPoint) -> bool:
        """Test membership, requiring canonical coordinates for affine points.

        Time Complexity:
            O(1) field operations.
        """
        if point is None:
            return True
        x, y = point
        try:
            x, y = index(x), index(y)
        except TypeError:
            return False
        f = self.field
        return (0 <= x < f.order and 0 <= y < f.order
                and f.multiply(y, f.add(y, self._linear(x))) == self._rhs(x))

    def point(self, x: int, y: int) -> tuple[int, int]:
        """Reduce both coordinates and reject points off the curve.

        Time Complexity:
            O(1) field operations.
        """
        pair = self.field.add(index(x), 0), self.field.add(index(y), 0)
        if not self.contains(pair):
            raise ValueError('point is not on this curve')
        return pair

    def negate(self, point: EllipticPoint) -> EllipticPoint:
        """Return the additive inverse of a point.

        Time Complexity:
            O(1) field operations.
        """
        if not self.contains(point):
            raise ValueError('point is not on this curve')
        if point is None:
            return None
        x, y = point
        return x, self.field.subtract(0, self.field.add(y, self._linear(x)))

    def _add(self, p: EllipticPoint, q: EllipticPoint) -> EllipticPoint:
        if p is None:
            return q
        if q is None:
            return p
        x, y = p
        u, v = q
        f = self.field
        add, sub, mul, sq = f.add, f.subtract, f.multiply, f.square
        if x != u:
            slope = f.divide(sub(v, y), sub(u, x))
        else:
            den = add(add(y, y), self._linear(x))
            if y != v or not den:
                return None
            # Differentiate the general equation without division by 2 or 3.
            t = add(sq(x), mul(self.a2, x))
            num = sub(add(add(t, t), add(sq(x), self.a4)), mul(self.a1, y))
            slope = f.divide(num, den)
        z = sub(sub(mul(slope, add(slope, self.a1)), self.a2), add(x, u))
        return z, sub(mul(slope, sub(x, z)), add(y, self._linear(z)))

    def add(self, p: EllipticPoint, q: EllipticPoint) -> EllipticPoint:
        """Add two points by the chord and tangent rule.

        Time Complexity:
            O(1) field operations including at most one division.

        Examples:
            >>> from cplib.mathematics import PrimeField
            >>> e = EllipticCurve(PrimeField(5), 1, 1)
            >>> e.add((0, 1), (0, 1))
            (4, 2)
        """
        if not self.contains(p) or not self.contains(q):
            raise ValueError('point is not on this curve')
        return self._add(p, q)

    def multiply(self, point: EllipticPoint, n: int) -> EllipticPoint:
        """Return n times a point for any integer n, including negative n.

        Time Complexity:
            O(log(abs(n)+2)) group operations.
        """
        n = index(n)
        if not self.contains(point):
            raise ValueError('point is not on this curve')
        if n < 0:
            point, n = self.negate(point), -n
        result: EllipticPoint = None
        while n:
            if n & 1:
                result = self._add(result, point)
            n >>= 1
            if n:
                point = self._add(point, point)
        return result

    def points(self, *, max_field_size: int = 65536) -> Iterator[EllipticPoint]:
        """Enumerate the point at infinity then affine points in increasing x order.

        This builds a table for the whole field. Increase max_field_size
        explicitly for fields larger than the default limit.

        Time Complexity:
            O(q) field operations for a field of order q.

        Space Complexity:
            O(q) field elements.
        """
        f = self.field
        if f.order > max_field_size:
            raise ValueError('field exceeds the enumeration limit')
        yield None
        add, sub, sq, mul = f.add, f.subtract, f.square, f.multiply
        binary = f.characteristic == 2
        # Tabulate one preimage of t²+t in characteristic 2, or t² otherwise.
        roots: dict[int, int] = {}
        for t in range(f.order):
            roots[add(sq(t), t) if binary else sq(t)] = t
        half = 0 if binary else f.inv(2)
        for x in range(f.order):
            b, c = self._linear(x), self._rhs(x)
            if binary:
                if not b:
                    yield x, f.sqrt(c)
                    continue
                t = roots.get(f.divide(c, sq(b)))
                if t is not None:
                    y = mul(t, b)
                    yield x, y
                    yield x, add(y, b)
            else:
                h = mul(b, half)
                t = roots.get(add(c, sq(h)))
                if t is not None:
                    yield x, sub(t, h)
                    if t:
                        yield x, sub(0, add(t, h))

    def count_points(self, degree: int = 1, *, mod: int | None = None, max_field_size: int = 65536) -> int:
        """Count points over the extension of the base field of the given degree.

        The base field is enumerated once per call. For binary coefficients
        in GF(2), enumeration uses just GF(2) even over a large binary field.
        The count includes infinity. A positive mod bounds the recurrence values.

        Time Complexity:
            O(q + log(degree+1)) arithmetic operations for enumerated field size q.

        Space Complexity:
            O(q) field elements plus integers of the size of the answer.
        """
        degree = index(degree)
        if degree < 1 or (mod is not None and index(mod) <= 0):
            raise ValueError('expected positive degree and modulus')
        f = self.field
        if f.degree > 1 and max(self._coefficients) <= 1:
            base = EllipticCurve(PrimeField(2), self.a4, self.a6, a1=self.a1, a2=self.a2, a3=self.a3)
            return base.count_points(f.degree*degree, mod=mod, max_field_size=max_field_size)
        count = sum(1 for _ in self.points(max_field_size=max_field_size))
        if degree == 1:
            return count if mod is None else count % mod
        q = f.order
        trace = q+1-count
        # Compute X^degree = u*X + v modulo X² - trace*X + q.
        # Summing at both roots gives the trace of the corresponding power.
        u, v = 0, 1
        for bit in bin(degree)[2:]:
            u, v = u*(trace*u + 2*v), v*v - q*u*u
            if bit == '1':
                u, v = trace*u+v, -q*u
            if mod is not None:
                u, v = u % mod, v % mod
        if mod is not None:
            return (pow(q, degree, mod)+1-(trace*u + 2*v)) % mod
        return q**degree+1-(trace*u + 2*v)

    def point_counts(self, max_degree: int, *, mod: int | None = None,
                     max_field_size: int = 65536) -> list[int]:
        """Return point counts for extension degrees 1 through max_degree.

        Time Complexity:
            One base point count and O(max_degree) integer operations.

        Examples:
            >>> e = EllipticCurve(PrimeField(2), 1, 1, a3=1)
            >>> e.point_counts(4)
            [1, 5, 13, 25]
        """
        if max_degree < 0 or (mod is not None and index(mod) <= 0):
            raise ValueError('expected nonnegative degree and positive modulus')
        if not max_degree:
            return []
        q = self.field.order
        count = self.count_points(mod=mod, max_field_size=max_field_size)
        trace = q+1-count
        previous, current, power = 2, trace, q
        result = [count]
        for _ in range(1, max_degree):
            previous, current = current, trace*current-q*previous
            power *= q
            if mod is not None:
                current, power = current % mod, power % mod
            count = power+1-current
            result.append(count if mod is None else count % mod)
        return result

    def closed_point_counts(self, max_degree: int, *, max_field_size: int = 65536) -> list[int]:
        """Count Frobenius orbits of each exact length from 1 through max_degree.

        Each orbit of length d contributes d points to extension degrees divisible by d.

        Time Complexity:
            One base point count and O(n log(n+1)) integer operations for n = max_degree.

        Examples:
            >>> e = EllipticCurve(PrimeField(2), 1, 1, a3=1)
            >>> e.closed_point_counts(4)
            [1, 2, 4, 5]
        """
        counts = self.point_counts(max_degree, max_field_size=max_field_size)
        for d, points in enumerate(counts, 1):
            for multiple in range(2*d, max_degree+1, d):
                counts[multiple-1] -= points
            counts[d-1] = points // d
        return counts

    def zeta_function(self, *, max_field_size: int = 65536) -> tuple[list[int], list[int]]:
        """Return integer numerator and denominator coefficients in ascending order.

        Time Complexity:
            One base point count.
        """
        q = self.field.order
        trace = q+1-self.count_points(max_field_size=max_field_size)
        return [1, -trace, q], [1, -q-1, q]

    def zeta_coefficient(self, n: int, *, mod: int | None = None, max_field_size: int = 65536) -> int:
        """Return the coefficient of degree n in the zeta function.

        For n positive this counts effective divisors of degree n.
        Any positive modulus is supported, including factors of q-1.

        Time Complexity:
            One base point count and O(log(n+2)) integer operations.

        Examples:
            >>> e = EllipticCurve(PrimeField(5), 1, 1)
            >>> e.zeta_coefficient(2, mod=8)
            6
        """
        n = index(n)
        if n < 0 or (mod is not None and index(mod) <= 0):
            raise ValueError('expected nonnegative degree and positive modulus')
        if n == 0:
            return 1 if mod is None else 1 % mod
        count = self.count_points(mod=mod, max_field_size=max_field_size)
        q = self.field.order
        if mod is None:
            return count*((q**n-1)//(q-1))
        # Retain the factor q-1 for exact division even when it is a nonunit.
        geometric = (pow(q, n, mod*(q-1))-1)//(q-1)
        return count*geometric % mod

    def zeta_series(self, size: int, *, mod: int | None = None, max_field_size: int = 65536) -> list[int]:
        """Return the first size integer coefficients of the zeta function.

        Time Complexity:
            One base point count and O(size) integer operations.
        """
        if size < 0 or (mod is not None and index(mod) <= 0):
            raise ValueError('expected nonnegative size and positive modulus')
        result = [1 if mod is None else 1 % mod]
        if size <= 1:
            return result[:size]
        count = self.count_points(mod=mod, max_field_size=max_field_size)
        result.append(count)
        for _ in range(2, size):
            value = self.field.order*result[-1]+count
            result.append(value if mod is None else value % mod)
        return result


class IntegralEllipticCurve:
    """An elliptic curve over the rationals given by integral Weierstrass coefficients.

    The equation is y² + a1*x*y + a3*y = x³ + a2*x² + a4*x + a6.
    A RationalEllipticPoint is None at infinity or an integer triple
    (X, Y, Z) representing (X/Z², Y/Z³). Results have Z positive and
    gcd(X, Z) = 1. The j-invariant is a reduced numerator and denominator.
    The integer invariants are b2, b4, b6, b8, c4, c6 and discriminant.

    Complexity counts integer operations, including gcd and integer square
    root. The bit lengths of coordinates can grow rapidly under multiplication.

    Space Complexity:
        O(1) integers for coefficients and invariants.

    Examples:
        >>> e = IntegralEllipticCurve(1, 1)
        >>> e.discriminant, e.j_invariant
        (-496, (6912, 31))
        >>> p = e.point(0, 1)
        >>> e.multiply(p, 2)
        (1, -9, 2)
        >>> e.reduce_point((1, -9, 2), 5)
        (4, 2)
    """

    def __init__(self, a4: int = 0, a6: int = 0, *,
                 a1: int = 0, a2: int = 0, a3: int = 0) -> None:
        self.a1, self.a2, self.a3, self.a4, self.a6 = map(index, (a1, a2, a3, a4, a6))
        a1, a2, a3, a4, a6 = self.a1, self.a2, self.a3, self.a4, self.a6
        self.b2 = b2 = a1*a1 + 4*a2
        self.b4 = b4 = a1*a3 + 2*a4
        self.b6 = b6 = a3*a3 + 4*a6
        self.b8 = b8 = (b2*b6-b4*b4)//4
        self.c4 = b2*b2 - 24*b4
        self.c6 = -b2**3 + 36*b2*b4 - 216*b6
        self.discriminant = delta = -b2*b2*b8 - 8*b4**3 - 27*b6*b6 + 9*b2*b4*b6
        if not delta:
            raise ValueError('singular Weierstrass equation')
        numerator = self.c4**3
        divisor = gcd(numerator, delta) * (1 if delta > 0 else -1)
        self.j_invariant = numerator//divisor, delta//divisor

    def contains_integer(self, x: int, y: int) -> bool:
        """Test whether the affine integer pair (x, y) lies on the curve.

        Time Complexity:
            O(1) integer operations.
        """
        try:
            x, y = index(x), index(y)
        except TypeError:
            return False
        return y*(y+self.a1*x+self.a3) == ((x+self.a2)*x+self.a4)*x+self.a6

    def integer_points(self, x_min: int, x_max: int) -> Iterator[tuple[int, int]]:
        """Yield integer pairs in lexicographic order for x_min <= x <= x_max.

        Wide intervals use the modular sieve of PlaneCubic.

        Time Complexity:
            O(1) integer operations per x including at most one integer square root.

        Examples:
            >>> list(IntegralEllipticCurve(1, 1).integer_points(-2, 3))
            [(0, -1), (0, 1)]
        """
        x_min, x_max = index(x_min), index(x_max)
        if x_max-x_min >= 16384:
            cubic = PlaneCubic(a=-1, e=-self.a2, f=self.a1, g=1, h=-self.a4, i=self.a3, j=-self.a6)
            yield from cubic.integer_points(x_min, x_max)
            return
        for x in range(x_min, x_max+1):
            # Complete the square in y. The square root has the parity of a1*x+a3.
            square = ((4*x+self.b2)*x+2*self.b4)*x+self.b6
            if square < 0:
                continue
            root = isqrt(square)
            if root*root == square:
                b = self.a1*x+self.a3
                yield x, (-b-root)//2
                if root:
                    yield x, (-b+root)//2

    def contains(self, point: RationalEllipticPoint) -> bool:
        """Test a rational point, allowing scaled triples with nonzero Z.

        Time Complexity:
            O(1) integer operations.
        """
        if point is None:
            return True
        try:
            x, y, z = map(index, point)
        except (TypeError, ValueError):
            return False
        if not z:
            return False
        z2 = z*z
        return (y*(y+(self.a1*x+self.a3*z2)*z)
                == ((x+self.a2*z2)*x+self.a4*z2*z2)*x+self.a6*z2**3)

    @staticmethod
    def _normalize(x: int, y: int, z: int) -> tuple[int, int, int]:
        # In lowest terms the x denominator is a square and the y denominator
        # is the corresponding cube, so gcd(X, Z²) is the square of the scale.
        if z < 0:
            y, z = -y, -z
        d = isqrt(gcd(x, z*z))
        if d == 1:
            return x, y, z
        return x//(d*d), y//(d*d*d), z//d

    def point(self, x: int, y: int, z: int = 1) -> tuple[int, int, int]:
        """Validate and normalize an integer triple, defaulting to an affine integer point.

        Time Complexity:
            O(1) integer operations.

        Examples:
            >>> IntegralEllipticCurve(1, 1).point(4, -72, 4)
            (1, -9, 2)
        """
        x, y, z = index(x), index(y), index(z)
        if not self.contains((x, y, z)):
            raise ValueError('invalid rational point')
        return self._normalize(x, y, z)

    def _checked(self, point: RationalEllipticPoint) -> RationalEllipticPoint:
        if point is None:
            return None
        x, y, z = point
        return self.point(x, y, z)

    def negate(self, point: RationalEllipticPoint) -> RationalEllipticPoint:
        """Return the inverse in the group of rational points.

        Time Complexity:
            O(1) integer operations.
        """
        point = self._checked(point)
        if point is None:
            return None
        x, y, z = point
        return x, -y-(self.a1*x+self.a3*z*z)*z, z

    def _add(self, p: RationalEllipticPoint, q: RationalEllipticPoint) -> RationalEllipticPoint:
        if p is None:
            return q
        if q is None:
            return p
        x, y, z = p
        u, v, w = q
        # Scale both points to the same denominator. The slope below is
        # multiplied by d, so no rational arithmetic is needed.
        d = lcm(z, w)
        a, b = d//z, d//w
        x, y, u, v = x*a*a, y*a**3, u*b*b, v*b**3
        d2 = d*d
        if x == u:
            den = 2*y + (self.a1*x+self.a3*d2)*d
            if y != v or not den:
                return None
            num = 3*x*x + (2*self.a2*x+self.a4*d2)*d2 - self.a1*y*d
        else:
            num, den = v-y, u-x
        g = gcd(num, den)
        num, den = num//g, den//g
        z3 = d*den
        x3 = num*(num+self.a1*z3) - (x+u+self.a2*d2)*den*den
        y3 = num*(x*den*den-x3) - y*den**3 - (self.a1*x3+self.a3*z3*z3)*z3
        return self._normalize(x3, y3, z3)

    def add(self, p: RationalEllipticPoint, q: RationalEllipticPoint) -> RationalEllipticPoint:
        """Add two rational points and return a normalized triple or None.

        Time Complexity:
            O(1) integer operations.

        Examples:
            >>> e = IntegralEllipticCurve(1, 1)
            >>> e.add((0, 1, 1), (1, -9, 2))
            (72, 611, 1)
        """
        return self._add(self._checked(p), self._checked(q))

    def multiply(self, point: RationalEllipticPoint, n: int) -> RationalEllipticPoint:
        """Return n times a rational point for any integer n.

        Time Complexity:
            O(log(abs(n)+2)) group operations.
        """
        n = index(n)
        point = self.negate(point) if n < 0 else self._checked(point)
        result: RationalEllipticPoint = None
        for bit in bin(abs(n))[2:]:
            result = self._add(result, result)
            if bit == '1':
                result = self._add(result, point)
        return result

    def _minimization_step(self, p: int) -> tuple[IntegralEllipticCurve, int, int, int] | None:
        # Try x = p²*x' + r, y = p³*y' + s*p²*x' + t. Translations of the
        # new coordinates let us choose s, r, t modulo p, p², p³ in that order.
        def solutions(a: int, b: int, m: int) -> range:
            g = gcd(a, m)
            if b % g:
                return range(0)
            step = m//g
            first = (b//g)*pow(a//g, -1, step) % step
            return range(first, m, step)

        a1, a2, a3, a4, a6 = self.a1, self.a2, self.a3, self.a4, self.a6
        for s in solutions(2, -a1, p):
            for r in solutions(3, s*a1+s*s-a2, p*p):
                for t in solutions(2, -r*a1-a3, p**3):
                    u = a4-s*a3+2*r*a2-(t+r*s)*a1+3*r*r-2*s*t
                    v = a6+r*a4+r*r*(a2+r)-t*(a3+r*a1+t)
                    if u % p**4 or v % p**6:
                        continue
                    model = IntegralEllipticCurve(
                        u//p**4, v//p**6, a1=(a1+2*s)//p,
                        a2=(a2-s*a1+3*r-s*s)//(p*p), a3=(a3+r*a1+2*t)//p**3,
                    )
                    return model, r, s, t
        return None

    def _minimal(
        self, p: int, point: RationalEllipticPoint = None,
    ) -> tuple[IntegralEllipticCurve, RationalEllipticPoint]:
        model: IntegralEllipticCurve = self
        scale = p**12
        while model.discriminant % scale == 0:
            step = model._minimization_step(p)
            if step is None:
                break
            model, r, s, t = step
            if point is not None:
                x, y, z = point
                x -= r*z*z
                point = self._normalize(x, y-s*x*z-t*z**3, p*z)
        return model, point

    def minimal_model(self, p: int) -> IntegralEllipticCurve:
        """Return an integral equation minimal at the prime p.

        Each successful change divides the discriminant by p to the twelfth
        power. The congruences also handle p = 2 and p = 3.

        Time Complexity:
            O(1 + v_p(discriminant)) integer operations after primality testing.

        Examples:
            >>> IntegralEllipticCurve(16, 64).minimal_model(2).discriminant
            -496
        """
        return self._minimal(PrimeField(p).order)[0]

    def reduction(self, p: int) -> EllipticCurve:
        """Reduce a p-minimal model over GF(p), raising ValueError at bad primes.

        Time Complexity:
            One local minimization and construction of a finite-field curve.

        Examples:
            >>> IntegralEllipticCurve(1, 1).reduction(5).count_points()
            9
        """
        field = PrimeField(p)
        model, _ = self._minimal(field.order)
        if model.discriminant % field.order == 0:
            raise ValueError('bad reduction at this prime')
        return EllipticCurve(field, model.a4, model.a6, a1=model.a1, a2=model.a2, a3=model.a3)

    def reduce_point(self, point: RationalEllipticPoint, p: int) -> EllipticPoint:
        """Map a rational point to the same model as reduction at a good prime.

        If the normalized denominator vanishes modulo p the image is infinity.

        Time Complexity:
            One local minimization and at most one modular inverse.
        """
        p = PrimeField(p).order
        model, point = self._minimal(p, self._checked(point))
        if model.discriminant % p == 0:
            raise ValueError('bad reduction at this prime')
        if point is None or point[2] % p == 0:
            return None
        x, y, z = point
        inv = pow(z, -1, p)
        return x*inv**2 % p, y*inv**3 % p

    def _local_factor(self, p: int, max_field_size: int) -> tuple[int, int]:
        if p > max_field_size:
            raise ValueError('prime exceeds the enumeration limit')
        model, _ = self._minimal(p)
        # Count all points on the reduced cubic, including any singular point.
        # At a bad prime this gives a_p = 0 (cusp) or +/-1 (node).
        if p == 2:
            count = sum((y*(y+model.a1*x+model.a3) - ((x+model.a2)*x+model.a4)*x-model.a6) % 2 == 0
                        for x in range(2) for y in range(2))
        else:
            roots = bytearray(p)
            for y in range(p):
                roots[y*y % p] += 1
            b, c, d = model.b2 % p, 2*model.b4 % p, model.b6 % p
            count = 0
            for x in range(p):
                count += roots[(((4*x+b)*x+c)*x+d) % p]
        return p-count, p if model.discriminant % p else 0

    def frobenius_trace(self, p: int, *, max_field_size: int = 65536) -> int:
        """Return a_p, the Frobenius trace at good primes and the local coefficient otherwise.

        At bad primes this is 1 for split multiplicative reduction, -1 for
        nonsplit multiplicative reduction and 0 for additive reduction.

        Time Complexity:
            O(p) integer operations after local minimization.

        Examples:
            >>> IntegralEllipticCurve(1, 1).frobenius_trace(5)
            -3
        """
        return self._local_factor(PrimeField(p).order, max_field_size)[0]

    def frobenius_traces(self, limit: int, *, max_field_size: int = 65536) -> dict[int, int]:
        """Return a dictionary of a_p for all primes up to and including limit.

        Time Complexity:
            O(sum of primes up to limit) integer operations plus local minimizations.

        Examples:
            >>> IntegralEllipticCurve(a2=-1, a3=1).frobenius_traces(11)
            {2: -2, 3: -1, 5: 1, 7: -2, 11: 1}
        """
        limit = index(limit)
        if limit < 0 or limit > max_field_size:
            raise ValueError('prime limit out of range')
        return {p: self._local_factor(p, max_field_size)[0] for p in enumerate_primes(limit)}

    def euler_factor(self, p: int, *, max_field_size: int = 65536) -> list[int]:
        """Return the denominator of the local L-factor in ascending powers of T.

        The polynomial is 1 - a_p*T + p*T² at good primes and 1 - a_p*T
        at bad primes. Trailing zeros are omitted.

        Time Complexity:
            O(p) integer operations after local minimization.

        Examples:
            >>> e = IntegralEllipticCurve(a2=-1, a3=1)
            >>> e.euler_factor(2), e.euler_factor(11)
            ([1, 2, 2], [1, -1])
        """
        trace, det = self._local_factor(PrimeField(p).order, max_field_size)
        if det:
            return [1, -trace, det]
        return [1, -trace] if trace else [1]

    def l_coefficient(self, n: int, *, mod: int | None = None, max_field_size: int = 65536) -> int:
        """Return the Dirichlet coefficient a_n of the Hasse-Weil L-function for n >= 1.

        Only the primes dividing n are enumerated. A positive mod gives the residue.

        Time Complexity:
            Factorization of n, one local factor per distinct prime and O(log(n+1)) operations.

        Examples:
            >>> IntegralEllipticCurve(a2=-1, a3=1).l_coefficient(12)
            -2
        """
        n = index(n)
        if n < 1 or (mod is not None and index(mod) <= 0):
            raise ValueError('expected positive index and modulus')
        result = 1
        for p, exponent in Counter(PrimeFactor.factorize(n)).items():
            trace, det = self._local_factor(p, max_field_size)
            prev, curr = 0, 1
            for _ in range(exponent):
                prev, curr = curr, trace*curr-det*prev
                if mod is not None:
                    curr %= mod
            result *= curr
        return result if mod is None else result % mod

    def l_series(self, size: int, *, mod: int | None = None, max_field_size: int = 65536) -> list[int]:
        """Return the coefficients a_n for 0 <= n < size, with a_0 = 0 and a_1 = 1.

        These are also the q-series coefficients of the associated normalized
        weight-two newform. A positive mod gives residues. The upper index
        size-1 must not exceed max_field_size.

        Time Complexity:
            O(sum of primes below size) integer operations plus local minimizations.

        Space Complexity:
            O(size) integers.

        Examples:
            >>> IntegralEllipticCurve(a2=-1, a3=1).l_series(9)
            [0, 1, -2, -1, 2, 1, 2, -2, 0]
        """
        size = index(size)
        if size < 0 or size-1 > max_field_size or (mod is not None and index(mod) <= 0):
            raise ValueError('precision out of range or nonpositive modulus')
        values = [0]*size
        if size < 2 or mod == 1:
            return values
        values[1] = 1
        for p in enumerate_primes(size-1):
            trace, det = self._local_factor(p, max_field_size)
            # a_(pm) = a_p*a_m - det*a_(m/p). An entry becomes final when
            # processing its largest prime factor, in increasing order of m.
            for m in range(1, (size-1)//p+1):
                term = trace*values[m]
                if m % p == 0:
                    term -= det*values[m//p]
                values[p*m] = term if mod is None else term % mod
        return values


class FermatCubic:
    """Convert sums or differences of two cubes to an integral elliptic curve.

    The equation is x³ + y³ = n*z³, or x³ - y³ = n*z³ with difference=True.
    Require nonzero n. A cubic triple (x, y, z) represents (x/z, y/z) when
    z is nonzero. The associated curve is Y² = X³ - 432*n².

    Space Complexity:
        O(1) integers.

    Examples:
        >>> cubic = FermatCubic(9)
        >>> p = cubic.to_elliptic(1, 2)
        >>> p
        (36, -108, 1)
        >>> cubic.from_elliptic(cubic.curve.multiply(p, 2))
        (20, -17, 7)
    """

    def __init__(self, n: int, *, difference: bool = False) -> None:
        self.n = index(n)
        if not self.n:
            raise ValueError('the cubic is singular for n = 0')
        self._sign = -1 if difference else 1
        self.curve = IntegralEllipticCurve(0, -432*self.n*self.n)

    def to_elliptic(self, x: int, y: int, z: int = 1) -> RationalEllipticPoint:
        """Map a valid cubic triple to a normalized elliptic point.

        The unique rational point at infinity maps to None. Reject the zero
        triple and triples off the cubic.

        Time Complexity:
            O(1) integer operations.

        Examples:
            >>> FermatCubic(397, difference=True).to_elliptic(12, 11)
            (4764, 328716, 1)
        """
        x, y, z = index(x), self._sign*index(y), index(z)
        if x**3+y**3 != self.n*z**3 or not (x or y or z):
            raise ValueError('invalid point on the cubic')
        if not z:
            return None
        # X = 12*n*z/d and Y = 36*n*(x-y)/d, with d = x+y.
        # Elliptic triples store X*d² and Y*d³.
        d = x+y
        return self.curve.point(12*self.n*z*d, 36*self.n*(x-y)*d*d, d)

    def from_elliptic(self, point: RationalEllipticPoint) -> tuple[int, int, int]:
        """Return a primitive cubic triple with positive common denominator.

        Infinity returns (1, -1, 0) for a sum or (1, 1, 0) for a difference.
        A denominator of one identifies an affine integer solution.

        Time Complexity:
            O(1) integer operations.

        Examples:
            >>> FermatCubic(397, difference=True).from_elliptic((4764, 328716, 1))
            (12, 11, 1)
        """
        if point is None:
            return 1, -self._sign, 0
        x0, y0, z0 = point
        X, Y, Z = self.curve.point(x0, y0, z0)
        # Recover the sum and difference from the two affine coordinates.
        a = 36*self.n*Z**3
        x, y, z = a+Y, self._sign*(a-Y), 6*X*Z
        # X is positive since X³/Z⁶ = (Y/Z³)² + 432*n².
        g = gcd(x, y, z)
        return x//g, y//g, z//g

    def integer_solutions(self) -> Iterator[tuple[int, int]]:
        """Yield all ordered integer solutions, including zero and negative coordinates.

        Time Complexity:
            O(abs(n)^(1/3)) integer operations.

        Space Complexity:
            O(1) integers.

        Examples:
            >>> sorted(FermatCubic(9).integer_solutions())
            [(1, 2), (2, 1)]
        """
        # With the sign absorbed into y, 4*n = (x+y)*((x+y)² + 3*(x-y)²).
        # Thus d = abs(x+y) divides abs(n) and d³ <= 4*abs(n).
        m = abs(self.n)
        d = 1
        while d*d*d <= 4*m:
            if m % d == 0:
                X = 12*(m//d)
                for _, Y in self.curve.integer_points(X, X):
                    x, y, z = self.from_elliptic((X, Y, 1))
                    if z == 1:
                        yield x, y
            d += 1


class _CurvePointSearch:
    """Shared implementation for the two homogeneous models, viewed as polynomials in Y."""

    _weighted = False

    def _fiber(self, x: int, z: int) -> tuple[int, int, int, int]:
        raise NotImplementedError

    @classmethod
    def _roots_mod_prime(cls, a: int, b: int, c: int, d: int, p: int) -> Iterator[int]:
        # Coefficients are in descending powers of Y, possibly with leading zeros.
        a, b, c, d = a % p, b % p, c % p, d % p
        if a or p == 2:
            if a and not b and not c and p % 3 == 2:
                yield pow(-d*pow(a, -1, p), (2*p-1)//3, p)
                return
            if a and p > 1024:
                inv = pow(a, -1, p)
                yield from cls._monic_cubic_roots(b*inv % p, c*inv % p, d*inv % p, p)
                return
            for y in range(p):
                if ((a*y+b)*y*y+c*y+d) % p == 0:
                    yield y
        elif b:
            r = tonelli_shanks(c*c-4*b*d, p)
            if r >= 0:
                inv = pow(2*b, -1, p)
                yield (-c-r)*inv % p
                if r:
                    yield (-c+r)*inv % p
        elif c:
            yield -d*pow(c, -1, p) % p
        elif not d:
            yield from range(p)

    @classmethod
    def _monic_cubic_roots(cls, b: int, c: int, d: int, p: int) -> Iterator[int]:
        # Reduce (Y+s)^((p-1)/2) modulo F = Y³+bY²+cY+d. At any root
        # of F the remainder is 0 or ±1, leaving at most two quadratics.
        def mul(left: tuple[int, int, int], right: tuple[int, int, int]) -> tuple[int, int, int]:
            x, y, z = left
            u, v, w = right
            t4 = z*w
            t3 = (y*w+z*v-b*t4) % p
            return ((x*u-d*t3) % p, (x*v+y*u-d*t4-c*t3) % p,
                    (x*w+y*v+z*u-c*t4-b*t3) % p)

        for s in range(p):
            power = (s, 1, 0)
            result = (1, 0, 0)
            k = (p-1)//2
            while k:
                if k & 1:
                    result = mul(result, power)
                power = mul(power, power)
                k >>= 1
            r, v, u = result
            if not u and not v and r in (1, p-1):
                # A constant sign gives no split. It implies F divides Y^p-Y,
                # so shifting by the negative of any root eventually succeeds.
                continue
            if ((b-s)*s*s-c*s+d) % p == 0:
                yield -s % p
            for sign in (-1, 1):
                for y in cls._roots_mod_prime(0, u, v, r-sign, p):
                    if ((y+b)*y*y+c*y+d) % p == 0:
                        yield y
            return

    def _points_mod_prime(self, p: int, affine_only: bool) -> Iterator[tuple[int, int, int]]:
        if not affine_only:
            if not self._weighted and self._fiber(0, 0)[0] % p == 0:
                yield 0, 1, 0
            for y in self._roots_mod_prime(*self._fiber(1, 0), p):
                yield 1, y, 0
        for x in range(p):
            for y in self._roots_mod_prime(*self._fiber(x, 1), p):
                yield x, y, 1

    def _points_mod_power(self, p: int, q: int, affine_only: bool = False) -> Iterator[tuple[int, int, int]]:
        if p == q:
            yield from self._points_mod_prime(p, affine_only)
            return

        def value(x: int, y: int, z: int) -> int:
            a, b, c, d = self._fiber(x, z)
            return ((a*y+b)*y+c)*y+d

        def lift(x: int, y: int, z: int, m: int) -> Iterator[tuple[int, int, int]]:
            if m == q:
                yield x, y, z
                return

            # Keep the unit coordinate chosen modulo p equal to one.
            def shift(u: int, v: int) -> tuple[int, int, int]:
                if z % p:
                    return x+m*u, y+m*v, z
                if x % p:
                    return x, y+m*v, z+m*u
                return x+m*u, y, z+m*v

            # F(P + mD) / m is affine linear in the next digits modulo p.
            c = value(x, y, z)//m % p
            a = (value(*shift(1, 0))//m-c) % p
            b = (value(*shift(0, 1))//m-c) % p
            if b:
                inv = pow(b, -1, p)
                for u in range(p):
                    yield from lift(*shift(u, (-c-a*u)*inv % p), m*p)
            elif a:
                u = -c*pow(a, -1, p) % p
                for v in range(p):
                    yield from lift(*shift(u, v), m*p)
            elif not c:
                # At a singular point either all p² lifts work or none do.
                for u in range(p):
                    for v in range(p):
                        yield from lift(*shift(u, v), m*p)

        for point in self._points_mod_prime(p, affine_only):
            yield from lift(*point, p)

    @staticmethod
    def _prime_powers(m: int) -> list[tuple[int, int]]:
        m = index(m)
        if m < 2:
            raise ValueError('modulus must be at least two')
        return [(p, p**e) for p, e in Counter(PrimeFactor.factorize(m)).items()]

    def points_mod(self, m: int, *, affine_only: bool = False) -> Iterator[tuple[int, int, int]]:
        """Yield one primitive projective triple per unit orbit modulo m >= 2.

        For each prime power dividing m, normalize the first unit among
        Z, X, Y to one. On a quartic only Z and X may be chosen, and
        scaling by u multiplies Y by u². Combine the representatives by CRT.
        Coordinates lie in [0, m). This enumeration is intended for small m.

        With affine_only=True, yield only triples (X, Y, 1). This skips
        points with nonunit Z before lifting and combining prime powers.

        Time Complexity:
            O(m² log m) integer operations in the worst case after factorization.

        Examples:
            >>> sorted(PlaneCubic(a=1, d=1, j=-1).points_mod(2))
            [(0, 1, 1), (1, 0, 1), (1, 1, 0)]
            >>> sorted(PlaneCubic(a=1, i=-1).points_mod(4, affine_only=True))
            [(0, 0, 1), (1, 1, 1), (2, 0, 1), (3, 3, 1)]
        """
        factors = sorted(self._prime_powers(m), key=lambda pair: pair[1])
        m = index(m)
        # Stream the largest factor and reuse the smaller sets of lifts.
        p, q = factors.pop()
        partial = [(0, 0, 0)]
        for r, s in factors:
            k = (m//s)*pow(m//s, -1, s)
            partial = [((x+k*u) % m, (y+k*v) % m, (z+k*w) % m)
                       for u, v, w in self._points_mod_power(r, s, affine_only)
                       for x, y, z in partial]
            if not partial:
                return
        if q == m:
            yield from self._points_mod_power(p, q, affine_only)
            return
        k = (m//q)*pow(m//q, -1, q)
        for u, v, w in self._points_mod_power(p, q, affine_only):
            for x, y, z in partial:
                yield (x+k*u) % m, (y+k*v) % m, (z+k*w) % m

    def has_point_mod(self, m: int) -> bool:
        """Test for a primitive projective solution modulo m >= 2, including infinity.

        Stop at the first solution for each prime power. False rules out
        rational points. True alone gives no guarantee of a rational point.

        Time Complexity:
            O(m²) integer operations in the worst case after factorization.

        Examples:
            >>> q = BinaryQuartic(-1, e=-1)
            >>> q.has_point_mod(998244353), q.has_point_mod(4)
            (True, False)
        """
        return all(next(self._points_mod_power(p, q), None) is not None
                   for p, q in self._prime_powers(m))

    def local_obstructions(self, limit: int) -> list[int]:
        """Return the smallest obstructing power of each prime up to limit, sorted.

        Only powers at most limit are tested. An empty list leaves existence
        undecided. A nonempty list proves that no rational point exists.

        Time Complexity:
            O(limit³) integer operations in the worst case.

        Examples:
            >>> BinaryQuartic(-1, e=-1).local_obstructions(8)
            [4]
        """
        limit = index(limit)
        if limit < 0:
            raise ValueError('limit must be nonnegative')
        obstructions: list[int] = []
        for p in enumerate_primes(limit):
            q = p
            while q <= limit:
                if next(self._points_mod_power(p, q), None) is None:
                    obstructions.append(q)
                    break
                q *= p
        return sorted(obstructions)

    @staticmethod
    def _integer_roots(a: int, b: int, c: int, d: int, bound: int | None = None) -> Iterator[int]:
        """Distinct roots of aY³ + bY² + cY + d, in increasing order."""
        if (a or b) < 0:
            a, b, c, d = -a, -b, -c, -d
        if not a:
            if not b:
                if c:
                    if d % c == 0:
                        yield -d//c
                elif not d:
                    if bound is None:
                        raise ValueError('vertical line has infinitely many integer points')
                    yield from range(-bound, bound+1)
                return
            delta = c*c-4*b*d
            if delta < 0:
                return
            r = isqrt(delta)
            if r*r == delta:
                if (c+r) % (2*b) == 0:
                    yield (-c-r)//(2*b)
                if r and (c-r) % (2*b) == 0:
                    yield (-c+r)//(2*b)
            return

        def value(t: int) -> int:
            return ((a*t+b)*t+c)*t+d

        # Cauchy's bound and the floors of the two stationary points split
        # the integer domain into at most three disjoint monotone intervals.
        radius = 1+max(abs(b), abs(c), abs(d))//a
        if bound is not None:
            radius = min(radius, bound)
        delta = b*b-3*a*c
        ends: list[int] = []
        if delta > 0:
            ends = [(-b-isqrt(delta-1)-1)//(3*a), (-b+isqrt(delta))//(3*a)]
        lo = -radius
        for end in [*ends, radius]:
            hi = min(end, radius)
            if lo > hi:
                continue
            left, right = value(lo), value(hi)
            if left == 0:
                yield lo
            elif right == 0:
                yield hi
            elif (left < 0) != (right < 0):
                while hi-lo > 1:
                    mid = (lo+hi)//2
                    v = value(mid)
                    if not v:
                        yield mid
                        break
                    if (v < 0) == (left < 0):
                        lo = mid
                    else:
                        hi = mid
            lo = end+1

    def points_at_infinity(self) -> Iterator[tuple[int, int, int]]:
        """Yield all normalized rational points with Z = 0.

        Time Complexity:
            O(log(2 + H)) integer operations for coefficient height H.

        Examples:
            >>> list(PlaneCubic(a=8, d=27).points_at_infinity())
            [(3, -2, 0)]
            >>> list(BinaryQuartic(4, e=1).points_at_infinity())
            [(1, -2, 0), (1, 2, 0)]
        """
        a, b, c, d = self._fiber(1, 0)
        if self._weighted:
            for y in self._integer_roots(a, b, c, d):
                yield 1, y, 0
            return
        # If t = Y/X is rational, the leading coefficient times t is
        # integral. Solve the resulting monic polynomial without factoring.
        if a:
            scale = a
            roots = self._integer_roots(1, b, a*c, a*a*d)
        else:
            yield 0, 1, 0
            if b:
                scale = b
                roots = self._integer_roots(0, 1, c, b*d)
            elif c:
                scale = c
                roots = iter((-d,))
            else:
                return
        for t in roots:
            divisor = gcd(scale, t) * (1 if scale > 0 else -1)
            yield scale//divisor, t//divisor, 0

    _block = 1024

    def _sieve(self, size: int) -> list[list[int]] | None:
        # Each row is indexed by Z mod q. Bit i admits X = i mod q.
        tables: list[list[int]] = []
        for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43):
            if 4*p*p > size:
                break
            q = p
            if size >= 512 and p <= 3:
                q = 8 if p == 2 else 9
            masks = [0]*q
            units = [u for u in range(1, q) if u % p]
            for x, z in {(x, z) for x, _, z in self._points_mod_power(p, q)}:
                for u in units:
                    masks[z*u % q] |= 1 << (x*u % q)
            if not any(masks):
                return None
            # Repeat the period with room for an arbitrary starting offset.
            repeat = ((1 << (q*(self._block//q+2)))-1)//((1 << q)-1)
            tables.append([mask*repeat for mask in masks])
        return tables

    def _candidates(self, lo: int, hi: int, z: int, tables: list[list[int]]) -> Iterator[int]:
        if not tables:
            yield from range(lo, hi+1)
            return
        for start in range(lo, hi+1, self._block):
            mask = (1 << min(self._block, hi+1-start))-1
            for table in tables:
                q = len(table)
                mask &= table[z % q] >> (start % q)
                if not mask:
                    break
            while mask:
                bit = mask & -mask
                yield start+bit.bit_length()-1
                mask ^= bit

    def integer_points(self, lo: int, hi: int) -> Iterator[tuple[int, int]]:
        """Yield integer pairs in lexicographic order for lo <= x <= hi.

        There is no bound on y. A vertical line in the interval raises
        ValueError because it contributes infinitely many integer points.

        Time Complexity:
            O(n log(2 + H)) for a cubic in y, O(n) otherwise, for n values
            of x and maximum absolute coefficient H after substitution.

        Examples:
            >>> list(PlaneCubic(a=1, d=1, j=-9).integer_points(-2, 2))
            [(1, 2), (2, 1)]
        """
        lo, hi = index(lo), index(hi)
        tables = self._sieve(hi-lo+1)
        if tables is None:
            return
        for x in self._candidates(lo, hi, 1, tables):
            for y in self._integer_roots(*self._fiber(x, 1)):
                yield x, y

    def rational_points(self, bound: int, *, include_infinity: bool = True) -> Iterator[tuple[int, int, int]]:
        """Yield normalized rational points of height at most bound, without duplicates.

        For a plane cubic the height is max(abs(X), abs(Y), Z). For a binary
        quartic it is max(abs(X), Z), with Y determined up to sign. Points
        at infinity come first unless excluded. The bound must be nonnegative.

        Time Complexity:
            O(bound² log(2 + bound)) for a plane cubic and O(bound²) for a
            quartic, plus the cost of finding points at infinity. Counts
            gcd and integer square root as single operations.

        Examples:
            >>> list(BinaryQuartic(1, e=1).rational_points(1, include_infinity=False))
            [(0, -1, 1), (0, 1, 1)]
        """
        bound = index(bound)
        if bound < 0:
            raise ValueError('bound must be nonnegative')
        if not bound:
            return
        if include_infinity:
            for x, y, z in self.points_at_infinity():
                if self._weighted or max(abs(x), abs(y)) <= bound:
                    yield x, y, z
        tables = self._sieve(bound*(2*bound+1))
        if tables is None:
            return

        def strips() -> Iterator[tuple[int, int, int]]:
            # Grow the (X,Z) box without repeating its interior, so a large
            # bound does not delay discovery of small affine points.
            prev = 0
            while prev < bound:
                radius = min(bound, max(8, 2*prev))
                for z in range(1, prev+1):
                    yield -radius, -prev-1, z
                    yield prev+1, radius, z
                for z in range(prev+1, radius+1):
                    yield -radius, radius, z
                prev = radius

        for lo, hi, z in strips():
            for x in self._candidates(lo, hi, z, tables):
                if self._weighted and gcd(x, z) != 1:
                    continue
                for y in self._integer_roots(*self._fiber(x, z), bound):
                    if self._weighted or (abs(y) <= bound and gcd(x, y, z) == 1):
                        yield x, y, z

    def find_rational_point(self, bound: int, *, include_infinity: bool = True) -> tuple[int, int, int] | None:
        """Find a rational point within the given height bound, or return None.

        None leaves existence beyond the bound undecided. The height and
        infinity conventions are those of rational_points.

        Time Complexity:
            Same worst case as rational_points, stopping at the first match.

        Examples:
            >>> cubic = PlaneCubic(a=1, d=1, j=-9)
            >>> cubic.find_rational_point(1, include_infinity=False) is None
            True
            >>> cubic.find_rational_point(2, include_infinity=False)
            (1, 2, 1)
        """
        return next(self.rational_points(bound, include_infinity=include_infinity), None)


class PlaneCubic(_CurvePointSearch):
    """A plane cubic with integer coefficients in descending total degree.

    In the affine chart the coefficients a through j multiply x³, x²y, xy²,
    y³, x², xy, y², x, y and 1 respectively. A projective triple (x, y, z)
    represents (x/z, y/z) for nonzero z. Smoothness is checked when building
    the Weierstrass transform.

    Space Complexity:
        O(1) integers.

    Examples:
        >>> cubic = PlaneCubic(a=1, d=1, j=-9)
        >>> cubic.point(2, 4, 2)
        (1, 2, 1)
        >>> cubic.point(1, -1, 0)
        (1, -1, 0)
    """

    def __init__(self, a: int = 0, b: int = 0, c: int = 0, d: int = 0, e: int = 0,
                 f: int = 0, g: int = 0, h: int = 0, i: int = 0, j: int = 0) -> None:
        self.coefficients = tuple(map(index, (a, b, c, d, e, f, g, h, i, j)))
        if not any(self.coefficients[:4]):
            raise ValueError('expected a polynomial of degree three')

    def _fiber(self, x: int, z: int) -> tuple[int, int, int, int]:
        a, b, c, d, e, f, g, h, i, j = self.coefficients
        return d, c*x+g*z, (b*x+f*z)*x+i*z*z, (a*x+e*z)*x*x+(h*x+j*z)*z*z

    def evaluate(self, x: int, y: int, z: int = 1) -> int:
        """Evaluate the homogeneous cubic at (x, y, z).

        Time Complexity:
            O(1) integer operations.
        """
        a, b, c, d = self._fiber(index(x), index(z))
        y = index(y)
        return ((a*y+b)*y+c)*y+d

    def contains(self, point: tuple[int, int, int] | tuple[int, int]) -> bool:
        """Test a projective triple or an affine pair for membership.

        Time Complexity:
            O(1) integer operations.
        """
        try:
            x, y, z = map(index, (*point, 1) if len(point) == 2 else point)
        except (TypeError, ValueError):
            return False
        return bool(x or y or z) and self.evaluate(x, y, z) == 0

    def point(self, x: int, y: int, z: int = 1) -> tuple[int, int, int]:
        """Validate and normalize a projective point, taking z positive when finite.

        At infinity the first nonzero coordinate is positive.

        Time Complexity:
            O(1) integer operations including gcd.
        """
        x, y, z = index(x), index(y), index(z)
        if not (x or y or z) or self.evaluate(x, y, z):
            raise ValueError('invalid point on the plane cubic')
        scale = gcd(x, y, z)
        if (z or x or y) < 0:
            scale = -scale
        return x//scale, y//scale, z//scale

    def to_weierstrass(self, base_point: tuple[int, int, int] | tuple[int, int]) -> WeierstrassTransform:
        """Send the supplied rational point to infinity, including nonflex points.

        Time Complexity:
            O(1) integer operations including gcd and modular inversion.

        Examples:
            >>> cubic = PlaneCubic(a=1, d=1, j=-9)
            >>> transform = cubic.to_weierstrass((1, 2))
            >>> transform.inverse(None)
            (1, 2, 1)
        """
        return WeierstrassTransform(self, base_point)


class BinaryQuartic(_CurvePointSearch):
    """The double cover y² = a*x⁴ + b*x³*z + c*x²*z² + d*x*z³ + e*z⁴.

    A triple (x, y, z) represents (x/z, y/z²) when z is nonzero.
    At infinity use (1, y, 0) with y² = a. A cubic right-hand side is
    allowed when a = 0. Smoothness is checked when building the transform.

    Space Complexity:
        O(1) integers.

    Examples:
        >>> quartic = BinaryQuartic(1, 0, 0, 0, 1)
        >>> quartic.point(0, 4, -2)
        (0, 1, 1)
        >>> quartic.point(-2, -4, 0)
        (1, -1, 0)
    """

    _weighted = True

    def __init__(self, a: int = 0, b: int = 0, c: int = 0, d: int = 0, e: int = 0) -> None:
        self.coefficients = tuple(map(index, (a, b, c, d, e)))
        if not any(self.coefficients[:2]):
            raise ValueError('expected a right-hand side of degree three or four')

    def _fiber(self, x: int, z: int) -> tuple[int, int, int, int]:
        return 0, 1, 0, -self.evaluate(x, z)

    def evaluate(self, x: int, z: int = 1) -> int:
        """Evaluate the binary form on the right-hand side at (x, z).

        Time Complexity:
            O(1) integer operations.
        """
        x, z = index(x), index(z)
        a, b, c, d, e = self.coefficients
        return ((a*x+b*z)*x+c*z*z)*x*x + (d*x+e*z)*z**3

    def contains(self, point: tuple[int, int, int] | tuple[int, int]) -> bool:
        """Test a weighted projective triple or an affine pair for membership.

        Time Complexity:
            O(1) integer operations.
        """
        try:
            x, y, z = map(index, (*point, 1) if len(point) == 2 else point)
        except (TypeError, ValueError):
            return False
        return bool(x or z) and y*y == self.evaluate(x, z)

    def point(self, x: int, y: int, z: int = 1) -> tuple[int, int, int]:
        """Validate a point and make x and z coprime, scaling y by the square.

        Time Complexity:
            O(1) integer operations including gcd.
        """
        x, y, z = index(x), index(y), index(z)
        if not self.contains((x, y, z)):
            raise ValueError('invalid point on the quartic')
        scale = gcd(x, z)
        if (z or x) < 0:
            scale = -scale
        return x//scale, y//(scale*scale), z//scale

    def to_weierstrass(self, base_point: tuple[int, int, int] | tuple[int, int]) -> WeierstrassTransform:
        """Send a rational base point to infinity, allowing branch points and points at infinity.

        Time Complexity:
            O(1) integer operations including gcd and modular inversion.

        Examples:
            >>> transform = BinaryQuartic(1, 0, 0, 0, 1).to_weierstrass((0, 1))
            >>> transform.curve.j_invariant
            (1728, 1)
        """
        return WeierstrassTransform(self, base_point)


class WeierstrassTransform:
    """An exact map between a pointed cubic or quartic and an IntegralEllipticCurve.

    The normalized base_point on source maps to None on curve. Both directions
    use integer triples. A singular equation or invalid base point raises
    ValueError. No search for a rational point is performed.

    Space Complexity:
        O(1) integers.

    Examples:
        >>> cubic = PlaneCubic(a=1, d=1, j=-9)
        >>> t = cubic.to_weierstrass((1, -1, 0))
        >>> p = t.forward((1, 2))
        >>> t.inverse(t.curve.multiply(p, 2))
        (20, -17, 7)
    """

    class _Projection:
        """Project the cubic from P along the lines of direction (u:v)."""

        def __init__(self, cubic: PlaneCubic, base: tuple[int, int, int]) -> None:
            self.cubic, self.base = cubic, base
            # Use the basis e_i, e_j, P, choosing a nonzero pivot of small size.
            k = min((i for i in range(3) if base[i]), key=lambda i: abs(base[i]))
            i, j = (k+1) % 3, (k+2) % 3
            self.i, self.j, self.k = i, j, k

            def terms(u: int, v: int) -> tuple[int, int, int]:
                # F(R + tP) = L t² + Q t + C, since F(P) = 0.
                r = [0, 0, 0]
                r[i], r[j] = u, v
                x, y, z = r
                a, b, c = base
                constant = cubic.evaluate(x, y, z)
                plus = cubic.evaluate(x+a, y+b, z+c)
                minus = cubic.evaluate(x-a, y-b, z-c)
                return (plus+minus)//2-constant, (plus-minus)//2, constant

            l0, q0, c0 = terms(1, 0)
            l1, q2, c3 = terms(0, 1)
            if not (l0 or l1):
                raise ValueError('singular base point')
            _, q_sum, c_sum = terms(1, 1)
            _, _, c_diff = terms(1, -1)
            q1 = q_sum-q0-q2
            c1 = (c_sum-c_diff)//2-c3
            c2 = (c_sum+c_diff)//2-c0
            self.linear = l0, l1
            self.quadratic = q0, q1, q2
            self.constant = c0, c1, c2, c3
            # Completing the square gives w² = Q² - 4LC, w = 2Lt + Q.
            self.quartic = BinaryQuartic(
                q0*q0-4*l0*c0,
                2*q0*q1-4*(l0*c1+l1*c0),
                q1*q1+2*q0*q2-4*(l0*c2+l1*c1),
                2*q1*q2-4*(l0*c3+l1*c2),
                q2*q2-4*l1*c3,
            )
            # At P the direction is the tangent L = 0 and w = -Q.
            _, q = self._line(l1, -l0)
            self.origin = self.quartic.point(l1, -q, -l0)

        def _line(self, u: int, v: int) -> tuple[int, int]:
            a, b = self.linear
            c, d, e = self.quadratic
            return a*u+b*v, (c*u+d*v)*u+e*v*v

        def forward(self, point: tuple[int, int, int]) -> tuple[int, int, int]:
            if point == self.base:
                return self.origin
            i, j, k = self.i, self.j, self.k
            t = point[k]
            u = self.base[k]*point[i]-t*self.base[i]
            v = self.base[k]*point[j]-t*self.base[j]
            linear, q = self._line(u, v)
            return self.quartic.point(u, 2*linear*t+q, v)

        def inverse(self, point: tuple[int, int, int]) -> tuple[int, int, int]:
            u, w, v = point
            linear, q = self._line(u, v)
            if linear:
                scale, t = 2*linear, w-q
            elif w == -q:
                return self.base
            else:
                # The third intersection of the tangent satisfies Q*t + C = 0.
                a, b, c, d = self.constant
                scale, t = q, -((a*u+b*v)*u*u+(c*u+d*v)*v*v)
            result = [t*x for x in self.base]
            result[self.i] += scale*u
            result[self.j] += scale*v
            return self.cubic.point(*result)

    def __init__(self, source: PlaneCubic | BinaryQuartic,
                 base_point: tuple[int, int, int] | tuple[int, int]) -> None:
        self.source = source
        self.base_point = source.point(*base_point)
        self._projection: WeierstrassTransform._Projection | None = None
        if isinstance(source, PlaneCubic):
            self._projection = self._Projection(source, self.base_point)
            quartic = self._projection.quartic
            origin = self._projection.origin
        else:
            quartic, origin = source, self.base_point

        # Change (x,z) = (r*u + x0*v, s*u + z0*v) with determinant one.
        # The base point becomes (u,w,v) = (0,q,1).
        x0, q, z0 = origin
        if x0:
            r = pow(z0, -1, abs(x0))
            s = (r*z0-1)//x0
        else:
            r, s = 1, 0
        self._basis = r, s, x0, z0
        self._q = q

        def derivative(x: int, z: int, dx: int, dz: int) -> int:
            a, b, c, d, e = quartic.coefficients
            fx = 4*a*x**3 + 3*b*x*x*z + 2*c*x*z*z + d*z**3
            fz = b*x**3 + 2*c*x*x*z + 3*d*x*z*z + 4*e*z**3
            return fx*dx + fz*dz

        # w² = a*u⁴ + b*u³v + c*u²v² + d*uv³ + q²*v⁴.
        a = quartic.evaluate(r, s)
        b = derivative(r, s, x0, z0)
        d = derivative(x0, z0, r, s)
        e = q*q
        c = quartic.evaluate(r+x0, s+z0)-a-b-d-e
        self._form = a, b, c, d
        self.curve = IntegralEllipticCurve(b*d-4*a*e, e*b*b+a*d*d-4*a*c*e, a2=c)

    def forward(self, point: tuple[int, int, int] | tuple[int, int]) -> RationalEllipticPoint:
        """Map a source point to a normalized elliptic triple, with None for infinity.

        Time Complexity:
            O(1) integer operations including gcd and integer square root.
        """
        p = self.source.point(*point)
        x, w, z = p if self._projection is None else self._projection.forward(p)
        r, s, x0, z0 = self._basis
        u, v = z0*x-x0*z, r*z-s*x
        _, b, c, d = self._form
        q = self._q
        if not u:
            if w == q*v*v:
                return None
            # The conjugate (0,-q,1) is the finite limit of the formulas below.
            h = 2*q
            num = d*d-c*h*h
            return self.curve.point(num, -d*num-2*q*q*b*h*h, h)

        # Use Z = u in elliptic coordinates (X/Z², Y/Z³). Eliminating
        # w gives Y² = X³ + c*X²*Z² + a4*X*Z⁴ + a6*Z⁶.
        x_num = 2*q*(w+q*v*v)+d*u*v
        y_num = 2*q*(x_num+c*u*u)*v + d*(w+q*v*v)*u + q*b*u**3
        return self.curve.point(x_num, y_num, u)

    def inverse(self, point: RationalEllipticPoint) -> tuple[int, int, int]:
        """Map an elliptic point back to a normalized triple on the original curve.

        Time Complexity:
            O(1) integer operations including gcd and integer square root.
        """
        if point is None:
            return self.base_point
        x, y, z = self.curve.point(*point)
        a, b, c, d = self._form
        q = self._q
        if not q:
            # At a branch point the quartic is already cubic in v/u.
            u, w, v = d*z*z, d*y*z, x
        else:
            # For affine elliptic coordinates X, Y and t = v/u, put
            # M = (2q)²(X+c)-d², L = dX+2q²b and K = X²-4q²a.
            # Then 2qY = Mt+L and Mt²+2Lt = K. Use the latter when M = 0.
            h = 2*q
            m = h*h*(x+c*z*z)-d*d*z*z
            ell = (d*x+2*q*q*b*z*z)*z
            if m:
                u, v = z*m, h*y-ell
            else:
                u, v = z*(h*y+ell), x*x-h*h*a*z**4
            if not u:
                u, w, v = 0, -q, 1
            else:
                scale = gcd(u, v)
                u, v = u//scale, v//scale
                # A rational square root of the integral binary form is integral.
                w = (x*u*u//(z*z)-d*u*v-2*q*q*v*v)//h

        r, s, x0, z0 = self._basis
        result = r*u+x0*v, w, s*u+z0*v
        if self._projection is not None:
            return self._projection.inverse(result)
        return self.source.point(*result)


def q_series_power(coefficients: Sequence[int], exponent: int, size: int, *,
                   mod: int | None = None) -> list[int]:
    """Raise an integer series to a signed power and keep degrees below size.

    Coefficients start at degree zero and missing terms are zero. Use a
    positive mod for residues. Negative powers require a constant term
    of 1 or -1 over the integers, or a unit modulo mod.

    Time Complexity:
        O(log(abs(exponent)+2)) convolutions of length at most size.
        Negative powers also use O(log(size+1)) convolutions of doubling length.

    Examples:
        >>> q_series_power([1, -1], -2, 5)
        [1, 2, 3, 4, 5]
        >>> q_series_power([1, 1], 4, 4, mod=6)
        [1, 4, 0, 4]
    """
    exponent = index(exponent)
    if size < 0 or (mod is not None and index(mod) <= 0):
        raise ValueError('expected nonnegative size and positive modulus')
    if not size or mod == 1:
        return [0]*size
    if exponent == 0:
        return [1] + [0]*(size-1)
    a = [index(x) for x in coefficients[:size]]
    if mod is not None:
        for i, x in enumerate(a):
            a[i] = x % mod
    while a and not a[-1]:
        a.pop()
    conv = ConvolutionLargeIntegers.convolution
    if exponent < 0:
        if not a or (mod is None and abs(a[0]) != 1):
            raise ValueError('constant coefficient must be invertible')
        g = [a[0] if mod is None else pow(a[0], -1, mod)]
        # If a*g = 1 mod q^h, only the high half of g*(1-a*g) is needed.
        while len(g) < size and len(a) > 1:
            h = len(g)
            end = min(2*h, size)
            error = [-x for x in conv(a[:end], g, mod or 0)[h:end]]
            g.extend(conv(g, error, mod or 0)[:end-h])
        a, exponent = g, -exponent
    if not a:
        return [0]*size
    if len(a) == 1:
        constant = a[0]**exponent if mod is None else pow(a[0], exponent, mod)
        return [constant] + [0]*(size-1)
    result = a
    for bit in bin(exponent)[3:]:
        result = ConvolutionLargeIntegers.autoconvolution(result, mod or 0)[:size]
        if bit == '1':
            result = conv(result, a, mod or 0)[:size]
    result.extend([0]*(size-len(result)))
    return result


def divisor_power_sums(power: int, size: int, *, mod: int | None = None) -> list[int]:
    """Return the sums of d**power over positive divisors d of each index.

    Index zero is set to zero. Power zero counts divisors.

    Time Complexity:
        O(size log(size+1)) additions and O(size) exponentiations.

    Examples:
        >>> divisor_power_sums(1, 7)
        [0, 1, 3, 4, 7, 6, 12]
    """
    power = index(power)
    if size < 0 or power < 0 or (mod is not None and index(mod) <= 0):
        raise ValueError('expected nonnegative size and power and positive modulus')
    coef = [0]*size
    for d in range(1, size):
        term = d**power if mod is None else pow(d, power, mod)
        for i in range(d, size, d):
            coef[i] += term
    return coef if mod is None else [x % mod for x in coef]


def eisenstein_series(weight: int, size: int, *, mod: int | None = None) -> list[int]:
    """Return normalized Eisenstein coefficients for weights 2, 4, 6, 8, 10 and 14.

    The variable is exp(2*pi*i*tau). E2 is quasimodular.

    Time Complexity:
        O(size log(size+1)) integer operations.

    Examples:
        >>> eisenstein_series(4, 4)
        [1, 240, 2160, 6720]
    """
    scale = {2: -24, 4: 240, 6: -504, 8: 480, 10: -264, 14: -24}.get(index(weight))
    if scale is None:
        raise ValueError('expected weight 2, 4, 6, 8, 10 or 14')
    coef = divisor_power_sums(weight-1, size, mod=mod)
    for i in range(1, size):
        coef[i] *= scale
    if size:
        coef[0] = 1
    return coef if mod is None else [x % mod for x in coef]


def theta_series(size: int, *, alternating: bool = False, mod: int | None = None) -> list[int]:
    """Return theta3 at zero, or theta4 with alternating signs, through degree size-1.

    The variable is exp(pi*i*tau). Each positive square has two representations.

    Time Complexity:
        O(size)

    Examples:
        >>> theta_series(6)
        [1, 2, 0, 0, 2, 0]
    """
    if size < 0 or (mod is not None and index(mod) <= 0):
        raise ValueError('expected nonnegative size and positive modulus')
    coef = [0]*size
    if size:
        coef[0] = 1 if mod is None else 1 % mod
    n = 1
    while n*n < size:
        term = -2 if alternating and n % 2 else 2
        coef[n*n] = term if mod is None else term % mod
        n += 1
    return coef


def sum_of_squares_series(k: int, size: int, *, mod: int | None = None) -> list[int]:
    """Count ordered integer k-tuples whose squares sum to each index below size.

    Zero is allowed and opposite signs count separately.

    Time Complexity:
        O(size) setup and O(log(k+2)) convolutions of length at most size.

    Examples:
        >>> sum_of_squares_series(2, 6)
        [1, 4, 4, 0, 4, 8]
    """
    if k < 0:
        raise ValueError('negative tuple length')
    return q_series_power(theta_series(size), k, size, mod=mod)


def triangular_sum_series(k: int, size: int, *, mod: int | None = None) -> list[int]:
    """Count ordered nonnegative k-tuples with sum of x*(x+1)//2 equal to each index.

    Time Complexity:
        O(size) setup and O(log(k+2)) convolutions of length at most size.

    Examples:
        >>> triangular_sum_series(2, 6)
        [1, 2, 1, 2, 2, 0]
    """
    if k < 0 or size < 0:
        raise ValueError('negative tuple length or precision')
    coef = [0]*size
    i = 0
    while i*(i+1)//2 < size:
        coef[i*(i+1)//2] = 1
        i += 1
    return q_series_power(coef, k, size, mod=mod)


def eta_power_series(exponent: int, size: int, *, mod: int | None = None) -> list[int]:
    """Return coefficients of the product of (1-q^n)^exponent over positive n.

    This omits the fractional leading power of the Dedekind eta function.
    Exponent -1 gives the partition numbers.

    Time Complexity:
        O(size) setup followed by one call to q_series_power.

    Examples:
        >>> eta_power_series(-1, 7)
        [1, 1, 2, 3, 5, 7, 11]
    """
    exponent = index(exponent)
    if size < 0:
        raise ValueError('negative precision')
    a = [0]*size
    if exponent % 3 == 0:
        # Jacobi's identity gives the cube directly at triangular indices.
        i = 0
        while i*(i+1)//2 < size:
            a[i*(i+1)//2] = (2*i+1) * (-1 if i % 2 else 1)
            i += 1
        exponent //= 3
    else:
        # Euler's pentagonal number theorem.
        if size:
            a[0] = 1
        i = 1
        while (j := i*(3*i-1)//2) < size:
            a[j] = -1 if i % 2 else 1
            if j+i < size:
                a[j+i] = a[j]
            i += 1
    return q_series_power(a, exponent, size, mod=mod)


def modular_discriminant_series(size: int, *, mod: int | None = None) -> list[int]:
    """Return integer coefficients of the modular discriminant Delta, starting at degree zero.

    The coefficient at positive index n is Ramanujan's tau(n).
    The variable is exp(2*pi*i*tau).

    Time Complexity:
        Three integer convolutions of length at most size.

    Examples:
        >>> modular_discriminant_series(6)
        [0, 1, -24, 252, -1472, 4830]
    """
    if size < 0 or (mod is not None and index(mod) <= 0):
        raise ValueError('expected nonnegative size and positive modulus')
    if not size:
        return []
    return [0, *eta_power_series(24, size-1, mod=mod)]


def j_invariant_series(size: int, *, mod: int | None = None) -> list[int]:
    """Return coefficients of q*j(q), so index i gives the term of degree i-1 in j.

    Compute E4 cubed divided by Delta/q. The denominator has constant term one.

    Time Complexity:
        O(size log(size+1)) arithmetic operations plus O(log(size+2)) convolutions.

    Examples:
        >>> j_invariant_series(5)
        [1, 744, 196884, 21493760, 864299970]
    """
    numerator = q_series_power(eisenstein_series(4, size, mod=mod), 3, size, mod=mod)
    reciprocal = eta_power_series(-24, size, mod=mod)
    return ConvolutionLargeIntegers.convolution(numerator, reciprocal, mod or 0)[:size]


def sum_of_squares_count(k: int, n: int) -> int:
    """Count ordered signed representations of n by k squares for k in {2,3,4,8}.

    Zeros are allowed. For three squares, sum the two-square counts for
    each possible last coordinate. For a whole prefix use sum_of_squares_series.

    Time Complexity:
        One factorization for k = 2, divisor enumeration for k = 4 or 8,
        at most 1 + sqrt(n) factorizations for k = 3.

    Examples:
        >>> [sum_of_squares_count(k, 1) for k in (2, 3, 4, 8)]
        [4, 6, 8, 16]
    """
    k, n = index(k), index(n)
    if k not in (2, 3, 4, 8):
        raise ValueError('expected 2, 3, 4 or 8 squares')
    if n <= 0:
        return int(n == 0)
    if k == 2:
        count = 4
        for p, e in Counter(PrimeFactor.factorize(n)).items():
            if p % 4 == 3 and e % 2:
                return 0
            if p % 4 == 1:
                count *= e+1
        return count
    if k == 3:
        while n % 4 == 0:
            n //= 4
        if n % 8 == 7:
            return 0
        return sum_of_squares_count(2, n)+2*sum(
            sum_of_squares_count(2, n-x*x) for x in range(1, isqrt(n)+1)
        )
    if k == 4:
        return 8*sum(d for d in PrimeFactor.divisors(n) if d % 4)
    return 16*sum(-d**3 if (d+n) % 2 else d**3 for d in PrimeFactor.divisors(n))
