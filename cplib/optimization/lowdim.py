"""Randomized incremental linear programming in two and three dimensions."""

from collections.abc import Iterable
from math import lcm
from random import Random

from cplib.mathematics.rational import Rational
from cplib.optimization.linear import LPNumber, OptimizationResult


def _boxed_lp(rows: list[tuple[int, int, int]], p: int, q: int, size: int) -> tuple[int, int, int] | None:
    # Homogeneous coordinates (x/z, y/z). Break objective ties by x, then y.
    x, y, z = size if p >= 0 else -size, size if q >= 0 else -size, 1
    prior = [(1, 0, size), (-1, 0, size), (0, 1, size), (0, -1, size)]
    for a, b, c in rows:
        if a * x + b * y > c * z:
            norm = a * a + b * b
            if not norm:
                return None
            # The new optimum lies on the boundary. Intersect earlier
            # inequalities with (a*c + b*t, b*c - a*t) / norm.
            lower = upper = 0
            ld = ud = 0
            for u, v, w in prior:
                k = u * b - v * a
                h = w * norm - (u * a + v * b) * c
                if k > 0:
                    if not ud or h * ud < upper * k:
                        upper, ud = h, k
                elif k < 0:
                    if not ld or -h * ld > lower * -k:
                        lower, ld = -h, -k
                elif h < 0:
                    return None
            if lower * ud > upper * ld:
                return None
            t, d = (upper, ud) if (p * b - q * a, b, -a) > (0, 0, 0) else (lower, ld)
            x, y, z = a * c * d + b * t, b * c * d - a * t, norm * d
        prior.append((a, b, c))
    return x, y, z


def linear_programming_2d(constraints: Iterable[tuple[int, int, int]], objective: tuple[int, int],
                          *, minimize: bool = False, seed: int | None = None) -> OptimizationResult:
    """Optimize p*x + q*y over unrestricted reals with integer half-planes a*x + b*y <= c.

    Each constraint is (a, b, c), and objective is (p, q). Returns exact
    fractions. Add (-1, 0, 0) and (0, -1, 0) for nonnegative variables.

    Time Complexity:
        Expected O(m) integer operations for m constraints, worst case O(m^2).
    Space Complexity:
        O(m).

    Examples:
        >>> linear_programming_2d([(2, 1, 4), (1, 2, 4)], (1, 1)).value
        Rational(8, 3)
    """
    rows = list(constraints)
    p, q = objective
    if minimize:
        p, q = -p, -q
    # Cramer's rule bounds every vertex by 2*B^2. A feasible region
    # without vertices is a strip, a half-plane, a line or the entire
    # plane, and has an optimum inside this box whenever one exists.
    bound = max((max(abs(a), abs(b), abs(c)) for a, b, c in rows), default=0)
    size = 2 * bound * bound + 1
    Random(seed).shuffle(rows)
    point = _boxed_lp(rows, p, q, size)
    if point is None:
        return OptimizationResult('INFEASIBLE')
    x, y, z = point
    value = Rational(p * x + q * y, z)
    if max(abs(x), abs(y)) == size * z:
        # A ray improving the objective also improves it in any larger box.
        larger = _boxed_lp(rows, p, q, 2 * size)
        assert larger is not None
        u, v, w = larger
        if p * u + q * v > value * w:
            return OptimizationResult('UNBOUNDED')
    return OptimizationResult('OPTIMAL', -value if minimize else value, [Rational(x, z), Rational(y, z)])


def _integer_plane(a: LPNumber, b: LPNumber, c: LPNumber, d: LPNumber) -> tuple[int, int, int, int]:
    if isinstance(a, int) and isinstance(b, int) and isinstance(c, int) and isinstance(d, int):
        return a, b, c, d
    ratios = [Rational.from_finite(v).as_integer_ratio() for v in (a, b, c, d)]
    scale = lcm(*(den for _, den in ratios))
    x, y, z, w = (num * (scale // den) for num, den in ratios)
    return x, y, z, w


def _boxed_lp_3d(rows: list[tuple[int, int, int, int]], objective: tuple[int, int, int],
                 size: int) -> tuple[int, int, int, int] | None:
    point = [size if v >= 0 else -size for v in objective]
    den = 1
    for index, plane in enumerate(rows):
        a, b, c, d = plane
        if a * point[0] + b * point[1] + c * point[2] <= d * den:
            continue
        if not (a or b or c):
            return None
        # Eliminate the last nonzero coordinate. With that choice the 2D
        # solver's lexicographic ties agree with the original x,y,z order.
        i, j, k = (0, 1, 2) if c else (0, 2, 1) if b else (1, 2, 0)
        sign = 1 if plane[k] > 0 else -1
        u, v, w, h = sign * plane[i], sign * plane[j], abs(plane[k]), sign * d
        # x[k] = (h - u*x[i] - v*x[j]) / w. Include its two box faces.
        projected = [(u, v, size * w + h), (-u, -v, size * w - h)]
        for t in range(index):
            row = rows[t]
            projected.append((w * row[i] - u * row[k], w * row[j] - v * row[k], w * row[3] - h * row[k]))
        p = w * objective[i] - u * objective[k]
        q = w * objective[j] - v * objective[k]
        result = _boxed_lp(projected, p, q, size)
        if result is None:
            return None
        x, y, z = result
        point[i], point[j], point[k] = w * x, w * y, h * z - u * x - v * y
        den = w * z
    return point[0], point[1], point[2], den


def linear_programming_3d(constraints: Iterable[tuple[LPNumber, LPNumber, LPNumber, LPNumber]],
                          objective: tuple[LPNumber, LPNumber, LPNumber], *,
                          minimize: bool = False, seed: int | None = None) -> OptimizationResult:
    """Optimize a linear form over unrestricted x,y,z subject to a*x + b*y + c*z <= d.

    Each row is (a, b, c, d). Integer and Rational inputs are exact. Finite
    floats are interpreted as their exact binary values. Returns fractions.

    Time Complexity:
        Expected O(m) integer operations for m constraints, worst case O(m^3).
    Space Complexity:
        O(m).

    Examples:
        >>> rows = [(1, 0, 0, 3), (0, 1, 0, 4), (0, 0, 2, 1)]
        >>> linear_programming_3d(rows, (1, 1, 1)).value
        Rational(15, 2)
    """
    rows = [_integer_plane(*row) for row in constraints]
    p, q, r, _ = _integer_plane(*objective, 0)
    direction = (-p, -q, -r) if minimize else (p, q, r)
    # Cramer's rule after adding coordinate planes to remove lineality:
    # a finite optimum has a representative with coordinates <= 6*B^3
    # in absolute value. The same bound works for feasibility alone.
    bound = max((max(abs(a), abs(b), abs(c), abs(d)) for a, b, c, d in rows), default=0)
    size = 6 * bound**3 + 1
    Random(seed).shuffle(rows)
    point = _boxed_lp_3d(rows, direction, size)
    if point is None:
        return OptimizationResult('INFEASIBLE')
    x, y, z, den = point
    if max(abs(x), abs(y), abs(z)) == size * den:
        larger = _boxed_lp_3d(rows, direction, 2 * size)
        assert larger is not None
        a, b, c, other = larger
        p, q, r = direction
        if (p * a + q * b + r * c) * den > (p * x + q * y + r * z) * other:
            return OptimizationResult('UNBOUNDED')
    value = (Rational.from_finite(objective[0]) * x + Rational.from_finite(objective[1]) * y + Rational.from_finite(objective[2]) * z) / den
    return OptimizationResult('OPTIMAL', value, [Rational(x, den), Rational(y, den), Rational(z, den)])
