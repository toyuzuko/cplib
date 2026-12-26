"""Search for fast evaluators of sequences, words, trees and range queries."""

from collections import Counter
from collections.abc import Callable, Collection, Generator, Iterable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, replace
from functools import cache
from itertools import accumulate, chain, count, groupby, islice, product
from operator import add, index
from random import Random
from typing import Any, Generic, Literal, TypeVar, cast, overload

from cplib.datastructure.segtree import SegmentTree
from cplib.mathematics import (
    ConvolutionMod,
    FormalPowerSeriesMod as FPS,
    FPSAutomaton,
    MaxPlusAutomaton,
    PolynomialTransition,
    PrimeFactor,
    TreeAutomaton,
    WeightedAutomaton,
    WeightedFPSAutomaton,
    evaluate_newton,
    find_algebraic_generating_function,
    find_fps_automaton,
    find_linear_recurrence,
    find_max_plus_automaton,
    find_polynomial_transition,
    find_tree_automaton,
    find_weighted_automaton,
    find_weighted_fps_automaton,
    forward_differences,
    polynomial_interpolation,
    set_convolution_mod,
    sum_order_statistics,
)
from cplib.mathematics._alphabet import Symbol, distinct_symbols, tree_layers, tuple_oracle
from cplib.mathematics._tree_input import GraphCodec, GraphFormat, GraphTree, TreeFormat
from cplib.sequence.rangeoffline import range_frequency_sums
from cplib.sequence.window import SubarraySummary
from cplib.tools._dp.active import ActiveModel, WordValidation, independent_checks, learn_active, word_challenges
from cplib.tools._dp.choices import ChoiceOracle, choice_optimum
from cplib.tools._dp.codegen import (
    WordOperation, automaton_source, compact_choices_source, compact_digits_source, compact_scores_source,
    compact_word_source, export_dp_source, fold_source, word_input,
)
from cplib.tools._dp.digits import decode_digits, digit_box_state, encode_digits
from cplib.tools._dp.elements import ElementFit, ElementShape, active_elements, fit_elements
from cplib.tools._dp.sequence import (
    IntegerSequenceFit, SequenceCandidate, disagreement, integer_sequence_search,
    polynomial_model, reject_model, sequence_candidates,
)
from cplib.tools._dp.states import CycleFit, StateFit, simulate_vectors, state_graph
from cplib.tools._dp.transform import WeightDomain, domain_probes, extend_domain, padded_subsets, subset_counts
from cplib.tools._dp.trials import Trial, trial_schedule, validation_words, weighted_trials
from cplib.tools._dp.vectors import FoldFit, VectorShape, fit_fold
from cplib.tools._search import SearchDeadline as _Deadline, SearchRun, SearchStatus as _Status, search_report


@contextmanager
def _field(mod: int) -> Generator[None, None, None]:
    # The caller may have configured the transform and FPS fields separately.
    fps, ntt = FPS.get_mod(), ConvolutionMod.get_mod()
    try:
        FPS.set_mod(mod)
        FPS.get_prime_mod()
        yield
    finally:
        FPS.set_mod(fps)
        set_convolution_mod(ntt)


def _samples(checks: Iterable[tuple[int, int]], mod: int) -> dict[int, int]:
    expected: dict[int, int] = {}
    for k, value in checks:
        k, value = index(k), index(value)
        if mod:
            value %= mod
        if k < 0 or expected.setdefault(k, value) != value:
            raise ValueError(f'invalid or conflicting checks at n={k}')
    return expected


@dataclass(frozen=True)
class GuessResult:
    """Search outcome with validation counts, candidate costs and rejection reasons.

    PROVEN assumes the supplied linear order bound or algebraic equation. VALIDATED requires both
    held-out terms and a check beyond the consumed prefix. CONJECTURED lacks
    an external check. AMBIGUOUS and FAILED disable evaluation and export.

    Space Complexity:
        O(L + U) for L consumed terms and U fitted coefficients.
    """

    status: _Status
    mod: int
    training_terms: int
    validation_terms: int
    external_checks: int
    max_n: int | None
    _models: tuple[SequenceCandidate, ...]
    diagnostics: tuple[str, ...]
    algebraic_relation: list[list[int]] | None = None

    @property
    def method(self) -> str | None:
        """Return the selected method, or None when there is no unique choice."""
        return None if self.status in ('FAILED', 'AMBIGUOUS') else self._models[0].method

    def _selected(self) -> SequenceCandidate:
        if self.method is None:
            raise ValueError(f'{self.status}: no evaluator selected')
        return self._models[0]

    def evaluate(self, n: int) -> int:
        """Evaluate the selected model at a nonnegative index in its regular range."""
        model = self._selected()
        if n < 0 or (model.limit is not None and n > model.limit):
            raise ValueError('index outside the evaluable range')
        with _field(self.mod):
            return model.at(n)

    def validate(self, checks: Iterable[tuple[int, int]]) -> bool:
        """Compare additional samples modulo the fitted prime without changing the result."""
        self._selected()
        expected = _samples(checks, self.mod)
        return all(self.evaluate(n) == y for n, y in expected.items())

    def report(self) -> str:
        """Describe the last search round and the cost of each surviving evaluator."""
        lines = [f'{self.status}  method={self.method}  mod={self.mod}  max_n={self.max_n}',
                 f'training={self.training_terms}  holdout={self.validation_terms}  '
                 f'external checks={self.external_checks}']
        with _field(self.mod):
            lines.extend(m.describe() for m in self._models)
        lines.extend(self.diagnostics)
        if self.algebraic_relation is not None:
            lines.append(f'Algebraic equation: {self.algebraic_relation}')
        return '\n'.join(lines)

    @property
    def expression(self) -> tuple[str, str]:
        """Return setup code and an expression in n for use alongside other fitted sequences."""
        return self._selected().expression(self.mod)

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        """Generate a solver for one index. Use minimal=True for a compact standalone program."""
        return self._selected().source(self.mod, standalone=standalone, minimal=minimal)


