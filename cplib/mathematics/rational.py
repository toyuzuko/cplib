#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from decimal import Decimal, localcontext
from functools import total_ordering
from math import gcd, isfinite, isqrt
from operator import index

from cplib.mathematics.summatory import Summatory
from cplib.mathematics.utility import floor_sum, generate_quotient


class Rational:
    """
    Exact rational number with lazy normalization.

    The class stores a numerator and denominator and delays normalization until
    needed for hashing, display or limiting intermediate growth. A zero denominator is
    used to represent signed infinity. Denominator signs and infinities are
    normalized immediately; gcd reduction may be deferred. Treat num and den
    as read-only attributes to preserve normalization and hash invariants.
    Python integers are unbounded: the internal size threshold merely triggers
    gcd reduction and is not a numeric limit.

    Attributes:
        num: Numerator.
        den: Denominator, with ``0`` representing signed infinity.
        _normalized: Whether ``num`` and ``den`` are in canonical form.

    Space Complexity:
        - ``O(1)``

    Complexity Notation:
        Arithmetic operation costs assume Python integer arithmetic is treated
        as constant time. Normalization itself uses one gcd computation.

    Examples:
        >>> Rational(1, 2) + Rational(1, 3)
        Rational(5, 6)
        >>> str(Rational(6, 8))
        '3/4'

    """

    __slots__ = ('num', 'den', '_normalized')

    # Keep small intermediates in PyPy's signed machine-word range.
    _MAX_SAFE_INT = (1 << 63) - 1

    def __init__(self, num: int, den: int = 1, _should_normalize: bool = True) -> None:
        """
        Initialize a rational number.

        Args:
            num: Numerator.
            den: Denominator. ``0`` represents signed infinity.
            _should_normalize: Whether to normalize immediately.

        Returns:
            None.

        Time Complexity:
            ``O(log min(abs(num), abs(den)))`` when normalization is requested;
            otherwise ``O(1)``.
        """
        if den < 0:
            num, den = -num, -den
        self.num: int = num
        self.den: int = den
        self._normalized: bool = False
        if _should_normalize or den == 0:
            self._normalize()

    def _normalize(self) -> None:
        if self.den == 0:
            if self.num == 0:
                raise ValueError("0/0 is undefined")
            self.num = 1 if self.num > 0 else -1
            self._normalized = True
            return

        if self.num == 0:
            self.den = 1
            self._normalized = True
            return

        if self.den < 0:
            self.num, self.den = -self.num, -self.den

        if self.den == 1:
            self._normalized = True
            return

        g = gcd(abs(self.num), self.den)
        self.num //= g
        self.den //= g
        self._normalized = True

    def ensure_normalized(self) -> None:
        """
        Ensure this rational is normalized, doing so if necessary.

        This method checks if the rational is already normalized and only
        performs normalization if needed. This is more efficient than
        calling the internal normalization routine directly when you're not sure if normalization
        is needed.

        Use this method when:
        - You need to access num/den attributes reliably
        - You want to ensure canonical form before comparison
        - You're unsure if the rational is already normalized


        Returns:
            None; num and den are put in canonical form.

        Time Complexity:
            ``O(log min(abs(num), abs(den)))`` if normalization is needed;
            otherwise ``O(1)``.
        """
        if not self._normalized:
            self._normalize()

    def _check_overflow(self) -> bool:
        """Check if the numbers are getting too large and normalize if needed."""
        if (abs(self.num) > self._MAX_SAFE_INT or abs(self.den) > self._MAX_SAFE_INT):
            if not self._normalized:
                self._normalize()
            return True
        return False

    def sign(self) -> int:
        """
        Get the sign of the rational number.

        Returns:
            -1 if negative, 0 if zero, 1 if positive.

        Time Complexity:
            O(1)
        """
        return (self.num > 0) - (self.num < 0)

    @staticmethod
    def _bounded_nonnegative(bound: int, num: int, den: int) -> tuple['Rational', 'Rational']:
        if num == 0:
            zero = Rational(0, 1)
            return zero, zero
        if den == 0:
            inf = Rational(1, 0)
            return inf, inf

        p, q = 0, 1
        r, s = 1, 0
        is_left = False

        while True:
            steps: int = num // den
            if is_left:
                if p > 0:
                    steps = min(steps, (bound - r) // p)
                steps = min(steps, (bound - s) // q)
                r += steps * p
                s += steps * q
            else:
                steps = min(steps, (bound - p) // r)
                if s > 0:
                    steps = min(steps, (bound - q) // s)
                p += steps * r
                q += steps * s

            if is_left and steps == 0:
                break

            num -= steps * den
            if num == 0:
                if is_left:
                    exact = Rational(r, s)
                else:
                    exact = Rational(p, q)
                return exact, exact

            num, den = den, num
            is_left = not is_left

        return Rational(p, q), Rational(r, s)

    def bounded_floor(self, bound: int) -> 'Rational':
        """
        Find the maximum bounded rational not greater than this value.

        Args:
            bound: Upper bound for ``abs(num)`` and ``abs(den)`` of the answer.

        Returns:
            The largest rational ``r`` such that ``r <= self`` and
            ``abs(r.num), abs(r.den) <= bound``.

        Raises:
            ValueError: If bound < 1. Signed infinities are valid answers.

        Time Complexity:
            ``O(log max(abs(num), den))``
        """
        if bound < 1:
            raise ValueError('bound must be positive')
        self.ensure_normalized()
        if self.num < 0:
            return -(-self).bounded_ceil(bound)
        floor, _ = self._bounded_nonnegative(bound, self.num, self.den)
        return floor

    def bounded_ceil(self, bound: int) -> 'Rational':
        """
        Find the minimum bounded rational not less than this value.

        Args:
            bound: Upper bound for ``abs(num)`` and ``abs(den)`` of the answer.

        Returns:
            The smallest rational ``r`` such that ``self <= r`` and
            ``abs(r.num), abs(r.den) <= bound``.

        Raises:
            ValueError: If bound < 1. Signed infinities are valid answers.

        Time Complexity:
            ``O(log max(abs(num), den))``
        """
        if bound < 1:
            raise ValueError('bound must be positive')
        self.ensure_normalized()
        if self.num < 0:
            return -(-self).bounded_floor(bound)
        _, ceil = self._bounded_nonnegative(bound, self.num, self.den)
        return ceil

    def continued_fraction(self) -> list[int]:
        """Return the finite simple continued fraction of a finite rational.

        Time Complexity:
            O(log(2 + den)) integer operations.

        Examples:
            >>> Rational(43, 30).continued_fraction()
            [1, 2, 3, 4]
        """
        a, b = self.as_integer_ratio()
        result: list[int] = []
        while b:
            q, r = divmod(a, b)
            result.append(q)
            a, b = b, r
        return result

    def limit_denominator(self, bound: int) -> Rational:
        """Return the closest rational with denominator at most bound, breaking ties downward.

        Time Complexity:
            O(log(2 + den)) integer operations.

        Examples:
            >>> Rational.from_string('0.45').limit_denominator(5)
            Rational(2, 5)
        """
        lo, hi = self.approximation_bounds(bound)
        return lo if self-lo <= hi-self else hi

    def approximation_bounds(self, bound: int) -> tuple[Rational, Rational]:
        """Return the tight lower and upper rational bounds with denominator at most bound.

        Time Complexity:
            O(log(bound + 1)) continued fraction steps.
        """
        bound = index(bound)
        if bound < 1:
            raise ValueError('bound must be positive')
        n, d = self.as_integer_ratio()
        if d <= bound:
            return Rational(n, d), Rational(n, d)
        integer, r = divmod(n, d)
        lo, hi = self._bounded_nonnegative(bound, r, d)
        return lo + integer, hi + integer

    def __add__(self, other: object) -> 'Rational':
        """Return the exact sum.

        Args:
            other: Rational or integer operand.

        Returns:
            A new Rational, possibly signed infinity.

        Raises:
            ValueError: Opposite signed infinities are added.

        Time Complexity:
            O(1) integer operations, plus one gcd if the intermediate numerator
            or denominator exceeds the size threshold.
        """
        if isinstance(other, int):
            other = Rational(other, 1, _should_normalize=False)
        elif not isinstance(other, Rational):
            return NotImplemented
        if self.den == 0 and other.den == 0 and self.num * other.num < 0:
            raise ValueError("inf + (-inf) is undefined")
        if self.den == 0:
            result = Rational(self.num, 0, _should_normalize=True)
            return result
        if other.den == 0:
            result = Rational(other.num, 0, _should_normalize=True)
            return result

        new_num = self.num * other.den + other.num * self.den
        new_den = self.den * other.den
        result = Rational(new_num, new_den, _should_normalize=False)
        result._check_overflow()
        return result

    def __sub__(self, other: object) -> 'Rational':
        """Return the exact difference.

        Args:
            other: Rational or integer operand.

        Returns:
            A new Rational, possibly signed infinity.

        Raises:
            ValueError: Equal signed infinities are subtracted.

        Time Complexity:
            O(1) integer operations, plus one gcd if the intermediate numerator
            or denominator exceeds the size threshold.
        """
        if isinstance(other, int):
            other = Rational(other, 1, _should_normalize=False)
        elif not isinstance(other, Rational):
            return NotImplemented
        if self.den == 0 and other.den == 0 and self.num * other.num > 0:
            raise ValueError("inf - inf is undefined")
        if self.den == 0:
            result = Rational(self.num, 0, _should_normalize=True)
            return result
        if other.den == 0:
            result = Rational(-other.num, 0, _should_normalize=True)
            return result

        new_num = self.num * other.den - other.num * self.den
        new_den = self.den * other.den
        result = Rational(new_num, new_den, _should_normalize=False)
        result._check_overflow()
        return result

    def __mul__(self, other: object) -> 'Rational':
        """Return the exact product.

        Args:
            other: Rational or integer operand.

        Returns:
            A new Rational, possibly signed infinity.

        Raises:
            ValueError: Zero is multiplied by infinity.

        Time Complexity:
            O(1) integer operations, plus one gcd if the intermediate numerator
            or denominator exceeds the size threshold.
        """
        if isinstance(other, int):
            other = Rational(other, 1, _should_normalize=False)
        elif not isinstance(other, Rational):
            return NotImplemented
        if (self.num == 0 and other.den == 0) or (self.den == 0 and other.num == 0):
            raise ValueError("0 * inf is undefined")
        new_num = self.num * other.num
        new_den = self.den * other.den
        result = Rational(new_num, new_den, _should_normalize=False)
        result._check_overflow()
        return result

    def __truediv__(self, other: object) -> 'Rational':
        """Return the exact quotient.

        Args:
            other: Rational or integer operand.

        Returns:
            A new Rational, possibly signed infinity. Finite nonzero division by
            zero returns signed infinity.

        Raises:
            ValueError: The operation is 0/0, inf/0 or inf/inf.

        Time Complexity:
            O(1) integer operations, plus one gcd if the intermediate numerator
            or denominator exceeds the size threshold.
        """
        if isinstance(other, int):
            other = Rational(other, 1, _should_normalize=False)
        elif not isinstance(other, Rational):
            return NotImplemented
        if other.num == 0:
            if self.num == 0:
                raise ValueError("0/0 is undefined")
            if self.den == 0:
                raise ValueError("inf/0 is undefined")
            result = Rational(self.num * other.den, 0, _should_normalize=True)
            return result

        if self.den == 0 and other.den == 0:
            raise ValueError("inf/inf is undefined")
        if self.den == 0:
            return Rational(self.num * other.num, 0)

        new_num = self.num * other.den
        new_den = self.den * other.num
        result = Rational(new_num, new_den, _should_normalize=False)
        result._check_overflow()
        return result

    __radd__ = __add__
    __rmul__ = __mul__

    def __rsub__(self, other: object) -> Rational:
        if not isinstance(other, int):
            return NotImplemented
        return Rational(other) - self

    def __rtruediv__(self, other: object) -> Rational:
        if not isinstance(other, int):
            return NotImplemented
        return Rational(other) / self

    def __floor__(self) -> int:
        if not self.den:
            raise OverflowError("cannot round infinity")
        return self.num // self.den

    def __ceil__(self) -> int:
        if not self.den:
            raise OverflowError("cannot round infinity")
        return -(-self.num // self.den)

    def __int__(self) -> int:
        return self.__ceil__() if self.num < 0 else self.__floor__()

    def reciprocal(self) -> Rational:
        """Return 1/self, including positive infinity for zero and zero for infinity."""
        return Rational(self.den, self.num)

    def __pow__(self, exponent: int) -> Rational:
        """Raise to an integer power, using the reciprocal for negative powers."""
        exponent = index(exponent)
        if exponent < 0:
            return self.reciprocal() ** -exponent
        self.ensure_normalized()
        return Rational(self.num ** exponent, self.den ** exponent)

    def is_integer(self) -> bool:
        """Return whether the value is a finite integer."""
        return self.den != 0 and self.num % self.den == 0

    def is_finite(self) -> bool:
        """Return whether the denominator is nonzero."""
        return self.den != 0

    @staticmethod
    def from_string(text: str) -> Rational:
        """Parse a finite decimal, including scientific notation, without float rounding."""
        value = Decimal(text)
        if not value.is_finite():
            raise ValueError("expected a finite decimal")
        return Rational(*value.as_integer_ratio())

    def to_decimal(self, precision: int = 28) -> Decimal:
        """Round to the given number of significant decimal digits."""
        with localcontext() as ctx:
            ctx.prec = precision
            if not self.den:
                return Decimal("Infinity" if self.num > 0 else "-Infinity")
            return Decimal(self.num) / Decimal(self.den)

    def __bool__(self) -> bool:
        return self.num != 0

    def __abs__(self) -> Rational:
        return -self if self.num < 0 else self

    def __float__(self) -> float:
        if self.den == 0:
            return float('inf') if self.num > 0 else float('-inf')
        return self.num / self.den

    @staticmethod
    def from_finite(value: int | float | Rational) -> Rational:
        """Convert a finite number exactly, including the binary value of a float.

        Time Complexity:
            O(1) for an existing Rational, otherwise one integer ratio conversion and gcd.
        """
        if isinstance(value, Rational):
            if value.is_inf():
                raise ValueError('expected a finite number')
            return value
        if isinstance(value, float) and not isfinite(value):
            raise ValueError('expected a finite number')
        return Rational(*value.as_integer_ratio())

    def as_integer_ratio(self) -> tuple[int, int]:
        """Return the reduced numerator and positive denominator of a finite value."""
        if self.den == 0:
            raise OverflowError('infinity has no finite integer ratio')
        self.ensure_normalized()
        return self.num, self.den

    def __eq__(self, other: object) -> bool:
        if isinstance(other, int):
            return self.den != 0 and self.num == other * self.den
        if not isinstance(other, Rational):
            return NotImplemented
        if self.den == other.den:
            return self.num == other.num
        return self.num * other.den == other.num * self.den

    def __lt__(self, other: object) -> bool:
        if isinstance(other, int):
            return self.num < other * self.den
        if not isinstance(other, Rational):
            return NotImplemented
        if self.den == other.den:
            return self.num < other.num
        return self.num * other.den < other.num * self.den

    def __le__(self, other: object) -> bool:
        if isinstance(other, int):
            return self.num <= other * self.den
        if not isinstance(other, Rational):
            return NotImplemented
        if self.den == other.den:
            return self.num <= other.num
        return self.num * other.den <= other.num * self.den

    def __gt__(self, other: object) -> bool:
        if isinstance(other, int):
            return self.num > other * self.den
        if not isinstance(other, Rational):
            return NotImplemented
        if self.den == other.den:
            return self.num > other.num
        return self.num * other.den > other.num * self.den

    def __ge__(self, other: object) -> bool:
        if isinstance(other, int):
            return self.num >= other * self.den
        if not isinstance(other, Rational):
            return NotImplemented
        if self.den == other.den:
            return self.num >= other.num
        return self.num * other.den >= other.num * self.den

    def __neg__(self) -> 'Rational':
        """Negate this value.

        Returns:
            A new Rational with the opposite sign.

        Time Complexity:
            O(1) integer operations.
        """
        return Rational(-self.num, self.den, _should_normalize=False)

    def __str__(self) -> str:
        """Format the canonical rational value.

        Returns:
            An integer, numerator/denominator, inf or -inf as text.

        Time Complexity:
            O(1) integer operations plus gcd normalization when needed; text formatting
            additionally depends on the number of digits.
        """
        self.ensure_normalized()
        if self.den == 0:
            return "inf" if self.num > 0 else "-inf"
        if self.den == 1:
            return str(self.num)
        return f"{self.num}/{self.den}"

    def __repr__(self) -> str:
        """Format the canonical constructor representation.

        Returns:
            Text of the form Rational(numerator, denominator).

        Time Complexity:
            O(1) integer operations plus gcd normalization when needed; text formatting
            additionally depends on the number of digits.
        """
        self.ensure_normalized()
        return f"Rational({self.num}, {self.den})"

    def is_inf(self) -> bool:
        """
        Return whether this value is signed infinity.

        Returns:
            True for either signed infinity.

        Time Complexity:
            O(1)
        """
        return self.den == 0

    def is_zero(self) -> bool:
        """
        Return whether this value is zero.

        Returns:
            True for finite zero.

        Time Complexity:
            O(1)
        """
        return self.num == 0 and self.den != 0

    def __hash__(self) -> int:
        """Hash the canonical rational value.

        Returns:
            An integer hash; equal Rational values have equal hashes.

        Time Complexity:
            O(1) integer operations, plus gcd normalization when needed.
        """
        self.ensure_normalized()
        if self.den == 1:
            return hash(self.num)
        u = self.num * 2 if self.num >= 0 else -self.num * 2 - 1
        v = self.den * 2 if self.den >= 0 else -self.den * 2 - 1
        s = u + v
        return (s * (s + 1) // 2) + v


class SternBrocotTree:
    """
    Node on the Stern-Brocot tree of positive rational numbers.

    The root is ``1/1``. Each node stores the open rational interval occupied by
    its subtree and the run-length encoded path from the root.

    Attributes:
        _left: Left boundary of the open interval of the subtree.
        _right: Right boundary of the open interval of the subtree.
        _path: Run-length encoded path from the root.
        _depth: Total path length from the root.

    Space Complexity:
        ``O(k)`` where ``k`` is the number of direction runs in the path.

    Complexity Notation:
        ``k`` is the number of run-length encoded direction blocks in a path,
        and ``d`` is the total depth from the root.

    Examples:
        >>> tree = SternBrocotTree(3, 2)
        >>> tree.value()
        Rational(3, 2)
    """

    def __init__(self, num: int | Rational = 1, den: int = 1) -> None:
        """
        Initialize a Stern-Brocot node from a positive finite rational.

        Args:
            num: Numerator, or a ``Rational`` value.
            den: Denominator when ``num`` is an integer.

        Returns:
            None.

        Time Complexity:
            ``O(log max(num, den))``
        """
        self._left = Rational(0, 1)
        self._right = Rational(1, 0)
        self._path: list[tuple[str, int]] = []
        self._depth = 0

        if isinstance(num, Rational):
            num.ensure_normalized()
            num, den = num.num, num.den
        self._set_from_fraction(num, den)

    @staticmethod
    def from_path(path: Sequence[tuple[str, int]]) -> 'SternBrocotTree':
        """
        Build a node from a run-length encoded path.

        Args:
            path: List of ``('L' or 'R', count)`` moves from the root.

        Returns:
            The node reached by following ``path``.

        Time Complexity:
            ``O(len(path))``
        """
        node = SternBrocotTree()
        for direction, count in path:
            node.move_down(direction, count)
        return node

    def _set_from_fraction(self, num: int, den: int) -> None:
        if num <= 0 or den <= 0:
            raise ValueError('Stern-Brocot tree nodes must be positive finite rationals')

        direction = 'L' if num < den else 'R'
        if direction == 'L':
            num, den = den, num
        while den:
            q, r = divmod(num, den)
            self.move_down(direction, q - (1 if r == 0 else 0))
            num, den = den, r
            direction = 'R' if direction == 'L' else 'L'

    def value(self) -> Rational:
        """
        Return the rational number corresponding to this node.

        Returns:
            The mediant of the current subtree bounds.

        Time Complexity:
            ``O(1)``
        """
        return Rational(self._left.num + self._right.num, self._left.den + self._right.den, _should_normalize=False)

    def range(self) -> tuple[Rational, Rational]:
        """
        Return the open interval occupied by this node's subtree.

        Returns:
            The left and right endpoints of the subtree interval.

        Time Complexity:
            ``O(1)``
        """
        return Rational(self._left.num, self._left.den, _should_normalize=False), Rational(self._right.num, self._right.den, _should_normalize=False)

    def path(self) -> list[tuple[str, int]]:
        """
        Return the run-length encoded path from the root.

        Returns:
            List of ``('L' or 'R', count)`` moves from ``1/1``.

        Time Complexity:
            ``O(k)`` where ``k`` is the number of direction runs.
        """
        return [(direction, count) for direction, count in self._path]

    def depth(self) -> int:
        """
        Return the distance from the root ``1/1``.

        Returns:
            The number of edge moves from the root.

        Time Complexity:
            ``O(1)``
        """
        return self._depth

    def move_down(self, direction: str, count: int = 1) -> None:
        """
        Move this node downward by repeating one direction.

        Args:
            direction: ``'L'`` for left child or ``'R'`` for right child.
            count: Number of repeated moves.


        Returns:
            None.

        Raises:
            ValueError: If direction is not L or R, or count is negative.

        Time Complexity:
            ``O(1)``
        """
        if direction not in ('L', 'R'):
            raise ValueError("direction must be 'L' or 'R'")
        if count < 0:
            raise ValueError('count must be nonnegative')
        if count == 0:
            return
        direction_value: str = 'L' if direction == 'L' else 'R'
        count_value: int = count

        if self._path and self._path[-1][0] == direction_value:
            prev_path: tuple[str, int] = self._path[-1]
            self._path[-1] = (prev_path[0], prev_path[1] + count_value)
        else:
            self._path.append((direction_value, count_value))
        self._depth += count_value

        if direction_value == 'L':
            self._right = Rational(
                self._right.num + self._left.num * count_value,
                self._right.den + self._left.den * count_value,
                _should_normalize=False,
            )
        else:
            self._left = Rational(
                self._left.num + self._right.num * count_value,
                self._left.den + self._right.den * count_value,
                _should_normalize=False,
            )

    def move_up(self, count: int = 1) -> bool:
        """
        Move this node toward the root.

        Args:
            count: Number of upward moves.

        Returns:
            ``True`` if the move was valid, otherwise ``False`` and this node is
            left unchanged.

        Time Complexity:
            ``O(k)`` where ``k`` is the number of removed direction runs.
        """
        if count < 0 or count > self._depth:
            return False

        while count:
            last_path = self._path.pop()
            direction: str = last_path[0]
            path_count: int = last_path[1]
            move_count: int = min(count, path_count)
            count -= move_count
            self._depth -= move_count

            if direction == 'L':
                self._right = Rational(
                    self._right.num - self._left.num * move_count,
                    self._right.den - self._left.den * move_count,
                    _should_normalize=False,
                )
            else:
                self._left = Rational(
                    self._left.num - self._right.num * move_count,
                    self._left.den - self._right.den * move_count,
                    _should_normalize=False,
                )

            remaining_count: int = path_count - move_count
            if remaining_count:
                self._path.append((direction, remaining_count))
        return True

    def ancestor(self, depth: int) -> 'SternBrocotTree | None':
        """
        Return the ancestor at a given depth from the root.

        Args:
            depth: Target depth, where the root ``1/1`` has depth ``0``.

        Returns:
            The ancestor node, or ``None`` if ``depth`` is outside this path.

        Time Complexity:
            ``O(k)`` where ``k`` is the number of direction runs in this path.
        """
        node = SternBrocotTree.from_path(self._path)
        if node.move_up(node.depth() - depth):
            return node
        return None

    @staticmethod
    def lca(a: 'SternBrocotTree', b: 'SternBrocotTree') -> 'SternBrocotTree':
        """
        Find the lowest common ancestor of two Stern-Brocot nodes.

        Args:
            a: First node.
            b: Second node.

        Returns:
            The lowest common ancestor of ``a`` and ``b``.

        Time Complexity:
            ``O(k)`` where ``k`` is the common path run length.
        """
        node = SternBrocotTree()
        for (dir_a, count_a), (dir_b, count_b) in zip(a._path, b._path):
            if dir_a != dir_b:
                break
            count = min(count_a, count_b)
            node.move_down(dir_a, count)
            if count_a != count_b:
                break
        return node

    def is_ancestor_of(self, other: 'SternBrocotTree') -> bool:
        """
        Check whether this node is an ancestor of ``other``.

        Args:
            other: Candidate descendant.

        Returns:
            ``True`` if ``other`` is in this node's subtree.

        Time Complexity:
            ``O(1)``
        """
        value = other.value()
        return self._left < value and value < self._right

    def is_descendant_of(self, other: 'SternBrocotTree') -> bool:
        """
        Check whether this node is a descendant of ``other``.

        Args:
            other: Candidate ancestor.

        Returns:
            ``True`` if this node is in ``other``'s subtree.

        Time Complexity:
            ``O(1)``
        """
        return other.is_ancestor_of(self)

    @staticmethod
    def hops(a: 'SternBrocotTree', b: 'SternBrocotTree') -> int:
        """
        Return the tree distance between two nodes.

        Args:
            a: First node.
            b: Second node.

        Returns:
            Number of edges on the path between ``a`` and ``b``.

        Time Complexity:
            ``O(k)`` where ``k`` is the common path run length.
        """
        c = SternBrocotTree.lca(a, b)
        return a.depth() + b.depth() - c.depth() * 2


def continued_fraction_convergents(coefficients: Iterable[int]) -> Iterator[Rational]:
    """Yield successive convergents of a simple continued fraction.

    Time Complexity:
        O(1) integer operations per coefficient.

    Examples:
        >>> list(continued_fraction_convergents([1, 2, 2]))
        [Rational(1, 1), Rational(3, 2), Rational(7, 5)]
    """
    p, q, r, s = 0, 1, 1, 0
    for term in coefficients:
        a = index(term)
        if s and a <= 0:
            raise ValueError('continued fraction tail must be positive')
        p, q, r, s = r, s, a*r+p, a*s+q
        yield Rational(r, s, _should_normalize=False)


def sqrt_continued_fraction(n: int) -> tuple[int, list[int]]:
    """Return (integer part, repeating block) of sqrt(n), with an empty block for squares.

    Time Complexity:
        O(1 + period length) integer operations.

    Examples:
        >>> sqrt_continued_fraction(13)
        (3, [1, 1, 1, 1, 6])
    """
    n = index(n)
    initial = isqrt(n)
    period: list[int] = []
    if initial*initial != n:
        m, den, a = 0, 1, initial
        while True:
            m = den*a-m
            den = (n-m*m)//den
            a = (initial+m)//den
            period.append(a)
            if a == 2*initial:
                break
    return initial, period


@total_ordering
class QuadraticSurd:
    """Exact real (a + b sqrt(D)) / c with nonnegative integer D and nonzero c.

    Arithmetic supports integers and elements with the same radicand.
    Comparisons with rationals and across different radicands are exact. Square radicands
    reduce to rational values.

    Space Complexity:
        O(1) integers.

    Examples:
        >>> x = QuadraticSurd(0, 1, 2)
        >>> (x**2 == 2, (10**20*x).floor())
        (True, 141421356237309504880)
        >>> QuadraticSurd(1, 1, 5, 2).continued_fraction()
        ([], [1])
    """
    def __init__(self, a: int, b: int, D: int, c: int = 1) -> None:
        a, b, c = map(index, (a, b, c))
        self.D = index(D)
        if not c:
            raise ZeroDivisionError('zero denominator')
        root = isqrt(D)
        if root*root == D:
            a, b = a+b*root, 0
        g = gcd(a, b, c) * (1 if c > 0 else -1)
        self.a, self.b, self.c = a//g, b//g, c//g

    def __repr__(self) -> str:
        """Return a constructor expression.

        Time Complexity:
            Linear in the output size apart from integer formatting.
        """
        return f'QuadraticSurd({self.a}, {self.b}, {self.D}, {self.c})'

    def conjugate(self) -> QuadraticSurd:
        """Negate the irrational part.

        Time Complexity:
            O(1) integer operations including gcd and isqrt.
        """
        return QuadraticSurd(self.a, -self.b, self.D, self.c)

    def norm(self) -> Rational:
        """Return the product with the conjugate as a rational.

        Time Complexity:
            O(1) integer operations including gcd.
        """
        return Rational(self.a*self.a-self.D*self.b*self.b, self.c*self.c)

    def reciprocal(self) -> QuadraticSurd:
        """Return the multiplicative inverse of a nonzero value.

        Time Complexity:
            O(1) integer operations including gcd and isqrt.
        """
        return QuadraticSurd(self.c*self.a, -self.c*self.b, self.D,
                             self.a*self.a-self.D*self.b*self.b)

    @staticmethod
    def _sign(a: int, b: int, D: int) -> int:
        if not b:
            return (a > 0)-(a < 0)
        if a*b >= 0:
            return 1 if b > 0 else -1
        diff = a*a-b*b*D
        return ((diff > 0)-(diff < 0)) * (1 if a > 0 else -1)

    def sign(self) -> int:
        """Return -1, 0 or 1 according to the sign.

        Time Complexity:
            O(1) integer operations.
        """
        return self._sign(self.a, self.b, self.D)

    def floor(self) -> int:
        """Return the greatest integer at most this value.

        Time Complexity:
            O(1) integer operations including isqrt.
        """
        t = isqrt(self.b*self.b*self.D)
        return (self.a + (t if self.b >= 0 else -t-1))//self.c

    def ceil(self) -> int:
        """Return the least integer at least this value.

        Time Complexity:
            O(1) integer operations including isqrt.
        """
        return -(-self).floor()

    __floor__ = floor
    __ceil__ = ceil

    def _compare(self, other: object) -> int:
        if isinstance(other, int):
            return self._sign(self.a-self.c*other, self.b, self.D)
        if isinstance(other, Rational):
            if not other.den:
                return -other.sign()
            return self._sign(self.a*other.den-self.c*other.num, self.b*other.den, self.D)
        if not isinstance(other, QuadraticSurd):
            raise TypeError('expected a quadratic surd, rational or integer')
        a, b = self.a*other.c-other.a*self.c, self.b*other.c
        y = other.b*self.c
        # Compare A = a + b sqrt(D) to y sqrt(E) by signs, then by squares.
        s = self._sign(a, b, self.D)
        t = (y > 0)-(y < 0)
        if s != t:
            return 1 if s > t else -1
        return s*self._sign(a*a+b*b*self.D-y*y*other.D, 2*a*b, self.D)

    def __eq__(self, other: object) -> bool:
        """Test exact equality.

        Time Complexity:
            O(1) integer operations.
        """
        if not isinstance(other, (int, Rational, QuadraticSurd)):
            return NotImplemented
        return self._compare(other) == 0

    def __lt__(self, other: Rational | QuadraticSurd | int) -> bool:
        """Compare two values exactly.

        Time Complexity:
            O(1) integer operations.
        """
        return self._compare(other) < 0

    def _coerce(self, other: object) -> QuadraticSurd:
        if isinstance(other, int):
            return QuadraticSurd(other, 0, self.D)
        if not isinstance(other, QuadraticSurd):
            raise TypeError('expected a quadratic surd or an integer')
        if self.D != other.D:
            raise ValueError('different radicands')
        return other

    def __neg__(self) -> QuadraticSurd:
        """Return the additive inverse.

        Time Complexity:
            O(1) integer operations.
        """
        return QuadraticSurd(-self.a, -self.b, self.D, self.c)

    def __add__(self, other: QuadraticSurd | int) -> QuadraticSurd:
        """Add two values.

        Time Complexity:
            O(1) integer operations.
        """
        t = self._coerce(other)
        return QuadraticSurd(self.a*t.c+t.a*self.c, self.b*t.c+t.b*self.c, self.D, self.c*t.c)

    def __sub__(self, other: QuadraticSurd | int) -> QuadraticSurd:
        """Subtract two values.

        Time Complexity:
            O(1) integer operations.
        """
        return self + (-other)

    def __rsub__(self, other: int) -> QuadraticSurd:
        """Subtract this value from an integer.

        Time Complexity:
            O(1) integer operations.
        """
        return -self + other

    def __mul__(self, other: QuadraticSurd | int) -> QuadraticSurd:
        """Multiply two values.

        Time Complexity:
            O(1) integer operations.
        """
        t = self._coerce(other)
        return QuadraticSurd(self.a*t.a+self.b*t.b*self.D, self.a*t.b+self.b*t.a, self.D, self.c*t.c)

    __rmul__ = __mul__
    __radd__ = __add__

    def __truediv__(self, other: QuadraticSurd | int) -> QuadraticSurd:
        """Divide by a nonzero value.

        Time Complexity:
            O(1) integer operations.
        """
        return self * self._coerce(other).reciprocal()

    def __rtruediv__(self, other: int) -> QuadraticSurd:
        """Divide an integer by this nonzero value.

        Time Complexity:
            O(1) integer operations.
        """
        return self.reciprocal() * other

    def __pow__(self, n: int) -> QuadraticSurd:
        """Raise to an integer power using the reciprocal for negative exponents.

        Time Complexity:
            O(log(abs(n) + 2)) integer operations.
        """
        n = index(n)
        x = self.reciprocal() if n < 0 else self
        result = QuadraticSurd(1, 0, self.D)
        n = abs(n)
        while n:
            if n & 1:
                result *= x
            n >>= 1
            if n:
                x *= x
        return result

    def continued_fraction(self) -> tuple[list[int], list[int]]:
        """Return the nonrepeating prefix and the period, empty for rational values.

        Time Complexity:
            O(number of terms returned) integer operations including gcd and isqrt.
        """
        x = self
        terms: list[int] = []
        seen: dict[tuple[int, int, int], int] = {}
        while True:
            key = x.a, x.b, x.c
            if key in seen:
                k = seen[key]
                return terms[:k], terms[k:]
            seen[key] = len(terms)
            a = x.floor()
            terms.append(a)
            if x == a:
                return terms, []
            x = (x-a).reciprocal()

    def limit_denominator(self, bound: int) -> Rational:
        """Return the closest fraction with denominator at most bound, breaking ties downward.

        Time Complexity:
            O(log(bound + 1)) continued fraction steps.

        Examples:
            >>> QuadraticSurd(0, 1, 2).limit_denominator(10)
            Rational(7, 5)
        """
        lo, hi = self.approximation_bounds(bound)
        return lo if self*(2*lo.den*hi.den) <= lo.num*hi.den+hi.num*lo.den else hi

    def approximation_bounds(self, bound: int) -> tuple[Rational, Rational]:
        """Return the tight lower and upper rational bounds with denominator at most bound.

        Time Complexity:
            O(log(bound + 1)) continued fraction steps.
        """
        bound = index(bound)
        if bound < 1:
            raise ValueError('bound must be positive')
        x = self
        p, q, r, s = 0, 1, 1, 0
        while True:
            a = x.floor()
            if q+a*s > bound:
                break
            p, q, r, s = r, s, p+a*r, q+a*s
            if x == a:
                return Rational(r, s), Rational(r, s)
            x = (x-a).reciprocal()
        k = (bound-q)//s
        a1, a2 = Rational(r, s), Rational(p+k*r, q+k*s)
        return (a1, a2) if a1 <= a2 else (a2, a1)


def farey_sequence(order: int) -> Iterator[Rational]:
    """Yield the reduced fractions in [0, 1] with denominator at most order, in order.

    Time Complexity:
        O(1) integer operations per fraction.
    """
    order = index(order)
    if order < 1:
        raise ValueError('order must be positive')
    a, b, c, d = 0, 1, 1, order
    yield Rational(0)
    while c <= order:
        yield Rational(c, d, _should_normalize=False)
        k = (order+b)//d
        a, b, c, d = c, d, k*c-a, k*d-b


def farey_rank(order: int, value: Rational, *, sums: Summatory | None = None) -> int:
    """Return the zero-based index of the largest Farey fraction at most value in [0,1].

    Time Complexity:
        O(sqrt(order)) floor sums and cached Mertens queries.

    Examples:
        >>> farey_rank(5, Rational(1, 2))
        5
    """
    order = index(order)
    if order < 1 or not 0 <= value <= 1:
        raise ValueError('expected positive order and a value in [0,1]')
    a, b = value.as_integer_ratio()
    if sums is None:
        sums = Summatory(order)
    # Excluding 0/1 turns the inclusive count into a zero-based index.
    return sum((sums.mertens(r-1)-sums.mertens(l-1))*floor_sum(q, b, a, a)
               for q, l, r in generate_quotient(order))


def best_lower_approximation(value: Rational | QuadraticSurd, bound: int) -> Rational:
    """Return the largest fraction at most value with denominator through bound.

    Time Complexity:
        O(log(bound + 1)) continued fraction steps.
    """
    return value.approximation_bounds(bound)[0]


def best_upper_approximation(value: Rational | QuadraticSurd, bound: int) -> Rational:
    """Return the smallest fraction at least value with denominator through bound.

    Time Complexity:
        O(log(bound + 1)) continued fraction steps.
    """
    return value.approximation_bounds(bound)[1]


def simplest_fraction(left: Rational | QuadraticSurd, right: Rational | QuadraticSurd, *,
                      include_left: bool = False, include_right: bool = False) -> Rational:
    """Minimize denominator then numerator in a finite interval, open by default.

    Time Complexity:
        O(log(q + 1)) continued fraction steps for the open interval answer of denominator q.

    Examples:
        >>> simplest_fraction(Rational(2, 5), Rational(1, 2))
        Rational(3, 7)
        >>> simplest_fraction(QuadraticSurd(0, 1, 2), QuadraticSurd(0, 1, 3))
        Rational(3, 2)
    """
    # Under x -> 1/(x-a) the endpoints swap. Accumulate the inverse
    # transformations in a unimodular matrix until an integer fits.
    u, v, w, z = 1, 0, 0, 1
    if isinstance(left, Rational) and isinstance(right, Rational):
        a, b = left.as_integer_ratio()
        c, d = right.as_integer_ratio()
        if a*d >= b*c:
            if a*d == b*c and include_left and include_right:
                return Rational(a, b)
            raise ValueError('empty interval')
        while True:
            t, rem = divmod(a, b)
            if (t+1)*d < c:
                p, q = t+1, 1
                break
            if not rem:
                q = d//(c-t*d)+1
                p = t*q+1
                break
            a, b, c, d = d, c-t*d, b, rem
            u, v, w, z = t*u+v, u, t*w+z, w
    else:
        def surd(x: Rational | QuadraticSurd) -> QuadraticSurd:
            if isinstance(x, QuadraticSurd):
                return x
            n, den = x.as_integer_ratio()
            return QuadraticSurd(n, 0, 0, den)

        x, y = surd(left), surd(right)
        if x >= y:
            if x == y and not x.b and include_left and include_right:
                return Rational(x.a, x.c)
            raise ValueError('empty interval')
        while True:
            t = x.floor()
            if t+1 < y:
                p, q = t+1, 1
                break
            if x == t:
                q = (y-t).reciprocal().floor()+1
                p = t*q+1
                break
            x, y = (y-t).reciprocal(), (x-t).reciprocal()
            u, v, w, z = t*u+v, u, t*w+z, w
    result = Rational(u*p+v*q, w*p+z*q)
    for include, endpoint in ((include_left, left), (include_right, right)):
        if not include:
            continue
        if isinstance(endpoint, QuadraticSurd):
            if endpoint.b:
                continue
            n, den = endpoint.a, endpoint.c
        else:
            n, den = endpoint.as_integer_ratio()
        if (den, n) < (result.den, result.num):
            result = Rational(n, den)
    return result


def farey_predecessor(order: int, value: Rational) -> Rational | None:
    """Return the strict predecessor in the Farey sequence, or None at zero.

    Time Complexity:
        O(log(order + 1)) integer operations.
    """
    if index(order) < 1 or not 0 <= value <= 1:
        raise ValueError('expected positive order and a value in [0,1]')
    a, b = value.as_integer_ratio()
    if not a:
        return None
    if b > order:
        return best_lower_approximation(value, order)
    # a*q - b*p = 1 with q as large as allowed.
    q = order - (order-pow(a, -1, b)) % b
    return Rational((a*q-1)//b, q)


def farey_successor(order: int, value: Rational) -> Rational | None:
    """Return the strict successor in the Farey sequence, or None at one.

    Time Complexity:
        O(log(order + 1)) integer operations.
    """
    prev = farey_predecessor(order, 1-value)
    return None if prev is None else 1-prev


def farey_select(order: int, k: int) -> Rational:
    """Return the zero-based k-th Farey fraction, without enumerating the sequence.

    Time Complexity:
        O(log(order + 1)) rank queries with shared Mertens tables.
    """
    order, k = index(order), index(k)
    if order < 1:
        raise ValueError('expected a positive order')
    sums = Summatory(order)
    if not 0 <= k <= sums.totient(order):
        raise IndexError('Farey index out of range')
    if k == 0:
        return Rational(0)
    # Distinct fractions are separated by at least 1/order².
    lo, hi = 0, order*order
    scale = hi
    while hi-lo > 1:
        mid = (lo+hi)//2
        if farey_rank(order, Rational(mid, scale), sums=sums) < k:
            lo = mid
        else:
            hi = mid
    return best_lower_approximation(Rational(hi, scale), order)


def count_fractions(order: int, left: Rational | QuadraticSurd, right: Rational | QuadraticSurd, *,
                    include_left: bool = False, include_right: bool = False) -> int:
    """Count reduced fractions of denominator through order between finite bounds.

    Time Complexity:
        Two rank queries and one totient sum.
    """
    if index(order) < 1 or left > right:
        raise ValueError('expected positive order and ordered bounds')
    sums = Summatory(order)
    # Only the last permitted fraction at or below an endpoint affects its rank.
    lo = left if isinstance(left, Rational) else best_lower_approximation(left, order)
    hi = right if isinstance(right, Rational) else best_lower_approximation(right, order)
    a, b = lo.as_integer_ratio()
    c, d = hi.as_integer_ratio()
    i, r = divmod(a, b)
    j, s = divmod(c, d)
    count = (j-i)*sums.totient(order) if i != j else 0
    count += farey_rank(order, Rational(s, d), sums=sums)-farey_rank(order, Rational(r, b), sums=sums)
    count += int(include_left and b <= order and lo == left)-int(not include_right and d <= order and hi == right)
    return max(0, count)


def egyptian_fraction(value: Rational) -> list[int]:
    """Return distinct increasing unit denominators for a rational in [0,1].

    Time Complexity:
        O(number of terms) integer operations including gcd.
    """
    a, b = value.as_integer_ratio()
    if not 0 <= a <= b:
        raise ValueError('expected a value in [0,1]')
    result: list[int] = []
    while a:
        d = (b+a-1)//a
        result.append(d)
        a, b = a*d-b, b*d
        g = gcd(a, b)
        a, b = a//g, b//g
    return result
