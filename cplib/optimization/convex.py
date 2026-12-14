"""Unimodal searches, the planar geometric median and isotonic regression."""

from collections.abc import Callable, Iterable, Sequence
from math import fsum, hypot, isfinite, sqrt
from operator import index

from cplib.mathematics.rational import Rational


def _check_interval(left: float, right: float, iterations: int) -> None:
    if not isfinite(left) or not isfinite(right) or left > right or iterations < 0:
        raise ValueError('expected ordered finite endpoints and nonnegative iterations')


def _interpolate(left: float, right: float, t: float) -> float:
    if left < 0 < right:
        return (1 - t) * left + t * right
    return left + (right - left) * t


def ternary_search(f: Callable[[float], float], left: float, right: float, *,
                   maximize: bool = False, iterations: int = 100) -> float:
    """Approximate an extremizer of a unimodal function on [left, right].

    Minimize by default. Require strict monotonicity on either side of the
    possibly flat optimum. Return a coordinate, not the function value.

    Time Complexity:
        O(iterations), at most two evaluations per step.

    Space Complexity:
        O(1).

    Examples:
        >>> round(ternary_search(lambda x: -(x - 2)**2, 0, 5, maximize=True), 6)
        2.0
    """
    _check_interval(left, right, iterations)
    for _ in range(iterations):
        x = _interpolate(left, right, 1 / 3)
        y = _interpolate(left, right, 2 / 3)
        if x >= y:
            break
        if (f(x) > f(y)) != maximize:
            left = x
        else:
            right = y
    return _interpolate(left, right, 0.5)


def golden_section_search(f: Callable[[float], float], left: float, right: float, *,
                          maximize: bool = False, iterations: int = 80) -> float:
    """Approximate an extremizer under the same assumptions as ternary_search.

    Time Complexity:
        O(iterations), at most iterations + 1 function evaluations.

    Space Complexity:
        O(1).

    Examples:
        >>> round(golden_section_search(lambda x: (x - 3)**2, -10, 10), 6)
        3.0
    """
    _check_interval(left, right, iterations)
    if not iterations or left == right:
        return _interpolate(left, right, 0.5)
    ratio = (sqrt(5) - 1) / 2
    x = _interpolate(left, right, 1 - ratio)
    y = _interpolate(left, right, ratio)
    fx, fy = f(x), f(y)
    for step in range(iterations):
        if x >= y:
            break
        if (fx > fy) != maximize:
            left, x, fx = x, y, fy
            y = _interpolate(left, right, ratio)
            if step + 1 < iterations:
                fy = f(y)
        else:
            right, y, fy = y, x, fx
            x = _interpolate(left, right, 1 - ratio)
            if step + 1 < iterations:
                fx = f(x)
    return _interpolate(left, right, 0.5)


def discrete_convex_minimize(f: Callable[[int], float], left: int, right: int) -> int:
    """Return the leftmost minimizer of a discrete convex function on [left, right].

    Time Complexity:
        O(log(right - left + 2)) function evaluations.

    Space Complexity:
        O(1).

    Examples:
        >>> discrete_convex_minimize(lambda x: (2*x - 7)**2, 0, 10)
        3
    """
    if left > right:
        raise ValueError('empty interval')
    while left < right:
        mid = (left + right) // 2
        if f(mid) <= f(mid + 1):
            right = mid
        else:
            left = mid + 1
    return left


def fibonacci_search(f: Callable[[int], float], left: int, right: int, *, maximize: bool = False) -> int:
    """Return the leftmost integer optimum on [left, right] using Fibonacci search.

    Minimize by default. Require strict monotonicity outside the optimal plateau.
    The padded tail is never evaluated.

    Time Complexity:
        O(log(right - left + 2)) evaluations, reusing one probe per step.

    Space Complexity:
        O(1).

    Examples:
        >>> fibonacci_search(lambda x: x * (10 - x), 0, 10, maximize=True)
        5
    """
    if left > right:
        raise ValueError('empty interval')
    # The open interval (base, base + b) contains the remaining candidates.
    base = left - 1
    a, b = 1, 2
    while base + b <= right:
        a, b = b, a + b
    cached, value = base, 0.0
    while b > 2:
        x, y = base + b - a, base + a
        fx = value if cached == x else f(x)
        if y > right:
            cached, value = x, fx
        else:
            fy = value if cached == y else f(y)
            if (fx < fy if maximize else fx > fy):
                base, cached, value = x, y, fy
            else:
                cached, value = x, fx
        a, b = b - a, a
    return base + 1