def auto_guess(
    sequence: Iterable[int], *, checks: Iterable[tuple[int, int]] = (),
    mod: int = 998244353, max_n: int | None = None, max_terms: int = 256,
    validation_terms: int = 4, order_bound: int | None = None,
    bases: Sequence[int] = (2, 10), max_dimension: int = 16,
    max_period: int = 32, max_order: int = 4, max_degree: int = 6, max_power: int = 0,
    known_sequences: Sequence[str] = ('one', 'fibonacci', 'pow2', 'pow3', 'factorial',
                                     'inverse_factorial', 'central_binomial', 'catalan'),
    equation: Sequence[Sequence[int]] | None = None,
) -> GuessResult:
    """Search for a fast evaluator of a zero-based scalar DP over a prime field.

    Args:
        sequence: Terms in order. Iterators stop on success. A Sequence uses its entire budget.
        checks: Trusted index-value pairs for the same problem parameters.
        mod: Prime used for fitting, checking and evaluation.
        max_n: Optional largest required index. Reject recurrences singular in this range.
        max_terms: Maximum number of terms to consume, including validation.
        validation_terms: Desired holdout size, reduced for short inputs.
        order_bound: Proven linear order bound D. Restrict the search to Berlekamp–Massey and require D+d terms for a fit of order d.
        bases: Digit bases to try in order. Use an empty tuple to skip digit inference.
        max_dimension: Maximum rank of a digit representation.
        max_period: Largest quasipolynomial period.
        max_order: Largest polynomial recurrence order.
        max_degree: Maximum polynomial degree, capped at mod-1.
        max_power: Positive values enable inference of an algebraic equation and conversion to a recurrence.
        known_sequences: Reference names for rational multipliers. Pass () to disable.
        equation: Trusted polynomial equation in ascending y then x order. Use the first term to select its simple branch.

    Returns:
        A report with a selected evaluator when possible. Sample agreement alone is heuristic.

    Notes:
        The search tries quasipolynomials, linear recurrences, digit models,
        hypergeometric ratios, reference formulas and higher-order recurrences.
        It probes the next 16 terms for disagreement.
        The FPS and convolution moduli are temporarily changed during the search.

    Examples:
        >>> result = auto_guess((n * n for n in range(100)), checks=[(1000, 1000000)])
        >>> assert (result.status, result.method, result.evaluate(50)) == ('VALIDATED', 'quasipolynomial', 2500)

    Time Complexity:
        Per round, O(L² + L P (h+1) + L U² d (h+1)) for fitting, plus root
        finding, digit inference, reference fits, algebraic conversion and external checks.
        L is the prefix length, P the period bound, d the order bound for
        polynomial recurrences, h the degree bound and U = (d+1)(h+1).

    Space Complexity:
        O(L U) for recurrence fitting plus digit inference, diagnostics, samples and evaluator workspace.
    """
    mod = index(mod)
    if (max_terms < 1 or validation_terms < 1 or max_period < 1 or max_order < 1
            or max_degree < 0 or max_power < 0 or (max_n is not None and max_n < 0)
            or (order_bound is not None and order_bound < 1)):
        raise ValueError('invalid search bounds')
    if max_dimension < 0 or any(not 2 <= base <= 36 for base in bases):
        raise ValueError('expected bases 2..36 and nonnegative max_dimension')
    if equation is not None and order_bound is not None:
        raise ValueError('choose either equation or order_bound')
    with _field(mod):
        trusted = equation is not None
        relation = None if equation is None else [[index(c) % mod for c in row] for row in equation]
        expected = _samples(checks, mod)
        degree = min(max_degree, mod - 1)
        source = iter(sequence)
        values: list[int] = []
        target = min(max_terms, 16 + validation_terms)
        if isinstance(sequence, Sequence):
            target = min(max_terms, len(sequence))
        elif trusted:
            target = 1
        elif order_bound is not None:
            target = min(max_terms, 2 * order_bound)

        while True:
            values.extend(index(x) % mod for x in islice(source, target - len(values)))
            size = len(values)
            last = (size < target or target == max_terms or isinstance(sequence, Sequence)
                    or order_bound is not None or trusted)
            holdout = min(validation_terms, max(1, size // 3)) if size else 0
            if order_bound is not None or trusted:
                holdout = 0
            split = size - holdout
            train = values[:split]
            accepted: list[SequenceCandidate] = []
            notes: list[str] = []
            conflict = next((n for n, y in expected.items() if n < size and values[n] != y), None)
            if conflict is not None:
                notes.append(f'check contradicts the DP at n={conflict}')
                last = True
            elif split:
                if not trusted and max_power and order_bound is None:
                    relation = find_algebraic_generating_function(train, max_power, degree)
                for model in sequence_candidates(train, max_period, max_order, degree, order_bound,
                                                 notes, bases, max_dimension, known_sequences, relation, trusted):
                    rejection = reject_model(model, values, split, expected, max_n)
                    if rejection:
                        notes.append(f'{model.method}: {rejection}')
                    else:
                        accepted.append(model)

            mismatch = disagreement(accepted, values, max_n)
            if last or (accepted and mismatch is None):
                break
            target = min(max_terms, 2 * target)

        external = sum(n >= size for n in expected)
        status: _Status
        if not accepted:
            status = 'FAILED'
            if not notes:
                notes.append('no fit within the supplied bounds')
        elif mismatch is not None:
            status = 'AMBIGUOUS'
            notes.append(f'candidates disagree at n={mismatch}')
        elif order_bound is not None or trusted:
            status = 'PROVEN'
        elif external:
            status = 'VALIDATED'
        else:
            status = 'CONJECTURED'
        return GuessResult(status, mod, split, holdout, external, max_n, tuple(accepted),
                           tuple(notes), relation)


@dataclass(frozen=True)
class WordGuessResult(Generic[Symbol]):
    """Word search outcome with the fitted automaton or a reason for failure.

    Space Complexity:
        O(b d²) for b letters and d states, plus diagnostics.
    """

    status: _Status
    automaton: WeightedAutomaton[Symbol] | None
    training_words: int
    validation_words: int
    external_checks: int
    reason: str
    _text: bool = True

    def _selected(self) -> WeightedAutomaton[Symbol]:
        if self.automaton is None:
            raise ValueError(self.reason)
        return self.automaton

    def evaluate(self, word: Iterable[Symbol]) -> int:
        """Evaluate one word with the selected automaton."""
        return self._selected().evaluate(word)

    def validate(self, checks: Iterable[tuple[Iterable[Symbol], int]]) -> bool:
        """Compare new word samples modulo the fitted prime."""
        model = self._selected()
        return all(model.evaluate(w) == y % model.mod for w, y in checks)

    def report(self) -> str:
        """Show the dimension, sample counts and evidence for the result."""
        d = None if self.automaton is None else self.automaton.dimension
        return (f'{self.status}  dimension={d}  training={self.training_words}  '
                f'holdout={self.validation_words}  external checks={self.external_checks}\n{self.reason}')

    def generate_code(
        self, *, standalone: bool = False, minimal: bool = False, operation: WordOperation = 'evaluate',
        choices: Mapping[Any, Iterable[Symbol]] | None = None,
    ) -> str:
        """Generate a solver reading one word from stdin, optionally expanded with expander.sh.

        Use minimal=True or a sum operation for a self-contained DP loop.
        See DPSearchResult.generate_code for input formats and operations.
        """
        model = self._selected()
        if minimal or operation != 'evaluate' or choices is not None:
            return compact_word_source(model, self._text, (model.final,), operation, choices)
        return export_dp_source(automaton_source(model, self._text), standalone)


@overload
def auto_guess_word(
    naive: Callable[[str], int],
    alphabet: str, *, checks: Iterable[tuple[Iterable[str], int]] = (),
    mod: int = 998244353, max_length: int = 6, max_dimension: int = 32,
    dimension_bound: int | None = None, max_words: int = 10000,
) -> WordGuessResult[str]:
    ...


@overload
def auto_guess_word(
    naive: Callable[[tuple[Symbol, ...]], int],
    alphabet: Iterable[Symbol], *, checks: Iterable[tuple[Iterable[Symbol], int]] = (),
    mod: int = 998244353, max_length: int = 6, max_dimension: int = 32,
    dimension_bound: int | None = None, max_words: int = 10000,
) -> WordGuessResult[Symbol]:
    ...


def auto_guess_word(
    naive: Callable[[str], int] | Callable[[tuple[Symbol, ...]], int],
    alphabet: Iterable[Symbol], *, checks: Iterable[tuple[Iterable[Symbol], int]] = (),
    mod: int = 998244353, max_length: int = 6, max_dimension: int = 32,
    dimension_bound: int | None = None, max_words: int = 10000,
) -> WordGuessResult[Symbol]:
    """Infer letter matrices and reserve the entire last length for validation.

    Args:
        naive: Answer for any short word, including the empty word.
        alphabet: A string of distinct characters, or a finite iterable of hashable symbols for a tuple oracle.
        checks: Known answers. Only longer words count as external checks.
        mod: Prime modulus.
        max_length: Last length to enumerate, at least two.
        max_dimension: Rank limit for fitting.
        dimension_bound: Proven dimension bound D. Require rank D or exhaustive agreement through length D+d-1.
        max_words: Reject larger enumeration budgets before calling naive.

    Examples:
        >>> result = auto_guess_word(lambda w: w.count('a'), 'ab', dimension_bound=2)
        >>> assert (result.status, result.evaluate('aba')) == ('PROVEN', 2)

    Time Complexity:
        O(max_length * (N (d+1)² + b d³)) plus oracle and external checks for
        N enumerated words, b letters and d states. Unary elimination adds O(N² (d+1)).

    Space Complexity:
        O(N (d+1) + b d²) plus checks and oracle workspace.
    """
    if dimension_bound is not None and dimension_bound < 0:
        raise ValueError('invalid word search bounds or alphabet')
    symbols = distinct_symbols(alphabet)
    text = isinstance(alphabet, str)
    oracle = tuple_oracle(naive, text)
    train = _training_size(len(symbols), max_length, max_words)
    expected: dict[tuple[Symbol, ...], int] = {}
    if mod < 2:
        raise ValueError('expected a prime modulus')
    allowed = set(symbols)
    for sample, y in checks:
        word = tuple(sample)
        if any(c not in allowed for c in word) or expected.setdefault(word, y % mod) != y % mod:
            raise ValueError(f'invalid or conflicting checks for {word!r}')
    model = find_weighted_automaton(oracle, symbols, max_length-1, mod=mod,
                                    max_dimension=max_dimension)
    tested = external = 0

    def failed(reason: str) -> WordGuessResult[Symbol]:
        return WordGuessResult('FAILED', None, train, tested, external, reason, text)

    if model is None:
        return failed('no consistent Hankel fit within the dimension limit')
    for word in product(symbols, repeat=max_length):
        tested += 1
        if model.evaluate(word) != oracle(word) % mod:
            return failed(f'holdout mismatch on {word!r}')
    for word, y in expected.items():
        external += int(len(word) > max_length)
        if model.evaluate(word) != y:
            return failed(f'check mismatch on {word!r}')
    status, reason = _word_status(model.dimension, dimension_bound, max_length, external)
    if status == 'FAILED':
        return failed(reason)
    return WordGuessResult(status, model, train, tested, external, reason, text)


def _word_status(d: int, dimension_bound: int | None, max_length: int, external: int) -> tuple[_Status, str]:
    if dimension_bound is not None:
        if d > dimension_bound:
            return 'FAILED', 'observed rank exceeds dimension_bound'
        if d < dimension_bound and max_length < dimension_bound + d - 1:
            return 'FAILED', 'insufficient coverage for dimension_bound'
        return 'PROVEN', f'assuming dimension <= {dimension_bound}'
    return ('VALIDATED' if external else 'CONJECTURED'), 'finite samples agree'


def _weight_status(d: int, bound: int | None, length: int, external: int, degree: int) -> tuple[_Status, str]:
    status, reason = _word_status(d, bound, length, external)
    if status == 'PROVEN':
        reason += f' and degree <= {degree}'
    return status, reason


def _tree_status(d: int, bound: int | None, external: int) -> tuple[_Status, str]:
    if bound is None:
        return ('VALIDATED' if external else 'CONJECTURED'), 'finite samples agree'
    if d != bound:
        return 'FAILED', 'observed tree rank does not match dimension_bound'
    return 'PROVEN', f'assuming bilinear dimension <= {bound}'


@dataclass(frozen=True)
class WeightGuessResult:
    """Search result for integer weights with polynomial transitions.

    Space Complexity:
        O(d² (h+1)) for dimension d and degree h.
    """

    status: _Status
    model: PolynomialTransition | None
    reason: str

    def _selected(self) -> PolynomialTransition:
        if self.model is None:
            raise ValueError(self.reason)
        return self.model

    def evaluate(self, weights: Iterable[int]) -> int:
        """Evaluate the fitted DP on a sequence of integer weights."""
        return self._selected().evaluate(weights)

    def validate(self, checks: Iterable[tuple[Sequence[int], int]]) -> bool:
        """Check additional weight sequences."""
        model = self._selected()
        return all(model.evaluate(w) == y % model.mod for w, y in checks)

    def report(self) -> str:
        """Describe the fit or the first failed check."""
        d = None if self.model is None else self.model.dimension
        return f'{self.status}  dimension={d}  {self.reason}'

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        """Generate a solver reading a line of space-separated weights."""
        return fold_source(self._selected(), False, None, standalone, minimal)


def auto_guess_weights(
    naive: Callable[[tuple[int, ...]], int], max_degree: int, *,
    nodes: Sequence[int] | None = None, checks: Iterable[tuple[Sequence[int], int]] = (),
    mod: int = 998244353, max_length: int = 6, max_dimension: int = 32,
    dimension_bound: int | None = None, max_words: int = 10000,
) -> WeightGuessResult:
    """Fit polynomial transitions, holding out the last length of the interpolation grid.

    Use max_degree+1 distinct nodes. Include checks outside this grid.
    PROVEN assumes both the stated dimension and the per-weight degree bound.

    Examples:
        >>> result = auto_guess_weights(sum, 1, checks=[([10, -2], 8)])
        >>> assert (result.status, result.evaluate([5, 8])) == ('VALIDATED', 13)

    Time Complexity:
        Transition fitting plus O(b**max_length * max_length * (d+1)² b)
        for b nodes and d states, plus oracle calls and external checks.

    Space Complexity:
        Transition fitting workspace plus checks.
    """
    if max_length < 2 or not 0 <= max_degree < mod or (dimension_bound is not None and dimension_bound < 0):
        raise ValueError('invalid weight search bounds')
    b = max_degree + 1
    total = layer = 1
    for _ in range(max_length):
        layer *= b
        total += layer
        if total > max_words:
            raise ValueError('word enumeration exceeds max_words')
    xs = tuple(range(b)) if nodes is None else tuple(nodes)
    model = find_polynomial_transition(naive, max_degree, max_length-1, nodes=xs, mod=mod,
                                       max_dimension=max_dimension, max_words=total-layer)
    if model is None:
        return WeightGuessResult('FAILED', None, 'no consistent fit')
    for w in product(xs, repeat=max_length):
        if model.evaluate(w) != naive(w) % mod:
            return WeightGuessResult('FAILED', None, f'holdout mismatch on {w}')
    external = 0
    grid = {x % mod for x in xs}
    for weights, y in checks:
        if model.evaluate(weights) != y % mod:
            return WeightGuessResult('FAILED', None, f'check mismatch on {weights}')
        external += int(len(weights) > max_length or any(x % mod not in grid for x in weights))
    status, reason = _weight_status(model.dimension, dimension_bound, max_length, external, max_degree)
    return WeightGuessResult(status, None if status == 'FAILED' else model, reason)


_Structured = TreeAutomaton[Any] | MaxPlusAutomaton[Any] | FPSAutomaton[Any]
_Machine = TypeVar('_Machine', bound=_Structured)
_Answer = int | None | Sequence[int]


def _trim_coefficients(value: Sequence[int], mod: int) -> list[int]:
    v = [x % mod for x in value]
    while v and not v[-1]:
        v.pop()
    return v


def _normalize(model: _Structured, value: _Answer) -> _Answer:
    if isinstance(model, FPSAutomaton) and isinstance(value, Sequence):
        return _trim_coefficients(value, model.mod)
    if isinstance(model, TreeAutomaton) and isinstance(value, int):
        return value % model.mod
    if isinstance(model, MaxPlusAutomaton) and (value is None or isinstance(value, int)):
        return value
    raise ValueError('incompatible answer type')


@dataclass(frozen=True)
class StructuredGuessResult(Generic[_Machine, Symbol]):
    """Search outcome for trees, max-plus scores or polynomial answers.

    Space Complexity:
        The fitted automaton and one diagnostic message.
    """

    status: _Status
    automaton: _Machine | None
    training_cases: int
    validation_cases: int
    external_checks: int
    reason: str
    _text: bool = True
    _minimize: bool = False
    _choice_rows: bool = False

    def _selected(self) -> _Machine:
        if self.automaton is None:
            raise ValueError(self.reason)
        return self.automaton

    def evaluate(self, word: Iterable[Symbol] | GraphTree, *, tree_format: TreeFormat | None = None,
                 root: int | None = None, labels: Iterable[Symbol] | None = None) -> int | None | list[int]:
        """Evaluate a tree, a word or a choice score table. Graph inputs accept vertex labels in vertex order."""
        model = self._selected()
        if isinstance(model, TreeAutomaton):
            return model.evaluate(word, tree_format=tree_format, root=root, labels=labels)
        if tree_format is not None or root is not None or labels is not None:
            raise ValueError('tree options require a tree automaton')
        if self._choice_rows:
            assert isinstance(model, MaxPlusAutomaton)
            result = choice_optimum(model, self._minimize, cast(Iterable[Any], word), None)
            assert result is None or isinstance(result, int)
            return result
        value = model.evaluate(word)
        return -value if self._minimize and isinstance(value, int) else value

    def validate(self, checks: Iterable[tuple[Iterable[Symbol] | GraphTree, _Answer]]) -> bool:
        """Check additional answers, ignoring trailing zero coefficients."""
        model = self._selected()
        return all(self.evaluate(w) == _normalize(model, y) for w, y in checks)

    def report(self) -> str:
        """Show the fitted dimension, sample counts and validation outcome."""
        d = None if self.automaton is None else self.automaton.dimension
        return (f'{self.status}  dimension={d}  training={self.training_cases}  '
                f'holdout={self.validation_cases}  external checks={self.external_checks}\n{self.reason}')

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        """Read one line and print the score, None or space-separated coefficients."""
        model = self._selected()
        if isinstance(model, TreeAutomaton):
            return fold_source(model, self._text, None, standalone, minimal)
        prelude, word = word_input(model.matrices, self._text)
        if isinstance(model, MaxPlusAutomaton):
            if self._choice_rows:
                return compact_choices_source(model, self._minimize)
            if minimal:
                return compact_scores_source(model, prelude, word, self._minimize)
            args = model.initial, model.matrices, model.final
        else:
            args = model.matrices, model.final, model.mod
        cls = type(model).__name__
        unpack = '*' if isinstance(model, FPSAutomaton) else ''
        source = prelude + f'from cplib.mathematics import {cls}\n\nmachine = {cls}{args!r}\n'
        if self._minimize:
            source += f'value = machine.evaluate({word})\nprint(None if value is None else -value)\n'
        else:
            source += f'print({unpack}machine.evaluate({word}))\n'
        return export_dp_source(source, standalone or minimal)


def _check_structured(
    model: _Machine | None, naive: Callable[[tuple[Symbol, ...]], _Answer], train: int,
    holdout: Iterable[tuple[Symbol, ...]], length: int, checks: Iterable[tuple[Iterable[Symbol], _Answer]],
    text: bool, bound: int | None = None, in_grid: Callable[[Symbol], bool] | None = None,
) -> StructuredGuessResult[_Machine, Symbol]:
    tested = external = 0

    def failed(reason: str) -> StructuredGuessResult[_Machine, Symbol]:
        return StructuredGuessResult('FAILED', None, train, tested, external, reason, text)

    if model is None:
        return failed('no consistent fit within the search limits')
    expected: dict[tuple[Symbol, ...], _Answer] = {}
    for sample, y in checks:
        word = tuple(sample)
        if in_grid is None and not isinstance(model, TreeAutomaton) and any(c not in model.matrices for c in word):
            raise ValueError(f'invalid check for {word!r}')
        value = _normalize(model, y)
        if expected.setdefault(word, value) != value:
            raise ValueError(f'conflicting checks for {word!r}')
    for word in holdout:
        tested += 1
        if model.evaluate(word) != _normalize(model, naive(word)):
            return failed(f'holdout mismatch on {word!r}')
    for word, value in expected.items():
        external += int(len(word) > length or (in_grid is not None and any(not in_grid(c) for c in word)))
        if model.evaluate(word) != value:
            return failed(f'check mismatch on {word!r}')
    status: _Status = 'VALIDATED' if external else 'CONJECTURED'
    reason = 'finite samples agree'
    if isinstance(model, TreeAutomaton):
        status, reason = _tree_status(model.dimension, bound, external)
        if status == 'FAILED':
            return failed(reason)
    return StructuredGuessResult(status, model, train, tested, external, reason, text)


def _graph_model(m: TreeAutomaton[int], codec: GraphCodec[Symbol]) -> TreeAutomaton[Symbol]:
    return TreeAutomaton(codec.restore(m.leaves), codec.restore(m.tensors), m.final, m.mod, codec.fmt)


def _graph_result(
    fit: StructuredGuessResult[TreeAutomaton[int], int], codec: GraphCodec[Symbol],
) -> StructuredGuessResult[TreeAutomaton[Symbol], Symbol]:
    m = fit.automaton
    model = None if m is None else _graph_model(m, codec)
    return StructuredGuessResult(fit.status, model, fit.training_cases, fit.validation_cases,
                                 fit.external_checks, fit.reason, False)


@overload
def auto_guess_tree(
    naive: Callable[[str], int],
    leaves: str = 'x', *, operations: str = '*',
    checks: Iterable[tuple[Iterable[str], int]] = (), mod: int = 998244353, max_nodes: int | None = None,
    max_dimension: int = 16, dimension_bound: int | None = None, max_trees: int = 10000,
    tree_format: Literal['postfix'] = 'postfix',
) -> StructuredGuessResult[TreeAutomaton[str], str]:
    ...


@overload
def auto_guess_tree(
    naive: Callable[[tuple[Symbol, ...]], int],
    leaves: Iterable[Symbol] = 'x', *, operations: Iterable[Symbol] = '*',
    checks: Iterable[tuple[Iterable[Symbol], int]] = (), mod: int = 998244353, max_nodes: int | None = None,
    max_dimension: int = 16, dimension_bound: int | None = None, max_trees: int = 10000,
    tree_format: Literal['postfix'] = 'postfix',
) -> StructuredGuessResult[TreeAutomaton[Symbol], Symbol]:
    ...


@overload
def auto_guess_tree(
    naive: Callable[..., int],
    leaves: Iterable[Symbol] = 'x', *, operations: Iterable[Symbol] = '*',
    checks: Iterable[tuple[GraphTree, int]] = (), mod: int = 998244353, max_nodes: int | None = None,
    max_dimension: int = 16, dimension_bound: int | None = None, max_trees: int = 10000,
    tree_format: GraphFormat,
) -> StructuredGuessResult[TreeAutomaton[Symbol], Symbol]:
    ...


def auto_guess_tree(
    naive: Callable[..., int],
    leaves: Iterable[Symbol] = 'x', *, operations: Iterable[Symbol] = '*',
    checks: Iterable[tuple[Iterable[Symbol] | GraphTree, int]] = (), mod: int = 998244353, max_nodes: int | None = None,
    max_dimension: int = 16, dimension_bound: int | None = None, max_trees: int = 10000,
    tree_format: TreeFormat = 'postfix',
) -> StructuredGuessResult[TreeAutomaton[Symbol], Symbol]:
    """Hold out trees with exactly max_nodes operations and learn on smaller postfix trees.

    Use the same tree_format for the oracle, checks and default evaluation.
    For "adjacency", "edges" and "parent", max_nodes counts edges and the
    oracle receives vertices in preorder from root 0. Multiple leaves give
    naive(tree, labels) and checks of the form ((tree, labels), answer).
    Multiple operations label the edges. See TreeAutomaton.

    The default max_nodes is 8. For labelled graph inputs it is reduced
    to fit max_trees. An explicit limit must fit the enumeration budget.

    A trusted bilinear dimension bound must equal the observed rank to
    certify the tensor. The word length criterion does not apply here.

    Examples:
        >>> result = auto_guess_tree(lambda t: t.count('x'), dimension_bound=2)
        >>> assert (result.status, result.evaluate('xxx**')) == ('PROVEN', 3)
        >>> result = auto_guess_tree(len, tree_format='adjacency', max_nodes=5)
        >>> result.evaluate([[1, 2], [0], [0]])
        3

    Time Complexity:
        One find_tree_automaton call plus oracle and evaluation costs for the holdout and checks.

    Space Complexity:
        Fit workspace plus O(N max_nodes) for N trees and storage for checks.
    """
    if tree_format != 'postfix':
        codec = GraphCodec(tree_format, leaves, operations)
        if max_nodes is None:
            max_nodes = codec.default_nodes(8, max_trees)
        fit = auto_guess_tree(codec.oracle(naive), codec.vertices.values(), operations=codec.edges.values(),
                              checks=((codec.encode(cast(GraphTree, t)), y) for t, y in checks), mod=mod,
                              max_nodes=max_nodes, max_dimension=max_dimension,
                              dimension_bound=dimension_bound, max_trees=max_trees)
        return _graph_result(fit, codec)
    if max_nodes is None:
        max_nodes = 8
    if max_nodes < 2 or (dimension_bound is not None and dimension_bound < 0):
        raise ValueError('invalid tree search bounds')
    leaf_symbols = distinct_symbols(leaves)
    op_symbols = distinct_symbols(operations)
    text = isinstance(leaves, str) and isinstance(operations, str)
    oracle: Callable[[tuple[Symbol, ...]], int] = tuple_oracle(naive, text)
    layers = tree_layers(leaf_symbols, op_symbols, max_nodes, max_trees)
    model = find_tree_automaton(oracle, leaf_symbols, max_nodes-1, operations=op_symbols, mod=mod,
                                max_dimension=max_dimension, max_trees=max_trees)
    return _check_structured(model, oracle, sum(map(len, layers[:-1])), layers[-1],
                             2*max_nodes+1, cast(Iterable[tuple[Iterable[Symbol], int]], checks),
                             text, dimension_bound)


def _training_size(size: int, length: int, cap: int) -> int:
    if length < 2:
        raise ValueError('invalid word search bounds or alphabet')
    total = 1
    for _ in range(length):
        total = total * size + 1
        if total > cap:
            raise ValueError('word enumeration exceeds max_words')
    return total - size**length


@overload
def auto_guess_max_plus(
    naive: Callable[[str], int | None],
    alphabet: str, *,
    checks: Iterable[tuple[Iterable[str], int | None]] = (), max_length: int = 6,
    max_dimension: int = 16, max_words: int = 10000,
) -> StructuredGuessResult[MaxPlusAutomaton[str], str]:
    ...


@overload
def auto_guess_max_plus(
    naive: Callable[[tuple[Symbol, ...]], int | None],
    alphabet: Iterable[Symbol], *,
    checks: Iterable[tuple[Iterable[Symbol], int | None]] = (), max_length: int = 6,
    max_dimension: int = 16, max_words: int = 10000,
) -> StructuredGuessResult[MaxPlusAutomaton[Symbol], Symbol]:
    ...


def auto_guess_max_plus(
    naive: Callable[[str], int | None] | Callable[[tuple[Symbol, ...]], int | None],
    alphabet: Iterable[Symbol], *,
    checks: Iterable[tuple[Iterable[Symbol], int | None]] = (), max_length: int = 6,
    max_dimension: int = 16, max_words: int = 10000,
) -> StructuredGuessResult[MaxPlusAutomaton[Symbol], Symbol]:
    """Learn integer max-plus scores and validate all words of the last length.

    Examples:
        >>> result = auto_guess_max_plus(len, 'ab', checks=[('a' * 50, 50)])
        >>> assert (result.status, result.evaluate('abba')) == ('VALIDATED', 4)

    Time Complexity:
        One find_max_plus_automaton call plus oracle and evaluation costs for the holdout and checks.

    Space Complexity:
        Fit workspace plus storage for checks.
    """
    symbols = distinct_symbols(alphabet)
    text = isinstance(alphabet, str)
    oracle = tuple_oracle(naive, text)
    train = _training_size(len(symbols), max_length, max_words)
    model = find_max_plus_automaton(oracle, symbols, max_length-1,
                                    max_dimension=max_dimension, max_words=max_words)
    holdout = product(symbols, repeat=max_length)
    return _check_structured(model, oracle, train, holdout, max_length, checks, text)


@overload
def auto_guess_fps(
    naive: Callable[[str], Sequence[int]],
    alphabet: str, *,
    checks: Iterable[tuple[Iterable[str], Sequence[int]]] = (), max_length: int = 6,
    max_degree: int = 1, max_dimension: int = 8, max_words: int = 10000, mod: int = 998244353,
) -> StructuredGuessResult[FPSAutomaton[str], str]:
    ...


@overload
def auto_guess_fps(
    naive: Callable[[tuple[Symbol, ...]], Sequence[int]],
    alphabet: Iterable[Symbol], *,
    checks: Iterable[tuple[Iterable[Symbol], Sequence[int]]] = (), max_length: int = 6,
    max_degree: int = 1, max_dimension: int = 8, max_words: int = 10000, mod: int = 998244353,
) -> StructuredGuessResult[FPSAutomaton[Symbol], Symbol]:
    ...


def auto_guess_fps(
    naive: Callable[[str], Sequence[int]] | Callable[[tuple[Symbol, ...]], Sequence[int]],
    alphabet: Iterable[Symbol], *,
    checks: Iterable[tuple[Iterable[Symbol], Sequence[int]]] = (), max_length: int = 6,
    max_degree: int = 1, max_dimension: int = 8, max_words: int = 10000, mod: int = 998244353,
) -> StructuredGuessResult[FPSAutomaton[Symbol], Symbol]:
    """Learn polynomial matrices and compare full coefficient lists on the last length.

    Examples:
        >>> result = auto_guess_fps(lambda w: [0] * len(w) + [1], 'a')
        >>> result.evaluate('aa')
        [0, 0, 1]

    Time Complexity:
        One find_fps_automaton call plus oracle and evaluation costs for the holdout and checks.

    Space Complexity:
        Fit workspace plus storage for checks.
    """
    symbols = distinct_symbols(alphabet)
    text = isinstance(alphabet, str)
    oracle = tuple_oracle(naive, text)
    train = _training_size(len(symbols), max_length, max_words)
    model = find_fps_automaton(oracle, symbols, max_length-1, max_degree=max_degree,
                               max_dimension=max_dimension, max_words=max_words, mod=mod)
    holdout = product(symbols, repeat=max_length)
    return _check_structured(model, oracle, train, holdout, max_length, checks, text)


def auto_guess_weighted_fps(
    naive: Callable[[tuple[tuple[Symbol, int], ...]], Sequence[int]],
    alphabet: Iterable[Symbol], weight_degree: int = 1, *,
    nodes: Sequence[int] | None = None,
    checks: Iterable[tuple[Iterable[tuple[Symbol, int]], Sequence[int]]] = (),
    max_length: int = 5, max_degree: int = 1, max_dimension: int = 8,
    max_words: int = 10000, mod: int = 998244353,
) -> StructuredGuessResult[WeightedFPSAutomaton[Symbol], tuple[Symbol, int]]:
    """Learn FPS transitions on (symbol, weight) pairs and hold out the last length.

    weight_degree controls interpolation in the weight. max_degree bounds
    the degree in the FPS variable. Checks outside the grid modulo mod or
    longer than max_length count as external validation.

    Examples:
        >>> result = auto_guess_weighted_fps(lambda w: [sum(v for _, v in w)], 'a',
        ...                                  checks=[([('a', 8)], [8])])
        >>> assert (result.status, result.evaluate([('a', 5), ('a', 7)])) == ('VALIDATED', [12])

    Time Complexity:
        One find_weighted_fps_automaton call plus oracle and evaluation costs for the holdout and checks.

    Space Complexity:
        Fit workspace plus storage for checks.
    """
    symbols = distinct_symbols(alphabet)
    if not 0 <= weight_degree < mod:
        raise ValueError('invalid weight degree')
    train = _training_size(len(symbols)*(weight_degree+1), max_length, max_words)
    xs = tuple(range(weight_degree+1)) if nodes is None else tuple(nodes)
    model = find_weighted_fps_automaton(
        naive, symbols, weight_degree, max_length-1, nodes=xs, max_degree=max_degree,
        max_dimension=max_dimension, max_words=train, mod=mod,
    )
    holdout = product(product(symbols, xs), repeat=max_length)
    residues = {x % mod for x in xs}
    return _check_structured(model, naive, train, holdout, max_length, checks, False,
                             in_grid=lambda pair: pair[1] % mod in residues)


@dataclass(frozen=True)
class OrderStatisticResult:
    """Recovered score polynomial and rank factors for independent choices.

    The score coefficients are in ascending order. Factor j describes a
    row with j choices preceding the candidate. Each rank receives the
    sum of candidate scores times the corresponding product coefficient.

    Space Complexity:
        O(choices + score degree).
    """

    status: _Status
    score: tuple[int, ...]
    factors: tuple[tuple[int, ...], ...]
    mod: int
    validation_cases: int
    external_checks: int

    def evaluate(self, rows: Iterable[Iterable[int]]) -> list[int]:
        """Return all ranks, including trailing zeros, using sum_order_statistics."""
        with _field(self.mod):
            return sum_order_statistics(rows, len(self.factors)-1, score=self.score, factors=self.factors)

    def validate(self, checks: Iterable[tuple[Iterable[Iterable[int]], Sequence[int]]]) -> bool:
        """Compare complete rank lists modulo the fitted prime."""
        return all(self.evaluate(rows) == [x % self.mod for x in y] for rows, y in checks)

    def report(self) -> str:
        """Show the fitted degree, choice count and validation counts."""
        return (f'{self.status}  choices={len(self.factors)-1}  score degree={len(self.score)-1}  '
                f'holdout={self.validation_cases}  external checks={self.external_checks}')

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        """Read n and n rows of choices, then print one answer per line."""
        source = ('from cplib.mathematics import FormalPowerSeriesMod, sum_order_statistics\n\n'
                  f'FormalPowerSeriesMod.set_mod({self.mod})\n'
                  'n = int(input())\n'
                  'rows = [tuple(map(int, input().split())) for _ in range(n)]\n'
                  f'ans = sum_order_statistics(rows, {len(self.factors)-1}, '
                  f'score={self.score!r}, factors={self.factors!r})\n'
                  'for x in ans:\n    print(x)\n')
        return export_dp_source(source, standalone or minimal)


@dataclass(frozen=True)
class _DigitFit:
    word: 'WordGuessResult[Any] | _VectorFit'
    base: int
    arity: int

    @property
    def status(self) -> _Status:
        return self.word.status

    @property
    def machine(self) -> WeightedAutomaton[Any]:
        if isinstance(self.word, _VectorFit):
            return self.word.model.machine
        assert self.word.automaton is not None
        return self.word.automaton

    def evaluate(self, point: Any) -> int | list[int]:
        return self.word.evaluate(encode_digits(point, self.base, self.arity))

    def sum_ranges(self, bounds: tuple[tuple[int | str, int | str], ...],
                   inclusive: bool | Sequence[bool]) -> int | list[int]:
        state = digit_box_state(self.machine, self.base, self.arity, bounds, inclusive)
        if isinstance(self.word, _VectorFit):
            return self.word.model.output(state)
        return self.machine.output(state)

    def validate(self, checks: Iterable[tuple[Any, Any]]) -> bool:
        return self.word.validate((encode_digits(x, self.base, self.arity), y) for x, y in checks)

    def report(self) -> str:
        return f'base={self.base} arity={self.arity}\n'+self.word.report()

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        if minimal:
            return self.compact(False, False)
        prelude = 'from cplib.tools._dp.digits import encode_digits\n'
        # Generated programs read decimal input, even for a nondecimal model.
        values = 'input().split()' if self.base == 10 else 'tuple(map(int, input().split()))'
        word = f'encode_digits({values}, {self.base}, {self.arity})'
        if isinstance(self.word, _VectorFit):
            return export_dp_source(self.word.source(prelude, word), standalone)
        m = self.machine
        source = (prelude+'from cplib.mathematics import WeightedAutomaton\n'
                  f'm = WeightedAutomaton({m.initial!r}, {m.matrices!r}, {m.final!r}, {m.mod})\n'
                  f'print(m.evaluate({word}))\n')
        return export_dp_source(source, standalone)

    def compact(self, ranges: bool, inclusive: bool | Sequence[bool]) -> str:
        outputs = self.word.model.outputs if isinstance(self.word, _VectorFit) else (self.machine.final,)
        return compact_digits_source(self.machine, outputs, self.base, self.arity, ranges, inclusive)


@dataclass(frozen=True)
class _VectorFit:
    status: _Status
    model: ActiveModel
    text: bool

    def evaluate(self, word: Iterable[Any]) -> list[int]:
        return self.model.evaluate(word)

    def validate(self, checks: Iterable[tuple[Any, Any]]) -> bool:
        return all(self.evaluate(w) == [index(v) % self.model.machine.mod for v in y] for w, y in checks)

    def report(self) -> str:
        return f'dimension={self.model.machine.dimension} outputs={len(self.model.outputs)}'

    def source(self, prelude: str, word: str) -> str:
        m = self.model.machine
        return (prelude+'from cplib.mathematics import WeightedAutomaton\n'
                f'm = WeightedAutomaton({m.initial!r}, {m.matrices!r}, {m.final!r}, {m.mod})\n'
                f'state = m.initial\nfor c in {word}:\n    state = m.step(state, c)\n'
                f'print(*(sum(x * y for x, y in zip(state, col)) % m.mod for col in {self.model.outputs!r}))\n')

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        if minimal:
            return compact_word_source(self.model.machine, self.text, self.model.outputs, 'evaluate', None)
        prelude, word = word_input(self.model.machine.matrices, self.text)
        return export_dp_source(self.source(prelude, word), standalone)


@dataclass(frozen=True)
class _SubsetFit:
    model: PolynomialTransition | WeightedFPSAutomaton[int]
    size: int | None
    choose: int | None
    status: _Status

    def evaluate(self, values: Iterable[int]) -> int | list[int]:
        w = tuple(values)
        if self.size is not None and len(w) != self.size:
            raise ValueError('unexpected subset input size')
        if isinstance(self.model, PolynomialTransition):
            return self.model.evaluate(w)
        k = self.choose
        coef = self.model.evaluate(((0, x) for x in w), precision=None if k is None else k+1)
        if k is None:
            return (coef + [0] * (len(w) + 1))[:len(w) + 1]
        return coef[k] if k < len(coef) else 0

    def validate(self, checks: Iterable[tuple[Any, Any]]) -> bool:
        for w, y in checks:
            value = self.evaluate(w)
            if value != ([index(v) % self.model.mod for v in y] if isinstance(value, list) else index(y) % self.model.mod):
                return False
        return True

    def report(self) -> str:
        return f'subsets size={self.size} choose={self.choose} dimension={self.model.dimension}'

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        m = self.model
        if isinstance(m, PolynomialTransition):
            return WeightGuessResult(self.status, m, 'padded subsets').generate_code(
                standalone=standalone, minimal=minimal)
        source = ('from cplib.mathematics import WeightedFPSAutomaton\n'
                  f'm = WeightedFPSAutomaton({m.matrices!r}, {m.final!r}, {m.mod})\n'
                  'w = [(0, int(x)) for x in input().split()]\n'
                  f'coef = m.evaluate(w, precision={None if self.choose is None else self.choose+1})\n')
        if self.choose is None:
            source += 'print(*(coef + [0] * (len(w) + 1))[:len(w) + 1])\n'
        else:
            source += f'print(coef[{self.choose}] if {self.choose} < len(coef) else 0)\n'
        return export_dp_source(source, standalone or minimal)


_IndexModel = GuessResult | IntegerSequenceFit | StateFit


@dataclass(frozen=True)
class _IndexedFit:
    models: tuple[_IndexModel, ...]
    mod: int

    @property
    def status(self) -> _Status:
        # All components use the same prefix, checks and certificate.
        return self.models[0].status

    def evaluate(self, n: int) -> list[int]:
        return [model.evaluate(n) for model in self.models]

    def validate(self, checks: Iterable[tuple[int, Iterable[int]]]) -> bool:
        return all(self.evaluate(n) == [index(x) % self.mod if self.mod else index(x) for x in y]
                   for n, y in checks)

    def report(self) -> str:
        return '\n'.join(f'output[{i}] {m.report()}' for i, m in enumerate(self.models))

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        setups, expressions = zip(*(m.expression for m in self.models))
        setup = ''.join(dict.fromkeys(setups))
        source = setup + 'n = int(input())\nprint(' + ', '.join(expressions) + ')\n'
        return export_dp_source(source, bool(setup) and (standalone or minimal))


_Kind = Literal['auto', 'sequence', 'word', 'weights', 'tree', 'digits', 'states', 'simulation']
_Objective = Literal['auto', 'sum', 'max', 'min']
_Output = Literal['auto', 'scalar', 'vector', 'per_element', 'fps']
_WordMode = Literal['auto', 'word', 'weights', 'tree', 'max_plus', 'min_plus', 'fps', 'weighted_fps']
_WordFit = WordGuessResult[Any] | WeightGuessResult | StructuredGuessResult[Any, Any] | FoldFit | ElementFit
_Fit = _IndexModel | _IndexedFit | _WordFit | OrderStatisticResult | _DigitFit | _VectorFit | _SubsetFit | CycleFit
_Word = tuple[Any, ...]


@dataclass(frozen=True)
class DPSearchOptions:
    """Optional ceilings for auto_dp, including extra validation inputs.

    Omitted max_terms, max_dimension and max_degree start at 256, 32 and 6.
    The respective defaults rise to at least twice order_bound, dimension_bound
    and degree_bound. Explicit ceilings and interpolation nodes take priority.

    max_cases limits distinct oracle calls for words and trees. max_length
    and max_nodes also bound probes. For weights, nodes lists allowed
    interpolation and test values in priority order. Omit it to use small
    nonnegative integers. probes controls additional deterministic and
    seeded tests. Set it to zero to use only holdouts and supplied checks.

    For linear words and digits, extra probes combine prefixes and suffixes
    and test longer runs and cycles for zero candidates. The sampled Hankel
    rank gives a lower bound on the required dimension. The fit may still be
    incorrect.

    For digits, max_cases counts words including leading zero columns.
    The oracle is called once per distinct tuple of integers. For states,
    max_cases limits reachable states and max_terms limits the DP prefix.

    For weighted FPS, max_weight_degree bounds the weight degree and
    max_degree bounds the FPS transition degree. For order statistics,
    max_degree bounds the score degree and max_length must be at least 3.

    Space Complexity:
        O(len(nodes) + len(bases)).
    """

    max_terms: int | None = None
    max_length: int = 12
    max_nodes: int = 9
    max_cases: int = 20000
    max_dimension: int | None = None
    max_degree: int | None = None
    max_order: int = 6
    max_period: int = 64
    max_power: int = 4
    bases: tuple[int, ...] = (2, 10)
    nodes: Sequence[int] | None = None
    probes: int = 12
    max_weight_degree: int = 6

    def __post_init__(self) -> None:
        if (min(self.max_length, self.max_nodes) < 2
                or min(self.max_cases, self.max_order, self.max_period) < 1
                or (self.max_terms is not None and self.max_terms < 1)
                or (self.max_degree is not None and self.max_degree < 0)
                or (self.max_dimension is not None and self.max_dimension < 0)
                or min(self.max_weight_degree, self.max_power, self.probes) < 0
                or any(not 2 <= b <= 36 for b in self.bases)):
            raise ValueError('invalid DP search limits')


@dataclass(frozen=True)
class _SearchLimits(DPSearchOptions):
    """Concrete per-search limits. Keep the caller's options reusable across bounds."""

    max_terms: int = 256
    max_dimension: int = 32
    max_degree: int = 6

    @classmethod
    def resolve(cls, options: DPSearchOptions, order: int | None, dimension: int | None,
                degree: int | None) -> '_SearchLimits':
        values = vars(options).copy()
        if options.max_terms is None:
            values['max_terms'] = max(cls.max_terms, 2*(order or 0))
        if options.max_dimension is None:
            values['max_dimension'] = max(cls.max_dimension, dimension or 0)
        if options.max_degree is None:
            values['max_degree'] = max(cls.max_degree, degree or 0)
        return cls(**values)


_LetterMachine = WeightedAutomaton[Any] | MaxPlusAutomaton[Any]


def _power_product(machine: _LetterMachine, power: Any, count: int) -> Any:
    if count < 0:
        raise ValueError('negative repetition count')
    result: Any = machine.identity
    while count:
        if count & 1:
            result = machine.compose(result, power)
        count >>= 1
        if count:
            power = machine.compose(power, power)
    return result


class DPWordTree:
    """Dynamic transition products for word, max-plus and min-plus models.

    Space Complexity:
        O(n d²) for n letters and dimension d.
    """

    def __init__(self, machine: _LetterMachine, word: Iterable[Any], minimize: bool = False) -> None:
        self._machine = machine
        self._minimize = minimize
        leaves = [machine.matrices[c] for c in word]
        self._tree = SegmentTree[Any](len(leaves), machine.compose, machine.identity)
        self._tree.build(leaves)

    def set(self, i: int, c: Any) -> None:
        """Replace the letter at zero-based index i in O(d³ log n) time."""
        self._tree.set(i, self._machine.matrices[c])

    def _output(self, matrix: Any) -> int | None:
        x = self._machine.evaluate_product(matrix)
        return -x if self._minimize and x is not None else x

    def evaluate(self, l: int, r: int) -> int | None:
        """Evaluate the half-open interval [l,r) in O(d³ log n) time."""
        return self._output(self._tree.prod(l, r))

    def evaluate_all(self) -> int | None:
        """Evaluate the whole word in O(d²) time."""
        return self._output(self._tree.all_prod())


@dataclass(frozen=True)
class DPSearchResult:
    """Selected fit, search history and measurements from a single search.

    fit is None for FAILED and AMBIGUOUS results. Inspect report() before
    retrying. For other results, evaluate returns an integer, a list of
    integers or None for an unreachable score. The search releases its cache.

    Linear word models support pointwise +, -, * and nonnegative
    integer powers. Derived models are PROVEN only if all operands
    are PROVEN, otherwise CONJECTURED. Equivalence compares fitted
    models and does not certify agreement with the original oracle.

    Space Complexity:
        Selected model plus the recorded search history.
    """

    status: _Status
    method: str | None
    fit: _Fit | None
    elapsed: float
    oracle_calls: int
    timed_out: bool
    history: tuple[str, ...]

    def _selected(self) -> _Fit:
        if self.fit is None:
            raise ValueError(f'{self.status}: no evaluator selected')
        return self.fit

    @property
    def automaton(self) -> WeightedAutomaton[Any] | TreeAutomaton[Any] | MaxPlusAutomaton[Any] | FPSAutomaton[Any] | None:
        """Return the fitted word, tree, score or FPS automaton, or None for other results.

        Use isinstance to select the operations of a particular model. A min-plus
        fit stores negated scores. With choice_scores the automaton reads actions.
        For a vector tree, the automaton projects the first component. Use the search result for all components.
        """
        if isinstance(self.fit, (WordGuessResult, StructuredGuessResult)):
            return self.fit.automaton
        if isinstance(self.fit, FoldFit) and isinstance(self.fit.model, TreeAutomaton):
            return self.fit.model
        return None

    def evaluate(self, x: Any, *, tree_format: TreeFormat | None = None,
                 root: int | None = None, labels: Iterable[Any] | None = None) -> int | None | list[int]:
        """Evaluate an index, word, tree or choice score table. Graph inputs accept vertex labels in vertex order."""
        fit = self._selected()
        if isinstance(fit, (StructuredGuessResult, FoldFit, ElementFit)):
            return fit.evaluate(x, tree_format=tree_format, root=root, labels=labels)
        if tree_format is not None or root is not None or labels is not None:
            raise ValueError('tree options require a tree automaton')
        return fit.evaluate(x)

    def sum_ranges(self, *bounds: tuple[int | str, int | str],
                   inclusive: bool | Sequence[bool] = False) -> int | list[int]:
        """Sum a digits model over one interval per coordinate, componentwise for vectors.

        Args:
            *bounds: One pair (l, r) per coordinate with 0 <= l <= r. Integers and digit strings can be mixed. Strings use the model base (2 to 36) and may have leading zeros.
            inclusive: False selects [l, r), True selects [l, r]. A sequence of booleans sets the right endpoint rule per coordinate. An empty interval gives zero in every component.

        Examples:
            >>> def unit(x: int) -> int:
            ...     return 1
            >>> r = auto_dp(unit, kind="digits", base=10)
            >>> assert (r.sum_ranges((1, "30")), r.sum_ranges((1, "30"), inclusive=True)) == (29, 30)
        """
        fit = self._selected()
        if not isinstance(fit, _DigitFit):
            raise ValueError('sum_ranges requires a digits model')
        return fit.sum_ranges(bounds, inclusive)

    def _letters(self) -> tuple[_LetterMachine, bool]:
        self._selected()
        model = self.automaton
        if isinstance(model, (WeightedAutomaton, MaxPlusAutomaton)):
            return model, self.method == 'min_plus'
        raise ValueError('expected a word, max_plus or min_plus model')

    def _linear_word(self) -> WeightedAutomaton[Any]:
        model, _ = self._letters()
        if not isinstance(model, WeightedAutomaton):
            raise ValueError('expected a linear word model')
        return model

    def _derived(self, model: WeightedAutomaton[Any], operation: str,
                 other: 'DPSearchResult | None' = None) -> 'DPSearchResult':
        assert isinstance(self.fit, WordGuessResult)
        proven = self.status == 'PROVEN' and (other is None or other.status == 'PROVEN')
        status: _Status = 'PROVEN' if proven else 'CONJECTURED'
        fit = replace(self.fit, status=status, automaton=model, training_words=0,
                      validation_words=0, external_checks=0, reason=f'derived by {operation}')
        return DPSearchResult(status, 'word', fit, 0.0, 0, False, ())

    def __add__(self, other: 'DPSearchResult') -> 'DPSearchResult':
        return self._derived(self._linear_word() + other._linear_word(), 'addition', other)

    def __sub__(self, other: 'DPSearchResult') -> 'DPSearchResult':
        return self._derived(self._linear_word() - other._linear_word(), 'subtraction', other)

    def __mul__(self, other: 'DPSearchResult') -> 'DPSearchResult':
        return self._derived(self._linear_word() * other._linear_word(), 'multiplication', other)

    def __pow__(self, exponent: int) -> 'DPSearchResult':
        return self._derived(self._linear_word() ** index(exponent), 'power')

    def reverse(self) -> 'DPSearchResult':
        """Return a linear model evaluating the reversed word."""
        return self._derived(self._linear_word().reverse(), 'reversal')

    def minimize(self) -> 'DPSearchResult':
        """Return a minimal equivalent linear word model over a prime field."""
        return self._derived(self._linear_word().minimize(), 'minimization')

    def counterexample(self, other: 'DPSearchResult') -> tuple[Any, ...] | None:
        """Find a shortest word distinguishing the two linear models, or return None."""
        return self._linear_word().counterexample(other._linear_word())

    def equivalent(self, other: 'DPSearchResult') -> bool:
        """Decide equality of two fitted linear models on all words."""
        return self._linear_word().equivalent(other._linear_word())

    def prefix_values(self, word: Iterable[Any]) -> list[int]:
        """Evaluate all prefixes of a linear word model, starting with the empty word."""
        return self._linear_word().prefix_values(word)

    def suffix_values(self, word: Iterable[Any]) -> list[int]:
        """Evaluate all suffixes of a linear word model, ending with the empty word."""
        return self._linear_word().suffix_values(word)

    def remove_each(self, word: Iterable[Any]) -> list[int]:
        """Evaluate every single deletion with a linear word model."""
        return self._linear_word().remove_each(word)

    def replace_each(self, word: Iterable[Any], c: Any) -> list[int]:
        """Evaluate each independent replacement by c with a linear word model."""
        return self._linear_word().replace_each(word, c)

    def evaluate_replacements(self, word: Iterable[Any],
                              alphabet: Iterable[Any] | None = None) -> list[list[int]]:
        """Evaluate replacements by position and letter in the supplied or model order."""
        return self._linear_word().evaluate_replacements(word, alphabet)

    def sum_substrings(self, word: Iterable[Any]) -> int:
        """Sum a linear word model over all nonempty contiguous intervals."""
        return self._linear_word().sum_substrings(word)

    def _sum_rows(self, rows: Iterable[Iterable[tuple[Any, int]]], normalize: bool) -> int | list[int]:
        vector = self.fit.model if isinstance(self.fit, _VectorFit) else None
        model = vector.machine if vector else self._linear_word()
        state = model.initial
        for row in rows:
            total = 0
            nxt = [0]*model.dimension
            for c, weight in row:
                w = index(weight) % model.mod
                total += w
                for j, x in enumerate(model.step(state, c)):
                    nxt[j] += w*x
            scale = pow(total, -1, model.mod) if normalize else 1
            state = tuple(x*scale % model.mod for x in nxt)
        return vector.output(state) if vector else model.output(state)

    def sum_choices(self, word: Iterable[Any], *, choices: Mapping[Any, Iterable[Any]] | None = None) -> int | list[int]:
        """Sum over independent choices per position, or expand mapped symbols in a word."""
        if choices is None:
            return self._sum_rows((((c, 1) for c in row) for row in word), False)
        table = {k: tuple(v) for k, v in choices.items()}
        return self._sum_rows((((c, 1) for c in table.get(k, (k,))) for k in word), False)

    @overload
    def best_choices(
        self, rows: Iterable[Mapping[Any, int] | Sequence[int]], *, steps: Mapping[Any, int] | None = None,
        restore: Literal[False] = False,
    ) -> int | None: ...

    @overload
    def best_choices(
        self, rows: Iterable[Mapping[Any, int] | Sequence[int]], *, steps: Mapping[Any, int] | None = None,
        restore: Literal[True],
    ) -> tuple[int, list[Any]] | None: ...

    @overload
    def best_choices(
        self, rows: Iterable[Mapping[Any, int] | Sequence[int]], *, steps: Mapping[Any, int] | None = None,
        restore: bool,
    ) -> int | tuple[int, list[Any]] | None: ...

    def best_choices(
        self, rows: Iterable[Mapping[Any, int] | Sequence[int]], *, steps: Mapping[Any, int] | None = None,
        restore: bool = False,
    ) -> int | tuple[int, list[Any]] | None:
        """Optimize the learned word score plus one local score per selected action.

        Args:
            rows: A score table in alphabet order, or a mapping of available actions to scores at each position.
            steps: Positive jump length per action. A jump ending at position i earns the score in rows[i - 1]. Start at 0 and finish at len(rows). Omit for one action per row.
            restore: Return (score, actions) for one optimal path. Unreachable paths still return None.

        Returns:
            The maximum or minimum including the fitted word score, or None if no path reaches the last row.

        Examples:
            >>> def score(s: str) -> int | None:
            ...     return None if 'aa' in s else 0
            >>> r = auto_dp(score, 'ab', objective='max')
            >>> r.best_choices([[5, 1], [8, 2]])
            9
            >>> r.best_choices([[5, 1], [8, 2]], steps={'a': 2, 'b': 1}, restore=True)
            (8, ['a'])
        """
        machine, minimize = self._letters()
        if not isinstance(machine, MaxPlusAutomaton):
            raise ValueError('best_choices requires objective="max" or "min"')
        return choice_optimum(machine, minimize, rows, steps, restore)

    def expectation(self, rows: Iterable[Mapping[Any, int]]) -> int | list[int]:
        """Average independent integer-weighted choices modulo the prime. Each row sum must be invertible."""
        return self._sum_rows((row.items() for row in rows), True)

    def sum_subsequences(self, word: Iterable[Any]) -> int:
        """Sum over position subsets, including the empty subsequence and counting duplicates."""
        model = self._linear_word()
        state = model.initial
        for c in word:
            state = tuple((x+y) % model.mod for x, y in zip(state, model.step(state, c)))
        return model.output(state)

    def sum_all(self, length: int) -> int:
        """Sum over all words of the given length by powering the sum of letter matrices."""
        model = self._linear_word()
        matrix = tuple(tuple(sum(col) % model.mod for col in zip(*rows))
                       for rows in zip(*model.matrices.values()))
        return model.evaluate_product(_power_product(model, matrix, index(length)))

    def segment_tree(self, word: Iterable[Any]) -> DPWordTree:
        """Build a point-update tree of ordered transition products in O(n d³) time."""
        model, minimize = self._letters()
        return DPWordTree(model, word, minimize)

    def evaluate_runs(self, runs: Iterable[tuple[Any, int]]) -> int | None:
        """Evaluate (symbol, repetition count) pairs without expanding the word."""
        model, minimize = self._letters()
        acc: Any = model.identity
        for c, n in runs:
            acc = model.compose(acc, _power_product(model, model.matrices[c], index(n)))
        x = model.evaluate_product(acc)
        return -x if minimize and x is not None else x

    def sum_products(
        self, symbols: Iterable[Any], terms: Iterable[tuple[int, Sequence[int]]], *,
        precision: int | None = None,
    ) -> list[int]:
        """Sum scaled outputs by multiplicity using a selected one-state FPS model."""
        self._selected()
        model = self.automaton
        if isinstance(model, FPSAutomaton):
            return model.sum_products(symbols, terms, precision=precision)
        raise ValueError('sum_products requires an FPS model')

    def validate(self, checks: Iterable[tuple[Any, Any]]) -> bool:
        """Check fresh cases without resuming the search."""
        return self._selected().validate(checks)

    def report(self) -> str:
        """Show attempted parameters, rejected candidates and the selected fit."""
        return search_report(self.status, self.method, self.elapsed, self.oracle_calls,
                             self.history, self.fit.report() if self.fit else '')

    def generate_code(
        self, *, standalone: bool = False, minimal: bool = False,
        operation: WordOperation | Literal['sum_ranges', 'best_choices'] = 'evaluate',
        steps: Mapping[Any, int] | None = None,
        choices: Mapping[Any, Iterable[Any]] | None = None, inclusive: bool | Sequence[bool] = False,
    ) -> str:
        """Generate the selected solver without search or oracle code.

        Args:
            standalone: Expand cplib dependencies into the solver. Compact solvers are already standalone.
            minimal: Emit a standalone evaluator. Use a direct loop where possible and expand existing cplib routines for recurrences and polynomial arithmetic.
            operation: Default evaluate. Word, vector and moments support sum_choices. Scalar word also supports sum_subsequences and sum_substrings. Digits supports sum_ranges. Scored models support best_choices. Sum and best_choices operations select compact code.
            steps: Positive jump lengths for best_choices. Read a Python literal of score rows on one line.
            choices: Fixed replacements for sum_choices. Read one word as for evaluate. Without a table, read a Python literal of per-position choices on one line.
            inclusive: Include upper endpoints for sum_ranges, globally or per coordinate. Read decimal pairs L1 R1 L2 R2 ... on one line.
        """
        fit = self._selected()
        if operation == 'best_choices':
            machine, minimize = self._letters()
            if not isinstance(machine, MaxPlusAutomaton) or choices is not None or inclusive is not False:
                raise ValueError('best_choices requires a scored model without choices or inclusive')
            return compact_choices_source(machine, minimize, steps)
        if steps is not None:
            raise ValueError('steps requires operation="best_choices"')
        if operation == 'sum_ranges':
            if not isinstance(fit, _DigitFit) or choices is not None:
                raise ValueError('sum_ranges requires a digits model without choices')
            return fit.compact(True, inclusive)
        if inclusive is not False:
            raise ValueError('inclusive requires operation="sum_ranges"')
        if isinstance(fit, WordGuessResult):
            return fit.generate_code(standalone=standalone, minimal=minimal, operation=operation, choices=choices)
        if operation != 'evaluate' or choices is not None:
            if not isinstance(fit, _VectorFit) or operation != 'sum_choices':
                raise ValueError('unsupported operation or choices for this model')
            return compact_word_source(fit.model.machine, fit.text, fit.model.outputs, operation, choices)
        if isinstance(fit, (StateFit, CycleFit)):
            return export_dp_source(fit.source(minimal), standalone and not minimal)
        return fit.generate_code(standalone=standalone, minimal=minimal)


class _Search(SearchRun):
    def __init__(self, seconds: float, options: _SearchLimits, verbose: bool) -> None:
        super().__init__(seconds, verbose)
        self.strategy = 'auto'
        self.options = options
        self.ambiguous = False

    def finish(self, method: str | None, fit: _Fit | None, *, timed_out: bool = False) -> DPSearchResult:
        if timed_out:
            self.log('time limit reached before completing validation')
        status: _Status = fit.status if fit else 'AMBIGUOUS' if self.ambiguous else 'FAILED'
        return DPSearchResult(status, method, fit, self.elapsed(), self.calls, timed_out,
                              tuple(self.history))


def _normalized_sequence(values: list[int], expected: dict[int, int], mod: int,
                         horizon: int | None, limit: int) -> GuessResult | None:
    # A linear recurrence for a[n]/n! or a[n]*n! becomes a polynomial
    # recurrence for a itself. Clear the ratios so evaluation and export
    # use the usual singularity checks, even beyond the training prefix.
    if len(values) < 10 or len(values) > mod:
        return None
    split = len(values)-4
    accepted: list[SequenceCandidate] = []
    notes: list[str] = []
    with _field(mod):
        for sign in (-1, 1):
            seq: list[int] = []
            fact = 1
            for i, x in enumerate(values[:split]):
                if i:
                    fact = fact*i % mod
                seq.append(x*pow(fact, sign, mod) % mod)
            linear = find_linear_recurrence(seq)
            d = len(linear)
            if not 1 <= d <= min(limit, split//2):
                continue
            # At index n+j, multiply by (n+j)!/n! for sign +1,
            # or (n+d)!/(n+j)! for sign -1.
            polys: list[list[int]] = []
            for j, c in enumerate([*(-x for x in reversed(linear)), 1]):
                row = FPS([c % mod])
                factors = range(1, j+1) if sign == 1 else range(j+1, d+1)
                for shift in factors:
                    row = row*FPS([shift, 1])
                polys.append(row.coef or [0])
            model = polynomial_model(polys, values[:split])
            if reject_model(model, values, split, expected, horizon) is None:
                accepted.append(model)
                notes.append(f'linear after multiplying by (n!)^{sign}')
        if not accepted or disagreement(accepted, values, horizon) is not None:
            return None
    external = sum(n >= len(values) for n in expected)
    return GuessResult('VALIDATED' if external else 'CONJECTURED', mod, split, 4, external, horizon,
                       tuple(accepted), tuple(notes))


def _indexed_checks(
    checks: Iterable[tuple[int, Any]], shape: VectorShape, vector: bool,
) -> dict[int, tuple[int, ...]]:
    expected: dict[int, tuple[int, ...]] = {}
    for n, y in checks:
        n = index(n)
        row = shape(y if vector else (y,))
        if n < 0 or expected.setdefault(n, row) != row:
            raise ValueError(f'invalid or conflicting checks at n={n}')
    return expected


def _fit_column(
    run: _Search, values: list[int], expected: dict[int, int], mod: int, max_n: int | None,
    order_bound: int | None, equation: Sequence[Sequence[int]] | None, last: bool,
) -> GuessResult | IntegerSequenceFit | None:
    opt = run.options
    if not mod:
        return integer_sequence_search(run, values, expected, max_degree=opt.max_degree,
                                       max_period=opt.max_period, probes=opt.probes)
    trusted = equation is not None or order_bound is not None
    n = len(values)
    # A short prefix may identify an equation before a direct
    # polynomial recurrence. Try that before paying for more terms.
    order = min(opt.max_order, max(4, n//16))
    degree = min(opt.max_degree, max(3, n//8))
    period = min(opt.max_period, max(1, n//2))
    if last:
        order, degree = opt.max_order, opt.max_degree
    fits = [(order, degree, 0)]
    if opt.max_power and not trusted:
        fits.append((order, degree, opt.max_power))
    fit = None
    for d, h, power in fits:
        run.tick()
        fit = auto_guess(values, checks=expected.items(), mod=mod, max_n=max_n,
                         max_terms=opt.max_terms, order_bound=order_bound,
                         equation=equation, bases=opt.bases, max_dimension=opt.max_dimension,
                         max_order=d, max_degree=h, max_period=period, max_power=power)
        run.tick()
        detail = fit.method or (fit.diagnostics[-1] if fit.diagnostics else '')
        run.log(f'terms={n} order={d} degree={h} power={power}  {fit.status} {detail}')
        run.ambiguous = fit.status == 'AMBIGUOUS'
        if fit.method is not None or run.ambiguous:
            break
    assert fit is not None
    if fit.status == 'FAILED' and not trusted:
        normalized = _normalized_sequence(values, expected, mod, max_n, min(order, degree))
        if normalized is not None:
            fit = normalized
            run.log(normalized.diagnostics[0])
    return fit if fit.method is not None else None


def _sequence_search(
    run: _Search, sequence: Iterable[Any], checks: Iterable[tuple[int, Any]], mod: int,
    max_n: int | None, order_bound: int | None, equation: Sequence[Sequence[int]] | None, vector: bool,
) -> tuple[str, _IndexModel | _IndexedFit] | None:
    opt = run.options
    shape = VectorShape(mod)
    expected = _indexed_checks(checks, shape, vector)
    source = iter(sequence)
    rows: list[tuple[int, ...]] = []
    trusted = equation is not None or order_bound is not None

    def extend(target: int, *, probing: bool = False) -> bool:
        for n in range(len(rows), target):
            if mod and not trusted and not probing and not run.affordable(2):
                run.log('reserving time to fit the current prefix')
                break
            run.tick()
            try:
                x = next(source)
            except StopIteration:
                break
            run.calls += 1
            row = shape(x if vector else (x,))
            if expected.get(n, row) != row:
                run.log(f'check contradicts the DP at n={n}')
                return False
            rows.append(row)
        run.tick()
        return True

    # Share the prefix and all validation terms across components, even for
    # one-shot streams. Retry every column if any of the predictions fails.
    target = 1 if equation is not None else 2*order_bound if order_bound is not None else 20
    if not mod:
        target = opt.max_terms
    elif isinstance(sequence, Sequence):
        target = len(sequence)
    target = min(target, opt.max_terms)
    while extend(target) and rows:
        n = len(rows)
        last = n < target or target == opt.max_terms or isinstance(sequence, Sequence) or trusted
        models: list[_IndexModel] = []
        methods: set[str] = set()
        for j, column in enumerate(zip(*rows)):
            fit = _fit_column(run, list(column), {i: y[j] for i, y in expected.items()},
                              mod, max_n, order_bound, equation, last)
            if fit is None:
                break
            assert fit.method is not None
            models.append(fit)
            methods.add(fit.method)
        if len(models) == shape.width:
            if not last:
                if not extend(min(n+opt.probes, opt.max_terms), probing=True):
                    return None
                run.log(f'extra terms={len(rows)-n}')
                try:
                    valid = all(tuple(m.evaluate(i) for m in models) == rows[i] for i in range(n, len(rows)))
                except ValueError:
                    # An extra term may cross a singular index.
                    valid = False
                if not valid:
                    run.log('counterexample or singularity in extra terms')
                    target = min(opt.max_terms, max(2*target, len(rows)))
                    continue
                outside = sum(i >= len(rows) for i in expected)
                for j, model in enumerate(models):
                    assert isinstance(model, GuessResult)
                    models[j] = replace(model, external_checks=outside,
                                        status='VALIDATED' if outside else 'CONJECTURED')
            method = next(iter(methods)) if len(methods) == 1 else 'sequence'
            return method, _IndexedFit(tuple(models), mod) if vector else models[0]
        if last:
            break
        target = min(opt.max_terms, 2*target)
    return None


class _Unreachable(Exception):
    pass


class _Oracle:
    def __init__(self, run: _Search, naive: Callable[[Any], Any], text: bool,
                 vector: VectorShape | ElementShape | None = None, observed: Collection[_Word] = ()) -> None:
        self.run = run
        self.naive = naive
        self.text = text
        self.vector = vector
        self.observed = observed
        self.cache: dict[_Word, Any] = {}

    def __call__(self, word: Iterable[Any]) -> Any:
        self.run.tick()
        key = tuple(word)
        if key not in self.cache:
            value = self.naive(''.join(key) if self.text else key)
            self.run.calls += 1
            self.run.tick()
            if self.vector is not None:
                value = self.vector.normalize(key, value)
            elif isinstance(value, Sequence):
                # Copy coefficient lists in case the oracle reuses its buffer.
                value = tuple(cast(Sequence[int], value))
            self.cache[key] = value
        return self.cache[key]

    def scalar(self, word: Iterable[Any]) -> int:
        value = self(word)
        if value is None:
            raise _Unreachable
        return index(value)


def _fit_trial(
    trial: Trial, oracle: _Oracle, alphabet: _Word, ops: _Word, checks: list[tuple[_Word, Any]],
    mod: int, dimension_bound: int | None,
) -> _WordFit | None:
    opt = oracle.run.options
    method, length, h = trial.method, trial.length, trial.degree
    if oracle.vector is not None:
        if isinstance(oracle.vector, ElementShape):
            vector = fit_elements(trial, oracle, oracle.vector, alphabet, ops, oracle.text, mod, opt)
        else:
            vector = fit_fold(trial, oracle, alphabet, ops, oracle.text, mod, opt)
        if vector is None or vector.status == 'FAILED':
            return vector
        for w, y in checks:
            if tuple(vector.evaluate(w)) != y:
                return replace(vector, status='FAILED', reason=f'check mismatch on {w!r}')
        if method == 'weights':
            grid = {x % mod for x in alphabet[:h+1]}
            external = sum(len(w) > length or any(x % mod not in grid for x in w) for w, _ in checks)
        else:
            cutoff = 2*length+1 if method == 'tree' else length
            external = sum(len(w) > cutoff for w, _ in checks)
        if isinstance(vector, ElementFit):
            return vector.checked(dimension_bound, external, length)
        d = vector.model.dimension
        if method == 'tree':
            status, reason = _tree_status(d, dimension_bound, external)
        else:
            status, reason = _weight_status(d, dimension_bound, length, external, h)
        return replace(vector, status=status, reason=reason, external_checks=external)
    symbols = ''.join(alphabet) if oracle.text else alphabet
    if method == 'tree':
        operations = ''.join(ops) if oracle.text else ops
        return auto_guess_tree(oracle.scalar, symbols, operations=operations, max_nodes=length,
                               max_trees=opt.max_cases, max_dimension=opt.max_dimension,
                               dimension_bound=dimension_bound, checks=checks, mod=mod)
    if method == 'weights':
        return auto_guess_weights(oracle.scalar, h, nodes=alphabet[:h+1], max_length=length,
                                  max_words=opt.max_cases, max_dimension=opt.max_dimension,
                                  dimension_bound=dimension_bound, checks=checks, mod=mod)
    if method == 'weighted_fps':
        return auto_guess_weighted_fps(oracle, alphabet, len(trial.nodes)-1, nodes=trial.nodes,
                                       max_length=length, max_degree=h, checks=checks, mod=mod,
                                       max_words=opt.max_cases, max_dimension=opt.max_dimension)
    if method == 'fps':
        return auto_guess_fps(oracle, symbols, max_length=length, max_degree=h, checks=checks,
                              max_words=opt.max_cases, max_dimension=opt.max_dimension, mod=mod)
    if method == 'word':
        return auto_guess_word(oracle.scalar, symbols, max_length=length, checks=checks, mod=mod,
                               max_words=opt.max_cases, max_dimension=opt.max_dimension,
                               dimension_bound=dimension_bound)

    def negate(x: int | None) -> int | None:
        return -x if method == 'min_plus' and x is not None else x

    score = auto_guess_max_plus(lambda w: negate(oracle(w)), symbols, max_length=length,
                                checks=[(w, negate(y)) for w, y in checks],
                                max_words=opt.max_cases, max_dimension=opt.max_dimension)
    return replace(score, _minimize=method == 'min_plus')


def _cost(fit: _WordFit) -> int:
    # Approximate per-symbol work for comparing fits on the same domain.
    if isinstance(fit, ElementFit):
        return fit.cost
    m: _Structured | WeightedAutomaton[Any] | PolynomialTransition | None
    m = fit.model if isinstance(fit, (WeightGuessResult, FoldFit)) else fit.automaton
    assert m is not None
    if isinstance(m, PolynomialTransition):
        return sum(len(p) for row in m.coefficients for p in row if any(p))
    if isinstance(m, TreeAutomaton):
        return m.dimension**3
    if isinstance(m, FPSAutomaton):
        return max(sum(len(p) for row in mat for p in row) for mat in m.matrices.values())
    if isinstance(m, MaxPlusAutomaton):
        return max(sum(x is not None for row in mat for x in row) for mat in m.matrices.values())
    return max(sum(x != 0 for row in mat for x in row) for mat in m.matrices.values())


def _matches(fit: _WordFit, word: _Word, answer: Any) -> bool:
    if answer is None:
        return fit.evaluate(word) is None
    return fit.validate([(word, answer)])


_PROBE_POOL_FACTOR = 4


def _probe(
    oracle: _Oracle, trials: list[tuple[Trial, _WordFit]], alphabet: _Word, ops: _Word, rng: Random,
) -> list[tuple[Trial, _WordFit]]:
    run = oracle.run
    opt = run.options
    trial = trials[0][0]
    budget = min(opt.probes, opt.max_cases-run.calls)
    if not budget:
        return trials
    pool = (w for w in validation_words(trial, alphabet, ops, opt, rng) if w not in oracle.cache)
    words = list(dict.fromkeys(islice(pool, _PROBE_POOL_FACTOR*budget)))
    if len(trials) > 1:
        def agrees(w: _Word) -> bool:
            predictions = [fit.evaluate(w) for _, fit in trials]
            return all(x == predictions[0] for x in predictions)
        words.sort(key=agrees)
    tested = 0
    for w in words[:budget]:
        actual = oracle(w)
        tested += 1
        remaining = [(t, m) for t, m in trials if _matches(m, w, actual)]
        if len(remaining) < len(trials):
            run.log(f'counterexample {w!r} rejected {len(trials)-len(remaining)} fit(s)')
        trials = remaining
        if not trials:
            break
    run.log(f'extra probes={tested}')
    return trials


def _methods(
    kind: _WordMode, oracle: _Oracle, symbols: _Word, expected: list[tuple[_Word, Any]],
    mod: int | None, dimension_bound: int | None, output: _Output,
) -> tuple[str, ...]:
    prime = 998244353 if mod is None else mod
    opt = oracle.run.options
    if kind in ('auto', 'word'):
        first = oracle(())
        if isinstance(first, tuple):
            if output == 'scalar' or oracle.run.strategy != 'auto':
                raise ValueError('expected a scalar score, use output="vector" or output="fps" for sequences')
            methods = ('fps',)
        elif kind == 'word':
            methods = ('word',)
        elif first is None or any(y is None for _, y in expected):
            methods = ('max_plus',)
        elif mod is not None or dimension_bound is not None or not opt.max_dimension:
            methods = ('word',)
        else:
            methods = ('word', 'max_plus')
        # A large finite integer alphabet can be much cheaper to probe on
        # an interpolation grid. Only query symbols in the supplied domain.
        if (kind == 'auto' and 'word' in methods and dimension_bound is None and len(symbols) > 2
                and all(type(x) is int for x in symbols)
                and len(set(x % prime for x in symbols)) == len(symbols)):
            methods += ('weights',)
    else:
        methods = (kind,)
    if not opt.max_dimension and methods[0] in ('fps', 'max_plus', 'min_plus'):
        raise ValueError('expected a positive dimension limit')
    if dimension_bound is not None and methods[0] not in ('word', 'tree', 'weights'):
        raise ValueError('no dimension certificate for this kind')
    if mod is not None and methods[0] in ('max_plus', 'min_plus'):
        raise ValueError('integer optimization uses no modulus')
    return methods


def _active_search(
    run: _Search, naive: Callable[[Any], Any], alphabet: Iterable[Any], kind: Literal['word', 'vector', 'moments'],
    checks: Iterable[tuple[Any, Any]], prime: int, bound: int | None, moments: int, rng: Random,
    oracle: _Oracle | None = None,
) -> WordGuessResult[Any] | _VectorFit | None:
    symbols = distinct_symbols(alphabet)
    text = isinstance(alphabet, str)
    opt = run.options
    shape = VectorShape(prime)
    raw = oracle if oracle is not None else _Oracle(run, naive, text)

    def vector(y: Any) -> tuple[int, ...]:
        return (index(y) % prime,) if kind == 'word' else shape(y)

    expected: dict[_Word, tuple[int, ...]] = {}
    for word, answer in checks:
        w, y = tuple(word), vector(answer)
        if any(c not in symbols for c in w) or expected.setdefault(w, y) != y:
            raise ValueError('invalid active check')

    @cache
    def query(w: _Word) -> tuple[int, ...]:
        run.tick()
        if len(w) > opt.max_length or (w not in raw.cache and run.calls >= opt.max_cases):
            raise _QueryLimit
        y = raw(w)
        if kind == 'word' and y is None:
            raise _Unreachable
        if kind == 'moments':
            y = [pow(index(y), j, prime) for j in range(moments+1)]
        return vector(y)

    plan = None
    if kind == 'word' and run.strategy == 'auto' and opt.probes:
        run.log('combining active and exhaustive word search')
        plan = WordValidation(symbols, opt, prime, rng, run.log, run.tick)
    try:
        with _field(prime):
            learned = learn_active(query, symbols, prime, opt, expected, rng, run.log, run.tick, bound,
                                   lambda: run.calls < opt.max_cases and run.affordable(1), plan, raw.cache)
    except _QueryLimit:
        run.log('active search exceeds max_length or max_cases')
        return None
    if learned is None:
        if plan is not None and plan.ambiguous:
            run.ambiguous = True
        return None
    model, holdout = learned
    d = model.machine.dimension
    external = sum(w not in raw.cache for w in expected)
    # A nonsingular d-row minor plus its one-letter extensions determines
    # any representation of dimension at most d, even for vector outputs.
    status: _Status = 'PROVEN' if d == bound else 'VALIDATED' if external and holdout else 'CONJECTURED'
    if kind == 'word':
        reason = f'assuming dimension <= {d}' if status == 'PROVEN' else 'finite active probes'
        if plan is not None and d != bound:
            if bound is not None:
                status, reason = _word_status(d, bound, plan.depth, external)
                if status == 'FAILED':
                    run.log(reason)
                    return None
            else:
                reason = f'active fit with exhaustive checks through length {plan.depth}'
        return WordGuessResult(status, model.machine, run.calls-holdout, holdout, external, reason, text)
    return _VectorFit(status, model, text)


def _word_search(
    run: _Search, naive: Callable[[Any], Any], kind: _WordMode, alphabet: Iterable[Any] | None,
    operations: Iterable[Any], checks: Iterable[tuple[Any, Any]], mod: int | None,
    dimension_bound: int | None, degree_bound: int | None, rng: Random,
    weights: Iterable[int] | None, *, oracle: _Oracle | None = None, output: _Output = 'auto',
    elements: ElementShape | None = None,
) -> tuple[str, _WordFit] | None:
    opt = run.options
    prime = 998244353 if mod is None else mod
    if kind == 'weights':
        if alphabet is not None and opt.nodes is not None:
            raise ValueError('supply either alphabet or nodes for weights')
        if alphabet is None:
            alphabet = opt.nodes if opt.nodes is not None else range(min(prime, opt.max_degree+3))
    elif kind == 'tree' and alphabet is None:
        alphabet = 'x'
    if alphabet is None:
        raise ValueError('provide a finite alphabet, or specify kind="weights" or "tree"')
    symbols = distinct_symbols(alphabet)
    ops = distinct_symbols(operations) if kind == 'tree' else ()
    text = isinstance(alphabet, str) and (kind != 'tree' or isinstance(operations, str))
    if kind == 'weights' and (not all(isinstance(x, int) for x in symbols)
                              or len({x % prime for x in symbols}) != len(symbols)):
        raise ValueError('expected distinct integer nodes modulo the prime')
    if set(symbols).intersection(ops):
        raise ValueError('tree leaves and operations must be disjoint')
    weighted = weights is not None or kind == 'weighted_fps'
    if oracle is None:
        vector = VectorShape(prime) if output == 'vector' else elements
        oracle = _Oracle(run, naive, text and not weighted, vector)
    expected: list[tuple[_Word, Any]]
    if oracle.vector is not None:
        normalized: dict[_Word, tuple[int, ...]] = {}
        for word, y in checks:
            w = tuple(word)
            row = oracle.vector.normalize(w, y)
            if normalized.setdefault(w, row) != row:
                raise ValueError(f'conflicting checks for {w!r}')
        expected = list(normalized.items())
    else:
        expected = [(tuple(w), y) for w, y in checks]
    if kind != 'weights' and not weighted:
        domain = set(symbols).union(ops)
        if any(c not in domain for w, _ in expected for c in w):
            raise ValueError('check outside the alphabet')
    if degree_bound is not None:
        if len(symbols) <= degree_bound:
            raise ValueError('insufficient nodes for degree_bound')
        opt = replace(opt, max_degree=degree_bound)
    weight_domain: tuple[int, ...] = ()
    if isinstance(oracle.vector, ElementShape):
        if kind == 'word' and (run.strategy == 'active' or (
            run.strategy == 'auto' and len(symbols)**min(5, opt.max_length) > opt.max_cases
        )):
            def read(w: _Word) -> tuple[int, ...]:
                if len(w) > opt.max_length or (w not in oracle.cache and run.calls >= opt.max_cases):
                    raise _QueryLimit
                return oracle(w)

            depth = opt.max_length if opt.probes else min(opt.max_length, 3)
            tests = word_challenges(symbols, depth, opt.probes, rng)
            try:
                active_fit = active_elements(read, symbols, text, prime, opt, oracle.cache, dict(expected),
                                             tests, dimension_bound,
                                             lambda: run.calls < opt.max_cases and run.affordable(1), run.log)
                if active_fit is not None:
                    return kind, active_fit
            except _QueryLimit:
                run.log('active search exceeds max_length or max_cases')
            if run.strategy == 'active':
                return None
        methods = (kind,)
        agenda = [t for t in trial_schedule(methods, symbols, ops, opt) if t.length >= 3]
    elif weighted:
        if not opt.max_dimension:
            raise ValueError('expected a positive dimension limit')
        agenda, weight_domain = weighted_trials(symbols, weights, expected, opt, prime, kind == 'auto')
        methods = tuple(dict.fromkeys(t.method for t in agenda))
    else:
        b = len(symbols)
        first_layer = 1+b+b*b
        large = b >= 8 and b**min(4, opt.max_length) > opt.max_cases
        # A fixed alphabet cannot fall back to a smaller interpolation grid.
        # Avoid even the empty-word probe if neither search can start.
        if kind == 'word' and first_layer > opt.max_cases and not (
            run.strategy == 'active' or (run.strategy == 'auto' and large)
        ):
            return None
        methods = _methods(kind, oracle, symbols, expected, mod, dimension_bound, output)
        active = run.strategy == 'active'
        if run.strategy == 'auto':
            active = (large or first_layer <= opt.max_cases) if opt.probes else (large and 'weights' not in methods)
        if active and 'word' in methods:
            # Preserve cheap interpolation for integer alphabets. If the
            # fitted transitions ignore the symbols, check the full alphabet
            # before trusting a rule inferred from a few interpolation nodes.
            if 'weights' in methods:
                grids = [t for t in trial_schedule(('weights',), symbols, (), opt)
                         if t.count < first_layer]
                early = _scheduled_search(oracle, grids, methods, kind, symbols, ops, expected,
                                          prime, dimension_bound, rng)
                if early is not None:
                    _, fit = early
                    assert isinstance(fit, WeightGuessResult) and fit.model is not None
                    if any(any(p[1:]) for row in fit.model.coefficients for p in row):
                        return early
                    run.log('checking the full alphabet because interpolated transitions ignore symbols')
            try:
                result = _active_search(run, naive, alphabet if text else symbols, 'word', expected,
                                        prime, dimension_bound, 0, rng, oracle)
            except _Unreachable:
                if kind != 'auto':
                    raise ValueError('unreachable scores require objective="max" or "min"') from None
                result = None
            # A modular fit cannot represent an unbounded integer optimum.
            optimize = 'max_plus' in methods and any(
                y is None or not 0 <= y < prime
                for y in chain(oracle.cache.values(), (v for _, v in expected)))
            if optimize:
                methods = ('max_plus',)
            elif isinstance(result, WordGuessResult):
                return 'word', result
            elif run.strategy == 'active' or run.ambiguous:
                return None
            else:
                run.log('falling back to exhaustive trials with cached answers')
        agenda = trial_schedule(methods, symbols, ops, opt)
    run.log('searching ' + ', '.join(methods))
    if degree_bound is not None:
        agenda = [t for t in agenda if t.degree == degree_bound]
    selection = _scheduled_search(oracle, agenda, methods, kind, symbols, ops, expected, prime,
                                  dimension_bound, rng, weight_domain)
    if selection is None:
        run.log('no fit within the search limits')
    return selection


def _scheduled_search(
    oracle: _Oracle, agenda: list[Trial], methods: tuple[str, ...], kind: _WordMode,
    symbols: _Word, ops: _Word, expected: list[tuple[_Word, Any]], prime: int,
    dimension_bound: int | None, rng: Random, weight_domain: tuple[int, ...] = (),
) -> tuple[str, _WordFit] | None:
    run = oracle.run
    opt = run.options
    for _, group in groupby(agenda, key=lambda t: (t.count, t.length, t.degree)):
        candidates: list[tuple[Trial, _WordFit]] = []
        trial_symbols = symbols
        for trial in group:
            run.tick()
            grid: set[Any] = set()
            if trial.method == 'weighted_fps':
                grid = set(product(symbols, trial.nodes))
                if trial.probe_weights and not opt.probes and not any(
                        w not in trial.nodes for word, _ in expected for _, w in word):
                    continue
                if len(trial.nodes) == 1 and any(
                        len({tuple(_trim_coefficients(oracle.cache[((c, w),)], prime)) for w in weight_domain
                             if ((c, w),) in oracle.cache}) > 1 for c in symbols):
                    continue
            elif weight_domain:
                trial_symbols = tuple(product(symbols, weight_domain))
            if trial.method == 'weights':
                if kind == 'auto' and (trial.degree == 0 or trial.degree+1 == len(symbols)):
                    continue
                # If two singletons already differ, no transition of
                # degree zero can explain them, even at a larger depth.
                if trial.degree == 0 and len({y if oracle.vector else y % prime for w, y in oracle.cache.items()
                                              if len(w) == 1 and y is not None}) > 1:
                    continue
                grid = set(symbols[:trial.degree+1])
            needed = trial.count - sum(trial.covers(w, grid) for w in oracle.cache)
            if needed + run.calls > opt.max_cases or not run.affordable(needed):
                run.log(f'skipped {trial.count} cases (estimated budget)')
                continue
            desc = f'{trial.method} length={trial.length}'
            if trial.nodes:
                desc += f' weight_degree={len(trial.nodes)-1}'
            if trial.method in ('weights', 'fps', 'weighted_fps'):
                desc += f' degree={trial.degree}'
            try:
                fit = _fit_trial(trial, oracle, trial_symbols, ops, expected, prime, dimension_bound)
            except _Unreachable:
                if kind != 'auto':
                    raise ValueError('unreachable scores require objective="max" or "min"') from None
                continue
            run.tick()
            if fit is None:
                run.log(f'{desc}  FAILED no consistent vector fit')
                continue
            run.log(f'{desc}  {fit.status}  {fit.reason}')
            if fit.status == 'FAILED':
                continue
            # Reuse counterexamples even when they lie outside this grid.
            if any(not _matches(fit, w, y) for w, y in oracle.cache.items()
                   if not trial.covers(w, grid)):
                run.log('rejected by an earlier probe')
                continue
            if fit.status == 'PROVEN':
                return trial.method, fit
            candidates.append((trial, fit))
        if not candidates:
            continue
        candidates = _probe(oracle, candidates, trial_symbols, ops, rng)
        if candidates and candidates[0][0].probe_weights:
            # A small budget can run out exactly at the end of a grid.
            residues = {x % prime for x in candidates[0][0].nodes}
            if not any(x % prime not in residues
                       for w in chain(oracle.cache, (t for t, _ in expected)) for _, x in w):
                continue
        if 'max_plus' in methods and any(isinstance(y, int) and not 0 <= y < prime
                                         for y in chain(oracle.cache.values(), (v for _, v in expected))):
            # Modular agreement cannot certify a negative or unbounded
            # integer score. Explicit kind="word" still accepts residues.
            candidates = [(t, f) for t, f in candidates if t.method == 'max_plus']
        if candidates:
            run.tick()
            winner, best = min(candidates, key=lambda pair: (_cost(pair[1]), pair[0].method != 'word'))
            if isinstance(best, WordGuessResult) and best.automaton is not None and opt.probes:
                machine = best.automaton
                try:
                    bad, _ = independent_checks(
                        symbols, opt, rng, winner.length, machine.dimension, prime,
                        lambda w: (oracle.scalar(w) % prime,), lambda w: (machine.evaluate(w),),
                        {w for w, _ in expected}, lambda: run.calls < opt.max_cases and run.affordable(1),
                        run.log,
                    )
                except _Unreachable:
                    if kind != 'auto':
                        raise ValueError('unreachable scores require objective="max" or "min"') from None
                    continue
                if bad is not None:
                    run.log(f'counterexample length={len(bad)} rejected word fit')
                    continue
            # A rank-zero fit has seen no nonzero answer. A single word in
            # the next layer can refute it. If the layer fits in the usual
            # probe pool, finish it via the next exhaustive trial.
            if (isinstance(best, WordGuessResult) and best.automaton is not None
                    and best.automaton.dimension == 0 and winner.length < opt.max_length):
                length = winner.length+1
                size = len(symbols)**length
                if size <= _PROBE_POOL_FACTOR*opt.probes:
                    needed = size - sum(len(w) == length for w in oracle.cache)
                    if needed and run.calls + needed <= opt.max_cases and run.affordable(needed):
                        run.log('zero word model: extending exhaustive search')
                        continue
            if isinstance(oracle.naive, ChoiceOracle):
                assert isinstance(best, StructuredGuessResult)
                external = len(oracle.naive.external)
                best = replace(best, _choice_rows=True, external_checks=external,
                               status='VALIDATED' if external else 'CONJECTURED')
                if not best.validate(oracle.naive.checks):
                    run.log('rejected by a choice score table')
                    continue
            elif best.status == 'VALIDATED':
                # The fit only knows about its own grid. Earlier trials and
                # extra probes may already have queried a supplied check.
                unseen = {w for w, _ in expected if w not in oracle.cache and w not in oracle.observed}
                if winner.method == 'weighted_fps':
                    residues = {x % prime for x in winner.nodes}
                    unseen = {w for w in unseen if len(w) > winner.length
                              or any(x % prime not in residues for _, x in w)}
                if winner.method == 'weights':
                    residues = {x % prime for x in symbols[:winner.degree + 1]}
                    unseen = {w for w in unseen if len(w) > winner.length or any(x % prime not in residues for x in w)}
                if isinstance(best, WeightGuessResult):
                    if not unseen:
                        best = replace(best, status='CONJECTURED')
                else:
                    best = replace(best, external_checks=len(unseen),
                                   status='VALIDATED' if unseen else 'CONJECTURED')
            extra = f'weight_degree={len(winner.nodes)-1} ' if winner.nodes else ''
            run.log(f'selected {winner.method} length={winner.length} degree={winner.degree} {extra}'
                    f'transition cost={_cost(best)}')
            return winner.method, best
    return None


_Rows = tuple[tuple[int, ...], ...]


class _RankMismatch(Exception):
    pass


def _rank_search(
    run: _Search, naive: Callable[[Any], Any], k: int, checks: Iterable[tuple[Any, Any]],
    prime: int, rng: Random,
) -> OrderStatisticResult:
    opt = run.options
    if k < 1 or k >= prime:
        raise ValueError('choices must be positive and smaller than the prime')
    if not opt.max_dimension or opt.max_length < 3:
        raise _RankMismatch('rank recovery needs one state and inputs of up to three rows')
    degree = min(opt.max_degree, prime-2)
    if degree+2 > opt.max_cases or 1+(k+1)+(k+1)**2 > opt.max_cases:
        raise _RankMismatch('insufficient cases for score and rank validation')
    cache: dict[_Rows, tuple[int, ...]] = {}

    def query(rows: _Rows) -> tuple[int, ...]:
        run.tick()
        if rows not in cache:
            if run.calls >= opt.max_cases:
                raise _RankMismatch('oracle case limit reached')
            answer = tuple(index(x) % prime for x in naive(list(rows)))
            run.calls += 1
            run.tick()
            if len(answer) != len(rows):
                raise _RankMismatch('expected one answer per rank')
            cache[rows] = answer
        return cache[rows]

    # For one row, varying one entry gives g(x) = score(x) + C.
    # The other k-1 fixed entries have g-values summing to k*C.
    xs = list(range(k+1, k+degree+3))
    high = tuple(range(xs[-1]+1, xs[-1]+k+1))
    anchors = high[:k-1]
    ys = [query(((x,)+anchors,))[0] for x in xs]
    with _field(prime):
        coef = polynomial_interpolation(xs[:-1], ys[:-1]).coef
    if not coef:
        coef = [0]

    def value(x: int) -> int:
        v = 0
        for c in reversed(coef):
            v = (v*x+c) % prime
        return v

    if value(xs[-1]) != ys[-1]:
        raise _RankMismatch('score exceeds the degree limit or is not polynomial')
    offset = sum(value(x) for x in anchors)*pow(k, -1, prime)
    coef[0] = (coef[0]-offset) % prime
    score = tuple(_trim_coefficients(coef, prime) or [0])
    run.log(f'order_statistics choices={k} score degree={len(score)-1}')

    # Change one entry without crossing any other value. Dividing the
    # difference by the single-row change leaves just its rank distribution.
    pivot = next((i for i in range(1, len(ys)) if ys[i] != ys[0]), None)
    if pivot is None:
        # A constant score has no usable derivative. The ratio of two-
        # and one-row outputs still detects normalization by k per row.
        scale = 1
        if ys[0]:
            row = (xs[0],)+anchors
            scale = query((row, row))[0]*pow(ys[0]*k, -1, prime) % prime
        factors = tuple(((k-j)*scale % prime, j*scale % prime) for j in range(k+1))
    else:
        inv = pow((ys[pivot]-ys[0]) % prime, -1, prime)
        lo, hi = (xs[0],)+anchors, (xs[pivot],)+anchors
        patterns = [tuple(range(1, j+1))+high[:k-j] for j in range(k+1)]

        def delta(word: tuple[int, ...]) -> list[int]:
            rest = tuple(patterns[j] for j in word)
            a, b = query((lo,)+rest), query((hi,)+rest)
            return [(v-u)*inv % prime for u, v in zip(a, b)]

        fit = auto_guess_fps(delta, range(k+1), max_length=2, max_dimension=1,
                             max_degree=1, mod=prime, max_words=opt.max_cases)
        model = fit.automaton
        if model is None or model.dimension != 1 or model.evaluate(()) != [1]:
            raise _RankMismatch('rank differences do not factor into linear transitions')
        factors = tuple(map(tuple, model.factors(range(k+1))))
        run.log(f'rank differences fit one state on {fit.validation_cases} held-out pairs')

    result = OrderStatisticResult('CONJECTURED', score, factors, prime, 0, 0)
    # Validate the original output too. Differences alone lose additive
    # terms and can miss dependencies between rows.
    def probes() -> Iterator[_Rows]:
        yield (tuple(range(1, k+1)),)*2
        yield tuple(tuple(range(i, 3*k+1, 3)) for i in range(1, 4))
        # A naive solver often enumerates all k**n outcomes.
        limit = min(5, opt.max_length)
        while limit > 3 and k**limit > opt.max_cases:
            limit -= 1
        for i in range(opt.probes):
            n = 2+i % (limit-1)
            yield tuple(tuple(sorted(rng.sample(range(1, 4*k+degree+5), k))) for _ in range(n))

    tested = 0
    for rows in probes():
        if tested >= 2 and run.calls >= opt.max_cases:
            break
        if rows in cache:
            continue
        if not result.validate([(rows, query(rows))]):
            raise _RankMismatch(f'full rank output mismatch on {rows!r}')
        tested += 1
    external = 0
    for raw, answer in checks:
        run.tick()
        sample = tuple(tuple(row) for row in raw)
        if not result.validate([(sample, answer)]):
            raise _RankMismatch('supplied rank check failed')
        external += int(sample not in cache)
    run.tick()
    return replace(result, status='VALIDATED' if external else 'CONJECTURED',
                   validation_cases=tested, external_checks=external)


class _QueryLimit(Exception):
    pass


def _transformed_search(
    run: _Search, naive: Callable[[Any], Any], checks: Iterable[tuple[Any, Any]],
    prime: int, dimension: int | None, degree: int | None, rng: Random,
    domain: WeightDomain | None, size: int | None, choose: int | None, output: _Output,
) -> tuple[str, WeightGuessResult | FoldFit | ElementFit | _SubsetFit] | None:
    opt = run.options
    shape: VectorShape | ElementShape | None = None
    if output == 'vector':
        shape = VectorShape(prime)
    elif output == 'per_element':
        shape = ElementShape(prime)
    samples: list[tuple[tuple[int, ...], Any]] = []
    for word, y in checks:
        w = tuple(word)
        samples.append((w, shape.normalize(w, y) if shape else y))
    # Count real queries separately from synthetic interpolation probes.
    observed: dict[tuple[int, ...], tuple[int, ...]] = {}

    def observe(w: tuple[int, ...]) -> tuple[int, ...]:
        run.tick()
        if w not in observed:
            if len(observed) >= opt.max_cases:
                raise _QueryLimit
            observed[w] = shape.normalize(w, naive(w)) if shape else (index(naive(w)) % prime,)
            run.tick()
        return observed[w]

    def query(w: tuple[int, ...]) -> int:
        return observe(w)[0]

    try:
        if domain is not None:
            degrees = [degree] if degree is not None else range(min(prime, opt.max_degree+1))
            for d in degrees:
                run.calls = 0
                extended = extend_domain(observe, domain, d, prime)
                if degree is None:
                    if callable(domain):
                        raise ValueError('custom grids require degree_bound')
                    # Check the actual oracle on legal, off-grid inputs.
                    # Vary first, interior and final coordinates independently.
                    if any(extended(w) != observe(w) for w in domain_probes(domain, d, opt.max_length)):
                        run.log(f'degree={d} contradicted on legal inputs')
                        continue
                oracle = _Oracle(run, extended if shape else lambda w: extended(w)[0], False, shape, observed)
                candidate = _word_search(run, oracle.naive, 'weights', None, '*', samples, prime,
                                         dimension, d, rng, None, oracle=oracle)
                if candidate is not None:
                    result = candidate[1]
                    assert isinstance(result, (WeightGuessResult, FoldFit, ElementFit))
                    valid = (result.validate(observed.items()) if isinstance(result, (FoldFit, ElementFit))
                             else result.validate((w, y[0]) for w, y in observed.items()))
                    if not valid:
                        run.log('rejected by an earlier legal input')
                        continue
                    return 'weights', result
            return None
        if choose is not None:
            assert size is not None
            if any(len(w) != size for w, _ in samples):
                raise ValueError('subset checks require size entries')
            padded = padded_subsets(query, size, choose, prime, run.tick)
            # Without a certificate, reserve most of the query budget
            # for the FPS fallback if a small scalar model cannot be found.
            if dimension is None:
                run.options = replace(opt, max_length=min(6, opt.max_length),
                                      max_cases=min(opt.max_cases, max(128, opt.max_cases//3)))
            try:
                candidate = _word_search(run, padded, 'weights', None, '*', samples, prime,
                                         dimension, degree, rng, None)
            finally:
                run.options = opt
            if candidate is not None:
                result = candidate[1]
                assert isinstance(result, WeightGuessResult) and result.model is not None
                return 'weights', _SubsetFit(result.model, size, choose, result.status)
            if dimension is not None:
                return None
        run.calls = 0

        def counts(word: _Word) -> list[int]:
            return subset_counts(query, tuple(x for _, x in word), prime)
        nodes = None if opt.nodes is not None else range(min(prime, opt.max_weight_degree+3))
        full = [([(0, x) for x in w], y) for w, y in samples] if choose is None else []
        candidate = _word_search(run, counts, 'weighted_fps', (0,), '*', full, prime, None, None,
                                 rng, nodes)
        if candidate is not None:
            fps = candidate[1]
            assert isinstance(fps, StructuredGuessResult)
            model: _Structured | None = fps.automaton
            assert isinstance(model, WeightedFPSAutomaton)
            subset = _SubsetFit(cast(WeightedFPSAutomaton[int], model), size, choose, fps.status)
            if subset.validate(samples):
                return 'weighted_fps', subset
        return None
    except _QueryLimit:
        run.log('transformed inputs exceed max_cases')
        return None
    finally:
        run.calls = len(observed)


def _states_search(
    run: _Search, transitions: Callable[[Any], Iterable[Any]], initial: Any,
    accept: Callable[[Any], Any] | None, canonicalize: Callable[[Any], Any] | None,
    checks: Iterable[tuple[int, Any]], mod: int, max_n: int | None, vector: bool,
) -> tuple[str, _IndexModel | _IndexedFit] | None:
    shape = VectorShape(mod)
    expected = _indexed_checks(checks, shape, vector)

    def terminal(state: Any) -> tuple[int, ...]:
        if accept is None:
            return shape((1,))
        y = accept(state)
        return shape(y if vector else (y,))

    def successors(s: Any) -> Iterable[Any]:
        run.calls += 1
        return transitions(s)

    horizon = None if max_n is None else max([max_n, *expected])
    limit = run.options.max_terms
    cutoff = horizon if horizon is not None and horizon < limit else None
    graph = state_graph(successors, initial, terminal, canonicalize, run.options.max_cases, mod, run.tick, cutoff)
    if graph is None:
        run.log('reachable states exceed max_cases')
        return None
    size = len(graph.edges)
    run.log(f'states={size} edges={sum(map(len, graph.edges))}')
    # If BFS was cut off, size >= horizon+1, so only use the prefix.
    models: list[_IndexModel] = []
    if cutoff is not None and cutoff < 2*size:
        method, length = 'direct', cutoff+1
    elif size <= 3:
        method, length = 'matrix', 0
        models.extend(StateFit([], mod, graph.machine(j)) for j in range(shape.width))
    elif 2*size <= limit:
        # Cayley-Hamilton gives the same order bound for every terminal weight.
        run.log(f'order <= {size}')
        method, length = 'linear', 2*size
    else:
        run.log(f'need max_terms >= {2*size} for a certified recurrence')
        return None
    prefix: list[tuple[int, ...]] = []
    for row in islice(graph.terms(), length):
        run.tick()
        prefix.append(row)
    for column in zip(*prefix):
        run.tick()
        if method == 'direct':
            models.append(StateFit(list(column), mod))
        else:
            fit = auto_guess(column, mod=mod, max_terms=limit, order_bound=size)
            if fit.status != 'PROVEN':
                return None
            models.append(fit)
    if all(tuple(m.evaluate(n) for m in models) == y for n, y in expected.items()):
        return method, _IndexedFit(tuple(models), mod) if vector else models[0]
    run.log('state DP check mismatch')
    return None


def _digit_search(
    run: _Search, naive: Callable[..., Any], checks: Iterable[tuple[Any, Any]],
    base: int, arity: int, prime: int, bound: int | None, rng: Random,
    output: _Output, moments: int | None,
) -> _DigitFit | None:
    if arity > run.options.max_cases.bit_length() or base**arity > run.options.max_cases:
        raise ValueError('digit alphabet exceeds max_cases')
    symbols = tuple(product(range(base), repeat=arity))
    samples = [(encode_digits(x, base, arity), y) for x, y in checks]
    unseen = {w for w, _ in samples}
    zero = (0,)*arity

    @cache
    def score(word: _Word) -> Any:
        unseen.discard(word)
        value = naive(*decode_digits(word, base, arity))
        # The oracle may reuse the same mutable output buffer.
        return tuple(cast(Sequence[int], value)) if isinstance(value, Sequence) else value

    def digits(word: _Word) -> Any:
        # The learner distinguishes words, but the oracle and checks refer
        # to integer tuples. Only columns that are zero on every axis vanish.
        start = 0
        while start < len(word) and word[start] == zero:
            start += 1
        return score(word[start:])

    # The empty word represents zero in every coordinate. Reuse the
    # observation that determines the output shape in the learner.
    oracle = _Oracle(run, digits, False)
    try:
        vector = isinstance(oracle(()), tuple)
        if moments is not None and vector:
            raise ValueError('moments requires a scalar score')
        if output != 'auto' and (output == 'vector') != (vector or moments is not None):
            raise ValueError('digit score does not match the requested output')
        if vector or moments is not None:
            if run.strategy == 'exhaustive':
                raise ValueError('vector digit outputs require active or auto strategy')
            learned = _active_search(run, digits, symbols, 'vector' if moments is None else 'moments',
                                     samples, prime, bound, moments or 0, rng, oracle)
            if learned is None:
                return None
            assert isinstance(learned, _VectorFit)
            model: WordGuessResult[Any] | _VectorFit = learned
        else:
            found = _word_search(run, digits, 'word', symbols, (), samples, prime,
                                 bound, None, rng, None, oracle=oracle)
            if found is None:
                return None
            _, word = found
            assert isinstance(word, WordGuessResult)
            model = replace(word, external_checks=len(unseen))
    finally:
        # Leading zero columns matter for fitting. Count them towards the
        # word budget, but report the actual number of distinct input points.
        run.calls = score.cache_info().misses
    if model.status == 'VALIDATED' and not unseen:
        model = replace(model, status='CONJECTURED')
    fit = _DigitFit(model, base, arity)
    machine = fit.machine
    if tuple(machine.step(machine.initial, zero)) != machine.initial:
        run.log('leading zeros change the initial state')
        return None
    return fit


def auto_guess_order_statistics(
    naive: Callable[[list[tuple[int, ...]]], Iterable[int]], *, choices: int = 2,
    checks: Iterable[tuple[Any, Any]] = (), mod: int = 998244353, time_limit: float = 10.0,
    options: DPSearchOptions | None = None, seed: int = 0, verbose: bool = False,
) -> DPSearchResult:
    """Learn sums by sorted rank for independent choices from each row.

    Args:
        naive: Given a list of rows, return one sum per sorted rank.
        choices: Number of entries in each row.
        checks: Additional pairs of rows and expected rank sums.
        mod: Prime larger than the row width.
        time_limit: Soft time budget in seconds.
        options: Limits for the score degree, probes and validation.
        seed: Random seed for additional checks.
        verbose: Print search progress to stderr.

    Returns:
        A search result with the inferred polynomial score and rank factors on success.

    Time Complexity:
        Polynomial interpolation, rank recovery and validation within the search budget.

    Space Complexity:
        Cached inputs and answers plus the fitted score and rank factors.
    """
    limits = _SearchLimits.resolve(options or DPSearchOptions(), None, None, None)
    run = _Search(time_limit, limits, verbose)
    try:
        fit = _rank_search(run, naive, index(choices), checks, mod, Random(seed))
        run.tick()
    except _RankMismatch as exc:
        run.log(str(exc))
        return run.finish(None, None)
    except _Deadline:
        return run.finish(None, None, timed_out=True)
    return run.finish('order_statistics', fit)


_NO_STATE = object()


def auto_dp(
    naive: Iterable[int | Sequence[int]] | Callable[..., Any], alphabet: Iterable[Any] | None = None, *,
    checks: Iterable[tuple[Any, Any]] = (), kind: _Kind = 'auto',
    objective: _Objective = 'auto', output: _Output = 'auto', mod: int | None = None,
    max_n: int | None = None, time_limit: float = 10.0, order_bound: int | None = None,
    dimension_bound: int | None = None, degree_bound: int | None = None,
    equation: Sequence[Sequence[int]] | None = None, operations: Iterable[Any] = '*',
    tree_format: TreeFormat = 'postfix', weights: Iterable[int] | None = None,
    initial: Any = _NO_STATE, accept: Callable[[Any], int | Sequence[int]] | None = None,
    canonicalize: Callable[[Any], Any] | None = None, affine: bool = False,
    domain: WeightDomain | None = None, subsets: bool = False,
    size: int | None = None, choose: int | None = None,
    strategy: Literal['auto', 'active', 'exhaustive'] = 'auto', moments: int | None = None,
    base: int = 2, arity: int = 1,
    choice_scores: tuple[int, int] | None = None,
    options: DPSearchOptions | None = None,
    seed: int = 0, verbose: bool = False,
) -> DPSearchResult:
    """Search for a DP evaluator under a soft time budget, caching oracle answers.

    Args:
        naive: Zero-based terms, a short-input oracle, a digit score or a state transition. For digits return an integer or a nonempty fixed-length vector of integers.
        alphabet: Finite symbols, tree leaves or interpolation nodes. A string gives a string oracle.
        checks: Trusted input and output pairs. A check already queried during fitting or validation does not count as external.
        kind: Input structure. Choose auto, sequence, word, weights, tree, digits, states or simulation.
        objective: Use sum for modular counting or max or min for integer optimization on words. The default is auto.
        output: Use scalar for one score, vector for a nonempty fixed-length integer vector or fps for polynomial coefficients. Use per_element for one integer per word or weight position, or per tree vertex in vertex number order. For postfix trees return one score per leaf or one per token. Both vector and per_element preserve trailing zeros. The default is auto.
        mod: Prime for counting, default 998244353. Set zero for exact integer sequence search. Specifying a modulus disables automatic integer optimization.
        max_n: Largest required index for a sequence or step for states. Reject singular recurrences in this range. A direct state DP only stores values through the larger of max_n and the supplied check indices.
        time_limit: Positive seconds, checked between calls. One oracle call or fit can overrun.
        order_bound: Trusted upper bound on the order of a constant-coefficient recurrence valid from the start. Raises the default term limit to at least twice this bound.
        dimension_bound: Trusted upper bound on the state dimension, shared across all outputs. For per_element it bounds each of the two state dimensions. Raises the default dimension limit if necessary.
        degree_bound: Trusted degree in one weight for weights or fixed-size subsets. Raises the default degree limit and expands automatic interpolation nodes if necessary.
        equation: Trusted scalar generating function equation as in auto_guess.
        operations: Binary postfix operations or the finite edge label set in graph formats.
        tree_format: Selecting adjacency, edges or parent implies kind="tree". With multiple vertex symbols use naive(tree, labels) and ((tree, labels), answer) checks.
        weights: Integer probes for (label, weight) words. Set output="fps" to require interpolation in the weight.
        initial: Starting state for states or integer vector for simulation.
        accept: Terminal weight per state, default one. For vector output return a fixed-length vector of weights. Yield a successor once per choice.
        canonicalize: Merge states preserving terminal weights and successor multiplicities.
        affine: Assert the deterministic step commutes with uniform integer shifts.
        domain: Legal weight grids for polynomial extension. Custom grids take position and node count.
        subsets: Sum scores over subsets by cardinality. Supplying size and choose also enables this transformation.
        size: Fixed input length for subsets with a specified selection count.
        choose: Number of selected positions. With subsets=True, omit size and choose for all counts.
        strategy: For word and digits, auto combines active learning with exhaustive checks for scalar scores when the budget permits. Fixed-width vectors use active learning. For per_element words, auto favors active learning on large alphabets. Other kinds require auto.
        moments: Learn powers zero through this exponent of a scalar word or digit score.
        base: Radix of at least 2 for kind="digits". String inputs require a base up to 36. The oracle receives integers, including zero.
        arity: Number of nonnegative integer arguments read in parallel.
        choice_scores: Probe scores (low, high) for max_plus (default) or min_plus. The oracle optimizes the sum of one entry per row under score-independent constraints. Columns follow alphabet order. Supply score tables to checks and evaluate.
        options: Ceilings and validation settings for expensive oracles.
        seed: Seed for reproducible additional probes.
        verbose: Write the search history to stderr as the search progresses.

    Examples:
        >>> r = auto_dp(sum, [1, 3], checks=[([3] * 20, 60)])
        >>> assert (r.status, r.evaluate([3, 1, 3])) == ('VALIDATED', 7)
        >>> r = auto_dp(lambda t: (t.count('x'), t.count('*')), kind='tree', output='vector')
        >>> r.evaluate('xxx**')
        [3, 2]
        >>> r = auto_dp(lambda w: (sum(w), len(w), 0), kind='weights', output='vector')
        >>> r.evaluate([4, -1, 5])
        [8, 3, 0]
        >>> r = auto_dp(lambda w: [sum(w)-x for x in w], kind='weights', output='per_element')
        >>> r.evaluate([4, -1, 5])
        [4, 9, 3]
        >>> r.evaluate([])
        []
        >>> def total(word: tuple[tuple[str, int], ...]) -> list[int]:
        ...     return [sum(v for _, v in word)]
        >>> r = auto_dp(total, 'a', weights=range(10))
        >>> r.evaluate([('a', 7), ('a', 8)])
        [15]

    Time Complexity:
        Sum of the attempted fits, distinct oracle calls and validation work.

    Space Complexity:
        Cached inputs and answers up to the case or term limit, plus fitting workspace.
    """
    if kind not in ('auto', 'sequence', 'word', 'weights', 'tree', 'digits', 'states', 'simulation'):
        raise ValueError('unknown DP kind')
    if objective not in ('auto', 'sum', 'max', 'min'):
        raise ValueError('unknown DP objective')
    if output not in ('auto', 'scalar', 'vector', 'per_element', 'fps'):
        raise ValueError('unknown DP output')
    limits = _SearchLimits.resolve(options or DPSearchOptions(), order_bound, dimension_bound, degree_bound)
    run = _Search(time_limit, limits, verbose)
    if order_bound is not None:
        run.log(f'order_bound={order_bound} max_terms={limits.max_terms}')
    if dimension_bound is not None:
        run.log(f'dimension_bound={dimension_bound} max_dimension={limits.max_dimension}')
    if degree_bound is not None:
        run.log(f'degree_bound={degree_bound} max_degree={limits.max_degree}')
    indexed = max_n is not None or equation is not None or order_bound is not None
    automatic = kind == 'auto'
    if tree_format != 'postfix':
        if kind not in ('auto', 'tree'):
            raise ValueError('tree_format requires kind="tree"')
        kind = 'tree'
    elif kind == 'auto':
        if not callable(naive) or indexed:
            kind = 'sequence'
        elif alphabet is None or degree_bound is not None:
            kind = 'weights'
        else:
            kind = 'word'

    if output == 'per_element' and kind not in ('word', 'tree', 'weights'):
        raise ValueError('per_element requires word, weights or tree')
    if strategy not in ('active', 'exhaustive', 'auto'):
        raise ValueError('unknown strategy')
    if strategy != 'auto' and kind not in ('word', 'digits'):
        raise ValueError('word strategy requires a word or digit oracle')
    run.strategy = strategy
    if kind != 'digits' and (base != 2 or arity != 1):
        raise ValueError('base and arity require digits')
    if moments is not None:
        if moments < 0 or kind not in ('word', 'digits') or output not in ('auto', 'vector'):
            raise ValueError('moments requires a word or digit score and vector output')
        output = 'vector'
    if choice_scores is not None:
        if objective == 'sum' or alphabet is None or not callable(naive):
            raise ValueError('choice_scores requires a score table oracle and a finite action alphabet')
        if objective == 'auto':
            objective = 'max'
        alphabet = distinct_symbols(alphabet)
        run.log(f'learning legal action sequences with choice_scores={choice_scores}')
    if objective in ('max', 'min'):
        if kind != 'word' or output not in ('auto', 'scalar') or mod is not None or strategy != 'auto':
            raise ValueError('integer optimization requires scalar words without a modulus or strategy')
    if weights is not None:
        if kind != 'word' or alphabet is None or output not in ('auto', 'fps') or objective in ('max', 'min'):
            raise ValueError('weighted labels require an alphabet and polynomial output')
        if run.options.nodes is not None:
            raise ValueError('supply either weights or nodes')
    if (output == 'fps' and kind == 'word') or weights is not None:
        if dimension_bound is not None or strategy != 'auto':
            raise ValueError('FPS models do not support dimension bounds or word strategies')
    if output == 'vector' and strategy == 'exhaustive':
        raise ValueError('vector outputs require active or auto strategy')

    prime = mod if mod is not None else 998244353
    if prime == 0 and kind == 'sequence':
        if order_bound is not None or equation is not None:
            raise ValueError('sequence certificates require a prime modulus')
    elif prime < 2:
        raise ValueError('expected a prime modulus')
    if degree_bound is not None and (kind != 'weights' or not 0 <= degree_bound < prime):
        raise ValueError('degree_bound requires weights and a degree below the modulus')
    if kind == 'weights' and dimension_bound is not None and degree_bound is None:
        raise ValueError('certifying weights requires degree_bound as well as dimension_bound')
    if domain is not None and (kind != 'weights' or alphabet is not None):
        raise ValueError('domain requires weights without an alphabet')
    subsets = subsets or size is not None or choose is not None
    if subsets:
        if kind != 'weights' or alphabet is not None or domain is not None or (size is None) != (choose is None):
            raise ValueError('subsets requires integer weights and optional size and choose together')
        if size is not None and choose is not None and not 0 <= choose <= size < prime:
            raise ValueError('expected 0 <= choose <= size < mod')
        if choose is None and degree_bound is not None:
            raise ValueError('subset certificates require a fixed size and a degree bound')
        if output != 'auto' and output != ('fps' if choose is None else 'scalar'):
            raise ValueError('subsets returns all coefficients or one scalar for a fixed selection count')
    elif output == 'vector' and equation is not None:
        raise ValueError('equation requires a scalar sequence')
    elif output == 'vector' and kind == 'states' and accept is None:
        raise ValueError('vector state scores require a vector-valued accept')
    elif output == 'fps' and kind != 'word':
        raise ValueError('polynomial output requires words')
    field_output = output == 'per_element' or (output == 'vector' and kind in ('tree', 'weights'))
    if field_output and not PrimeFactor.is_prime(prime):
        raise ValueError('expected a prime modulus')
    if kind in ('states', 'simulation'):
        if (initial is _NO_STATE or alphabet is not None or order_bound is not None or equation is not None
                or dimension_bound is not None or (max_n is not None and max_n < 0)):
            raise ValueError('state models require an initial state and no inference bounds')
        if kind == 'simulation' and (objective != 'auto' or output not in ('auto', 'vector')
                                     or accept is not None or canonicalize is not None
                                     or mod is not None or max_n is not None):
            raise ValueError('simulation uses exact integer vectors')
        if kind == 'states' and affine:
            raise ValueError('affine requires simulation')
    elif initial is not _NO_STATE or accept is not None or canonicalize is not None or affine:
        raise ValueError('state options require states or simulation')
    if kind not in ('sequence', 'states') and indexed:
        raise ValueError('index bounds and equations require a sequence')
    if dimension_bound is not None and (dimension_bound < 0 or kind == 'sequence' or objective in ('max', 'min')):
        raise ValueError('invalid dimension bound')
    if kind == 'sequence':
        if alphabet is not None or (order_bound is not None and order_bound < 1):
            raise ValueError('invalid sequence alphabet or order bound')
        if (max_n is not None and max_n < 0) or (order_bound is not None and equation is not None):
            raise ValueError('invalid index limit or conflicting certificates')
    fit: _Fit | None = None
    method = None
    try:
        if degree_bound is not None and degree_bound > limits.max_degree:
            run.log(f'degree_bound={degree_bound} exceeds max_degree={limits.max_degree}')
        elif degree_bound is not None and 1+(degree_bound+1)+(degree_bound+1)**2 > limits.max_cases:
            run.log(f'interpolation for degree_bound={degree_bound} exceeds max_cases={limits.max_cases}')
        elif kind == 'word' and output == 'vector':
            if alphabet is None or not callable(naive):
                raise ValueError('vector models require a finite alphabet and an oracle')
            vector_mode: Literal['vector', 'moments'] = 'vector' if moments is None else 'moments'
            fit = _active_search(run, naive, alphabet, vector_mode, checks, prime, dimension_bound,
                                 moments or 0, Random(seed))
            if fit is not None:
                method = vector_mode
        elif subsets or domain is not None:
            if not callable(naive):
                raise ValueError('expected an oracle')
            transformed = _transformed_search(run, naive, checks, prime, dimension_bound,
                                              degree_bound, Random(seed), domain, size, choose, output)
            if transformed is not None:
                method, fit = transformed
        elif kind in ('states', 'simulation'):
            if not callable(naive):
                raise ValueError('expected a transition function')
            if kind == 'states':
                with _field(prime):
                    state_fit = _states_search(run, naive, initial, accept, canonicalize, checks, prime,
                                               max_n, output == 'vector')
                if state_fit is not None:
                    method, fit = state_fit
            else:
                def advance(state: tuple[int, ...]) -> Iterable[int]:
                    run.calls += 1
                    return naive(state)
                trajectory = simulate_vectors(advance, initial, affine, run.options.max_cases, run.tick)
                if trajectory is None:
                    run.log('no cycle within max_cases')
                elif trajectory.validate(checks):
                    method, fit = 'affine_cycle' if trajectory.cycle.gain else 'cycle', trajectory
                else:
                    run.log('simulation check mismatch')
        elif kind == 'digits':
            if not callable(naive) or alphabet is not None or arity < 1 or base < 2:
                raise ValueError('digits needs a callable, base >= 2 and arity >= 1')
            fit = _digit_search(run, naive, checks, base, arity, prime, dimension_bound, Random(seed),
                                output, moments)
            if fit is not None:
                method = 'digits'
        elif kind == 'sequence':
            source = map(naive, count()) if callable(naive) else naive
            indexed_fit = _sequence_search(run, source, checks, prime, max_n, order_bound, equation,
                                           output == 'vector')
            if indexed_fit is not None:
                method, fit = indexed_fit
        else:
            if not callable(naive):
                raise ValueError('expected a callable oracle')
            codec = None
            elements = (ElementShape(prime, tree=kind == 'tree', graph=tree_format != 'postfix')
                        if output == 'per_element' else None)
            if choice_scores is not None:
                assert isinstance(alphabet, tuple)
                naive = ChoiceOracle(naive, alphabet, choice_scores, objective == 'min', checks)
                checks = ()
            if tree_format != 'postfix':
                codec = GraphCodec(tree_format, 'x' if alphabet is None else alphabet, operations)
                naive = codec.oracle(naive)
                alphabet, operations = codec.vertices.values(), codec.edges.values()
                checks = (elements.graph_checks(codec, checks) if elements is not None
                          else ((codec.encode(tree), y) for tree, y in checks))
            mode: _WordMode
            if kind in ('weights', 'tree'):
                mode = kind
            elif objective in ('max', 'min'):
                mode = 'max_plus' if objective == 'max' else 'min_plus'
            elif weights is not None:
                mode = 'weighted_fps' if output == 'fps' else 'auto'
            elif output == 'fps':
                mode = 'fps'
            elif automatic and strategy == 'auto' and elements is None:
                mode = 'auto'
            else:
                mode = 'word'
            found = _word_search(run, naive, mode, alphabet, operations, checks,
                                 prime if objective == 'sum' else mod,
                                 dimension_bound, degree_bound, Random(seed), weights, output=output, elements=elements)
            if found is not None:
                method, fit = found
                # All cached probes and checks use postfix until selection is complete.
                if codec is not None:
                    if isinstance(fit, ElementFit):
                        fit = fit.graph(codec)
                    elif isinstance(fit, FoldFit):
                        assert isinstance(fit.model, TreeAutomaton)
                        fit = replace(fit, model=_graph_model(fit.model, codec))
                    else:
                        assert isinstance(fit, StructuredGuessResult)
                        fit = _graph_result(fit, codec)
        run.tick()
    except _Deadline:
        return run.finish(None, None, timed_out=True)
    return run.finish(method, fit)


def auto_sequence(
    naive: Callable[[int], int] | Iterable[int], *, checks: Iterable[tuple[int, int]] = (),
    mod: int | None = None, max_n: int | None = None, time_limit: float = 10.0,
    order_bound: int | None = None, equation: Sequence[Sequence[int]] | None = None,
    options: DPSearchOptions | None = None, verbose: bool = False,
) -> DPSearchResult:
    """Learn a zero-based sequence from a function or an iterable.

    Omit mod for integer quasipolynomials, floor quotient sums, divisor sums
    and known arithmetic functions. A prime selects the modular sequence
    models of auto_dp, including order bounds and algebraic equations.
    Both return the same search result. Integer fits remain empirical.

    Time Complexity:
        For L integer terms, period bound p and fixed degree d, O(L p (d+1)
        + L^(7/4) + (d+1) L^(3/2)) excluding the oracle and external checks.
        Modular search has the cost of auto_dp.

    Examples:
        >>> r = auto_sequence(lambda n: sum(n//i for i in range(1, n+1)))
        >>> r.method, r.evaluate(10)
        ('floor_quotients', 27)
        >>> auto_sequence(lambda n: 2**n, mod=101, order_bound=1).evaluate(10)
        14
    """
    return auto_dp(naive, kind='sequence', checks=checks, mod=0 if mod is None else mod,
                   max_n=max_n, time_limit=time_limit, order_bound=order_bound, equation=equation,
                   options=options, verbose=verbose)


# Range queries on integer summaries, frequency polynomials or word automata.

@dataclass(frozen=True)
class _RangeProjection:
    name: str
    sign: int
    field: int
    mode: str

    def read(self, summary: SubarraySummary | tuple[int, int] | int | None) -> int:
        if summary is None:
            return int(self.mode in ('nonpositive', 'balanced'))
        if isinstance(summary, int):
            return self.sign * summary
        if isinstance(summary, SubarraySummary):
            total = summary.total
            value = (total, summary.prefix, summary.suffix, summary.best)[self.field]
        else:
            total, value = summary
        if self.mode == 'balanced':
            return int(value <= 0 and total == 0)
        if self.mode == 'nonpositive':
            return int(value <= 0)
        if self.mode == 'empty':
            value = max(0, value)
        return self.sign * value

    def evaluate(self, values: Sequence[int]) -> int:
        if self.mode == 'sum':
            return sum(map(index, values))
        if self.mode == 'element':
            return self.sign * max((self.sign * index(x) for x in values), default=0)
        summary = None
        for x in values:
            summary = SubarraySummary.merge(summary, SubarraySummary.single(self.sign * index(x)))
        return self.read(summary)


def _range_candidates() -> Iterable[_RangeProjection]:
    yield _RangeProjection('sum', 1, 0, 'sum')
    for sign, op in ((1, 'max'), (-1, 'min')):
        yield _RangeProjection(op, sign, 0, 'element')
        for field, name in enumerate(('prefix', 'suffix', 'subarray'), 1):
            yield _RangeProjection(f'{op}_{name}', sign, field, 'nonempty')
            yield _RangeProjection(f'{op}_{name}_or_empty', sign, field, 'empty')
        yield _RangeProjection(f'{op}_prefix_sign', sign, 1, 'nonpositive')
        yield _RangeProjection(f'{op}_prefix_sign_zero_sum', sign, 1, 'balanced')


@dataclass(frozen=True)
class FrequencyFit:
    """A size polynomial and an additive polynomial of positive frequencies.

    Space Complexity:
        O(d+1) for degree d.
    """

    size_coefficients: tuple[int, ...]
    frequency_coefficients: tuple[int, ...]

    def report(self) -> str:
        """Describe the two polynomials and their assumptions."""
        return (f'g(n)={self.size_coefficients} h(f-1)={self.frequency_coefficients} in binomial basis, '
                'assumes relabeling invariance and additivity after g, O(d) per change')

    def contribution(self, f: int) -> int:
        """Return the fitted contribution for one frequency."""
        if f < 0:
            raise ValueError("negative frequency")
        return evaluate_newton(self.frequency_coefficients, f-1) if f else 0

    def evaluate(self, values: Sequence[int]) -> int:
        """Evaluate one multiset in O(n (d+1)) expected time."""
        return evaluate_newton(self.size_coefficients, len(values)) + sum(
            self.contribution(f) for f in Counter(values).values())

    def solve(self, values: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]:
        """Evaluate half-open intervals in O((n+q)d + q log(q+1) + n sqrt(q+1)) time."""
        h = [self.contribution(f) for f in range(len(values)+1)]
        sums = range_frequency_sums(values, queries, [b - a for a, b in zip(h, h[1:])])
        if self.size_coefficients:
            for i, (l, r) in enumerate(queries):
                sums[i] += evaluate_newton(self.size_coefficients, r-l)
        return sums


def _fit_frequencies(oracle: Callable[[tuple[int, ...]], int], degree: int) -> FrequencyFit:
    # Fix h(1) = 0 so that distinct labels determine the entire size term.
    size = forward_differences([oracle(tuple(range(k))) for k in range(degree+1)])
    freq = forward_differences([oracle((0,) * k) - evaluate_newton(size, k) for k in range(1, degree+2)])
    return FrequencyFit(size, freq)


def _frequency_probes(limit: int, rng: Random, probes: int) -> Iterator[tuple[int, ...]]:
    for n in range(1, limit+1):
        yield tuple(range(n))
        yield (1,) * n
        yield tuple(i % 2 for i in range(n))
    for _ in range(probes):
        word = tuple(rng.randrange(3) for _ in range(rng.randint(2, limit)))
        yield word
        yield word[::-1]


class MultisetTracker:
    """Maintain the fitted value under single insertions and deletions.

    Space Complexity:
        O(u+d) for u distinct values and degree d.
    """

    def __init__(self, model: FrequencyFit):
        self._model = model
        self._counts: dict[int, int] = {}
        self._size = 0
        self.value = evaluate_newton(model.size_coefficients, 0)

    def _change(self, x: int, step: int) -> int:
        old = self._counts.get(x, 0)
        if old + step < 0:
            raise KeyError(x)
        if old + step:
            self._counts[x] = old + step
        else:
            del self._counts[x]
        coef = self._model.size_coefficients
        self.value += evaluate_newton(coef, self._size + step) - evaluate_newton(coef, self._size)
        self.value += self._model.contribution(old + step) - self._model.contribution(old)
        self._size += step
        return self.value

    def add(self, x: int) -> int:
        """Insert one copy and return the new value."""
        return self._change(x, 1)

    def remove(self, x: int) -> int:
        """Erase one copy and return the new value. Missing keys raise KeyError."""
        return self._change(x, -1)


def _range_maximum(a: int | None, b: int | None) -> int | None:
    return b if a is None else a if b is None else max(a, b)


_RangeFit = _RangeProjection | FrequencyFit | DPSearchResult


@dataclass(frozen=True)
class RangeResult:
    """Search result for static queries, point updates or multiset changes.

    Space Complexity:
        Selected model plus the recorded search history and a possible counterexample.
    """

    status: _Status
    method: str | None
    fit: _RangeFit | None
    elapsed: float
    oracle_calls: int
    timed_out: bool
    history: tuple[str, ...]
    counterexample: tuple[int, ...] | None = None

    def _selected(self) -> _RangeFit:
        if self.fit is None:
            raise ValueError(self.report())
        return self.fit

    def report(self) -> str:
        """Describe the selected model, validation and operation costs."""
        if isinstance(self.fit, DPSearchResult):
            return self.fit.report()
        detail = ''
        if isinstance(self.fit, FrequencyFit):
            detail = self.fit.report() + ", static queries use Mo's algorithm"
        elif isinstance(self.fit, _RangeProjection):
            detail = 'Assumes the summary holds on all intervals, O(log(n+1)) per tree operation'
            if self.fit.mode == 'sum':
                detail += ', static queries use prefix sums'
        return search_report(self.status, self.method, self.elapsed, self.oracle_calls, self.history, detail)

    def evaluate(self, values: Sequence[Any]) -> int:
        """Evaluate one interval directly."""
        result = self._selected().evaluate(values)
        assert isinstance(result, int)
        return result

    def validate(self, checks: Iterable[tuple[Sequence[Any], int]]) -> bool:
        """Check fresh cases without resuming the search."""
        fit = self._selected()
        if isinstance(fit, DPSearchResult):
            return fit.validate(checks)
        return all(fit.evaluate(a) == index(y) for a, y in checks)

    def solve(self, values: Sequence[Any], queries: Sequence[tuple[int, int]]) -> list[int]:
        """Answer static half-open queries in input order with prefix sums, Mo or a tree."""
        fit = self._selected()
        if any(not 0 <= l <= r <= len(values) for l, r in queries):
            raise ValueError('invalid interval')
        if isinstance(fit, FrequencyFit):
            return fit.solve(values, queries)
        if isinstance(fit, _RangeProjection) and fit.mode == 'sum':
            prefix = list(accumulate(map(index, values), initial=0))
            return [prefix[r] - prefix[l] for l, r in queries]
        tree = self.segment_tree(values)
        return [tree.evaluate(l, r) for l, r in queries]

    def tracker(self) -> MultisetTracker:
        """Create an empty multiset for a frequency model."""
        fit = self._selected()
        if not isinstance(fit, FrequencyFit):
            raise ValueError('a tracker requires a frequency polynomial')
        return MultisetTracker(fit)

    def segment_tree(self, values: Sequence[Any]) -> 'RangeTree':
        """Build a tree in linear time for a fixed integer summary or word model."""
        return RangeTree(self, values)


class RangeTree:
    """Point assignments, swaps and half-open queries for a selected model.

    Space Complexity:
        O(n) for integers or O(n d^2) for dimension d.
    """

    def __init__(self, model: RangeResult, values: Sequence[Any]):
        fit = model.fit
        if fit is None or isinstance(fit, FrequencyFit):
            raise ValueError('a segment tree requires an integer summary or word model')
        self._values = list(values)
        self.projection = fit if isinstance(fit, _RangeProjection) else None
        self._tree: SegmentTree[Any] | DPWordTree
        if isinstance(fit, DPSearchResult):
            self._tree = fit.segment_tree(values)
        else:
            if fit.mode == 'sum':
                self._tree = SegmentTree[Any](len(values), add, 0)
            elif fit.mode == 'element':
                self._tree = SegmentTree[Any](len(values), _range_maximum, None)
            elif fit.field == 1:
                self._tree = SegmentTree[Any](len(values), SubarraySummary.merge_prefix, None)
            else:
                self._tree = SegmentTree[Any](len(values), SubarraySummary.merge, None)
            self._tree.build([self._leaf(x) for x in values])

    def _leaf(self, x: int) -> SubarraySummary | tuple[int, int] | int:
        assert self.projection is not None
        v = self.projection.sign * index(x)
        if self.projection.mode in ('element', 'sum'):
            return v
        return (v, v) if self.projection.field == 1 else SubarraySummary.single(v)

    def set(self, i: int, x: Any) -> None:
        """Replace one element at zero-based index i."""
        if not 0 <= i < len(self._values):
            raise IndexError(i)
        if isinstance(self._tree, DPWordTree):
            self._tree.set(i, x)
        else:
            self._tree.set(i, self._leaf(x))
        self._values[i] = x

    def swap(self, i: int, j: int) -> None:
        """Exchange two elements."""
        if not (0 <= i < len(self._values) and 0 <= j < len(self._values)):
            raise IndexError((i, j))
        x, y = self._values[i], self._values[j]
        if x != y:
            self.set(i, y)
            self.set(j, x)

    def evaluate(self, l: int, r: int) -> int:
        """Evaluate the interval [l,r)."""
        if not 0 <= l <= r <= len(self._values):
            raise ValueError('invalid interval')
        if isinstance(self._tree, DPWordTree):
            answer = self._tree.evaluate(l, r)
            assert answer is not None
            return answer
        assert self.projection is not None
        return self.projection.read(self._tree.prod(l, r))


def auto_range(
    naive: Callable[..., int], alphabet: Iterable[Any] | None = None, *,
    kind: Literal['auto', 'integer', 'multiset', 'word'] = 'auto',
    update: Literal['none', 'set', 'swap'] = 'none', checks: Iterable[tuple[Sequence[Any], int]] = (),
    mod: int | None = None, dimension_bound: int | None = None, time_limit: float = 10.0,
    options: DPSearchOptions | None = None, seed: int = 0, verbose: bool = False,
) -> RangeResult:
    """Learn an interval model from a deterministic small solver.

    Supply an alphabet for the modular word search of auto_dp. Otherwise try
    signed integer tuples including the empty tuple. Extrema return zero on
    empty input. Static searches can also fit a size polynomial plus a sum
    of polynomials in positive frequencies. Use kind='multiset' to probe only
    nonnegative labels. Point assignments and swaps require a tree model.

    Options limit distinct calls, length and extra probes. The frequency
    degree defaults to four. Checks outside the probes can give VALIDATED.
    Agreement on finite samples alone never proves a formula.

    Time Complexity:
        Bounded probes with O(n (d+1)) work per frequency test at length n
        and degree d, or the cost of auto_dp for words.

    Examples:
        >>> r = auto_range(lambda a: len(set(a)))
        >>> r.solve([2, 1, 2], [(0, 3), (1, 2)])
        [2, 1]
        >>> tree = auto_range(sum, update='set').segment_tree([1, 2, 3])
        >>> tree.set(1, 7)
        >>> tree.evaluate(0, 2)
        8
    """
    if update not in ('none', 'set', 'swap') or kind not in ('auto', 'integer', 'multiset', 'word'):
        raise ValueError('unknown range kind or update')
    if alphabet is not None:
        if kind not in ('auto', 'word'):
            raise ValueError('alphabet requires a word model')
        word = auto_dp(naive, alphabet, kind='word', objective='sum', output='scalar', mod=mod,
                       dimension_bound=dimension_bound, checks=checks, options=options,
                       time_limit=time_limit, seed=seed, verbose=verbose)
        return RangeResult(word.status, word.method, word if word.fit is not None else None,
                           word.elapsed, word.oracle_calls, word.timed_out, word.history)
    if kind == 'word' or mod is not None or dimension_bound is not None:
        raise ValueError('word models, mod and dimension_bound require a finite alphabet')
    if kind == 'multiset' and update != 'none':
        raise ValueError('frequency models cannot support point updates')
    opt = options or DPSearchOptions()
    # Leave a longer constant tuple for validation even with a small length limit.
    degree = min(4 if opt.max_degree is None else opt.max_degree, opt.max_length - 2)
    run = SearchRun(time_limit, verbose)
    rng = Random(seed)
    cache: dict[tuple[int, ...], int] = {}
    counterexample = None

    def oracle(a: tuple[int, ...]) -> int:
        run.tick()
        if a not in cache:
            if run.calls >= opt.max_cases:
                raise _QueryLimit
            cache[a] = index(naive(a))
            run.calls += 1
            run.tick()
        return cache[a]

    def finish(status: _Status, fit: _RangeProjection | FrequencyFit | None = None,
               timed_out: bool = False) -> RangeResult:
        method = fit.name if isinstance(fit, _RangeProjection) else 'frequency_polynomial' if fit else None
        return RangeResult(status, method, fit, run.elapsed(), run.calls, timed_out,
                           tuple(run.history), counterexample if fit is None else None)

    def samples() -> Iterable[tuple[int, ...]]:
        for n in range(min(opt.max_length, 4)+1):
            yield from product((-2, 0, 2), repeat=n)
        for _ in range(opt.probes):
            yield tuple(rng.randint(-9, 9) for _ in range(rng.randint(2, opt.max_length)))

    try:
        expected = [(tuple(a), index(y)) for a, y in checks]
        if kind != 'multiset':
            candidates = list(_range_candidates())
            for a in samples():
                answer = oracle(a)
                candidates = [p for p in candidates if p.evaluate(a) == answer]
                if not candidates:
                    counterexample = a
                    break
            for a, answer in expected:
                if not candidates:
                    break
                run.tick()
                candidates = [p for p in candidates if p.evaluate(a) == answer]
                if not candidates:
                    counterexample = a
            run.tick()
            run.log(f'integer candidates={[p.name for p in candidates]}')
            if len(candidates) > 1:
                return finish('AMBIGUOUS')
            if candidates:
                external = any(a not in cache for a, _ in expected)
                return finish('VALIDATED' if external else 'CONJECTURED', candidates[0])
            run.log(f'no integer summary agrees on {counterexample}')
        if kind != 'integer' and update == 'none':
            run.log(f'trying frequency polynomials through degree {degree}')
            model = _fit_frequencies(oracle, degree)
            for a in _frequency_probes(opt.max_length, rng, opt.probes):
                oracle(a)
            for a, answer in chain(cache.items(), expected):
                run.tick()
                if model.evaluate(a) != answer:
                    counterexample = a
                    run.log(f'frequency polynomial disagrees on {a}')
                    return finish('FAILED')
            run.tick()
            external = any(a not in cache for a, _ in expected)
            return finish('VALIDATED' if external else 'CONJECTURED', model)
    except _QueryLimit:
        run.log('max_cases reached before completing validation')
    except _Deadline:
        run.log('time limit reached before completing validation')
        return finish('FAILED', timed_out=True)
    return finish('FAILED')
