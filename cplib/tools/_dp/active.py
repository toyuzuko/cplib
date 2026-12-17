"""Counterexample-guided recovery of scalar and vector-valued word functions."""

from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from itertools import chain, product
from random import Random
from typing import Any

from cplib.mathematics._row_span import RowSpan
from cplib.mathematics.weighted_automaton import WeightedAutomaton, find_weighted_automaton
from cplib.tools._dp.trials import WordSearchLimits

_Word = tuple[Any, ...]
_Vector = tuple[int, ...]
_Answers = dict[_Word, _Vector]


@dataclass
class ActiveModel:
    machine: WeightedAutomaton[Any]
    outputs: list[_Vector]

    def output(self, state: Sequence[int]) -> list[int]:
        return [sum(x*y for x, y in zip(state, col)) % self.machine.mod for col in self.outputs]

    def evaluate(self, word: Iterable[Any]) -> list[int]:
        state: Sequence[int] = self.machine.initial
        for c in word:
            state = self.machine.step(state, c)
        return self.output(state)


def _challenges(symbols: _Word, length: int, probes: int, rng: Random) -> Iterable[_Word]:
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
    challenges = iter(_challenges(symbols, max_length, probes, rng))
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
        if bad is None:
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
