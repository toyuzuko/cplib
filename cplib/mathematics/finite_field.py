"""Prime fields and binary extension fields with low-bit-first coefficients."""

from __future__ import annotations

from array import array
from operator import index
from typing import TypeAlias

from cplib.mathematics._binary_field import BinaryField64Ops
from cplib.mathematics.factorization import PrimeFactor
from cplib.mathematics.modular import tonelli_shanks


class PrimeField:
    """Arithmetic in the prime field GF(p) using integer residues.

    Inputs are reduced modulo p. Primality checking follows PrimeFactor.is_prime,
    which is deterministic below 2**64 and probabilistic above that range.

    Space Complexity:
        O(1) field elements.

    Examples:
        >>> f = PrimeField(7)
        >>> f.add(6, 2), f.divide(3, 2), f.sqrt(2)
        (1, 5, 3)
    """

    degree = 1

    def __init__(self, p: int) -> None:
        p = index(p)
        if not PrimeFactor.is_prime(p):
            raise ValueError('expected a prime characteristic')
        self.modulus = self.characteristic = self.order = p

    def add(self, a: int, b: int) -> int:
        """Add two residues.

        Time Complexity:
            O(1) arithmetic operations.
        """
        return (a+b) % self.modulus

    def subtract(self, a: int, b: int) -> int:
        """Subtract b from a in the field.

        Time Complexity:
            O(1) arithmetic operations.
        """
        return (a-b) % self.modulus

    def multiply(self, a: int, b: int) -> int:
        """Multiply two residues.

        Time Complexity:
            O(1) arithmetic operations.
        """
        return a*b % self.modulus

    def square(self, a: int) -> int:
        """Square a field element.

        Time Complexity:
            One multiplication.
        """
        return a*a % self.modulus

    def pow(self, a: int, n: int) -> int:
        """Raise a to a nonnegative integer power, defining 0**0 as one.

        Time Complexity:
            O(log(n+2)) field operations.
        """
        n = index(n)
        if n < 0:
            raise ValueError('negative exponent')
        return pow(a, n, self.modulus)

    def inv(self, a: int) -> int:
        """Invert a nonzero element. Zero raises ZeroDivisionError.

        Time Complexity:
            O(log p) arithmetic operations.
        """
        if not a % self.modulus:
            raise ZeroDivisionError('zero has no multiplicative inverse')
        return pow(a, -1, self.modulus)

    def divide(self, a: int, b: int) -> int:
        """Divide a by a nonzero b.

        Time Complexity:
            One inverse and one multiplication.
        """
        return self.multiply(a, self.inv(b))

    def sqrt(self, a: int) -> int:
        """Return the smaller nonnegative square root, or -1 if none exists.

        Time Complexity:
            Same as tonelli_shanks.
        """
        root = tonelli_shanks(a, self.modulus)
        return min(root, self.modulus-root)

    def frobenius(self, a: int, k: int = 1) -> int:
        """Apply the k-th Frobenius map, the identity on a prime field.

        Time Complexity:
            O(1) arithmetic operations.
        """
        index(k)
        return a % self.modulus

    def trace(self, a: int) -> int:
        """Return the trace to the prime field, here the element itself.

        Time Complexity:
            O(1) arithmetic operations.
        """
        return a % self.modulus

    def norm(self, a: int) -> int:
        """Return the norm to the prime field, here the element itself.

        Time Complexity:
            O(1) arithmetic operations.
        """
        return a % self.modulus


