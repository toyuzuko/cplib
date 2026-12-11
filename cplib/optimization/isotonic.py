"""Exact weighted least-squares isotonic regression on a sequence."""

from collections.abc import Sequence
from operator import index

from cplib.mathematics.rational import Rational


class IsotonicRegression:
    """Fit successive observations by pooling adjacent blocks with unordered means.

    Minimize the sum of weight * (fit - observation)^2 subject to a
    nondecreasing fit. Set increasing=False for a nonincreasing fit.
    Observations may be integers or finite Rational values. Weights are
    positive integers. All fitted values are exact.

    Space Complexity:
        O(n) blocks for n observations.
    """

    def __init__(self, *, increasing: bool = True) -> None:
        self._increasing = increasing
        # Each block stores its length, total weight, and weighted mean.
        self._blocks: list[tuple[int, int, Rational]] = []

    def append(self, value: int | Rational, weight: int = 1) -> Rational:
        """Append an observation and return the fitted value at the new endpoint.

        For a nondecreasing fit this is the largest weighted suffix average.

        Time Complexity:
            Amortized O(1) arithmetic operations.
        """
        weight = index(weight)
        if weight <= 0:
            raise ValueError('weights must be positive')
        mean = value if isinstance(value, Rational) else Rational(index(value), 1)
        if mean.den == 0:
            raise ValueError('observations must be finite')
        length = 1
        while self._blocks:
            size, mass, previous = self._blocks[-1]
            violates = mean < previous if self._increasing else previous < mean
            if not violates:
                break
            self._blocks.pop()
            mean = (previous * mass + mean * weight) / (mass + weight)
            length += size
            weight += mass
        self._blocks.append((length, weight, mean))
        return mean

    def fitted(self) -> list[Rational]:
        """Return the current fitted sequence in O(n) time and output space."""
        result: list[Rational] = []
        for length, _, mean in self._blocks:
            result.extend([mean] * length)
        return result


def isotonic_regression(values: Sequence[int | Rational], weights: Sequence[int] | None = None,
                        *, increasing: bool = True) -> list[Rational]:
    """Return the weighted least-squares monotone fit, with unit weights by default.

    Time Complexity:
        O(n) arithmetic operations.
    Space Complexity:
        O(n).

    Examples:
        >>> isotonic_regression([4, 1, 5], [1, 3, 2])
        [Rational(7, 4), Rational(7, 4), Rational(5, 1)]
    """
    if weights is not None and len(weights) != len(values):
        raise ValueError('expected one weight per observation')
    model = IsotonicRegression(increasing=increasing)
    for i, value in enumerate(values):
        model.append(value, 1 if weights is None else weights[i])
    return model.fitted()
