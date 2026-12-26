"""Integer and modular sequence candidates and checks on held-out terms."""

from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from itertools import chain
from operator import index
from typing import Literal

from cplib.mathematics import (
    FormalPowerSeriesMod as FPS,
    KnownSequenceRelation,
    Quasipolynomial,
    WeightedAutomaton,
    algebraic_series_prefix,
    algebraic_to_recurrence,
    count_primes,
    count_squarefrees,
    evaluate_linear_recurrence,
    evaluate_newton,
    evaluate_polynomial_recurrence,
    find_known_sequence_relation,
    find_linear_recurrence,
    find_polynomial_recurrence,
    find_quasipolynomial,
    find_regular_sequence,
    forward_differences,
    polynomial_roots,
    sum_of_primes,
    sum_over_divisors,
    sum_over_quotients,
)
from cplib.tools._dp.codegen import compact_word_source, export_dp_source
from cplib.tools._search import SearchRun, SearchStatus


@dataclass(frozen=True)
class _Model:
    method: Literal['quasipolynomial', 'linear', 'polynomial']
    coef: list[list[int]]
    init: list[int]
    limit: int | None = None

    def describe(self) -> str:
        degree = max(map(len, self.coef)) - 1
        if self.method == 'quasipolynomial':
            return f'quasipolynomial period={len(self.coef)} degree={degree}, O(degree+1)'
        if self.method == 'linear':
            return f'linear order={len(self.init)}, O(M(order) log(n+2))'
        limit = '' if self.limit is None else f', n <= {self.limit}'
        ratio = ''
        if len(self.coef) == 2 and len(self.init) == 1:
            ratio = f', hypergeometric P={[-x % FPS.get_mod() for x in self.coef[0]]} Q={self.coef[1]}'
        return (f'polynomial order={len(self.coef)-1} degree={degree}{ratio}, '
                f'O(M(sqrt(min(n,mod))) + log(n+2)) for fixed order and degree{limit}')

    def at(self, n: int) -> int:
        if self.method == 'quasipolynomial':
            return Quasipolynomial(self.coef, FPS.get_mod()).evaluate(n)
        if self.method == 'linear':
            return evaluate_linear_recurrence(self.coef[0], self.init, n)
        return evaluate_polynomial_recurrence(self.coef, self.init, n)

    def next_term(self, prefix: list[int]) -> int:
        if len(prefix) < len(self.init):
            return self.init[len(prefix)]
        if self.method == 'linear':
            return sum(c * prefix[-i] for i, c in enumerate(self.coef[0], 1)) % FPS.get_mod()
        if self.method == 'polynomial':
            return evaluate_polynomial_recurrence(self.coef, prefix, len(prefix))
        return self.at(len(prefix))

    def source(self, mod: int, *, standalone: bool, minimal: bool) -> str:
        if minimal and self.method == 'linear' and len(self.init) <= 1:
            if not self.init:
                return 'input()\nprint(0)\n'
            return f'n = int(input())\nprint({self.init[0]} * pow({self.coef[0][0]}, n, {mod}) % {mod})\n'
        if minimal and self.method == 'quasipolynomial':
            return f"""mod = {mod}
differences = {self.coef!r}
q, r = divmod(int(input()), len(differences))
q %= mod
a = differences[r]
num, den = a[-1], 1
for i in range(len(a) - 2, -1, -1):
    den = den * (i + 1) % mod
    num = (num * (q - i) + den * a[i]) % mod
print(num * pow(den, -1, mod) % mod)
"""
        setup, expr = self.expression(mod)
        return export_dp_source(setup + f'n = int(input())\nprint({expr})\n', standalone or minimal)

    def expression(self, mod: int) -> tuple[str, str]:
        if self.method == 'quasipolynomial':
            name = 'Quasipolynomial'
            expr = f'{name}({self.coef}, {mod}).evaluate(n)'
            setup = ''
        else:
            linear = self.method == 'linear'
            name = 'evaluate_linear_recurrence' if linear else 'evaluate_polynomial_recurrence'
            expr = f'{name}({self.coef[0] if linear else self.coef}, {self.init}, n)'
            name = f'FormalPowerSeriesMod, {name}'
            setup = f'FormalPowerSeriesMod.set_mod({mod})\n'
        return f'from cplib.mathematics import {name}\n\n{setup}', expr


@dataclass(frozen=True)
class _Digits:
    machine: WeightedAutomaton[str]
    method = 'regular'
    limit = None

    def describe(self) -> str:
        b = len(self.machine.alphabet)
        return (f'regular base={b} dimension={self.machine.dimension}, '
                f'O({self.machine.dimension}² log_{b}(n+2))')

    def at(self, n: int) -> int:
        return self.machine.evaluate_index(n)

    def next_term(self, prefix: list[int]) -> int:
        return self.at(len(prefix))

    def source(self, mod: int, *, standalone: bool, minimal: bool) -> str:
        if minimal:
            prelude = (f'alphabet = {self.machine.alphabet!r}\nn = int(input())\ndigits: list[str] = []\n'
                       'while n > 0:\n    n, i = divmod(n, len(alphabet))\n    digits.append(alphabet[i])\n')
            return compact_word_source(self.machine, True, (self.machine.final,), 'evaluate', None,
                                       input_spec=(prelude, 'reversed(digits)'))
        setup, expr = self.expression(mod)
        return export_dp_source(setup + f'n = int(input())\nprint({expr})\n', standalone)

    def expression(self, mod: int) -> tuple[str, str]:
        m = self.machine
        return ('from cplib.mathematics import WeightedAutomaton\n',
                f'WeightedAutomaton({m.initial!r}, {m.matrices!r}, {m.final!r}, {mod}).evaluate_index(n)')


