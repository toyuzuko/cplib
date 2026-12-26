"""Compile simultaneous polynomial updates to exact matrix transitions."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from operator import index
from types import MappingProxyType

from cplib.datastructure.segtree import LazySegmentTree
from cplib.mathematics.matrix import MatrixMod

_Poly = dict[tuple[int, ...], int]
# Per row, store (column, coefficient, parameter exponents).
_Row = list[tuple[int, int, tuple[int, ...]]]
_Expressions = Callable[..., int | Iterable[int]]
_Parameters = tuple[int, ...]
_Tag = MatrixMod | _Parameters | None


class ExpansionLimit(ValueError):
    """An expansion exceeded a term, degree or dimension limit.

    No terms are discarded. A different basis or a larger limit may succeed.

    Space Complexity:
        O(1)
    """


class PolynomialMap:
    """A simultaneous polynomial update of n coordinates modulo mod.

    The pure callback receives n state variables followed by any parameters.
    Return one expression per coordinate using integer constants, +, -, *
    and nonnegative integer powers. For n = 1 a single expression also works.
    Each expression reads the old state. Comparisons and data-dependent
    branches are unsupported.

    Args:
        n: Positive number of coordinates.
        update: Callback defining the new coordinates in order.
        mod: Integer modulus at least two, local to this map.
        parameters: Number of extra arguments supplied at each step.
        max_terms: Positive limit on nonzero terms per intermediate polynomial.

    Raises:
        ValueError: For invalid bounds, output length or a negative exponent.
        ExpansionLimit: If a polynomial exceeds max_terms.

    Space Complexity:
        O((n + p)(n + T)) for p parameters and T stored terms.

    Examples:
        >>> f = PolynomialMap(2, lambda x, s: (x + 1, s + x**2))
        >>> f([3, 5])
        [4, 14]
        >>> f.linearize().pow_vec(10, [1, 0])
        [11, 385]
    """

    def __init__(self, n: int, update: Callable[..., int | Iterable[int]],
                 mod: int = 998244353, *, parameters: int = 0, max_terms: int = 2048) -> None:
        n, mod, max_terms = index(n), index(mod), index(max_terms)
        if n < 1 or mod < 2 or max_terms < 1:
            raise ValueError('expected n > 0, mod >= 2 and max_terms > 0')
        self.n, self.mod, self.max_terms = n, mod, max_terms
        self.parameters = index(parameters)
        if self.parameters < 0:
            raise ValueError('negative parameter count')
        self._one: tuple[int, ...] = (0,) * (n+self.parameters)
        self._variables = [tuple(int(i == j) for j in range(n)) for i in range(n)]
        self._rules = self._parse(update, n+self.parameters)
        if len(self._rules) != n:
            raise ValueError('expected one polynomial per coordinate')

    def _parse(self, callback: _Expressions, arity: int) -> list[_Poly]:
        owner, mod = self, self.mod

        class Expr:
            def __init__(self, terms: _Poly) -> None:
                self.terms = terms

            @staticmethod
            def coerce(value: int | Expr) -> _Poly:
                if isinstance(value, Expr):
                    return value.terms
                c = index(value) % mod
                return {owner._one: c} if c else {}

            def __neg__(self) -> Expr:
                return Expr({m: mod-c for m, c in self.terms.items()})

            def __add__(self, other: int | Expr) -> Expr:
                result = self.terms.copy()
                owner._accumulate(result, self.coerce(other))
                return Expr(result)

            __radd__ = __add__

            def __sub__(self, other: int | Expr) -> Expr:
                return self + -other

            def __rsub__(self, other: int | Expr) -> Expr:
                return -self + other

            def __mul__(self, other: int | Expr) -> Expr:
                return Expr(owner._multiply(self.terms, self.coerce(other)))

            __rmul__ = __mul__

            def __pow__(self, k: int) -> Expr:
                return Expr(owner._power(self.terms, index(k)))

            def __bool__(self) -> bool:
                raise TypeError('conditional expressions are unsupported')

            def __eq__(self, other: object) -> bool:
                raise TypeError('comparisons are unsupported')

        def variable(i: int) -> Expr:
            return Expr({tuple(int(i == j) for j in range(len(self._one))): 1})

        raw = callback(*(variable(i) for i in range(arity)))
        if isinstance(raw, (int, Expr)):
            raw = (raw,)
        return [Expr.coerce(x) for x in raw]

    def _accumulate(self, out: _Poly, terms: _Poly, scale: int = 1) -> None:
        for m, c in terms.items():
            value = (out.get(m, 0) + scale*c) % self.mod
            if value:
                out[m] = value
            else:
                out.pop(m, None)
        if len(out) > self.max_terms:
            raise ExpansionLimit('too many polynomial terms')

    def _multiply(self, a: _Poly, b: _Poly, reduce_powers: bool = False) -> _Poly:
        out: _Poly = {}
        p = self.mod
        for u, c in a.items():
            for v, d in b.items():
                m = tuple(x+y for x, y in zip(u, v))
                if reduce_powers:
                    # x**p = x on F_p. A positive exponent must stay positive at x = 0.
                    m = tuple(1+(k-1) % (p-1) if k >= p else k for k in m)
                value = (out.get(m, 0) + c*d) % p
                if value:
                    out[m] = value
                    if len(out) > self.max_terms:
                        raise ExpansionLimit('too many polynomial terms')
                else:
                    out.pop(m, None)
        return out

    def _power(self, a: _Poly, k: int, reduce_powers: bool = False) -> _Poly:
        if k < 0:
            raise ValueError('negative exponent')
        result = {self._one: 1}
        while k:
            if k & 1:
                result = self._multiply(result, a, reduce_powers)
            k >>= 1
            if k:
                a = self._multiply(a, a, reduce_powers)
        return result

    @staticmethod
    def _evaluate(polys: Sequence[_Poly], v: Sequence[int], n: int, mod: int) -> list[int]:
        if len(v) != n:
            raise ValueError('wrong state dimension')
        state = [index(x) % mod for x in v]
        result: list[int] = []
        for poly in polys:
            total = 0
            for m, c in poly.items():
                for x, k in zip(state, m):
                    if k:
                        c = c*pow(x, k, mod) % mod
                total += c
            result.append(total % mod)
        return result

    def __call__(self, v: Sequence[int], parameters: Sequence[int] = ()) -> list[int]:
        """Return one update of v without requiring a finite linearization.

        Time Complexity:
            O((n+p)(1 + T log(d+2))) for p parameters and T terms of degree at most d.
        """
        if len(parameters) != self.parameters:
            raise ValueError('wrong parameter count')
        args = [*v, *parameters] if self.parameters else v
        return self._evaluate(self._rules, args, self.n+self.parameters, self.mod)

    def _substitution(self, reduce_powers: bool) -> Callable[[_Poly], _Poly]:
        # Different basis elements often reuse the same coordinate powers.
        cache: dict[tuple[int, int], _Poly] = {}

        def substitute(poly: _Poly) -> _Poly:
            out: _Poly = {}
            for m, c in poly.items():
                piece = {self._one: c}
                for j, k in enumerate(m):
                    if k:
                        if (j, k) not in cache:
                            cache[j, k] = self._power(self._rules[j], k, reduce_powers)
                        piece = self._multiply(piece, cache[j, k], reduce_powers)
                self._accumulate(out, piece)
            return out

        return substitute

    def linearize(self, *, outputs: Callable[..., int | Iterable[int]] | None = None,
                  outputs_only: bool = False, max_degree: int = 8, max_dimension: int = 64,
                  span: bool = False, reduce_powers: bool = False) -> LiftedMap:
        """Find a basis φ and matrix M satisfying φ(F(v)) = M φ(v).

        Start with the selected coordinates and outputs. Substitute the update
        into each basis element and append missing monomials until the basis closes.
        Construction uses coefficient identities and requires no samples.

        Args:
            outputs: Polynomials to read from the state. Defaults to the state itself.
            outputs_only: Start with only the requested outputs. State access is disabled.
            max_degree: Maximum total degree after substitution and optional reduction.
            max_dimension: Maximum number of basis elements.
            span: Append one independent polynomial remainder at a time over a prime field.
            reduce_powers: Use x**p = x as functions on the prime field of order p.

        Raises:
            ExpansionLimit: If the term, degree or dimension limit is exceeded.
            ValueError: For a parameterized update, invalid outputs or bounds,
                or a prime field option with a composite modulus.

        Time Complexity:
            Same as linearize_many for one update.

        Examples:
            >>> fib = PolynomialMap(2, lambda a, b: (b, a+b))
            >>> sums = fib.linearize(outputs=lambda a, b: (a**2, a**3), outputs_only=True)
            >>> sums.sum_outputs(10, [0, 1])
            [1870, 51436]
            >>> f = PolynomialMap(2, lambda x, y: (x + (x-y)**2, y + (x-y)**2))
            >>> plan = f.linearize(span=True)
            >>> plan.matrix.shape, plan.pow_vec(10, [5, 2])
            ((3, 3), [95, 92])
            >>> g = PolynomialMap(1, lambda x: x**2 + 1, mod=5)
            >>> g.linearize(reduce_powers=True).pow_vec(10**18, [0])
            [1]
        """
        return self.linearize_many([self], outputs=outputs, outputs_only=outputs_only,
                                   max_degree=max_degree, max_dimension=max_dimension,
                                   span=span, reduce_powers=reduce_powers)[0]

    @staticmethod
    def linearize_many(maps: Sequence[PolynomialMap], *,
                       outputs: Callable[..., int | Iterable[int]] | None = None,
                       outputs_only: bool = False, max_degree: int = 8, max_dimension: int = 64,
                       span: bool = False,
                       reduce_powers: bool = False) -> list[LiftedMap]:
        """Represent several updates on a common basis, in input order.

        Supply fixed maps with matching dimensions and moduli.
        The options and limits are those of linearize. Each substitution
        uses the term limit of its map. Matrices can be composed with then.

        Time Complexity:
            For r maps, D basis elements and q outputs, r D polynomial substitutions
            plus O((r D + q)(D+1) n T) for elimination with at most T terms per polynomial.
            Multiplying two expanded polynomials costs O(n T²).

        Examples:
            >>> inc = PolynomialMap(2, lambda x, s: (x+1, s))
            >>> add = PolynomialMap(2, lambda x, s: (x, s+x*x))
            >>> a, b = PolynomialMap.linearize_many([inc, add])
            >>> a.matrix.then(b.matrix).matvec(a.lift([2, 0]))[:2]
            [3, 9]
        """
        if any(f.parameters for f in maps):
            raise ValueError('use compile_action for parameterized updates')
        actions = PolynomialMap._compile(maps, outputs, outputs_only, max_degree,
                                         max_dimension, span, reduce_powers)
        return [action.bind(()) for action in actions]

    def compile_action(self, *, outputs: Callable[..., int | Iterable[int]] | None = None,
                       outputs_only: bool = False, max_degree: int = 8, max_dimension: int = 64,
                       span: bool = False, reduce_powers: bool = False) -> PolynomialAction:
        """Compile one basis for all values of the update parameters.

        Outputs depend only on the state. Separate parameter powers from
        state powers before extending the basis. max_degree bounds state
        degree only. The other options follow linearize.

        Time Complexity:
            As for linearize, with one elimination per parameter monomial.

        Examples:
            >>> f = PolynomialMap(2, lambda a, b, u, v: (a+u, b+v), parameters=2)
            >>> action = f.compile_action(outputs=lambda a, b: a*b, outputs_only=True)
            >>> action.bind([1, 2]).pow_outputs(3, [2, 4])
            [50]
        """
        return self._compile([self], outputs, outputs_only, max_degree,
                             max_dimension, span, reduce_powers)[0]

    @staticmethod
    def _compile(maps: Sequence[PolynomialMap], outputs: _Expressions | None, outputs_only: bool,
                 max_degree: int, max_dimension: int, span: bool,
                 reduce_powers: bool) -> list[PolynomialAction]:
        if not maps:
            raise ValueError('expected at least one map')
        first = maps[0]
        n, mod = first.n, first.mod
        if any(f.n != n or f.mod != mod for f in maps):
            raise ValueError('incompatible dimensions or moduli')
        max_degree, max_dimension = index(max_degree), index(max_dimension)
        if max_degree < 0 or max_dimension < 0:
            raise ValueError('negative basis limit')
        if not outputs_only and (max_degree < 1 or max_dimension < n):
            raise ExpansionLimit('the input coordinates exceed the limits')
        if outputs_only and outputs is None:
            raise ValueError('outputs_only requires outputs')

        class Transition(MatrixMod):
            @classmethod
            def configure(cls) -> None:
                cls.set_mod(mod)
                if (span or reduce_powers) and not cls._is_prime:
                    raise ValueError('span and reduce_powers require a prime modulus')

        Transition.configure()
        pivots = [] if outputs_only else first._variables.copy()
        basis: list[_Poly] = [{m: 1} for m in pivots]

        def coordinates(f: PolynomialMap, residual: _Poly) -> list[tuple[int, int]]:
            # Basis polynomials have pivot coefficient one and zero at all
            # earlier pivots. Later basis extensions leave old coordinates valid.
            degree = max(map(sum, residual), default=0)
            if degree > max_degree:
                raise ExpansionLimit(f'degree {degree} exceeds max_degree={max_degree}')
            row: list[tuple[int, int]] = []
            for j, (pivot, b) in enumerate(zip(pivots, basis)):
                c = residual.get(pivot, 0)
                if c:
                    row.append((j, c))
                    f._accumulate(residual, b, -c)
            if residual:
                extra = 1 if span else len(residual)
                if len(basis) + extra > max_dimension:
                    raise ExpansionLimit(f'more than {max_dimension} coordinates needed')
                if span:
                    pivot = next(iter(residual))
                    c = residual[pivot]
                    inv = pow(c, -1, mod)
                    row.append((len(basis), c))
                    pivots.append(pivot)
                    basis.append({m: x*inv % mod for m, x in residual.items()})
                else:
                    for m, c in residual.items():
                        row.append((len(basis), c))
                        pivots.append(m)
                        basis.append({m: 1})
            return row

        readout: list[list[tuple[int, int]]]
        if outputs is None:
            readout = [[(i, 1)] for i in range(n)]
        else:
            readout = []
            for poly in first._parse(outputs, n):
                if reduce_powers:
                    poly = first._multiply({first._one: 1}, poly, True)
                readout.append(coordinates(first, {m[:n]: c for m, c in poly.items()}))
            if not readout:
                raise ValueError('expected at least one output')

        rows: list[list[_Row]] = [[] for _ in maps]
        substitutions = [f._substitution(reduce_powers) for f in maps]
        i = 0
        while i < len(basis):
            for f, substitute, matrix in zip(maps, substitutions, rows):
                # Each coefficient of a parameter monomial must close in
                # the state basis, including for parameters not yet seen.
                groups: dict[tuple[int, ...], _Poly] = {}
                for m, c in substitute(basis[i]).items():
                    groups.setdefault(m[n:], {})[m[:n]] = c
                row: _Row = []
                for powers, poly in groups.items():
                    row.extend((j, c, powers) for j, c in coordinates(f, poly))
                matrix.append(row)
            i += 1

        def lift(v: Sequence[int]) -> list[int]:
            return PolynomialMap._evaluate(basis, v, n, mod)

        projection = Transition(len(readout), len(basis))
        for i, coeffs in enumerate(readout):
            for j, c in coeffs:
                projection[i, j] = c
        terms = tuple(MappingProxyType(b) for b in basis)
        return [PolynomialAction(n, f.parameters, terms, lift, matrix, projection, outputs_only)
                for f, matrix in zip(maps, rows)]

    def orbit(self, v: Sequence[int], *, max_states: int = 100000) -> StateOrbit:
        """Follow a fixed update from v until a full modular state repeats.

        The resulting orbit can sum the integer representatives without
        reducing the sum. For parameterized updates, pass a callback with
        fixed parameters directly to StateOrbit.

        Time Complexity:
            One evaluation and expected O(n) bookkeeping per distinct state.

        Examples:
            >>> orbit = PolynomialMap(1, lambda x: x*x, 1001).orbit([2])
            >>> orbit.sum_vec(6)
            [1369]
        """
        if self.parameters or len(v) != self.n:
            raise ValueError('expected a fixed map and a matching initial state')
        return StateOrbit([index(x) % self.mod for x in v], self, max_states=max_states)


class LiftedMap:
    """Exact matrix representation returned by PolynomialMap.linearize.

    The read-only basis maps exponent tuples to coefficients for each
    coordinate. Unless outputs_only was requested, the first n entries
    represent the input state. output_matrix reads the requested outputs.
    Keep matrix entries and the isolated modulus fixed while using the plan.

    Space Complexity:
        O(D² + q D + n T) for dimension D, q outputs and T terms across the basis.
    """

    def __init__(self, n: int, matrix: MatrixMod, basis: tuple[Mapping[tuple[int, ...], int], ...],
                 lift: Callable[[Sequence[int]], list[int]], output_matrix: MatrixMod | None = None,
                 outputs_only: bool = False) -> None:
        if output_matrix is None:
            if outputs_only or len(basis) < n:
                raise ValueError('expected an explicit output matrix')
            output_matrix = type(matrix)(n, len(basis))
            for i in range(n):
                output_matrix[i, i] = 1
        self.n = n
        self.matrix = matrix
        self.basis = basis
        self._lift = lift
        self.output_matrix = output_matrix
        self.outputs_only = outputs_only

    def lift(self, v: Sequence[int]) -> list[int]:
        """Evaluate the basis at v, normalizing all coordinates modulo the map modulus.

        Time Complexity:
            O(n + n T log(d+2)) for T terms of degree at most d.
        """
        return self._lift(v)

    def pow_vec(self, k: int, v: Sequence[int]) -> list[int]:
        """Return the original coordinates after k updates, with k >= 0.

        Raises:
            ValueError: If the plan was built with outputs_only=True.

        Time Complexity:
            Cost of lift plus MatrixMod.pow_vec in dimension D.
        """
        if self.outputs_only:
            raise ValueError('state unavailable in an output-only plan')
        return self.matrix.pow_vec(index(k), self.lift(v))[:self.n]

    def sum_vec(self, k: int, v: Sequence[int]) -> list[int]:
        """Sum original states at times 0 through k-1. The empty sum is zero.

        Raises:
            ValueError: If the plan was built with outputs_only=True.

        Time Complexity:
            Cost of lift plus O(D³ log(k+1) + D²).

        Examples:
            >>> plan = PolynomialMap(1, lambda x: x+1, mod=1000).linearize()
            >>> plan.sum_vec(10, [1])
            [55]
        """
        if self.outputs_only:
            raise ValueError('state unavailable in an output-only plan')
        return self.matrix.sum_vec_many([k], self.lift(v))[0][:self.n]

    def pow_outputs(self, k: int, v: Sequence[int]) -> list[int]:
        """Evaluate the requested outputs at time k, starting with v at time zero.

        Time Complexity:
            Cost of lift and MatrixMod.pow_vec plus O(q(D+1)) for q outputs.
        """
        return self.output_matrix.matvec(self.matrix.pow_vec(index(k), self.lift(v)))

    def sum_outputs(self, k: int, v: Sequence[int]) -> list[int]:
        """Sum each requested output at times 0 through k-1 modulo the map modulus.

        Time Complexity:
            Same as sum_outputs_many for a single length.
        """
        return self.sum_outputs_many([k], v)[0]

    def pow_outputs_many(self, exponents: Iterable[int], v: Sequence[int]) -> list[list[int]]:
        """Evaluate outputs at several times in input order, sharing matrix squares.

        Time Complexity:
            Cost of lift and MatrixMod.pow_vec_many plus O(Q q (D+1)) for Q times.
        """
        return [self.output_matrix.matvec(w) for w in self.matrix.pow_vec_many(exponents, self.lift(v))]

    def sum_outputs_many(self, lengths: Iterable[int], v: Sequence[int]) -> list[list[int]]:
        """Sum outputs for each prefix length in input order using shared matrix squares.

        Time Complexity:
            Cost of lift and MatrixMod.sum_vec_many plus O(Q q (D+1)) for Q lengths.

        Examples:
            >>> plan = PolynomialMap(1, lambda x: x+1).linearize(outputs=lambda x: x**2)
            >>> plan.sum_outputs_many([3, 0, 2], [1])
            [[14], [0], [5]]
        """
        return [self.output_matrix.matvec(w) for w in self.matrix.sum_vec_many(lengths, self.lift(v))]

    @staticmethod
    def weighted_sum(plans: Sequence[LiftedMap], weights: Sequence[int] | None = None) -> LiftedMap:
        """Sum transitions from the same compilation, with optional modular weights.

        At each step branch independently. The resulting powers sum states
        and outputs over all paths, weighted by the product of edge weights.
        Lift each starting state before combining alternatives. All weights
        default to one. Passing probabilities requires modular representatives.

        Time Complexity:
            O(r D²) for r transitions.

        Examples:
            >>> a, b = PolynomialMap.linearize_many(
            ...     [PolynomialMap(1, lambda x: x), PolynomialMap(1, lambda x: x+1)],
            ...     outputs=lambda x: x**2)
            >>> LiftedMap.weighted_sum([a, b]).pow_outputs(2, [0])
            [6]
        """
        if not plans or (weights is not None and len(weights) != len(plans)):
            raise ValueError('expected a nonempty family with one weight per plan')
        first = plans[0]
        if any(p.output_matrix is not first.output_matrix or p.basis is not first.basis for p in plans):
            raise ValueError('use linearize_many or bind the same action')
        matrix = type(first.matrix)(*first.matrix.shape)
        for i, plan in enumerate(plans):
            matrix = matrix + (plan.matrix if weights is None else plan.matrix.times(index(weights[i])))
        return LiftedMap(first.n, matrix, first.basis, first._lift, first.output_matrix, first.outputs_only)


class PolynomialAction:
    """Parameterized matrix family returned by PolynomialMap.compile_action.

    Each coefficient is a polynomial in the parameters. All bindings share
    the same state basis and output matrix.

    Space Complexity:
        O(n T + q (D+1) + (p+1) E) for T basis terms, q outputs, D coordinates,
        p parameters and E terms in matrix entries.
    """

    def __init__(self, n: int, parameters: int, basis: tuple[Mapping[tuple[int, ...], int], ...],
                 lift: Callable[[Sequence[int]], list[int]], rows: list[_Row],
                 output_matrix: MatrixMod, outputs_only: bool) -> None:
        self.n = n
        self.parameters = parameters
        self.basis = basis
        self._lift = lift
        self.output_matrix = output_matrix
        self.outputs_only = outputs_only
        self.mod = output_matrix.get_mod()
        # Reuse each parameter monomial across all rows. Slots 0..p contain
        # the constant one and the parameters themselves.
        slots = {(0,)*parameters: 0}
        for i in range(parameters):
            slots[tuple(int(i == j) for j in range(parameters))] = i+1
        self._powers: list[list[tuple[int, int]]] = []
        self._rows: list[list[tuple[int, int, int]]] = []
        for row in rows:
            packed: list[tuple[int, int, int]] = []
            for j, c, powers in row:
                if powers not in slots:
                    slots[powers] = len(slots)
                    self._powers.append([(i, k) for i, k in enumerate(powers) if k])
                packed.append((j, c, slots[powers]))
            self._rows.append(packed)

    def _coefficients(self, parameters: Sequence[int]) -> list[int]:
        if len(parameters) != self.parameters:
            raise ValueError('wrong parameter count')
        mod = self.mod
        values = [1] + [index(x) % mod for x in parameters]
        for factors in self._powers:
            c = 1
            for i, k in factors:
                x = values[i+1]
                c = c*(x if k == 1 else pow(x, k, mod)) % mod
            values.append(c)
        return values

    def lift(self, v: Sequence[int]) -> list[int]:
        """Evaluate the common basis at v.

        Time Complexity:
            Same as LiftedMap.lift.
        """
        return self._lift(v)

    def bind(self, parameters: Sequence[int]) -> LiftedMap:
        """Fix the parameters for any number of repeated updates.

        Time Complexity:
            O(D² + E) plus evaluation of distinct parameter monomials.
        """
        values = self._coefficients(parameters)
        d = len(self.basis)
        matrix = type(self.output_matrix)(d, d)
        for i, row in enumerate(self._rows):
            for j, c, slot in row:
                matrix[i, j] = (matrix[i, j] + c*values[slot]) % self.mod
        return LiftedMap(self.n, matrix, self.basis, self._lift, self.output_matrix, self.outputs_only)

    def apply_lifted(self, parameters: Sequence[int], state: Sequence[int]) -> list[int]:
        """Apply one update to a lifted vector or a sum of lifted vectors.

        Time Complexity:
            O(D + E) plus evaluation of distinct parameter monomials.
        """
        if len(state) != len(self.basis):
            raise ValueError('wrong lifted dimension')
        values = self._coefficients(parameters)
        result: list[int] = []
        mod = self.mod
        for row in self._rows:
            total = 0
            for j, c, slot in row:
                total += (state[j] if c == 1 else c*state[j] % mod)*values[slot]
            result.append(total % mod)
        return result

    def _range_mapping(self) -> Callable[[_Parameters, list[int]], list[int]]:
        # A small tree action runs millions of times. Unroll its sparse
        # rows once. Only internal integer indices enter the expression.
        if self.parameters > 16 or len(self._rows) > 16 or sum(map(len, self._rows)) > 64:
            return self.apply_lifted
        factors = ['1'] + [f'u[{i}]' for i in range(self.parameters)]
        for powers in self._powers:
            if sum(k for _, k in powers) != 2:
                return self.apply_lifted
            a, b = (i for i, k in powers for _ in range(k))
            factors.append(f'(u[{a}]*u[{b}]%m)')
        constants: list[int] = []
        rows: list[str] = []
        for row in self._rows:
            terms: list[str] = []
            for j, c, slot in row:
                term = f'x[{index(j)}]'
                if c != 1:
                    term = f'({term}*c[{len(constants)}]%m)'
                    constants.append(c)
                if slot:
                    term += '*'+factors[slot]
                terms.append(term)
            rows.append('(' + '+'.join(terms) + ')%m' if terms else '0')
        # Never interpolate the callback, its source, or any scalar values.
        expr = 'lambda u,x,m=m,c=c: [' + ','.join(rows) + ']'
        return eval(expr, {'__builtins__': {}, 'm': self.mod, 'c': constants})

    def segment_tree(self, values: Sequence[Sequence[int]], *,
                     composition: Callable[[tuple[int, ...], tuple[int, ...]], Sequence[int]] | None = None
                     ) -> PolynomialRange:
        """Build a lazy segment tree for range updates and sums of outputs.

        The default lazy tags are matrices. For a family closed under
        composition, a pure callback composition(new, old) may return
        parameters equivalent to applying old then new. Parameters are
        reduced modulo the map modulus. The caller guarantees this law.

        Time Complexity:
            O(N(D+1)) plus one lift per element.

        Examples:
            >>> f = PolynomialMap(2, lambda a, b, u, v: (a+u, b+v), parameters=2)
            >>> action = f.compile_action(outputs=lambda a, b: a*b, outputs_only=True)
            >>> tree = action.segment_tree([(1, 3), (2, 4)])
            >>> tree.range_apply(0, 2, (1, 0))
            >>> tree.prod(0, 2)
            [18]
        """
        mod, d = self.mod, len(self.basis)
        apply = self._range_mapping() if composition is not None else self.apply_lifted

        def tag_for(parameters: Sequence[int]) -> _Tag:
            if composition is None:
                return self.bind(parameters).matrix
            if len(parameters) != self.parameters:
                raise ValueError('wrong parameter count')
            if self.parameters == 2:
                return index(parameters[0]) % mod, index(parameters[1]) % mod
            return tuple(index(x) % mod for x in parameters)

        def merge(a: list[int], b: list[int]) -> list[int]:
            if d == 4:
                return [(a[0]+b[0]) % mod, (a[1]+b[1]) % mod,
                        (a[2]+b[2]) % mod, (a[3]+b[3]) % mod]
            return [(a[i]+b[i]) % mod for i in range(d)]

        def mapping(tag: _Tag, state: list[int]) -> list[int]:
            if tag is None:
                return state
            if isinstance(tag, MatrixMod):
                return tag.matvec(state)
            return apply(tag, state)

        def compose(new: _Tag, old: _Tag) -> _Tag:
            if new is None:
                return old
            if old is None:
                return new
            if isinstance(new, MatrixMod):
                assert isinstance(old, MatrixMod)
                return new * old
            assert composition is not None and isinstance(old, tuple)
            return tag_for(composition(new, old))

        class Tree(LazySegmentTree[list[int], _Tag]):
            def _push(self, k: int) -> None:
                if self.lz[k] is not None:
                    super()._push(k)

        tree = Tree(len(values), merge, [0]*d, mapping, compose, None)
        tree.build([self.lift(v) for v in values])
        return PolynomialRange(self, tree, tag_for)


class PolynomialRange:
    """Lazy segment tree storing the sum of lifted states on each interval.

    Use PolynomialAction.segment_tree to build it. Indices are zero-based
    and ranges are half-open. A constant basis element sums to the length.

    Space Complexity:
        O(N(D²+1)) with matrix tags or O(N(D+p+1)) with parameter tags.
    """

    def __init__(self, action: PolynomialAction, tree: LazySegmentTree[list[int], _Tag],
                 tag_for: Callable[[Sequence[int]], _Tag]) -> None:
        self.action = action
        self._tree = tree
        self._tag_for = tag_for

    def range_apply(self, l: int, r: int, parameters: Sequence[int]) -> None:
        """Apply the same parameterized update at all positions in [l, r).

        Time Complexity:
            Matrix binding plus O(D³ log(N+2)) by default. With parameter
            tags, O(log(N+2)) applications, merges and parameter compositions.
        """
        self._tree.range_apply(l, r, self._tag_for(parameters))

    def prod(self, l: int, r: int) -> list[int]:
        """Return the modular sum of each requested output over [l, r).

        Time Complexity:
            O(log(N+2)) lazy operations plus one output projection.
        """
        return self.action.output_matrix.matvec(self._tree.prod(l, r))

    def set(self, i: int, v: Sequence[int]) -> None:
        """Replace a single original state at position i.

        Time Complexity:
            One lift plus O(log(N+2)) lazy operations.
        """
        self._tree.set(i, self.action.lift(v))


class StateOrbit:
    """Record a deterministic integer vector trajectory through its first repeat.

    The full vector must determine the next state. start and period give
    the first index of the cycle and its length. The initial time is zero.
    States and prefix sums use exact integers. ExpansionLimit is raised
    if more than max_states distinct states would be needed.

    Time Complexity:
        One update and expected O(n) bookkeeping per distinct state.

    Space Complexity:
        O(L(n+1)) for L distinct states of dimension n.

    Examples:
        >>> orbit = StateOrbit([2], lambda v: [v[0]**2 % 16])
        >>> orbit.start, orbit.period, orbit.state(100), orbit.sum_vec(100)
        (2, 1, [0], [6])
    """

    def __init__(self, initial: Sequence[int], update: Callable[[Sequence[int]], Sequence[int]],
                 *, max_states: int = 100000) -> None:
        max_states = index(max_states)
        if max_states < 1:
            raise ValueError('max_states must be positive')
        v = tuple(map(index, initial))
        n = len(v)
        self._states: list[tuple[int, ...]] = []
        self._prefix = [[0]*n]
        seen: dict[tuple[int, ...], int] = {}
        while v not in seen:
            if len(seen) == max_states:
                raise ExpansionLimit('too many distinct states')
            seen[v] = len(seen)
            self._states.append(v)
            self._prefix.append([x+y for x, y in zip(self._prefix[-1], v)])
            v = tuple(map(index, update(v)))
            if len(v) != n:
                raise ValueError('state dimension changed')
        self.start = seen[v]
        self.period = len(seen)-self.start

    def _reduce(self, k: int) -> tuple[int, int]:
        k = index(k)
        if k < 0:
            raise ValueError('negative time')
        if k < self.start:
            return 0, k
        cycles, rest = divmod(k-self.start, self.period)
        return cycles, self.start+rest

    def state(self, k: int) -> list[int]:
        """Return a copy of the state at nonnegative time k.

        Time Complexity:
            O(n+1)
        """
        return list(self._states[self._reduce(k)[1]])

    def sum_vec(self, k: int, *, mod: int | None = None) -> list[int]:
        """Sum states at times 0 through k-1, optionally reducing by a positive modulus.

        Time Complexity:
            O(n+1)
        """
        count, end = self._reduce(k)
        before, after = self._prefix[self.start], self._prefix[-1]
        result = [x+count*(b-a) for x, a, b in zip(self._prefix[end], before, after)]
        if mod is None:
            return result
        mod = index(mod)
        if mod <= 0:
            raise ValueError('expected a positive modulus')
        return [x % mod for x in result]
