"""Compile ordered pair scores into polynomial sums on intervals."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from operator import index
from typing import Any

from cplib.datastructure.fenwicktree import FenwickTree

_Poly = dict[tuple[int, int], int]
_Test = tuple[int, int, int]  # a*x + b*y + c <= 0
_Score = Callable[[Any, Any], Any]


@dataclass(frozen=True)
class PairSumPlan:
    """An exact case split and the powers of earlier values required by the score.

    Space Complexity:
        O(s) for s compiled tests and monomials.
    """

    _pieces: tuple[tuple[tuple[_Test, ...], _Poly], ...]
    powers: tuple[int, ...]
    status = 'PROVEN'

    @property
    def method(self) -> str:
        """Return the data structure selected by the comparisons."""
        return 'fenwick' if any(a for tests, _ in self._pieces for a, _, _ in tests) else 'prefix'

    def report(self) -> str:
        """Describe the cost for a fixed expression."""
        cost = 'O(n log(n+1)) time O(n) space' if self.method == 'fenwick' else 'O(n) time O(1) space'
        return f'{self.status} method={self.method} powers={self.powers} {cost}'

    def evaluate(self, values: Sequence[int]) -> int:
        """Evaluate the score over i < j without reordering the input."""
        ordered = self.method == 'fenwick'
        keys = sorted(set(values)) if ordered else []
        trees = {p: FenwickTree(len(keys)) for p in self.powers} if ordered else {}
        totals = dict.fromkeys(self.powers, 0)
        answer = 0
        for value in values:
            y = index(value)
            for tests, terms in self._pieces:
                lo, hi = 0, len(keys)
                for a, b, c in tests:
                    limit = -b * y - c
                    if a > 0:
                        hi = min(hi, bisect_right(keys, limit // a))
                    elif a < 0:
                        lo = max(lo, bisect_left(keys, -(limit // -a)))
                    elif limit < 0:
                        break
                else:
                    if ordered and lo >= hi:
                        continue
                    for (p, q), coefficient in terms.items():
                        moment = trees[p].range_sum(lo, hi) if ordered else totals[p]
                        answer += coefficient * moment * y ** q
            if ordered:
                pos = bisect_left(keys, y)
                for p, tree in trees.items():
                    tree.add(pos, y ** p)
            else:
                for p in self.powers:
                    totals[p] += y ** p
        return answer


def compile_pair_sum(score: _Score, *, max_pieces: int = 64) -> PairSumPlan:
    """Expand integer arithmetic, nonnegative powers, affine comparisons, abs and max.

    Use only these operations in a pure callback. Each unresolved comparison
    splits the calculation into two paths. Unsupported comparisons or too many
    paths raise ValueError.

    Time Complexity:
        O(max_pieces) symbolic evaluations plus polynomial expansion.

    Examples:
        >>> compile_pair_sum(lambda x, y: max(0, y-x)**2).powers
        (0, 1, 2)
    """

    class Split(Exception):
        def __init__(self, test: _Test):
            self.test = test

    class Expr:
        def __init__(self, terms: _Poly, decisions: dict[_Test, bool]):
            self.terms = {k: v for k, v in terms.items() if v}
            self.decisions = decisions

        def coerce(self, value: int | Expr) -> Expr:
            if isinstance(value, Expr):
                return value
            return Expr({(0, 0): index(value)}, self.decisions)

        def __neg__(self) -> Expr:
            return Expr({k: -v for k, v in self.terms.items()}, self.decisions)

        def __add__(self, other: int | Expr) -> Expr:
            terms = self.terms.copy()
            for k, v in self.coerce(other).terms.items():
                terms[k] = terms.get(k, 0) + v
            return Expr(terms, self.decisions)

        __radd__ = __add__

        def __sub__(self, other: int | Expr) -> Expr:
            return self + -self.coerce(other)

        def __rsub__(self, other: int | Expr) -> Expr:
            return -self + other

        def __mul__(self, other: int | Expr) -> Expr:
            terms: _Poly = {}
            rhs = self.coerce(other)
            for (i, j), a in self.terms.items():
                for (p, q), b in rhs.terms.items():
                    key = i + p, j + q
                    terms[key] = terms.get(key, 0) + a * b
            return Expr(terms, self.decisions)

        __rmul__ = __mul__

        def __pow__(self, power: int) -> Expr:
            power = index(power)
            if power < 0:
                raise ValueError('expected a nonnegative exponent')
            result, base = self.coerce(1), self
            while power:
                if power & 1:
                    result *= base
                power >>= 1
                if power:
                    base *= base
            return result

        def __le__(self, other: int | Expr) -> bool:
            terms = (self - other).terms
            if any(i + j > 1 for i, j in terms):
                raise ValueError('comparison requires an affine difference')
            test = terms.get((1, 0), 0), terms.get((0, 1), 0), terms.get((0, 0), 0)
            if test[0] == test[1] == 0:
                return test[2] <= 0
            if test not in self.decisions:
                raise Split(test)
            return self.decisions[test]

        def __lt__(self, other: int | Expr) -> bool:
            return self + 1 <= other

        def __gt__(self, other: int | Expr) -> bool:
            return not self <= other

        def __ge__(self, other: int | Expr) -> bool:
            return not self < other

        def __eq__(self, other: object) -> bool:
            if not isinstance(other, (int, Expr)):
                raise TypeError('expected an integer or pair expression')
            return self <= other and self >= other

        def __bool__(self) -> bool:
            raise TypeError('use an explicit affine comparison')

        def __abs__(self) -> Expr:
            return self if self >= 0 else -self

    if max_pieces < 1:
        raise ValueError('max_pieces must be positive')
    pending: list[dict[_Test, bool]] = [{}]
    pieces: list[tuple[tuple[_Test, ...], _Poly]] = []
    leaves = 1
    while pending:
        decisions = pending.pop()
        x, y = Expr({(1, 0): 1}, decisions), Expr({(0, 1): 1}, decisions)
        try:
            terms = x.coerce(score(x, y)).terms
        except Split as split:
            leaves += 1
            if leaves > max_pieces:
                raise ValueError('comparison paths exceed max_pieces')
            for bit in (True, False):
                pending.append({**decisions, split.test: bit})
            continue
        if terms:
            # Negate an integer inequality by reversing signs and adding one.
            tests = tuple((a, b, c) if yes else (-a, -b, 1-c)
                          for (a, b, c), yes in decisions.items())
            pieces.append((tests, terms))
    powers = tuple(sorted({p for _, terms in pieces for p, _ in terms}))
    return PairSumPlan(tuple(pieces), powers)


def pair_sum(values: Sequence[int], score: _Score) -> int:
    """Sum score(values[i], values[j]) for i < j using compile_pair_sum.

    Time Complexity:
        O(n log(n+1)) for a fixed expression, O(n) without tests on x.

    Space Complexity:
        O(n+1)

    Examples:
        >>> pair_sum([2, 5, 3], lambda x, y: max(0, y-x))
        4
    """
    return compile_pair_sum(score).evaluate(values)