@dataclass(frozen=True)
class _Known:
    relation: KnownSequenceRelation
    limit: int | None
    method = 'known'

    def describe(self) -> str:
        name, p, q = self.relation
        cost = 'O(log(n+2))' if name in ('one', 'pow2', 'pow3', 'fibonacci') else 'O(M(sqrt(min(n,mod))) + log(n+2))'
        limit = '' if self.limit is None else f', n <= {self.limit}'
        return f'{name} * P/Q, P={p} Q={q}, {cost} for fixed degree{limit}'

    def at(self, n: int) -> int:
        return self.relation.evaluate(n)

    def next_term(self, prefix: list[int]) -> int:
        return self.at(len(prefix))

    def source(self, mod: int, *, standalone: bool, minimal: bool) -> str:
        setup, expr = self.expression(mod)
        return export_dp_source(setup + f'n = int(input())\nprint({expr})\n', standalone or minimal)

    def expression(self, mod: int) -> tuple[str, str]:
        return ('from cplib.mathematics import FormalPowerSeriesMod, KnownSequenceRelation\n\n'
                f'FormalPowerSeriesMod.set_mod({mod})\n', f'{self.relation!r}.evaluate(n)')


SequenceCandidate = _Model | _Digits | _Known


def polynomial_model(coef: list[list[int]], train: list[int]) -> _Model:
    # A root at row i prevents determining term i+d. Retain enough initial
    # values to restart after every singularity already in the training set.
    d = len(coef) - 1
    start = len(train) - d
    mod = FPS.get_mod()
    seed = d
    limit = None
    for root in polynomial_roots(FPS(coef[-1])):
        first = start + (root - start) % mod
        if first >= mod:
            seed = max(seed, first - mod + d + 1)
        if limit is None or first + d - 1 < limit:
            limit = first + d - 1
    return _Model('polynomial', coef, train[:seed], limit)


def _from_equation(equation: list[list[int]], train: list[int], order: int, degree: int,
                   notes: list[str], trusted: bool) -> _Model | None:
    if not train:
        notes.append('the constant term is required to select a branch')
        return None
    try:
        prefix = algebraic_series_prefix(equation, train[0], max(order, len(train)))
    except ValueError as exc:
        notes.append(f'algebraic: {exc}')
        return None
    if prefix[:len(train)] != train:
        notes.append('the algebraic equation contradicts the DP')
        return None
    coef = algebraic_to_recurrence(equation, train[0], order, degree)
    if coef is None:
        notes.append('no certified recurrence within the search bounds')
        return None
    origin = 'supplied' if trusted else 'guessed'
    notes.append(f'recurrence certified for the {origin} equation')
    return polynomial_model(coef, prefix[:max(len(train), len(coef)-1)])


def sequence_candidates(train: list[int], period: int, order: int, degree: int,
                        bound: int | None, notes: list[str], bases: Sequence[int],
                        max_dimension: int, references: Sequence[str],
                        equation: list[list[int]] | None, trusted: bool) -> Iterator[SequenceCandidate]:
    if trusted and equation is not None:
        derived = _from_equation(equation, train, order, degree, notes, True)
        if derived is not None:
            yield derived
        return
    linear = find_linear_recurrence(train)
    d = len(linear)
    if bound is not None:
        notes.append(f'assumed linear order <= {bound}')
        if d > bound:
            notes.append('prefix contradicts order_bound')
        elif len(train) < bound + d:
            notes.append(f'need at least {bound + d} terms for this bound and fit')
        else:
            yield _Model('linear', [linear], train[:d])
        return

    # Prefer direct evaluation, then logarithmic evaluation, then block products.
    quasi = find_quasipolynomial(train, period, degree)
    if quasi is not None:
        yield _Model('quasipolynomial', quasi.differences, [])
    if 2 * d <= len(train):
        yield _Model('linear', [linear], train[:d])
    for base in bases:
        machine = find_regular_sequence(train, base, max_dimension=max_dimension)
        if machine is not None:
            yield _Digits(machine)
    poly = find_polynomial_recurrence(train, order, degree)
    if poly is not None and len(poly) == 2 and any(len(p) > 1 for p in poly):
        yield polynomial_model(poly, train)
    for name in references:
        relation = find_known_sequence_relation(train, name, degree)
        if relation is not None and any(relation.numerator):
            first = relation.first_singularity()
            yield _Known(relation, None if first is None else first-1)
    if poly is not None and len(poly) > 2 and any(len(p) > 1 for p in poly):
        yield polynomial_model(poly, train)
    if equation is not None:
        derived = _from_equation(equation, train, order, degree, notes, False)
        if derived is not None and derived.coef != poly:
            yield derived


