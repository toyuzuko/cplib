"""Exact weighted partial Max-SAT for small Boolean models."""

from collections.abc import Iterable
from typing import NamedTuple


class MaxSatResult(NamedTuple):
    """Maximum satisfied soft weight and a witness, both None for infeasible hard clauses.

    Space Complexity:
        O(n) for n variables.
    """
    value: int | None
    assignment: list[bool] | None

    def __bool__(self) -> bool:
        return self.assignment is not None


class MaxSatSolver:
    """Maximize satisfied soft weight subject to all hard clauses.

    Literals are (variable, desired_value), as in CnfSatSolver. Uses iterative
    branch and bound with hard unit propagation and conflicting soft units.

    Time Complexity:
        Exponential in n, with O(m) bitset operations per propagation round.
    Space Complexity:
        O(m*n + n^2) bits for m clauses and the depth-first stack, excluding weights.

    Examples:
        >>> s = MaxSatSolver(2)
        >>> s.add_hard_clause([(0, False), (1, False)])
        >>> s.add_soft_clause([(0, True)], weight=10)
        >>> s.add_soft_clause([(1, True)], weight=7)
        >>> s.solve()
        MaxSatResult(value=10, assignment=[True, False])
    """

    def __init__(self, n: int) -> None:
        if n < 0:
            raise ValueError('n must be nonnegative')
        self.n = n
        self._clauses: list[tuple[int, int, int | None]] = []

    def _add(self, literals: Iterable[tuple[int, bool]], weight: int | None) -> None:
        pos = neg = 0
        for i, value in literals:
            if not 0 <= i < self.n:
                raise IndexError(i)
            if value:
                pos |= 1 << i
            else:
                neg |= 1 << i
        self._clauses.append((pos, neg, weight))

    def add_hard_clause(self, literals: Iterable[tuple[int, bool]]) -> None:
        """Require at least one of the given literals to hold."""
        self._add(literals, None)

    def add_soft_clause(self, literals: Iterable[tuple[int, bool]], weight: int = 1) -> None:
        """Earn a nonnegative integer weight if any literal holds."""
        if type(weight) is not int or weight < 0:
            raise ValueError('expected a nonnegative integer weight')
        self._add(literals, weight)

    def solve(self) -> MaxSatResult:
        """Return an exact optimum or a false result if hard clauses conflict."""
        total = sum(w for _, _, w in self._clauses if w is not None)
        clauses = [(p, q, w) for p, q, w in self._clauses if not p & q and w != 0]
        best, witness = -1, 0
        stack = [(0, 0)]
        while stack:
            yes, no = stack.pop()
            bound = total
            force_yes = force_no = 0
            units: dict[int, int] = {}
            branch = preferred = 0
            shortest = self.n + 1
            for pos, neg, weight in clauses:
                if pos & yes or neg & no:
                    continue
                free = (pos | neg) & ~(yes | no)
                if not free:
                    if weight is None:
                        bound = -1
                        break
                    bound -= weight
                elif free & (free - 1) == 0:
                    if weight is None:
                        if pos & free:
                            force_yes |= free
                        else:
                            force_no |= free
                    else:
                        # At least min(positive, negative) weight is lost
                        # among all residual unit clauses for this variable.
                        old = units.get(free, 0)
                        delta = weight if pos & free else -weight
                        if old * delta < 0:
                            bound -= min(abs(old), weight)
                        units[free] = old + delta
                elif free.bit_count() < shortest:
                    shortest = free.bit_count()
                    branch = free & -free
                    preferred = pos & branch
                if bound <= best:
                    break
            if bound <= best or force_yes & force_no:
                continue
            if force_yes or force_no:
                stack.append((yes | force_yes, no | force_no))
            elif not branch:
                # All remaining clauses are independent soft units.
                for bit, gain in units.items():
                    if gain > 0:
                        yes |= bit
                best, witness = bound, yes
                if best == total:
                    break
            else:
                if branch in units:
                    preferred = branch if units[branch] > 0 else 0
                stack.append((yes | (branch ^ preferred), no | preferred))
                stack.append((yes | preferred, no | (branch ^ preferred)))
        if best < 0:
            return MaxSatResult(None, None)
        return MaxSatResult(best, [bool(witness & (1 << i)) for i in range(self.n)])
