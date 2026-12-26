#!/usr/bin/env python3

from __future__ import annotations

from decimal import Decimal, localcontext
from math import (
    asin, asinh, atan, copysign, cos, exp, frexp, inf, isfinite, isnan, ldexp, pi,
    remainder, sin, sqrt, tan, tanh,
)
from operator import index
from types import NotImplementedType


_SPLITTER = 134217729.0


class FloatDouble:
    """Double-double floating-point number.

    A value is represented as ``hi + lo`` where both parts are Python floats.
    This improves precision over a single float while keeping the same basic
    exponent range. Operations aim for roughly 106 bits of significand
    precision away from overflow and underflow; they are not guaranteed to be
    correctly rounded. Subnormal results gradually lose this extra precision.
    Overflow produces signed infinity. NaN is unequal to every value and all
    ordered comparisons with NaN are false. Division by zero raises an error.

    Integer construction keeps a rounded high part and a rounded residual.
    Arithmetic converts integer operands this way, while comparisons with
    integers compare the exact represented sum without rounding the operand.
    A pair of floats still has finite precision, so arbitrary integers need
    not be represented exactly. float() and str() return single-float precision;
    repr() includes both parts. Do not mutate hi or lo directly.

    Complexity notes below count fixed-width floating-point operations.
    Converting or comparing arbitrarily large integers also depends on their
    bit length.

    Attributes:
        hi: Main floating-point part.
        lo: Error-correction floating-point part.

    Space Complexity:
        O(1)

    Examples:
        >>> float(FloatDouble(1) + 0.5)
        1.5
    """

    __slots__ = ('hi', 'lo')

    @staticmethod
    def _two_sum(a: float, b: float) -> tuple[float, float]:
        s = a + b
        if not isfinite(s):
            return s, 0.0
        bb = s - a
        err = (a - (s - bb)) + (b - bb)
        return s, err

    @staticmethod
    def _split(a: float) -> tuple[float, float]:
        c = _SPLITTER * a
        hi = c - (c - a)
        lo = a - hi
        return hi, lo

    @staticmethod
    def _two_prod(a: float, b: float) -> tuple[float, float]:
        p = a * b
        if not isfinite(p) or p == 0.0:
            return p, 0.0
        # Avoid exponent decomposition when all partial products are normal.
        if 1e-120 <= abs(a) <= 1e120 and 1e-120 <= abs(b) <= 1e120:
            ah, al = FloatDouble._split(a)
            bh, bl = FloatDouble._split(b)
            return p, ((ah * bh - p) + ah * bl + al * bh) + al * bl
        # Split bounded mantissas so the splitter and partial products cannot overflow.
        am, ae = frexp(a)
        bm, be = frexp(b)
        a_hi, a_lo = FloatDouble._split(am)
        b_hi, b_lo = FloatDouble._split(bm)
        product = am * bm
        err = ((a_hi * b_hi - product) + a_hi * b_lo + a_lo * b_hi) + a_lo * b_lo
        return p, ldexp(err, ae + be)

    def __init__(self, value: float | int | 'FloatDouble' = 0.0, lo: float = 0.0) -> None:
        """Initialize a double-double number.

        Args:
            value: Float, integer, or another FloatDouble. Integer residuals
                are retained to the precision available in two floats.
            lo: Additional floating-point low part. Ignored when value is
                FloatDouble. Infinities and NaN follow float addition.

        Returns:
            None.

        Raises:
            OverflowError: If an integer value is too large to convert to float.

        Time Complexity:
            O(1) for float inputs; integer conversion depends on its bit length.
        """
        if isinstance(value, FloatDouble):
            self.hi = value.hi
            self.lo = value.lo
            return
        hi = float(value)
        correction = float(value - int(hi)) if isinstance(value, int) else 0.0
        self.hi, self.lo = FloatDouble._two_sum(hi, correction) if correction else (hi, 0.0)
        if lo:
            hi, correction = FloatDouble._two_sum(self.hi, float(lo))
            self.hi, self.lo = FloatDouble._two_sum(hi, correction + self.lo)

    @classmethod
    def from_parts(cls, hi: float, lo: float) -> 'FloatDouble':
        """Construct a value from high and low parts.

        Args:
            hi: Main floating-point part.
            lo: Error-correction floating-point part.

        Returns:
            Normalized double-double value.

        Time Complexity:
            O(1)

        Space Complexity:
            O(1)
        """
        return cls(hi, lo)

    @classmethod
    def from_string(cls, text: str) -> FloatDouble:
        """Parse a finite decimal and round its exact residual into the low part."""
        value = Decimal(text)
        if not value.is_finite():
            raise ValueError("expected a finite decimal")
        hi = float(value)
        if not isfinite(hi):
            raise OverflowError("decimal outside float range")
        n, d = value.as_integer_ratio()
        h, k = hi.as_integer_ratio()
        return cls(hi, (n * k - h * d) / (d * k))

    def as_integer_ratio(self) -> tuple[int, int]:
        """Return the exact reduced fraction for the sum of the two components."""
        hn, hd = self.hi.as_integer_ratio()
        ln, ld = self.lo.as_integer_ratio()
        den = max(hd, ld)
        num = hn * (den // hd) + ln * (den // ld)
        # Both denominators are powers of two.
        factor = min(num & -num, den) if num else den
        return num // factor, den // factor

    def __format__(self, spec: str) -> str:
        """Format both parts for decimal specifications such as .18f or .30g."""
        if not spec:
            return str(self)
        if not self.lo:
            return format(self.hi, spec)
        # Addition must be exact before formatting, even for widely separated parts.
        with localcontext() as ctx:
            ctx.prec = 1400
            value = Decimal.from_float(self.hi) + Decimal.from_float(self.lo)
            return format(value, spec)

    def __float__(self) -> float:
        """Return the nearest Python float value.

        Args:
            None.

        Returns:
            The rounded sum of hi and lo, preserving the sign of zero.
        """
        return self.hi + self.lo if self.lo else self.hi

    def __repr__(self) -> str:
        """Represent both floating-point components.

        Args:
            None.

        Returns:
            FloatDouble(hi, lo) text preserving the components' precision.
        """
        return f'FloatDouble({self.hi!r}, {self.lo!r})'

    def __str__(self) -> str:
        """Format the value at ordinary float precision.

        Args:
            None.

        Returns:
            str(float(self)); use repr(self) to inspect both components.
        """
        return str(float(self))

    def __bool__(self) -> bool:
        """Test whether the value is nonzero.

        Args:
            None.

        Returns:
            False for either signed zero; True otherwise, including NaN.
        """
        return self.hi != 0.0 or self.lo != 0.0

    @staticmethod
    def _coerce(value: object) -> FloatDouble | NotImplementedType:
        if isinstance(value, FloatDouble):
            return value
        if isinstance(value, int | float):
            return FloatDouble(value)
        return NotImplemented

    def _scale(self, exponent: int) -> FloatDouble:
        try:
            hi = ldexp(self.hi, exponent)
        except OverflowError:
            return FloatDouble(copysign(float('inf'), self.hi))
        return FloatDouble.from_parts(hi, ldexp(self.lo, exponent))

    def __pos__(self) -> 'FloatDouble':
        return FloatDouble(self)

    def __neg__(self) -> 'FloatDouble':
        return FloatDouble.from_parts(-self.hi, -self.lo)

    def __abs__(self) -> 'FloatDouble':
        return -self if copysign(1.0, self.hi) < 0.0 else FloatDouble(self)

    def __add__(self, other: float | int | 'FloatDouble') -> 'FloatDouble':
        """Return the sum.

        Args:
            other: Value to add.

        Returns:
            ``self + other``.

        Time Complexity:
            O(1)
        """
        value = self._coerce(other)
        if isinstance(value, NotImplementedType):
            return NotImplemented
        hi, correction = FloatDouble._two_sum(self.hi, value.hi)
        if not isfinite(hi) and isfinite(self.hi) and isfinite(value.hi):
            return (self._scale(-1) + value._scale(-1))._scale(1)
        lo, tail = FloatDouble._two_sum(self.lo, value.lo)
        hi, correction = FloatDouble._two_sum(hi, correction + lo)
        return FloatDouble.from_parts(hi, correction + tail)

    def __radd__(self, other: float | int | 'FloatDouble') -> 'FloatDouble':
        return self.__add__(other)

    def __sub__(self, other: float | int | 'FloatDouble') -> 'FloatDouble':
        """Return the difference.

        Args:
            other: Value to subtract.

        Returns:
            ``self - other``.

        Time Complexity:
            O(1)
        """
        value = self._coerce(other)
        if isinstance(value, NotImplementedType):
            return NotImplemented
        hi, correction = FloatDouble._two_sum(self.hi, -value.hi)
        if not isfinite(hi) and isfinite(self.hi) and isfinite(value.hi):
            return (self._scale(-1) - value._scale(-1))._scale(1)
        lo, tail = FloatDouble._two_sum(self.lo, -value.lo)
        hi, correction = FloatDouble._two_sum(hi, correction + lo)
        return FloatDouble.from_parts(hi, correction + tail)

    def __rsub__(self, other: float | int | 'FloatDouble') -> 'FloatDouble':
        value = self._coerce(other)
        if isinstance(value, NotImplementedType):
            return NotImplemented
        return value - self

    def __mul__(self, other: float | int | 'FloatDouble') -> 'FloatDouble':
        """Return the product.

        Args:
            other: Value to multiply by.

        Returns:
            ``self * other``.

        Time Complexity:
            O(1)
        """
        value = self._coerce(other)
        if isinstance(value, NotImplementedType):
            return NotImplemented
        hi, lo = FloatDouble._two_prod(self.hi, value.hi)
        if not isfinite(hi):
            if isfinite(self.hi) and isfinite(value.hi):
                ah, ae = frexp(self.hi)
                bh, be = frexp(value.hi)
                left = FloatDouble.from_parts(ah, ldexp(self.lo, -ae))
                right = FloatDouble.from_parts(bh, ldexp(value.lo, -be))
                return (left * right)._scale(ae + be)
            return FloatDouble(hi)
        lo += self.hi * value.lo + self.lo * value.hi + self.lo * value.lo
        return FloatDouble.from_parts(hi, lo)

    def __rmul__(self, other: float | int | 'FloatDouble') -> 'FloatDouble':
        return self.__mul__(other)

    def __truediv__(self, other: float | int | 'FloatDouble') -> 'FloatDouble':
        """Return the quotient.

        Args:
            other: Divisor.

        Returns:
            ``self / other``.

        Raises:
            ZeroDivisionError: If ``other`` is zero.

        Time Complexity:
            O(1)
        """
        value = self._coerce(other)
        if isinstance(value, NotImplementedType):
            return NotImplemented
        if not value:
            raise ZeroDivisionError('division by zero')
        if not isfinite(self.hi) or not isfinite(value.hi) or self.hi == 0.0:
            return FloatDouble(self.hi / value.hi)
        if 1e-60 <= abs(self.hi) <= 1e60 and 1e-60 <= abs(value.hi) <= 1e60:
            q = self.hi / value.hi
            product, error = FloatDouble._two_prod(q, value.hi)
            residual = ((self.hi - product) - error) + (self.lo - q * value.lo)
            return FloatDouble.from_parts(q, residual / value.hi)
        ah, ae = frexp(self.hi)
        bh, be = frexp(value.hi)
        left = FloatDouble.from_parts(ah, ldexp(self.lo, -ae))
        right = FloatDouble.from_parts(bh, ldexp(value.lo, -be))
        q1 = ah / bh
        residual = left - right * q1
        q2 = residual.hi / bh
        quotient = FloatDouble.from_parts(q1, q2)
        residual = left - right * quotient
        quotient += residual.hi / bh
        return quotient._scale(ae - be)

    def __rtruediv__(self, other: float | int | 'FloatDouble') -> 'FloatDouble':
        value = self._coerce(other)
        if isinstance(value, NotImplementedType):
            return NotImplemented
        return value / self

    def __pow__(self, exponent: int) -> 'FloatDouble':
        """Return an integer power.

        Args:
            exponent: Integer exponent.

        Returns:
            ``self ** exponent``.

        Raises:
            TypeError: If exponent does not support integer indexing.
            ZeroDivisionError: If the base is zero and exponent is negative.

        Time Complexity:
            O(log(abs(exponent) + 1))
        """
        exponent = index(exponent)
        base = FloatDouble(self)
        if exponent < 0:
            base = FloatDouble(1.0) / base
            exponent = -exponent
        result = FloatDouble(1.0)
        while exponent:
            if exponent & 1:
                result *= base
            exponent >>= 1
            if exponent:
                base *= base
        return result

    def sqrt(self) -> 'FloatDouble':
        """Return the square root.

        Args:
            None.

        Returns:
            Square root of this value. Positive infinity and NaN propagate;
            signed zero is preserved.

        Raises:
            ValueError: If this value is negative.

        Time Complexity:
            O(1)
        """
        if self.hi < 0.0:
            raise ValueError('cannot take square root of a negative value')
        if not isfinite(self.hi) or self.hi == 0.0:
            return FloatDouble(self)
        if 1e-120 <= self.hi <= 1e120:
            y = sqrt(self.hi)
            square, error = FloatDouble._two_prod(y, y)
            residual = ((self.hi - square) - error) + self.lo
            return FloatDouble.from_parts(y, residual / (2.0 * y))
        hi, exponent = frexp(self.hi)
        if exponent & 1:
            hi *= 2.0
            exponent -= 1
        value = FloatDouble.from_parts(hi, ldexp(self.lo, -exponent))
        y = FloatDouble(sqrt(hi))
        result = y + (value - y * y) / (y * 2.0)
        return result._scale(exponent // 2)

    def _compare(self, other: object) -> int | None | NotImplementedType:
        if isinstance(other, int):
            if isnan(self.hi):
                return None
            if not isfinite(self.hi):
                return 1 if self.hi > 0.0 else -1
            # Compare exact represented values without rounding the integer operand.
            hn, hd = self.hi.as_integer_ratio()
            ln, ld = self.lo.as_integer_ratio()
            left = hn * ld + ln * hd
            right = other * hd * ld
            return (left > right) - (left < right)
        if isinstance(other, FloatDouble):
            hi, lo = other.hi, other.lo
        elif isinstance(other, float):
            hi, lo = other, 0.0
        else:
            return NotImplemented
        if isnan(self.hi) or isnan(hi):
            return None
        if self.hi != hi:
            return 1 if self.hi > hi else -1
        return (self.lo > lo) - (self.lo < lo)

    def __eq__(self, other: object) -> bool:
        result = self._compare(other)
        if isinstance(result, NotImplementedType):
            return NotImplemented
        return result is not None and result == 0

    def __lt__(self, other: float | int | FloatDouble) -> bool:
        result = self._compare(other)
        if isinstance(result, NotImplementedType):
            return NotImplemented
        return result is not None and result < 0

    def __le__(self, other: float | int | FloatDouble) -> bool:
        result = self._compare(other)
        if isinstance(result, NotImplementedType):
            return NotImplemented
        return result is not None and result <= 0

    def __gt__(self, other: float | int | FloatDouble) -> bool:
        result = self._compare(other)
        if isinstance(result, NotImplementedType):
            return NotImplemented
        return result is not None and result > 0

    def __ge__(self, other: float | int | FloatDouble) -> bool:
        result = self._compare(other)
        if isinstance(result, NotImplementedType):
            return NotImplemented
        return result is not None and result >= 0


class JacobiElliptic:
    """Real Legendre integrals and Jacobi functions with parameter m = k².

    Accepts finite m <= 1. Amplitudes are in radians. Omitting the amplitude
    selects a complete integral. Values are evaluated in double precision.

    Space Complexity:
        O(1) at fixed precision.

    Examples:
        >>> j = JacobiElliptic(0.5)
        >>> round(j.first(), 12), round(j.second(), 12)
        (1.854074677301, 1.350643881048)
        >>> tuple(round(x, 8) for x in j.sn_cn_dn(1))
        (0.80300182, 0.59597657, 0.823161)
    """

    def __init__(self, m: float) -> None:
        if not isfinite(m) or m > 1:
            raise ValueError('expected a finite parameter m <= 1')
        self.m = float(m)

    @staticmethod
    def _carlson(x: float, y: float, p: float | None) -> tuple[float, float]:
        # Carlson duplication for RF(x,y,1) and optionally RJ(x,y,1,p).
        # The means cancel the first-order corrections at the diagonal.
        z = 1.0
        total, factor = 0.0, 1.0
        for _ in range(640):
            mean = (x+y+z)/3
            if max(abs(mean-x), abs(mean-y), abs(mean-z)) <= 1e-8*mean:
                if p is None:
                    return 1/sqrt(mean), 0.0
                if abs(mean-p) <= 1e-8*mean:
                    mu = (x+y+z+2*p)/5
                    return 1/sqrt(mean), total + factor/(mu*sqrt(mu))
            a, b, c = sqrt(x), sqrt(y), sqrt(z)
            lam = a*b + b*c + c*a
            if p is not None:
                # RC(alpha²,beta²) in terms of elementary real functions.
                alpha, beta = p*(a+b+c) + a*b*c, sqrt(p)*(p+lam)
                if alpha == beta:
                    rc = 1/alpha
                elif alpha < beta:
                    t = sqrt(beta-alpha)*sqrt(beta+alpha)
                    rc = atan(t/alpha)/t
                else:
                    t = sqrt(alpha-beta)*sqrt(alpha+beta)
                    rc = asinh(t/beta)/t
                total += 3*factor*rc
                factor *= 0.25
                p = (p+lam)*0.25
            x, y, z = (x+lam)*0.25, (y+lam)*0.25, (z+lam)*0.25
        raise ArithmeticError('Carlson duplication failed to converge')

    def _principal(self, phi: float, kind: int, n: float) -> float:
        m = self.m
        if phi == 0:
            return 0.0
        if m == 1:
            if kind == 2:
                return sin(phi)
            if abs(phi) == pi/2:
                return copysign(inf, phi)
            if kind == 1:
                return asinh(tan(phi))
        s = sin(phi)
        x = 0.0 if abs(phi) == pi/2 else cos(phi)**2
        y = x+(1-m)*s*s
        if kind == 1:
            return s*self._carlson(x, y, None)[0]
        # RD(x,y,1) = RJ(x,y,1,1).
        p = 1.0 if kind == 2 else x+(1-n)*s*s
        rf, rj = self._carlson(x, y, p)
        return s*(rf + (n if kind == 3 else -m)*s*s*rj/3)

    def _integral(self, phi: float, kind: int, n: float = 0.0) -> float:
        if not isfinite(phi):
            raise ValueError('expected a finite amplitude')
        if self.m == 1 and kind != 2 and abs(phi) >= pi/2:
            return copysign(inf, phi)
        # All three integrands have period pi and are even.
        r = remainder(phi, pi)
        periods = round((phi-r)/pi)
        value = self._principal(r, kind, n)
        if periods:
            value += 2*periods*self._principal(pi/2, kind, n)
        return value

    def first(self, phi: float = pi/2) -> float:
        """Return F(phi | m), or K(m) by default. Divergent values are signed infinities.

        Time Complexity:
            O(1) at fixed precision by Carlson duplication.
        """
        return self._integral(phi, 1)

    def second(self, phi: float = pi/2) -> float:
        """Return E(phi | m), or the complete second integral by default.

        Time Complexity:
            O(1) at fixed precision by Carlson duplication.
        """
        return self._integral(phi, 2)

    def third(self, n: float, phi: float = pi/2) -> float:
        """Return Pi(n, phi | m) for finite characteristic n < 1.

        Time Complexity:
            O(1) at fixed precision by Carlson duplication.
        """
        if not isfinite(n) or n >= 1:
            raise ValueError('expected a finite characteristic n < 1')
        return self._integral(phi, 3, n)

    def sn_cn_dn(self, u: float) -> tuple[float, float, float]:
        """Return sn, cn and dn at a finite real argument by the arithmetic-geometric mean.

        Time Complexity:
            O(1) at fixed precision.
        """
        if not isfinite(u):
            raise ValueError('expected a finite argument')
        if self.m == 0:
            return sin(u), cos(u), 1.0
        if self.m == 1:
            t = exp(-abs(u))
            sech = 2*t/(1+t*t)
            return tanh(u), sech, sech
        a, b = 1.0, sqrt(1-self.m)
        ratios: list[float] = []
        while abs(a-b) > 3e-16*a:
            ratios.append((a-b)/(a+b))
            a, b = (a+b)/2, sqrt(a*b)
        k = pi/(2*a)
        u = remainder(u, 4*k)
        x = abs(u)
        reflected = x > k
        if reflected:
            x = 2*k-x
        # Work near zero to avoid loss of precision in cn near K.
        complement = x > k/2
        if complement:
            x = k-x
        phi = (1 << len(ratios))*a*x
        for ratio in reversed(ratios):
            phi = (phi + asin(ratio*sin(phi)))/2
        sn, cn = sin(phi), cos(phi)
        dn = sqrt((1-self.m)+self.m*cn*cn) if self.m > 0 else sqrt(1-self.m*sn*sn)
        if complement:
            root = sqrt(1-self.m)
            sn, cn, dn = cn/dn, root*sn/dn, root/dn
        return copysign(sn, u), -cn if reflected else cn, dn


__all__ = ['FloatDouble', 'JacobiElliptic']
