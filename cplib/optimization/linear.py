"""Dense simplex, mixed-integer programming and low-dimensional linear programming."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from copy import copy
from math import gcd, isfinite, lcm
from random import Random
from typing import Generic, Literal, NamedTuple, TypeVar

from cplib.mathematics.rational import Rational

LPNumber = int | float | Rational
_T = TypeVar("_T", float, Rational)
_Status = Literal['OPTIMAL', 'INFEASIBLE', 'UNBOUNDED', 'LIMIT']


class OptimizationResult(NamedTuple):
    """Objective and a primal optimizer, or a status explaining their absence.

    Only a limited integer search can return a nonoptimal incumbent.
    Infeasible and unbounded problems have no value or solution.

    Space Complexity:
        O(n) for n variables.

    Examples:
        >>> result = LinearProgramming(1).maximize([1])
        >>> result.status, result.value, result.solution
        ('UNBOUNDED', None, None)
    """
    status: _Status
    value: LPNumber | None = None
    solution: list[LPNumber] | None = None


class LinearProgramming:
    """Solve a dense linear program by two-phase simplex.

    Variables default to [0, infinity). Use None for an absent bound.
    With exact=True, integers and Rational inputs retain full precision.
    Float inputs in exact mode represent their exact binary values.

    Time Complexity:
        O((m+1)(n+1)) arithmetic operations per pivot, exponentially many
        pivots in the worst case. m includes explicit bounds.

    Space Complexity:
        O((m+1)(n+1)).

    Examples:
        >>> lp = LinearProgramming(2, exact=True)
        >>> lp.add_leq([2, 1], 4)
        >>> lp.add_leq([1, 2], 4)
        >>> lp.maximize([3, 2]).value
        Rational(20, 3)
        >>> lp.set_bounds(0, lower=1, upper=None)
        >>> lp.minimize([3, 2]).value
        Rational(3, 1)
    """

    class _Tableau(Generic[_T]):
        """Dictionary with basic = rhs - coefficients * nonbasic, objective last."""

        def __init__(self, rows: list[list[_T]], objective: list[_T], eps: _T, one: _T) -> None:
            n = len(objective)
            self.basic = list(range(n, n + len(rows)))
            self.free = list(range(n))
            self.rows: list[list[_T]] = rows
            self.one: _T = one
            self.zero: _T = one - one
            self.rows.append([-x for x in objective] + [self.zero])
            self.eps: _T = eps

        def _pivot(self, i: int, j: int) -> None:
            row = self.rows[i]
            inv = self.one / row[j]
            row[j] = self.one
            for k in range(len(row)):
                row[k] *= inv
            for r, other in enumerate(self.rows):
                if r == i or not other[j]:
                    continue
                factor = other[j]
                other[j] = self.zero
                for k in range(len(row)):
                    other[k] -= factor * row[k]
            self.free[j], self.basic[i] = self.basic[i], self.free[j]

        def _primal(self) -> bool:
            # Bland's rule breaks ties by variable ID, including slack variables.
            while True:
                cost = self.rows[-1]
                j = min((j for j in range(len(self.free)) if cost[j] < -self.eps),
                        key=self.free.__getitem__, default=-1)
                if j < 0:
                    return True
                i = min((i for i in range(len(self.basic)) if self.rows[i][j] > self.eps),
                        key=lambda i: (self.rows[i][-1] / self.rows[i][j], self.basic[i]), default=-1)
                if i < 0:
                    return False
                self._pivot(i, j)

        def solve(self) -> _Status:
            if self.basic:
                i = min(range(len(self.basic)), key=lambda i: self.rows[i][-1])
                if self.rows[i][-1] < -self.eps:
                    # Add one artificial variable t to all slacks and maximize -t.
                    one = self.one
                    for row in self.rows[:-1]:
                        row.insert(-1, -one)
                    self.rows[-1].insert(-1, self.zero)
                    self.rows.append([self.zero] * len(self.free) + [one, self.zero])
                    self.free.append(-1)
                    self._pivot(i, len(self.free) - 1)
                    if not self._primal() or self.rows[-1][-1] < -self.eps:
                        return 'INFEASIBLE'
                    self.rows.pop()
                    if -1 in self.basic:
                        i = self.basic.index(-1)
                        j = max(range(len(self.free)), key=lambda j: abs(self.rows[i][j]))
                        if self.rows[i][j] > self.eps or self.rows[i][j] < -self.eps:
                            self._pivot(i, j)
                        else:
                            self.basic.pop(i)
                            self.rows.pop(i)
                    if -1 in self.free:
                        j = self.free.index(-1)
                        self.free.pop(j)
                        for row in self.rows:
                            row.pop(j)
            return 'OPTIMAL' if self._primal() else 'UNBOUNDED'

        def solution(self, n: int, negatives: dict[int, int]) -> list[_T]:
            values = {v: self.rows[i][-1] for i, v in enumerate(self.basic)}
            return [values.get(i, self.zero) - values.get(negatives.get(i, -1), self.zero) for i in range(n)]

        def branch(
            self: LinearProgramming._Tableau[Rational], var: int, negative: int | None, sign: int, rhs: int
        ) -> LinearProgramming._Tableau[Rational] | None:
            """Add sign * x[var] <= rhs to an exact optimum and run dual simplex."""
            child = copy(self)
            child.basic = self.basic.copy()
            child.free = self.free.copy()
            child.rows = [r.copy() for r in self.rows]
            cut = [self.zero] * len(self.free)
            cut.append(Rational(rhs, 1))
            for v, coefficient in ((var, sign), (negative, -sign)):
                if v is None:
                    continue
                if v in self.free:
                    cut[self.free.index(v)] += coefficient
                else:
                    row = self.rows[self.basic.index(v)]
                    for j in range(len(cut)):
                        cut[j] -= coefficient * row[j]
            child.basic.append(len(self.basic) + len(self.free))
            child.rows.insert(-1, cut)
            while True:
                i = min((i for i in range(len(child.basic)) if child.rows[i][-1] < 0),
                        key=child.basic.__getitem__, default=-1)
                if i < 0:
                    return child
                row = child.rows[i]
                cost = child.rows[-1]
                j = min((j for j in range(len(child.free)) if row[j] < 0),
                        key=lambda j: (-cost[j] / row[j], child.free[j]), default=-1)
                if j < 0:
                    return None
                child._pivot(i, j)

    def __init__(self, n: int, *, exact: bool = False, eps: float = 1e-9) -> None:
        if n < 0 or not isfinite(eps) or eps < 0:
            raise ValueError('invalid dimension or tolerance')
        self.n = n
        self._exact = exact
        self._eps = 0.0 if exact else eps
        self._rows: list[list[LPNumber]] = []
        self._bounds: list[tuple[LPNumber | None, LPNumber | None]] = [(0, None)] * n

    def _number(self, x: LPNumber) -> LPNumber:
        if (isinstance(x, Rational) and x.is_inf()) or (isinstance(x, float) and not isfinite(x)):
            raise ValueError('coefficients must be finite')
        return x

    def _vector(self, a: Sequence[LPNumber]) -> list[LPNumber]:
        if len(a) != self.n:
            raise ValueError('wrong number of coefficients')
        return [self._number(x) for x in a]

    def add_leq(self, a: Sequence[LPNumber], b: LPNumber) -> None:
        """Add a dot x <= b."""
        self._rows.append(self._vector(a) + [self._number(b)])

    def add_geq(self, a: Sequence[LPNumber], b: LPNumber) -> None:
        """Add a dot x >= b."""
        self._rows.append([-x for x in self._vector(a)] + [-self._number(b)])

    def add_eq(self, a: Sequence[LPNumber], b: LPNumber) -> None:
        """Add a dot x == b."""
        self.add_leq(a, b)
        self.add_geq(a, b)

    def set_bounds(self, i: int, lower: LPNumber | None, upper: LPNumber | None) -> None:
        """Replace both bounds on variable i. Contradictory bounds imply infeasibility."""
        if not 0 <= i < self.n:
            raise IndexError(i)
        self._bounds[i] = (None if lower is None else self._number(lower),
                           None if upper is None else self._number(upper))

    def _tableau(
        self, c: list[LPNumber], convert: Callable[[LPNumber], _T], eps: _T
    ) -> tuple[LinearProgramming._Tableau[_T], dict[int, int]]:
        # Split variables that can be negative into a difference of two columns.
        neg: dict[int, int] = {}
        rows = self._rows.copy()
        for i, (lo, hi) in enumerate(self._bounds):
            if lo is None or lo < 0:
                neg[i] = self.n + len(neg)
            if lo is not None and lo != 0:
                row: list[LPNumber] = [0] * self.n
                row[i] = -1
                rows.append(row + [-lo])
            if hi is not None:
                row = [0] * self.n
                row[i] = 1
                rows.append(row + [hi])
        matrix: list[list[_T]] = []
        for row in rows:
            coefficients = [convert(v) for v in row[:-1]]
            matrix.append(coefficients + [-coefficients[i] for i in neg] + [convert(row[-1])])
        objective = [convert(v) for v in c] + [-convert(c[i]) for i in neg]
        return LinearProgramming._Tableau(matrix, objective, eps, convert(1)), neg

    def _solve(self, c: list[LPNumber]) -> OptimizationResult:
        if self._exact:
            tab, neg = self._tableau(c, Rational.from_finite, Rational(0, 1))
        else:
            tab, neg = self._tableau(c, float, self._eps)
        status = tab.solve()
        if status != 'OPTIMAL':
            return OptimizationResult(status)
        return OptimizationResult(status, tab.rows[-1][-1], list(tab.solution(self.n, neg)))

    def maximize(self, c: Sequence[LPNumber]) -> OptimizationResult:
        """Maximize c dot x without changing the model."""
        return self._solve(self._vector(c))

    def minimize(self, c: Sequence[LPNumber]) -> OptimizationResult:
        """Minimize c dot x without changing the model."""
        result = self._solve([-x for x in self._vector(c)])
        return result if result.value is None else result._replace(value=-result.value)


class IntegerProgramming(LinearProgramming):
    """Solve a rational MILP with exact LP bounds and dual simplex warm starts.

    All variables are integral by default. Supply integer_variables to select a
    subset, or use set_integer and set_binary. A node limit prevents indefinite
    branching on unbounded domains. LIMIT never certifies optimality.

    Time Complexity:
        Exponential in the worst case, with O((m+d+1)(n+1)) arithmetic
        operations per pivot at depth d. Rational bit lengths can grow.

    Space Complexity:
        O((d+1)(m+d+1)(n+1)) for depth-first search to depth d.

    Examples:
        >>> ip = IntegerProgramming(2)
        >>> ip.add_leq([2, 1], 4)
        >>> ip.add_leq([1, 2], 4)
        >>> ip.maximize([3, 2]).solution
        [2, 0]
        >>> ip.set_binary(0)
        >>> ip.maximize([3, 2]).solution
        [1, 1]
    """

    def __init__(self, n: int, *, integer_variables: Iterable[int] | None = None,
                 node_limit: int | None = 10000) -> None:
        super().__init__(n, exact=True)
        if node_limit is not None and node_limit < 1:
            raise ValueError('node_limit must be positive')
        self.node_limit = node_limit
        self._integer = [integer_variables is None] * n
        if integer_variables is not None:
            for i in integer_variables:
                self.set_integer(i)

    def set_integer(self, i: int, enabled: bool = True) -> None:
        """Require integrality, or allow continuous values if disabled."""
        if not 0 <= i < self.n:
            raise IndexError(i)
        self._integer[i] = enabled

    def set_binary(self, i: int) -> None:
        """Mark variable i integral and replace its bounds with [0, 1]."""
        self.set_integer(i)
        self.set_bounds(i, 0, 1)

    def _solve(self, c: list[LPNumber]) -> OptimizationResult:
        root, neg = self._tableau(c, Rational.from_finite, Rational(0, 1))
        # For an integer-only row, the left side is a multiple of the
        # rational gcd. Tighten before branching, including on equalities
        # like 2*x - 2*y = 1 that would otherwise allow infinite branching.
        for row in root.rows[:-1]:
            numerator, denominator = 0, 1
            for i, coefficient in enumerate(row[:self.n]):
                if not coefficient:
                    continue
                if not self._integer[i]:
                    break
                num, den = coefficient.as_integer_ratio()
                numerator = gcd(numerator, num)
                denominator = lcm(denominator, den)
            else:
                if numerator:
                    step = Rational(numerator, denominator)
                    multiple = row[-1] / step
                    row[-1] = (multiple.num // multiple.den) * step
        status = root.solve()
        if status == 'INFEASIBLE':
            return OptimizationResult('INFEASIBLE')
        unbounded = status == 'UNBOUNDED'
        if unbounded:
            # A rational improving ray can be scaled to integral steps. First
            # prove that a mixed-integer feasible starting point exists.
            root.rows[-1] = [Rational(0, 1)] * (len(root.free) + 1)
        indices = [i for i, flag in enumerate(self._integer) if flag]
        best = OptimizationResult('INFEASIBLE')
        best_bound: Rational | None = None
        stack = [root]
        visited = 0
        while stack:
            tab = stack.pop()
            bound = tab.rows[-1][-1]
            if best_bound is not None and bound <= best_bound:
                continue
            if self.node_limit is not None and visited >= self.node_limit:
                return best._replace(status='LIMIT')
            visited += 1
            x = tab.solution(self.n, neg)
            # Prefer a variable far from either adjacent integer.
            def fractionality(k: int) -> Rational:
                value = x[k]
                remainder = value.num % value.den
                return Rational(min(remainder, value.den - remainder), value.den)

            i = max(indices, key=fractionality, default=-1)
            if i < 0 or x[i].num % x[i].den == 0:
                if unbounded:
                    return OptimizationResult('UNBOUNDED')
                solution: list[LPNumber] = list(x)
                for k in indices:
                    solution[k] = x[k].num // x[k].den
                num, den = bound.as_integer_ratio()
                best_bound = bound
                best = OptimizationResult('OPTIMAL', num if den == 1 else bound, solution)
                continue
            lo = x[i].num // x[i].den
            for sign, rhs in ((1, lo), (-1, -lo - 1)):
                child = tab.branch(i, neg.get(i), sign, rhs)
                if child is not None:
                    stack.append(child)
        return best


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

    def integer_plane(a: LPNumber, b: LPNumber, c: LPNumber, d: LPNumber) -> tuple[int, int, int, int]:
        if isinstance(a, int) and isinstance(b, int) and isinstance(c, int) and isinstance(d, int):
            return a, b, c, d
        ratios = [Rational.from_finite(v).as_integer_ratio() for v in (a, b, c, d)]
        scale = lcm(*(den for _, den in ratios))
        x, y, z, w = (num * (scale // den) for num, den in ratios)
        return x, y, z, w

    def boxed_lp_3d(rows: list[tuple[int, int, int, int]], objective: tuple[int, int, int],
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

    rows = [integer_plane(*row) for row in constraints]
    p, q, r, _ = integer_plane(*objective, 0)
    direction = (-p, -q, -r) if minimize else (p, q, r)
    # Cramer's rule after adding coordinate planes to remove lineality:
    # a finite optimum has a representative with coordinates <= 6*B^3
    # in absolute value. The same bound works for feasibility alone.
    bound = max((max(abs(a), abs(b), abs(c), abs(d)) for a, b, c, d in rows), default=0)
    size = 6 * bound**3 + 1
    Random(seed).shuffle(rows)
    point = boxed_lp_3d(rows, direction, size)
    if point is None:
        return OptimizationResult('INFEASIBLE')
    x, y, z, den = point
    if max(abs(x), abs(y), abs(z)) == size * den:
        larger = boxed_lp_3d(rows, direction, 2 * size)
        assert larger is not None
        a, b, c, other = larger
        p, q, r = direction
        if (p * a + q * b + r * c) * den > (p * x + q * y + r * z) * other:
            return OptimizationResult('UNBOUNDED')
    value = (Rational.from_finite(objective[0]) * x + Rational.from_finite(objective[1]) * y + Rational.from_finite(objective[2]) * z) / den
    return OptimizationResult('OPTIMAL', value, [Rational(x, den), Rational(y, den), Rational(z, den)])