def reject_model(model: SequenceCandidate, values: list[int], split: int, checks: dict[int, int],
                 max_n: int | None) -> str | None:
    if model.limit is not None and model.limit < max(len(values)-1, max_n or 0, max(checks, default=0)):
        return f'singular before term {model.limit + 1}'
    prefix = values[:split]
    for i in range(split, len(values)):
        if model.next_term(prefix) != values[i]:
            return f'holdout mismatch at n={i}'
        prefix.append(values[i])
    for i, y in checks.items():
        if i >= len(values) and model.at(i) != y:
            return f'external mismatch at n={i}'
    return None


def disagreement(models: list[SequenceCandidate], values: list[int], max_n: int | None) -> int | None:
    # These probes can disprove agreement, never certify it.
    if len(models) < 2:
        return None
    prefix = values.copy()
    for n in range(len(values), len(values) + 16):
        if max_n is not None and n > max_n:
            break
        predictions = {m.next_term(prefix) for m in models if m.limit is None or n <= m.limit}
        if len(predictions) > 1:
            return n
        if not predictions:
            break
        prefix.append(predictions.pop())
    return None


@dataclass(frozen=True)
class IntegerSequenceFit:
    status: SearchStatus
    method: str
    formula: str
    evaluator: Callable[[int], int]
    expression: tuple[str, str]

    def evaluate(self, n: int) -> int:
        n = index(n)
        if n < 0:
            raise ValueError('negative index')
        return self.evaluator(n)

    def validate(self, checks: Iterable[tuple[int, int]]) -> bool:
        return all(self.evaluate(n) == index(y) for n, y in checks)

    def report(self) -> str:
        return self.formula

    @property
    def source(self) -> str:
        setup, expr = self.expression
        return setup + f'n = int(input())\nprint({expr})\n'

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        return export_dp_source(self.source, standalone or minimal)


def _weighted_sum(
    terms: Sequence[int], degree: int, aggregate: Callable[[int, Callable[[int], int]], int],
    method: str, status: SearchStatus,
) -> IntegerSequenceFit:
    # Both sums contain one copy of P(n). All other arguments are smaller.
    offset = terms[0]
    weights = [0]
    for n in range(1, min(degree + 2, len(terms) - 1)):
        weights.append(0)
        weights[n] = terms[n] - offset - aggregate(n, weights.__getitem__)
    coefficients = forward_differences(weights[1:])

    def weight(q: int) -> int:
        return evaluate_newton(coefficients, q-1)

    def evaluate(n: int) -> int:
        return offset + aggregate(n, weight)

    formula = f'{offset} + sum P(q), coefficients of C(q-1,i)={coefficients}, O((d+1) sqrt(n))'
    name = aggregate.__name__
    source = (f'from cplib.mathematics import evaluate_newton, {name}\n',
              f'{offset} + {name}(n, lambda q: evaluate_newton({coefficients!r}, q-1))')
    return IntegerSequenceFit(status, method, formula, evaluate, source)


def _integer_candidates(
    terms: Sequence[int], degree: int, period: int, status: SearchStatus,
) -> Iterator[IntegerSequenceFit]:
    quasi = find_quasipolynomial(terms, period, degree, exact=True)
    if quasi is not None:
        formula = f'Newton rows={quasi.differences}, O(d+1)'
        source = ('from cplib.mathematics import Quasipolynomial\n',
                  f'Quasipolynomial({quasi.differences!r}, 0).evaluate(n)')
        yield IntegerSequenceFit(status, 'quasipolynomial', formula, quasi.evaluate, source)
    yield _weighted_sum(terms, degree, sum_over_quotients, 'floor_quotients', status)
    yield _weighted_sum(terms, degree, sum_over_divisors, 'divisors', status)
    for fn, cost in ((count_primes, 'O(n^(3/4))'), (sum_of_primes, 'O(n^(3/4))'),
                     (count_squarefrees, 'O(n^(2/5))')):
        source = f'from cplib.mathematics import {fn.__name__}\n', f'{fn.__name__}(n)'
        yield IntegerSequenceFit(status, fn.__name__, cost, fn, source)


def integer_sequence_search(
    run: SearchRun, samples: list[int], checks: dict[int, int], *,
    max_degree: int, max_period: int, probes: int,
) -> IntegerSequenceFit | None:
    if len(samples) < 4:
        run.log('need at least four terms')
        return None
    split = len(samples) - min(max(1, probes), len(samples) // 3)
    external = [(n, y) for n, y in checks.items() if n >= len(samples)]
    run.log(f'integer training={split} holdout={len(samples)-split} external checks={len(external)}')
    status: SearchStatus = 'VALIDATED' if external else 'CONJECTURED'
    for fit in _integer_candidates(samples[:split], max_degree, max_period, status):
        for n, expected in chain(enumerate(samples), external):
            run.tick()
            if fit.evaluate(n) != expected:
                run.log(f'{fit.method} rejected at n={n}')
                break
        else:
            return fit
    run.log('no matching integer formula')
    return None