def geometric_median(points: Iterable[tuple[float, float]], *, weights: Iterable[float] | None = None,
                     eps: float = 1e-10, iterations: int = 1000) -> tuple[float, float]:
    """Approximate a point minimizing the weighted sum of Euclidean distances.

    Uses modified Weiszfeld iterations with a safeguarded Newton step and
    a subgradient test at input points. Nonnegative weights
    must have positive total. eps controls the step relative to the data
    spread. The last iterate is returned if the iteration budget expires.

    Time Complexity:
        O(n * (iterations + 1)), or O(n log n) for collinear points.

    Space Complexity:
        O(n).

    Examples:
        >>> geometric_median([(0, 0), (2, 0), (1, 0)])
        (1.0, 0.0)
    """
    if not isfinite(eps) or eps < 0 or iterations < 0:
        raise ValueError('invalid tolerance or iteration count')
    pts = list(points)
    ws = [1.0] * len(pts) if weights is None else list(weights)
    if len(pts) != len(ws) or not ws or any(not isfinite(w) or w < 0 for w in ws) or not max(ws):
        raise ValueError('expected one nonnegative weight per point and positive total weight')
    if any(not isfinite(x) or not isfinite(y) for x, y in pts):
        raise ValueError('expected finite coordinates')
    scale = max(ws)
    data = [(a, b, w / scale) for (a, b), w in zip(pts, ws) if w]
    total = fsum(w for _, _, w in data)
    # A weighted median solves the collinear case directly, even for
    # weights so close that Weiszfeld steps would be vanishingly small.
    ax, ay, _ = min(data)
    bx, by, _ = max(data)
    if (ax, ay) == (bx, by):
        return float(ax), float(ay)
    dx, dy = bx - ax, by - ay
    if all((a - ax) * dy == (b - ay) * dx for a, b, _ in data):
        cumulative = 0.0
        for a, b, w in sorted(data):
            cumulative += w
            if 2 * cumulative >= total:
                return float(a), float(b)

    x = fsum(a * (w / total) for a, _, w in data)
    y = fsum(b * (w / total) for _, b, w in data)
    checked: tuple[float, float] | None = None
    tolerance = eps * max(hypot(a - x, b - y) for a, b, _ in data)
    for _ in range(iterations):
        gx = gy = denom = mass = 0.0
        hxx = hxy = hyy = 0.0
        nearest = float('inf')
        nx, ny = x, y
        for a, b, w in data:
            dx, dy = a - x, b - y
            distance = hypot(dx, dy)
            if distance < nearest:
                nearest, nx, ny = distance, a, b
            if distance == 0:
                mass += w
            else:
                ex, ey = dx / distance, dy / distance
                factor = w / distance
                gx += w * ex
                gy += w * ey
                denom += factor
                hxx += factor * ey * ey
                hxy -= factor * ex * ey
                hyy += factor * ex * ex
        norm = hypot(gx, gy)
        if norm <= mass:
            break
        step = (1 - mass / norm) / denom
        u, v = x + step * gx, y + step * gy
        # Near a 120-degree triangle vertex convergence can be arbitrarily
        # slow. Certify a minimizing input point by its subgradient.
        if checked != (nx, ny):
            checked = nx, ny
            sx = sy = weight = 0.0
            for a, b, w in data:
                dist = hypot(a - nx, b - ny)
                if dist:
                    sx += w * ((a - nx) / dist)
                    sy += w * ((b - ny) / dist)
                else:
                    weight += w
            if hypot(sx, sy) <= weight:
                return float(nx), float(ny)
        # A full Newton step is fast on smooth, nearly flat instances.
        # Keep the Weiszfeld step unless the proposal beats it.
        det = hxx * hyy - hxy * hxy
        if not mass and det > 0:
            tx = x + (hyy * gx - hxy * gy) / det
            ty = y + (hxx * gy - hxy * gx) / det
            if isfinite(tx) and isfinite(ty):
                change = fsum(w * (hypot(a - tx, b - ty) - hypot(a - u, b - v)) for a, b, w in data)
                if change < 0:
                    u, v = tx, ty
        if hypot(u - x, v - y) <= tolerance:
            # Near a data point the denominator can be huge even far from
            # stationarity. Test that point explicitly on the next pass.
            if 0 < nearest <= tolerance and norm > eps * total:
                x, y = nx, ny
                continue
            x, y = u, v
            break
        x, y = u, v
    return x, y


class IsotonicRegression:
    """Fit successive observations by pooling adjacent blocks with unordered means.

    Minimize the sum of weight * (fit - observation)^2 subject to a
    nondecreasing fit. Set increasing=False for a nonincreasing fit.
    Observations may be integers or finite Rational values. Weights are
    positive integers. All fitted values are exact.

    Space Complexity:
        O(n) blocks for n observations.

    Examples:
        >>> fit = IsotonicRegression()
        >>> fit.append(4)
        Rational(4, 1)
        >>> fit.append(1, weight=2)  # The first fitted value also changes.
        Rational(2, 1)
        >>> fit.fitted()
        [Rational(2, 1), Rational(2, 1)]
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
