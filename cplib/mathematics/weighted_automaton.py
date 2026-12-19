"""Linear representations of words and base-k digits over finite fields."""

from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from itertools import product
from operator import index
from typing import Generic, cast, overload

from cplib.mathematics._alphabet import Symbol, distinct_symbols, tuple_oracle
from cplib.mathematics._row_span import RowSpan
from cplib.mathematics.factorization import PrimeFactor
from cplib.mathematics.holonomic import polynomial_matrix_product
from cplib.mathematics.matrix import LinearAlgebraFp
from cplib.mathematics.polynomial import FormalPowerSeriesMod


class _HankelMatrix(LinearAlgebraFp):
    """Keep elimination independent of the public matrix modulus."""


class WeightedAutomaton(Generic[Symbol]):
    """Evaluate a row vector times a product of letter matrices times a column.

    The initial and final vectors and all square matrices have dimension d.
    The matrix keys are hashable symbols in digit order. The empty word
    uses the identity. The automaton stores its own modulus and sparse rows.

    Operators +, - and * combine outputs on the same word modulo mod.
    Both models must have the same alphabet and modulus. Sums and
    differences add dimensions, products multiply them. A nonnegative
    power k raises the dimension to d**k. Power zero is constant one.

    Space Complexity:
        O(b d²) for b letters.

    Examples:
        >>> machine = WeightedAutomaton([1, 0], {'a': [[1, 1], [0, 1]]}, [0, 1])
        >>> machine.evaluate_repeated('aa', 100)
        200
    """

    def __init__(self, initial: Sequence[int], matrices: Mapping[Symbol, Sequence[Sequence[int]]],
                 final: Sequence[int], mod: int = 998244353) -> None:
        d = len(initial)
        if mod < 2 or len(final) != d or not matrices:
            raise ValueError('expected a modulus >= 2, matching vectors and a nonempty alphabet')
        self.mod = mod
        self.dimension = d
        self.initial = tuple(x % mod for x in initial)
        self.final = tuple(x % mod for x in final)
        self.alphabet: Sequence[Symbol] = tuple(matrices)
        if all(isinstance(c, str) and len(c) == 1 for c in matrices):
            self.alphabet = cast(Sequence[Symbol], ''.join(cast(Iterable[str], matrices)))
        self.identity = tuple(tuple(int(i == j) for j in range(d)) for i in range(d))
        self.matrices: dict[Symbol, tuple[tuple[int, ...], ...]] = {}
        self._edges: dict[Symbol, list[tuple[int, int, int]]] = {}
        for c, matrix in matrices.items():
            if len(matrix) != d or any(len(row) != d for row in matrix):
                raise ValueError('expected square transition matrices')
            rows = tuple(tuple(x % mod for x in row) for row in matrix)
            self.matrices[c] = rows
            self._edges[c] = [(i, j, x) for i, row in enumerate(rows)
                              for j, x in enumerate(row) if x]

    def step(self, state: Sequence[int], c: Symbol) -> list[int]:
        """Advance a row state by one letter in O(d + E) time."""
        if len(state) != self.dimension:
            raise ValueError('incompatible state dimension')
        nxt = [0] * self.dimension
        for i, j, x in self._edges[c]:
            nxt[j] += state[i] * x
        return [x % self.mod for x in nxt]

    def output(self, state: Sequence[int]) -> int:
        """Apply the final vector to a state in O(d) time."""
        if len(state) != self.dimension:
            raise ValueError('incompatible state dimension')
        return sum(x*y for x, y in zip(state, self.final)) % self.mod

    def evaluate(self, word: Iterable[Symbol]) -> int:
        """Read a word left to right using only nonzero transitions.

        Time Complexity:
            O(d + length * (d + E)) with at most E nonzeros per letter.
        """
        state: Sequence[int] = self.initial
        for c in word:
            state = self.step(state, c)
        return self.output(state)

    def prefix_values(self, word: Iterable[Symbol]) -> list[int]:
        """Return values of word[:i] for i from 0 to n in O(n (d + E)) time."""
        state: Sequence[int] = self.initial
        out = [self.output(state)]
        for c in word:
            state = self.step(state, c)
            out.append(self.output(state))
        return out

    def _backstep(self, c: Symbol, column: Sequence[int]) -> list[int]:
        prev = [0] * self.dimension
        for i, j, x in self._edges[c]:
            prev[i] += x * column[j]
        return [x % self.mod for x in prev]

    def suffix_values(self, word: Iterable[Symbol]) -> list[int]:
        """Return values of word[i:] for i from 0 to n in O(n (d + E)) time."""
        column: Sequence[int] = self.final
        out = [self.output(self.initial)]
        for c in reversed(tuple(word)):
            column = self._backstep(c, column)
            out.append(sum(x*y for x, y in zip(self.initial, column)) % self.mod)
        out.reverse()
        return out

    def _contexts(self, word: Iterable[Symbol]) -> Iterator[tuple[Sequence[int], Sequence[int]]]:
        letters = tuple(word)
        columns: list[Sequence[int]] = [self.final]
        for i in range(len(letters)-1, 0, -1):
            columns.append(self._backstep(letters[i], columns[-1]))
        row: Sequence[int] = self.initial
        for c in letters:
            yield row, columns.pop()
            row = self.step(row, c)

    def remove_each(self, word: Iterable[Symbol]) -> list[int]:
        """Evaluate every single deletion in O(n (d + E)) time and O(n (d + 1)) space."""
        return [sum(x*y for x, y in zip(left, right)) % self.mod
                for left, right in self._contexts(word)]

    def _insert(self, left: Sequence[int], c: Symbol, right: Sequence[int]) -> int:
        return sum(left[i]*x*right[j] for i, j, x in self._edges[c]) % self.mod

    def replace_each(self, word: Iterable[Symbol], c: Symbol) -> list[int]:
        """Evaluate replacing each position by c independently in O(n (d + E)) time."""
        return [self._insert(left, c, right) for left, right in self._contexts(word)]

    def evaluate_replacements(self, word: Iterable[Symbol],
                              alphabet: Iterable[Symbol] | None = None) -> list[list[int]]:
        """Return replacement values by position and letter, in the supplied or model order.

        Time Complexity:
            O(n (d + E + k (1 + E))) for k requested letters.
        """
        letters = self.alphabet if alphabet is None else tuple(alphabet)
        return [[self._insert(left, c, right) for c in letters]
                for left, right in self._contexts(word)]

    def sum_substrings(self, word: Iterable[Symbol]) -> int:
        """Sum values of all nonempty contiguous intervals in O(n (d + E)) time and O(d) space."""
        state = [0] * self.dimension
        total = 0
        for c in word:
            # Extend all previous suffixes and start a new one here.
            state = self.step([x+y for x, y in zip(state, self.initial)], c)
            total = (total + self.output(state)) % self.mod
        return total

    def _compatible(self, other: 'WeightedAutomaton[Symbol]') -> None:
        if self.mod != other.mod or self.matrices.keys() != other.matrices.keys():
            raise ValueError('expected the same modulus and alphabet')

    def _combine(self, other: 'WeightedAutomaton[Symbol]', sign: int) -> 'WeightedAutomaton[Symbol]':
        self._compatible(other)
        a, b = (0,)*self.dimension, (0,)*other.dimension
        matrices = {c: [row+b for row in rows] + [a+row for row in other.matrices[c]]
                    for c, rows in self.matrices.items()}
        final = self.final + tuple(sign*x for x in other.final)
        return WeightedAutomaton(self.initial+other.initial, matrices, final, self.mod)

    def __add__(self, other: 'WeightedAutomaton[Symbol]') -> 'WeightedAutomaton[Symbol]':
        return self._combine(other, 1)

    def __sub__(self, other: 'WeightedAutomaton[Symbol]') -> 'WeightedAutomaton[Symbol]':
        return self._combine(other, -1)

    def __mul__(self, other: 'WeightedAutomaton[Symbol]') -> 'WeightedAutomaton[Symbol]':
        self._compatible(other)

        def tensor(a: Sequence[int], b: Sequence[int]) -> list[int]:
            return [x*y % self.mod for x in a for y in b]

        matrices = {c: [tensor(a, b) for a in rows for b in other.matrices[c]]
                    for c, rows in self.matrices.items()}
        return WeightedAutomaton(tensor(self.initial, other.initial), matrices,
                                 tensor(self.final, other.final), self.mod)

    def __pow__(self, exponent: int) -> 'WeightedAutomaton[Symbol]':
        exponent = index(exponent)
        if exponent < 0:
            raise ValueError('expected a nonnegative exponent')
        if exponent == 0:
            return WeightedAutomaton([1], {c: [[1]] for c in self.matrices}, [1], self.mod)
        if exponent == 1:
            return self
        half = self ** (exponent // 2)
        square = half * half
        return square * self if exponent % 2 else square

    def reverse(self) -> 'WeightedAutomaton[Symbol]':
        """Return a model evaluating the reversed word in O(b d²) construction time."""
        matrices = {c: list(zip(*rows)) for c, rows in self.matrices.items()}
        return WeightedAutomaton(self.final, matrices, self.initial, self.mod)

    def counterexample(self, other: 'WeightedAutomaton[Symbol]') -> tuple[Symbol, ...] | None:
        """Find a shortest distinguishing word or return None over a prime field.

        Time Complexity:
            O(b D³) for combined dimension D and alphabet size b.
        """
        delta = self - other
        span = RowSpan(_prime(self.mod))
        initial = list(delta.initial)
        if not any(initial):
            return None
        span.add(initial)
        queue: list[tuple[list[int], tuple[Symbol, ...]]] = [(initial, ())]
        # A dependent prefix and every extension are linear combinations
        # of words of at most the same length. Expand only independent rows.
        for row, prefix in queue:
            if delta.output(row):
                return prefix
            for c in self.matrices:
                nxt = delta.step(row, c)
                if span.solve(nxt) is None:
                    span.add(nxt)
                    queue.append((nxt, prefix+(c,)))
        return None

    def equivalent(self, other: 'WeightedAutomaton[Symbol]') -> bool:
        """Decide equality on all words over a prime field in O(b D³) time."""
        return self.counterexample(other) is None

    def _reachable(self) -> 'WeightedAutomaton[Symbol]':
        span = RowSpan(self.mod)
        basis: list[list[int]] = []
        if any(self.initial):
            basis.append(list(self.initial))
            span.add(basis[0])
        matrices: dict[Symbol, list[list[int]]] = {c: [] for c in self.matrices}
        for row in basis:
            for c, rows in matrices.items():
                nxt = self.step(row, c)
                coords = span.solve(nxt)
                if coords is None:
                    coords = [0]*len(basis) + [1]
                    span.add(nxt)
                    basis.append(nxt)
                rows.append(coords)
        d = len(basis)
        for rows in matrices.values():
            for coords in rows:
                coords.extend([0]*(d-len(coords)))
        return WeightedAutomaton([int(i == 0) for i in range(d)], matrices,
                                 [self.output(v) for v in basis], self.mod)

    def minimize(self) -> 'WeightedAutomaton[Symbol]':
        """Remove unreachable and unobservable dimensions over a prime field in O(b d³) time."""
        _prime(self.mod)
        return self._reachable().reverse()._reachable().reverse()

    def evaluate_index(self, n: int) -> int:
        """Read n in base b in alphabet order, most significant digit first, using the empty word for zero.

        Time Complexity:
            O((d + E) log_b(n+2)) field operations.
        """
        b = len(self.alphabet)
        if b < 2 or n < 0:
            raise ValueError('expected base >= 2 and n >= 0')
        digits: list[Symbol] = []
        while n:
            n, r = divmod(n, b)
            digits.append(self.alphabet[r])
        return self.evaluate(reversed(digits))

    def compose(self, left: tuple[tuple[int, ...], ...],
                right: tuple[tuple[int, ...], ...]) -> tuple[tuple[int, ...], ...]:
        """Multiply two transition products in concatenation order for use with SegmentTree.

        Time Complexity:
            O(d³).
        """
        d = self.dimension
        if len(left) != d or len(right) != d:
            raise ValueError('incompatible matrix dimensions')
        rows: list[tuple[int, ...]] = []
        for row in left:
            out = [0] * d
            for k in range(d):
                if row[k]:
                    for j in range(d):
                        out[j] += row[k] * right[k][j]
            rows.append(tuple(x % self.mod for x in out))
        return tuple(rows)

    def product(self, word: Iterable[Symbol]) -> tuple[tuple[int, ...], ...]:
        """Return the transition matrix of a word.

        Time Complexity:
            O(length * d * (d + E)).
        """
        rows = self.identity
        for c in word:
            rows = tuple(tuple(self.step(row, c)) for row in rows)
        return rows

    def evaluate_product(self, matrix: Sequence[Sequence[int]]) -> int:
        """Apply the initial and final vectors to a transition product.

        Time Complexity:
            O(d²).
        """
        if len(matrix) != self.dimension:
            raise ValueError('incompatible matrix dimensions')
        return sum(x * self.output(row) for x, row in zip(self.initial, matrix) if x) % self.mod

    def evaluate_repeated(self, word: Iterable[Symbol], count: int) -> int:
        """Evaluate count copies of a word by binary powering.

        Time Complexity:
            O(length * d * (d + E) + d³ log(count+2)).
        """
        if count < 0:
            raise ValueError('negative repetition count')
        if count == 0:
            return self.output(self.initial)
        power = self.product(word)
        result = self.identity
        while count:
            if count & 1:
                result = self.compose(result, power)
            count >>= 1
            if count:
                power = self.compose(power, power)
        return self.evaluate_product(result)


def _recover(values: list[int], alphabet: Sequence[Symbol], offset: int, mod: int,
             max_dimension: int) -> WeightedAutomaton[Symbol] | None:
    # Index the prefix tree by child(p,c) = b*p+c+offset. Offset 1 gives
    # breadth-first word order. Offset 0 identifies leading zero digits.
    # Reserve a middle letter for shifted blocks. Try balanced shapes first:
    # the depths needed to see independent prefixes and suffixes can differ.
    b = len(alphabet)
    rows = (len(values) - offset) // b
    if b == 1:
        return _fit_block(values, alphabet, offset, mod, max_dimension,
                          (rows+1)//2, rows//2)
    shapes: list[tuple[int, int, int]] = []
    width = 1
    while rows:
        shapes.append((min(rows, width), rows, len(shapes)))
        rows = (rows - offset) // b
        width = width*b + 1
    for _, rows, depth in sorted(shapes, reverse=True):
        model = _fit_block(values, alphabet, offset, mod, max_dimension, rows, depth)
        if model is not None:
            return model
    return None


def _fit_block(values: list[int], alphabet: Sequence[Symbol], offset: int, mod: int,
               max_dimension: int, rows: int, depth: int) -> WeightedAutomaton[Symbol] | None:
    # Each suffix acts by p -> step*p+shift on prefix indices.
    b = len(alphabet)
    layer = [(1, 0)]
    suffixes = layer.copy()
    for _ in range(depth):
        layer = [(step*b, shift*b + c + offset) for step, shift in layer for c in range(b)]
        suffixes.extend(layer)

    # Select an invertible submatrix by recording the original row and
    # pivot column at each independent row. Never invert the whole table.
    basis: list[tuple[int, list[int]]] = []
    prefixes: list[int] = []
    for i in range(rows):
        row = [values[i*step + shift] for step, shift in suffixes]
        for j, pivot in basis:
            x = row[j]
            if x:
                row = [(a - x*y) % mod for a, y in zip(row, pivot)]
        for j, x in enumerate(row):
            if x:
                if len(basis) == max_dimension:
                    return None
                scale = pow(x, -1, mod)
                basis.append((j, [v * scale % mod for v in row]))
                prefixes.append(i)
                break
        if len(basis) == len(suffixes):
            break

    d = len(basis)
    columns = [suffixes[j] for j, _ in basis]

    def sample(i: int) -> list[int]:
        return [values[i*step + shift] for step, shift in columns]

    # Coordinates are coefficients on the prefix basis. Thus A_c = H_c H^-1.
    _HankelMatrix.set_mod(mod, primality_check=False)
    inverse = ~_HankelMatrix(d, d, [sample(i) for i in prefixes])

    def coordinates(i: int) -> list[int]:
        row = sample(i)
        return [sum(x * inverse[k, j] for k, x in enumerate(row)) % mod for j in range(d)]

    matrices = {c: [coordinates(i*b + j + offset) for i in prefixes]
                for j, c in enumerate(alphabet)}
    model = WeightedAutomaton(coordinates(0), matrices, [values[i] for i in prefixes], mod)

    # Replay every supplied observation, including the incomplete last layer.
    states = [list(model.initial)]
    if model.output(model.initial) != values[0]:
        return None
    for i in range(1, len(values)):
        parent, digit = divmod(i - offset, b)
        state = model.step(states[parent], alphabet[digit])
        if model.output(state) != values[i]:
            return None
        if i*b + offset < len(values):
            states.append(state)
    return model


def _prime(mod: int | None) -> int:
    if mod is None:
        return FormalPowerSeriesMod.get_prime_mod()
    if mod < 2 or not PrimeFactor.is_prime(mod):
        raise ValueError('inference requires a prime modulus')
    return mod


@overload
def find_weighted_automaton(
    naive: Callable[[str], int],
    alphabet: str, max_length: int = 5, *,
    max_dimension: int = 32, mod: int | None = None,
) -> WeightedAutomaton[str] | None:
    ...


@overload
def find_weighted_automaton(
    naive: Callable[[tuple[Symbol, ...]], int],
    alphabet: Iterable[Symbol], max_length: int = 5, *,
    max_dimension: int = 32, mod: int | None = None,
) -> WeightedAutomaton[Symbol] | None:
    ...


def find_weighted_automaton(
    naive: Callable[[str], int] | Callable[[tuple[Symbol, ...]], int],
    alphabet: Iterable[Symbol], max_length: int = 5, *,
    max_dimension: int = 32, mod: int | None = None,
) -> WeightedAutomaton[Symbol] | None:
    """Fit a linear representation from all words up to a length limit, including the empty word.

    The fitted rank is at most max_dimension. Return None if the sampled
    Hankel blocks cannot explain every sample. A fit is a conjecture unless
    its rank reaches a proven dimension bound or equivalence is shown separately.
    Use a string of distinct characters for a string oracle. Any other finite
    iterable of hashable symbols gives a tuple oracle, keeping the first
    occurrence of each symbol. The prime modulus defaults to the FPS field.

    Examples:
        >>> model = find_weighted_automaton(lambda s: s.count('a'), 'ab', 3)
        >>> model.dimension, model.evaluate('ababaaa')
        (2, 5)
        >>> find_weighted_automaton(sum, [1, 3, 3], 3).evaluate(iter([1, 3, 1]))
        5

    Time Complexity:
        Per block O(N (d+1)² + b d³), plus N oracle calls for N = sum(b**i, i=0..max_length),
        alphabet size b and dimension d. Word construction costs O(N max_length).

        Try at most max_length blocks. A unary alphabet uses one block
        with O(N² (d+1)) elimination.

    Space Complexity:
        O(N (d+1) + b d²) plus oracle workspace.
    """
    p = _prime(mod)
    if max_length < 1 or max_dimension < 0:
        raise ValueError('expected positive length and nonnegative dimension bound')
    symbols = distinct_symbols(alphabet)
    oracle = tuple_oracle(naive, isinstance(alphabet, str))
    values = [oracle(word) % p for i in range(max_length + 1)
              for word in product(symbols, repeat=i)]
    return _recover(values, symbols, 1, p, max_dimension)


def find_regular_sequence(
    sequence: Sequence[int], base: int = 2, *, max_dimension: int = 32, mod: int | None = None,
) -> WeightedAutomaton[str] | None:
    """Fit a base-k linear representation of a zero-based prefix, or return None.

    Call evaluate_index(n) on the result. Leading zeros preserve the initial
    state. The alphabet uses digits 0-9 then a-z. A finite fit is heuristic.

    Examples:
        >>> model = find_regular_sequence([i.bit_count() for i in range(64)])
        >>> model.evaluate_index(2**100 - 1)
        100

    Time Complexity:
        O((N (d+1)² + base * d³) log_base(N+2)) for N samples and dimension d.

    Space Complexity:
        O(N (d+1) + base * d²).
    """
    if not 2 <= base <= 36 or max_dimension < 0:
        raise ValueError('expected base 2..36 and nonnegative dimension bound')
    p = _prime(mod)
    return _recover([x % p for x in sequence], '0123456789abcdefghijklmnopqrstuvwxyz'[:base],
                    0, p, max_dimension)


class PolynomialTransition:
    """A linear DP whose row transition matrix is polynomial in each input weight.

    Entry (i,j) of coefficients is a polynomial in ascending degree order.
    Input weights may be negative. All arithmetic uses the stored prime modulus.

    Space Complexity:
        O(d² (h+1)) for dimension d and degree h.
    """

    def __init__(self, initial: Sequence[int], coefficients: Sequence[Sequence[Sequence[int]]],
                 final: Sequence[int], mod: int = 998244353) -> None:
        self.mod = _prime(mod)
        d = self.dimension = len(initial)
        if len(final) != d or len(coefficients) != d or any(len(row) != d for row in coefficients):
            raise ValueError('incompatible polynomial matrix dimensions')
        self.initial = tuple(x % mod for x in initial)
        self.final = tuple(x % mod for x in final)
        self.coefficients = tuple(tuple(tuple(x % mod for x in poly) for poly in row)
                                  for row in coefficients)
        self._edges = [(i, j, poly) for i, row in enumerate(self.coefficients)
                       for j, poly in enumerate(row) if any(poly)]

    def evaluate(self, weights: Iterable[int]) -> int:
        """Apply the weight-dependent transitions in input order.

        Time Complexity:
            O(d + length * (d + E (h+1))) with E nonzero entries.
        """
        state = list(self.initial)
        p = self.mod
        for x in weights:
            x %= p
            nxt = [0] * self.dimension
            for i, j, poly in self._edges:
                value = 0
                for c in reversed(poly):
                    value = (value * x + c) % p
                nxt[j] += value * state[i]
            state = [v % p for v in nxt]
        return sum(x*y for x, y in zip(state, self.final)) % p

    def evaluate_progression(self, n: int, *, start: int = 0) -> int:
        """Evaluate n consecutive weights from start using the matching FPS modulus.

        Time Complexity:
            O(M(sqrt(min(n,p))) + log(n+2)) for fixed dimension and degree.
        """
        if n < 0 or FormalPowerSeriesMod.get_prime_mod() != self.mod:
            raise ValueError('expected n >= 0 and the same FPS modulus as the model')
        if not self.dimension:
            return 0
        # polynomial_matrix_product acts on columns, so transpose each factor.
        matrix = polynomial_matrix_product(list(zip(*self.coefficients)), n, start=start)
        return sum(y * sum(x*v for x, v in zip(row, self.initial))
                   for y, row in zip(self.final, matrix)) % self.mod


def find_polynomial_transition(
    naive: Callable[[tuple[int, ...]], int], max_degree: int, max_length: int = 5, *,
    nodes: Sequence[int] | None = None, max_dimension: int = 32, max_words: int = 10000,
    checks: Iterable[tuple[Sequence[int], int]] = (), mod: int | None = None,
) -> PolynomialTransition | None:
    """Interpolate weight-dependent transitions in one common Hankel basis.

    Enumerate tuples over h+1 distinct nodes (default 0 through h), including
    the empty tuple. Use checks at other weights to test the degree assumption.
    Return None if reconstruction or a check fails. The word budget includes
    the empty tuple and is enforced before calling the oracle.

    Examples:
        >>> model = find_polynomial_transition(sum, 1, 3)
        >>> model.evaluate([25, -3, 10])
        32

    Time Complexity:
        Word inference on b=h+1 symbols plus O(b³ + d² b²) for interpolation
        and the cost of the supplied checks, with dimension d.

    Space Complexity:
        Word inference workspace plus O(b² + d² b).
    """
    p = _prime(mod)
    b = max_degree + 1
    if max_dimension < 0:
        raise ValueError('negative dimension limit')
    if not 1 <= b <= p or max_length < 1:
        raise ValueError('expected degree below the modulus and positive length')
    total = 1
    for _ in range(max_length):
        total = b * total + 1
        if total > max_words:
            raise ValueError('word enumeration exceeds max_words')
    xs = list(range(b)) if nodes is None else list(nodes)
    if len(xs) != b or len({x % p for x in xs}) != b:
        raise ValueError('expected degree+1 distinct nodes modulo the prime')
    # Fitting each weight independently would give unrelated state bases.
    values = [naive(word) % p for length in range(max_length + 1)
              for word in product(xs, repeat=length)]
    machine = _recover(values, ''.join(map(chr, range(b))), 1, p, max_dimension)
    if machine is None:
        return None

    vandermonde = [[pow(x, j, p) for j in range(b)] for x in xs]
    inverse = ~_HankelMatrix(b, b, vandermonde)
    matrices = list(machine.matrices.values())
    coefficients = [[inverse.matvec([a[i][j] for a in matrices]) for j in range(machine.dimension)]
                    for i in range(machine.dimension)]
    model = PolynomialTransition(machine.initial, coefficients, machine.final, p)
    if any(model.evaluate(word) != y % p for word, y in checks):
        return None
    return model
