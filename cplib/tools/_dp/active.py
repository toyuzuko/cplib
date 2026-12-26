"""Counterexample-guided recovery of scalar and vector-valued word functions."""

from collections.abc import Callable, Collection, Iterable, Iterator, Sequence
from dataclasses import dataclass
from itertools import chain, product
from math import isqrt
from random import Random
from typing import Any

from cplib.mathematics._row_span import RowSpan
from cplib.mathematics.weighted_automaton import WeightedAutomaton, find_weighted_automaton
from cplib.tools._dp.trials import WordSearchLimits
from cplib.tools._dp.vectors import project

_Word = tuple[Any, ...]
_Vector = tuple[int, ...]
_Answers = dict[_Word, _Vector]


@dataclass
class ActiveModel:
    machine: WeightedAutomaton[Any]
    outputs: list[_Vector]

    def output(self, state: Sequence[int]) -> list[int]:
        return project(state, self.outputs, self.machine.mod)

    def evaluate(self, word: Iterable[Any]) -> list[int]:
        state: Sequence[int] = self.machine.initial
        for c in word:
            state = self.machine.step(state, c)
        return self.output(state)


def word_challenges(symbols: _Word, length: int, probes: int, rng: Random) -> Iterable[_Word]:
    # Try short exhaustive layers when cheap, then runs, periodic and random inputs.
    yield ()
    for n in range(1, length+1):
        if n == 1 or len(symbols)**n <= 64:
            yield from product(symbols, repeat=n)
        else:
            for c in (symbols if n == 2 else symbols[:max(2, probes//2)]):
                yield (c,)*n
            yield tuple(symbols[i % len(symbols)] for i in range(n))
            for _ in range(probes):
                yield tuple(rng.choice(symbols) for _ in range(n))


def _zero_probes(symbols: _Word, depth: int, opt: WordSearchLimits) -> Iterator[_Word]:
    # A constant run tests thresholds. Cycles cover all symbols, including
    # a zero digit away from the leading position. Grow lengths gradually.
    b = len(symbols)
    for n in range(depth + 1, min(opt.max_length, depth + opt.probes) + 1):
        yield (symbols[-1],) * n
        if b > 1:
            yield (symbols[0],) * n
            yield tuple(symbols[i % b] for i in range(n))
            yield tuple(symbols[(i + 1) % b] for i in range(n))
            yield tuple(symbols[-1 - i % b] for i in range(n))


def _fragments(symbols: _Word, length: int, size: int, rng: Random) -> list[_Word]:
    # Include the boundaries and, for small alphabets, vary one symbol
    # systematically. Use the rest of the budget for distinct mixed words.
    b = len(symbols)
    total = b ** length
    if total <= 2 * size:
        words = list(product(symbols, repeat=length))
        return words if total <= size else [words[0], words[-1], *rng.sample(words[1:-1], size - 2)]
    pad = (symbols[0],) * (length - 1)
    sample = dict.fromkeys(((symbols[0],) * length, (symbols[-1],) * length))
    if 2 * b <= size:
        for c in symbols[1:]:
            sample[pad + (c,)] = None
            sample[(c,) + pad] = None
    while len(sample) < size:
        sample[tuple(rng.choice(symbols) for _ in range(length))] = None
    return list(sample)


def independent_checks(
    symbols: _Word, opt: WordSearchLimits, rng: Random, depth: int, dimension: int, mod: int,
    read: Callable[[_Word], _Vector], predict: Callable[[_Word], Sequence[int]],
    checks: Collection[_Word], can_probe: Callable[[], bool], log: Callable[[str], None],
    *, retries: int = 0, support: _Word = (),
) -> tuple[_Word | None, int]:
    """Check a fresh prefix/suffix grid. Return a witness and a rank lower bound."""
    if not opt.probes or depth >= opt.max_length or not can_probe():
        return None, 0
    if dimension == 0:
        log('zero model: probing longer runs and cycles')
        for w in _zero_probes(symbols, depth, opt):
            if not can_probe():
                break
            if w not in checks and any(read(w)):
                return w, 1

    # Each row is the concatenation of f(prefix + suffix) for all suffixes,
    # including every component of vector answers. Its rank cannot exceed
    # the dimension of any correct linear model. Check entries as well:
    # equal ranks need not imply equal functions.
    target = max(8, 2 * dimension + 1, 3 * len(symbols))
    size = min(3 * opt.probes, 2 * target if retries else target, isqrt(opt.max_cases))
    if size < 2:
        return None, 0
    length = min(opt.max_length, max(4, depth + 1) + retries)
    prefixes = _fragments(symbols, length // 2, size, rng)
    suffixes = _fragments(symbols, length - length // 2, size, rng)
    # With sparse scores, most random words can be rejected by a single
    # symbol. Mix in fragments made entirely of letters seen in successes.
    if support and size >= 4:
        half = size // 2
        prefixes = prefixes[:half] + _fragments(support, length // 2, half, rng)
        suffixes = suffixes[:half] + _fragments(support, length - length // 2, half, rng)
        prefixes = list(dict.fromkeys(prefixes))
        suffixes = list(dict.fromkeys(suffixes))
    span = RowSpan(mod)
    bad = None
    for prefix in prefixes:
        row: list[int] = []
        complete = True
        for suffix in suffixes:
            w = prefix + suffix
            if w in checks:
                complete = False
                continue
            if not can_probe():
                return bad, len(span.pivots)
            y = read(w)
            if bad is None and tuple(predict(w)) != y:
                bad = w
            row.extend(y)
        if complete:
            span.add(row)
    rank = len(span.pivots)
    log(f'Hankel check rows={span.size} suffixes={len(suffixes)} rank={rank} dimension={dimension}')
    return bad, rank


class WordValidation:
    """A resumable stream of validation words shared across active refinements."""

    def __init__(self, symbols: _Word, opt: WordSearchLimits, mod: int, rng: Random,
                 log: Callable[[str], None], tick: Callable[[], None]) -> None:
        self.symbols = symbols
        self.opt = opt
        self.mod = mod
        self.rng = rng
        self.log = log
        self.tick = tick
        self.depth = 0
        self.ambiguous = False
        self.alternative: WeightedAutomaton[Any] | None = None
        self.layers: Iterator[_Word] | None = None
        self.extra: Iterator[_Word] | None = None

    def challenges(self, machine: WeightedAutomaton[Any], observed: _Answers,
                   checks: _Answers, can_probe: Callable[[], bool]) -> Iterator[_Word]:
        # Resume the two streams after refinement, but recompute the
        # distinguishing word for each new hypothesis before optional probes.
        if self.layers is None:
            self.layers = self._layers(observed)
            self.extra = self._extra(observed, checks)
        assert self.extra is not None
        return chain(self.layers, self._distinguish(machine, observed, checks, can_probe), self.extra)

    def _layers(self, observed: _Answers) -> Iterator[_Word]:
        # Allow at most 384 short words at the default probe count, apart
        # from single letters. Deeper basis queries share the overall budget.
        opt, symbols = self.opt, self.symbols
        cap = min(opt.max_cases, max(64, 32*opt.probes))
        count = 1
        for n in range(1, opt.max_length+1):
            total = count*len(symbols)+1
            if n > 1 and total > cap:
                break
            yield from product(symbols, repeat=n)
            count = total
            self.depth = n
            self.log(f'exhaustive through length={n} cases={count}')

        # Only use answers actually obtained from the oracle. Fit independently
        # of the active table, reserving the last complete layer for validation.
        def score(word: _Word) -> int:
            return observed[word][0]

        for n in range(self.depth-1, 0, -1):
            self.tick()
            self.alternative = find_weighted_automaton(
                score, symbols, n, mod=self.mod, max_dimension=opt.max_dimension)
            if self.alternative is not None:
                self.log(f'exhaustive fit length={n} dimension={self.alternative.dimension}')
                break

    def _extra(self, observed: _Answers, checks: _Answers) -> Iterator[_Word]:
        # For a large alphabet even pairs may be too many to enumerate.
        # Try progressively longer mixed words with up to half the probes.
        opt, symbols = self.opt, self.symbols
        if self.depth == opt.max_length:
            return
        stop = min(opt.max_length, self.depth + max(1, opt.probes//2))
        periodic = (tuple(symbols[i % len(symbols)] for i in range(n))
                    for n in range(self.depth+1, stop+1))
        runs = ((c,)*(self.depth+1) for c in symbols[:max(1, opt.probes//4)])
        random_words = (tuple(self.rng.choice(symbols) for _ in range(self.rng.randint(self.depth+1, stop)))
                        for _ in range(opt.probes))
        tested = 0
        for w in chain(periodic, runs, random_words):
            if self.ambiguous or tested >= opt.probes:
                break
            if w not in observed and w not in checks:
                tested += 1
                yield w
        self.log(f'extra probes={tested}')

    def _distinguish(self, machine: WeightedAutomaton[Any], observed: _Answers,
                     checks: _Answers, can_probe: Callable[[], bool]) -> Iterator[_Word]:
        other = self.alternative
        if other is None:
            return
        self.tick()
        witness = machine.counterexample(other)
        if witness is None:
            self.log('active and exhaustive models are equivalent')
            return
        self.log(f'active/exhaustive counterexample length={len(witness)}')
        # The active candidate has passed every cached case. External
        # checks will be replayed by the learner before acceptance.
        if witness in observed:
            self.log('cached answer rejects the exhaustive fit')
            return
        if witness in checks:
            return
        if len(witness) <= self.opt.max_length and can_probe():
            yield witness
            return
        # A witness outside the budget is harmless if existing data
        # already rules out the other model.
        for samples in (observed, checks):
            for w, y in samples.items():
                self.tick()
                if other.evaluate(w) != y[0] or machine.evaluate(w) != y[0]:
                    return
        self.log('cannot resolve model disagreement within the search limits')
        self.ambiguous = True


def learn_active(query: Callable[[_Word], _Vector], symbols: _Word, mod: int,
                 opt: WordSearchLimits, checks: _Answers, rng: Random, log: Callable[[str], None],
                 tick: Callable[[], None], bound: int | None,
                 can_probe: Callable[[], bool],
                 validation_plan: WordValidation | None = None,
                 prior: Iterable[_Word] = ()) -> tuple[ActiveModel, int] | None:
    max_length, max_dimension, probes = opt.max_length, opt.max_dimension, opt.probes
    # Columns of the observation table are (suffix, output component).
    # Earlier interpolation trials may have already disproved a candidate.
    observed = {w: query(w) for w in prior}
    suffixes: list[_Word] = [()]
    width = len(query(()))

    def read(w: _Word) -> _Vector:
        if w not in observed:
            observed[w] = query(w)
        return observed[w]

    def sample(w: _Word) -> list[int]:
        return [x for tail in suffixes for x in read(w+tail)]

    # Reuse challenges after refinement. A failed prediction is never
    # treated as an independent validation sample in a later round.
    challenges = iter(word_challenges(symbols, max_length, probes, rng))
    grids = 0
    while True:
        tick()
        span = RowSpan(mod)
        basis: list[_Word] = []
        todo: list[_Word] = [()]
        coords: dict[_Word, list[int]] = {}
        for prefix in todo:
            row = sample(prefix)
            solved = span.solve(row)
            if solved is None:
                if len(basis) >= max_dimension:
                    log(f'Hankel rank exceeds {max_dimension}')
                    return None
                span.add(row)
                solved = [0]*len(basis)+[1]
                basis.append(prefix)
                todo.extend(prefix+(c,) for c in symbols)
            coords[prefix] = solved
        d = len(basis)
        log(f'active dimension={d} suffixes={len(suffixes)} queries={len(observed)}')

        def padded(w: _Word) -> list[int]:
            v = coords[w]
            return v+[0]*(d-len(v))

        matrices = {c: [padded(p+(c,)) for p in basis] for c in symbols}
        outputs = [tuple(read(p)[i] for p in basis) for i in range(width)]
        machine = WeightedAutomaton(padded(()), matrices, outputs[0], mod)
        candidate = ActiveModel(machine, outputs)

        def mismatch(w: _Word, expected: _Vector) -> bool:
            tick()
            return tuple(candidate.evaluate(w)) != expected

        bad = next((w for w, y in observed.items() if mismatch(w, y)), None)
        validation = 0
        if bound is not None and d > bound:
            log('Hankel rank exceeds dimension_bound')
            return None
        # Once the trusted bound is reached, the spanning table is
        # sufficient. Still replay all observed and external answers.
        if bad is None and d != bound:
            # Hold out the next short layer. Longer challenges are
            # optional and must not discard a fit at the case limit.
            holdout = max(2, 1+max(map(len, todo))+max(map(len, suffixes)))
            if validation_plan is not None:
                challenges = validation_plan.challenges(machine, observed, checks, can_probe)
            for w in challenges:
                if not probes and len(w) > holdout:
                    break
                if w in observed:
                    continue
                if validation_plan is None and w in checks:
                    continue
                if not can_probe():
                    if not validation:
                        log('no budget for active holdout')
                        return None
                    log('stopped optional probes at budget limit')
                    break
                validation += 1
                if mismatch(w, read(w)):
                    bad = w
                    break
            if validation_plan is not None and validation_plan.ambiguous:
                return None
        if bad is None:
            bad = next((w for w, y in checks.items() if mismatch(w, y)), None)
            if bad is not None and (len(bad) > max_length or read(bad) != checks[bad]):
                log('external check mismatch')
                return None
        if bad is None and d != bound and probes:
            # After a counterexample the entire block is training data.
            # Require a fresh check before trusting the refined hypothesis.
            if grids >= probes:
                log('Hankel checks exhausted during refinement')
                return None
            before = len(observed)
            if validation_plan is not None:
                depth = validation_plan.depth
            else:
                # Skip the short words already exhausted by word_challenges.
                depth = 1
                if len(symbols) > 1:
                    while depth < max_length and len(symbols) ** (depth + 1) <= 64:
                        depth += 1
            support = ()
            if grids:
                used = {c for w, y in observed.items() if any(y) for c in w}
                if 1 < len(used) < len(symbols):
                    support = tuple(c for c in symbols if c in used)
            bad, rank = independent_checks(symbols, opt, rng, depth, d, mod, read, candidate.evaluate,
                                            checks, can_probe, log, retries=grids, support=support)
            if grids and not validation and len(observed) == before:
                log('no fresh Hankel checks left after refinement')
                return None
            grids += 1
            validation += len(observed) - before
            if rank > max_dimension or (bound is not None and rank > bound):
                log('Hankel check exceeds the dimension limit')
                return None
        if bad is None:
            if not d and d != bound:
                log('no nonzero answer observed; supply a nonzero check if possible')
            return candidate, validation
        # A counterexample witnesses a missing column. Pick one that
        # actually separates a row from its current coordinates.
        log(f'counterexample length={len(bad)}')
        previous = len(suffixes)
        for k in range(1, len(bad)+1):
            tail = bad[-k:]
            if tail in suffixes:
                continue
            if any(len(p)+k > max_length for p in todo):
                break
            rows = [read(p+tail) for p in basis]
            if any(any(sum(x*row[j] for x, row in zip(coords[p], rows)) % mod != y
                       for j, y in enumerate(read(p+tail))) for p in todo):
                suffixes.append(tail)
                break
        else:
            log('no separating suffix found')
            return None
        if len(suffixes) == previous:
            log('separating suffix exceeds length budget')
            return None
