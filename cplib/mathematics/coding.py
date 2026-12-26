"""Error correction over binary extension fields."""

from collections.abc import Sequence
from operator import index

from cplib.mathematics.convolution import AdditiveFFT
from cplib.mathematics.finite_field import BinaryField, BinaryField8
from cplib.mathematics.polynomial import FormalPowerSeriesBinaryField
from cplib.mathematics.recurrence import berlekamp_massey_binary


class ReedSolomon:
    """Evaluation-form Reed–Solomon code over a binary field.

    The k message symbols are polynomial coefficients in ascending order.
    With systematic=True the first k encoded symbols are the message instead.
    The n distinct evaluation points default to 0 through n-1. All points
    and symbols must be in the field's unsigned range.

    Use None for an erasure. With E erroneous symbols and S erasures,
    recovery is guaranteed for 2E + S <= n - k. Outside that radius decoding
    may raise ValueError or return a different valid message.

    Space Complexity:
        O(n) for the code and O(n log(n+1)) working space.

    Examples:
        >>> code = ReedSolomon(4, 2)
        >>> code.encode([7, 11])
        [7, 12, 17, 26]
        >>> code.decode([None, 12, None, 26])
        [7, 11]
        >>> code.repair([99, 12, 17, 26])
        [7, 12, 17, 26]
    """

    def __init__(self, n: int, k: int, *, field: BinaryField = BinaryField8,
                 points: Sequence[int] | None = None, systematic: bool = False) -> None:
        n, k = index(n), index(k)
        if not 1 <= k <= n <= field.mask+1:
            raise ValueError('expected 1 <= k <= n <= field size')
        self.n, self.k, self.field = n, k, field
        self.systematic = systematic
        self.points = tuple(range(n)) if points is None else tuple(self._symbol(x) for x in points)
        if len(self.points) != n or len(set(self.points)) != n:
            raise ValueError('expected n distinct evaluation points')
        self._fft: AdditiveFFT | None = None
        if not n & (n-1):
            plan = AdditiveFFT(n, field=field)
            if tuple(plan.points) == self.points:
                self._fft = plan

    def _symbol(self, value: int) -> int:
        x = index(value)
        if not 0 <= x <= self.field.mask:
            raise ValueError('symbol outside field')
        return x

    def _evaluate(self, p: FormalPowerSeriesBinaryField) -> list[int]:
        if self._fft is not None:
            return self._fft.forward(p.coef)
        return p.multipoint_evaluation(self.points)

    def encode(self, message: Sequence[int]) -> list[int]:
        """Encode k symbols into n symbols.

        Time Complexity:
            O(n²) field operations or better with fast polynomial products.

        Examples:
            >>> ReedSolomon(4, 2, systematic=True).encode([7, 12])
            [7, 12, 17, 26]
        """
        if len(message) != self.k:
            raise ValueError('expected k message symbols')
        values = [self._symbol(x) for x in message]
        if self.systematic:
            p = FormalPowerSeriesBinaryField.interpolate(self.points[:self.k], values, field=self.field)
        else:
            p = FormalPowerSeriesBinaryField(values, field=self.field)
        return self._evaluate(p)

    def _locate(self, pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
        # Puncture the erased positions. For the remaining r points let
        # P(X) = product(X+x_i). The Lagrange coefficient of X^(r-1) in
        # X^t f(X) is zero for t < r-k, so only errors contribute below.
        mul = self.field.multiply
        syndrome = [0]*(len(pairs)-self.k)
        for x, y in pairs:
            if not y:
                continue
            denom = 1
            for z, _ in pairs:
                if z != x:
                    denom = mul(denom, x ^ z)
            value = self.field.divide(y, denom)
            for i in range(len(syndrome)):
                syndrome[i] ^= value
                value = mul(value, x)

        # A weighted sum of powers has the error points as characteristic
        # roots. Evaluate the monic polynomial directly to include x=0.
        locator = berlekamp_massey_binary(syndrome, field=self.field)
        errors = len(locator)-1
        if 2*errors > len(syndrome):
            raise ValueError('too many errors')
        good: list[tuple[int, int]] = []
        for x, y in pairs:
            v = 1
            for i in range(1, len(locator)):
                v = mul(v, x) ^ locator[i]
            if v:
                good.append((x, y))
        if len(good) != len(pairs)-errors:
            raise ValueError('invalid error locations')
        return good

    def _recover(self, received: Sequence[int | None]) -> tuple[list[int], list[int]]:
        if len(received) != self.n:
            raise ValueError('expected n received symbols')
        known = [(i, self._symbol(y)) for i, y in enumerate(received) if y is not None]
        if len(known) < self.k:
            raise ValueError('too many erasures')
        pairs = [(self.points[i], y) for i, y in known]
        # First try interpolation alone. This covers erasures without the
        # quadratic syndrome computation. Verify any candidate in full.
        for attempt in range(2):
            good = self._locate(pairs) if attempt else pairs
            xs, ys = zip(*good[:self.k])
            p = FormalPowerSeriesBinaryField.interpolate(xs, ys, field=self.field)
            word = self._evaluate(p)
            errors = sum(word[i] != y for i, y in known)
            if 2*errors <= len(pairs)-self.k:
                message = word[:self.k] if self.systematic else p.coef + [0]*(self.k-len(p))
                return message, word
        raise ValueError('no codeword within the correction radius')

    def decode(self, received: Sequence[int | None]) -> list[int]:
        """Recover the k message symbols, using None for missing symbols.

        Time Complexity:
            O(n²) field operations.
        """
        return self._recover(received)[0]

    def repair(self, received: Sequence[int | None]) -> list[int]:
        """Recover the complete n-symbol codeword, using None for missing symbols.

        Time Complexity:
            O(n²) field operations.
        """
        return self._recover(received)[1]
