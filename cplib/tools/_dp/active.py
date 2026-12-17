"""Counterexample-guided recovery of scalar and vector-valued word functions."""

from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from itertools import product
from random import Random
from typing import Any

from cplib.mathematics._row_span import RowSpan
from cplib.mathematics.weighted_automaton import WeightedAutomaton

_Word = tuple[Any, ...]
_Vector = tuple[int, ...]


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


def learn_active(query: Callable[[_Word], _Vector], symbols: _Word, mod: int,
                 max_length: int, max_dimension: int, probes: int,
                 checks: dict[_Word, _Vector], rng: Random, log: Callable[[str], None],
                 tick: Callable[[], None], bound: int | None,
                 can_probe: Callable[[], bool]) -> tuple[ActiveModel, int] | None:
    # Columns of the observation table are (suffix, output component).
    observed: dict[_Word, _Vector] = {}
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
            for w in challenges:
                if not probes and len(w) > holdout:
                    break
                if w in observed or w in checks:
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
        if bad is None:
            bad = next((w for w, y in checks.items() if mismatch(w, y)), None)
            if bad is None:
                return candidate, validation
            if len(bad) > max_length or read(bad) != checks[bad]:
                log('external check mismatch')
                return None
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