class BinaryExtensionField:
    """Arithmetic in GF(2^degree) with an explicit irreducible binary polynomial.

    Bit i encodes the coefficient of X^i. Include the leading bit of the
    modulus. Operands are masked to the low degree bits. Addition and
    subtraction are both XOR. Construction rejects reducible moduli.

    Time Complexity:
        O(degree²) shifts and XORs for the irreducibility test.

    Space Complexity:
        O(degree) bits.

    Examples:
        >>> f = BinaryExtensionField(3, 0b1011)
        >>> f.multiply(4, 2), f.divide(3, 2)
        (3, 4)
    """

    characteristic = 2

    def __init__(self, degree: int, modulus: int) -> None:
        degree, modulus = index(degree), index(modulus)
        if degree < 1 or modulus <= 0 or modulus.bit_length() != degree+1:
            raise ValueError('expected a positive degree and a monic modulus of that degree')
        self.degree, self.modulus = degree, modulus
        self.order = 1 << degree
        self.mask = self.order-1
        # A reducible polynomial has a factor of degree d <= degree/2.
        # Every irreducible factor of degree d divides X^(2^d) + X.
        x = 2
        for _ in range(degree//2):
            x = self.square(x)
            a, b = modulus, x ^ 2
            while b:
                while a.bit_length() >= b.bit_length():
                    a ^= b << (a.bit_length()-b.bit_length())
                a, b = b, a
            if a != 1:
                raise ValueError('reducible binary modulus')

    def add(self, a: int, b: int) -> int:
        """Add or subtract two field elements.

        Time Complexity:
            O(1) word operations for machine-sized inputs.
        """
        return (a ^ b) & self.mask

    def multiply(self, a: int, b: int) -> int:
        """Multiply two field elements using polynomial reduction.

        Time Complexity:
            O(degree) shifts and XORs.
        """
        a &= self.mask
        b &= self.mask
        result = 0
        while b:
            if b & 1:
                result ^= a
            b >>= 1
            a <<= 1
            if a > self.mask:
                a ^= self.modulus
        return result

    def square(self, a: int) -> int:
        """Square a field element.

        Time Complexity:
            One multiplication.
        """
        return self.multiply(a, a)

    def pow(self, a: int, n: int) -> int:
        """Raise a to a nonnegative integer power, defining 0**0 as one.

        Time Complexity:
            O(log(n+2)) field operations.
        """
        n = index(n)
        if n < 0:
            raise ValueError('negative exponent')
        result = 1
        while n:
            if n & 1:
                result = self.multiply(result, a)
            a = self.square(a)
            n >>= 1
        return result

    def inv(self, a: int) -> int:
        """Invert a nonzero element. Zero raises ZeroDivisionError.

        Time Complexity:
            O(degree) shifts and XORs.
        """
        a &= self.mask
        if not a:
            raise ZeroDivisionError('zero has no multiplicative inverse')
        b, u, v = self.modulus, 1, 0
        while a != 1:
            shift = a.bit_length() - b.bit_length()
            if shift < 0:
                a, b, u, v = b, a, v, u
                shift = -shift
            a ^= b << shift
            u ^= v << shift
        return u

    def divide(self, a: int, b: int) -> int:
        """Divide a by a nonzero b.

        Time Complexity:
            One inverse and one multiplication.
        """
        return self.multiply(a, self.inv(b))

    def subtract(self, a: int, b: int) -> int:
        """Subtract b from a in the field.

        Time Complexity:
            O(1) word operations for machine-sized inputs.
        """
        return (a ^ b) & self.mask

    def frobenius(self, a: int, k: int = 1) -> int:
        """Apply k iterations of squaring. Negative k applies the inverse map.

        Time Complexity:
            O(degree) field operations.
        """
        a &= self.mask
        for _ in range(index(k) % self.degree):
            a = self.square(a)
        return a

    def sqrt(self, a: int) -> int:
        """Return the unique square root by inverse Frobenius.

        Time Complexity:
            O(degree) field operations.
        """
        return self.frobenius(a, -1)

    def trace(self, a: int) -> int:
        """Return the absolute trace to GF(2), the XOR of all conjugates.

        Time Complexity:
            O(degree) field operations.
        """
        a &= self.mask
        total = a
        for _ in range(1, self.degree):
            a = self.square(a)
            total ^= a
        return total

    def norm(self, a: int) -> int:
        """Return the absolute norm to GF(2), one for every nonzero element.

        Time Complexity:
            O(1) word operations for machine-sized inputs.
        """
        return int(bool(a & self.mask))


class _FixedBinaryField:
    """Absolute field maps shared by the class-based specializations."""

    characteristic = 2
    degree: int
    mask: int

    @classmethod
    def square(cls, a: int) -> int:
        raise NotImplementedError

    @classmethod
    def subtract(cls, a: int, b: int) -> int:
        """Subtract b from a in the field.

        Time Complexity:
            O(1) word operations for machine-sized inputs.
        """
        return (a ^ b) & cls.mask

    @classmethod
    def frobenius(cls, a: int, k: int = 1) -> int:
        """Apply k iterations of squaring. Negative k applies the inverse map.

        Time Complexity:
            O(degree) field operations.
        """
        a &= cls.mask
        for _ in range(index(k) % cls.degree):
            a = cls.square(a)
        return a

    @classmethod
    def sqrt(cls, a: int) -> int:
        """Return the unique square root by inverse Frobenius.

        Time Complexity:
            O(degree) field operations.
        """
        return cls.frobenius(a, -1)

    @classmethod
    def trace(cls, a: int) -> int:
        """Return the absolute trace to GF(2), the XOR of all conjugates.

        Time Complexity:
            O(degree) field operations.
        """
        a &= cls.mask
        total = a
        for _ in range(1, cls.degree):
            a = cls.square(a)
            total ^= a
        return total

    @classmethod
    def norm(cls, a: int) -> int:
        """Return the absolute norm to GF(2), one for every nonzero element.

        Time Complexity:
            O(1) word operations for machine-sized inputs.
        """
        return int(bool(a & cls.mask))


class _TableField:
    """Shared fixed-field operations with lazily built tables for the generator X."""

    degree: int
    modulus: int
    mask: int
    _log: array[int] = array('H')
    _exp: array[int] = array('H')

    @classmethod
    def _prepare(cls) -> None:
        if cls._exp:
            return
        log = array('H', [0]) * (cls.mask+1)
        exp = array('H', [0]) * cls.mask
        x = 1
        for i in range(cls.mask):
            exp[i] = x
            log[x] = i
            x <<= 1
            if x > cls.mask:
                x ^= cls.modulus
        cls._log = log
        cls._exp = exp + exp

    @classmethod
    def add(cls, a: int, b: int) -> int:
        """Add or subtract two field elements.

        Time Complexity:
            O(1)
        """
        return (a ^ b) & cls.mask

    @classmethod
    def multiply(cls, a: int, b: int) -> int:
        """Multiply using logarithm and power tables.

        Time Complexity:
            O(1) after table initialization.
        """
        cls._prepare()
        a &= cls.mask
        b &= cls.mask
        return cls._exp[cls._log[a] + cls._log[b]] if a and b else 0

    @classmethod
    def square(cls, a: int) -> int:
        """Square a field element.

        Time Complexity:
            O(1) after table initialization.
        """
        return cls.multiply(a, a)

    @classmethod
    def inv(cls, a: int) -> int:
        """Invert a nonzero element. Zero raises ZeroDivisionError.

        Time Complexity:
            O(1) after table initialization.
        """
        a &= cls.mask
        if not a:
            raise ZeroDivisionError('zero has no multiplicative inverse')
        cls._prepare()
        return cls._exp[cls.mask-cls._log[a]]

    @classmethod
    def divide(cls, a: int, b: int) -> int:
        """Divide a by a nonzero b.

        Time Complexity:
            O(1) after table initialization.
        """
        return cls.multiply(a, cls.inv(b))

    @classmethod
    def pow(cls, a: int, n: int) -> int:
        """Raise a to a nonnegative integer power, defining 0**0 as one.

        Time Complexity:
            O(1) for machine-sized exponents after initialization.
        """
        n = index(n)
        if n < 0:
            raise ValueError('negative exponent')
        a &= cls.mask
        if not n or not a:
            return int(not n)
        cls._prepare()
        return cls._exp[cls._log[a]*(n % cls.mask) % cls.mask]


class BinaryField8(_TableField, _FixedBinaryField):
    """GF(2^8) with modulus 0x11D and a byte-product table.

    Space Complexity:
        64 KiB for products plus O(256) logarithm and power entries.

    Examples:
        >>> BinaryField8.multiply(128, 2)
        29
    """

    degree = 8
    order = 1 << 8
    modulus = 0x11D
    mask = 255
    _products = bytearray()

    @classmethod
    def multiply(cls, a: int, b: int) -> int:
        """Multiply the low bytes using the shared product table.

        Time Complexity:
            O(1) after a one-time O(256²) setup.
        """
        if not cls._products:
            cls._prepare()
            table = bytearray(65536)
            log, exp = cls._log, cls._exp
            for i in range(1, 256):
                for j in range(1, 256):
                    table[(i << 8) | j] = exp[log[i]+log[j]]
            cls._products = table
        return cls._products[((a & 255) << 8) | (b & 255)]


class BinaryField16(_TableField, _FixedBinaryField):
    """GF(2^16) with modulus 0x1100B and logarithm tables.

    Space Complexity:
        O(65536) entries, filled on first use.

    Examples:
        >>> BinaryField16.multiply(32768, 2)
        4107
    """

    degree = 16
    order = 1 << 16
    modulus = 0x1100B
    mask = 65535


class BinaryField64(BinaryField64Ops, _FixedBinaryField):
    """
    Arithmetic in ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)``.

    Field elements are 64-bit. The convolution routines operate on the signed
    two's-complement reinterpretation so values stay unboxed in PyPy, while the
    public methods reduce integer operands to their low 64 bits and return
    unsigned values in ``[0, 2^64)``.

    Space Complexity:
        O(1) per value, plus fixed-size module tables after initialization.

    Examples:
        >>> BinaryField64.add(5, 3)
        6
        >>> BinaryField64.multiply(3, 3)  # (1 + x)^2 = 1 + x^2
        5
        >>> BinaryField64.multiply(1 << 63, 2)
        27
        >>> BinaryField64.multiply(2, BinaryField64.inv(2))
        1
    """

    degree = 64
    order = 1 << 64
    modulus = (1 << 64) | 0x1B
    mask = (1 << 64) - 1

    @classmethod
    def square(cls, a: int) -> int:
        """Square the low 64 bits using a separate byte table.

        Time Complexity:
            O(1) after initialization.
        """
        cls._prepare_squares()
        return cls._square(a) & cls._mask

    @classmethod
    def divide(cls, a: int, b: int) -> int:
        """Divide a by a nonzero b.

        Time Complexity:
            One inverse and one multiplication.
        """
        return cls.multiply(a, cls.inv(b))

    @classmethod
    def add(cls, a: int, b: int) -> int:
        """
        Add two field elements.

        Args:
            a: First field element.
            b: Second field element.

        Returns:
            ``a + b`` in the field.

        Time Complexity:
            ``O(1)``.
        """
        return (a ^ b) & cls._mask

    @classmethod
    def multiply(cls, a: int, b: int) -> int:
        """
        Multiply two field elements.

        Args:
            a: First field element.
            b: Second field element.

        Returns:
            ``a * b`` in ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)`` as an unsigned
            value in ``[0, 2^64)``.

        Time Complexity:
            O(1) for 64-bit inputs, with 27 lookups in a 128 KiB table
            initialized on first use.
        """
        cls._prepare_products()
        return cls._mul(cls._signed(a), cls._signed(b)) & cls._mask

    @classmethod
    def pow(cls, a: int, n: int) -> int:
        """
        Return ``a ** n`` in the field.

        Args:
            a: Base field element.
            n: Non-negative exponent.

        Returns:
            Power of ``a``. The zeroth power is one, including for zero.

        Raises:
            ValueError: If n is negative.

        Time Complexity:
            ``O(log n)`` field multiplications.
        """
        if n < 0:
            raise ValueError('n must be non-negative')
        if not n:
            return 1
        if n == 1:
            return a & cls._mask
        cls._prepare_squares()
        if n & (n-1):
            cls._prepare_products()
        a = cls._signed(a)
        result = a
        for bit in bin(n)[3:]:
            result = cls._square(result)
            if bit == '1':
                result = cls._mul(result, a)
        return result & cls._mask

    @classmethod
    def inv(cls, a: int) -> int:
        """
        Return the multiplicative inverse of ``a``.

        Args:
            a: Nonzero field element.

        Returns:
            ``a^-1`` in the field.

        Raises:
            ZeroDivisionError: If the low 64 bits of a are zero.

        Time Complexity:
            O(64) polynomial degree reductions using shifts and XOR.
        """
        a &= cls._mask
        if a == 0:
            raise ZeroDivisionError('zero has no multiplicative inverse')
        # Extended Euclid over F_2[X]. The current a and b are congruent
        # to u and v times the original input, respectively.
        b = cls._modulus
        u, v = 1, 0
        while a != 1:
            shift = a.bit_length() - b.bit_length()
            if shift < 0:
                a, b, u, v = b, a, v, u
                shift = -shift
            a ^= b << shift
            u ^= v << shift
        return u


BinaryField: TypeAlias = (BinaryExtensionField | BinaryField8 | BinaryField16 | BinaryField64
                          | type[BinaryField8] | type[BinaryField16] | type[BinaryField64])
FiniteField: TypeAlias = PrimeField | BinaryField


def frobenius_orbit(a: int, *, field: FiniteField = BinaryField64) -> list[int]:
    """Return the distinct conjugates of a, starting at its canonical representative.

    Repeated Frobenius maps stop just before the first repetition. The orbit
    length is the degree of a over the prime field.

    Time Complexity:
        O(d) Frobenius maps for an orbit of length d.

    Examples:
        >>> frobenius_orbit(2, field=BinaryExtensionField(3, 0b1011))
        [2, 4, 6]
    """
    a = field.add(index(a), 0)
    orbit = [a]
    x = field.frobenius(a)
    while x != a:
        orbit.append(x)
        x = field.frobenius(x)
    return orbit


def field_minimal_polynomial(a: int, *, field: FiniteField = BinaryField64) -> list[int]:
    """Return the monic minimal polynomial of a over the prime field, low degree first.

    Multiply one linear factor for each distinct Frobenius conjugate.

    Time Complexity:
        O(d²) field operations for an orbit of length d.

    Examples:
        >>> field_minimal_polynomial(2, field=BinaryExtensionField(3, 0b1011))
        [1, 1, 0, 1]
        >>> field_minimal_polynomial(3, field=PrimeField(7))
        [4, 1]
    """
    coef = [1]
    for x in frobenius_orbit(a, field=field):
        coef.append(0)
        for i in range(len(coef)-1, 0, -1):
            coef[i] = field.subtract(coef[i-1], field.multiply(x, coef[i]))
        coef[0] = field.subtract(0, field.multiply(x, coef[0]))
    return coef
