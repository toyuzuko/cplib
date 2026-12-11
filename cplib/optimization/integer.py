"""Exact branch and bound for small integer and mixed-integer linear programs."""

from collections.abc import Iterable
from math import gcd, lcm

from cplib.mathematics.rational import Rational

from cplib.optimization.linear import LinearProgramming, LPNumber, OptimizationResult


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
