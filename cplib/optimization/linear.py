"""Dense two-phase simplex with floating-point or rational arithmetic."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from copy import copy
from math import isfinite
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
    """
    status: _Status
    value: LPNumber | None = None
    solution: list[LPNumber] | None = None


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

    def branch(self: _Tableau[Rational], var: int, negative: int | None, sign: int, rhs: int) -> _Tableau[Rational] | None:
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
    """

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

    def _tableau(self, c: list[LPNumber], convert: Callable[[LPNumber], _T], eps: _T) -> tuple[_Tableau[_T], dict[int, int]]:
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
        return _Tableau(matrix, objective, eps, convert(1)), neg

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
