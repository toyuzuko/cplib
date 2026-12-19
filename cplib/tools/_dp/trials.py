"""Search schedules and validation words for finite alphabets and trees."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass, replace
from itertools import islice, product
from math import isqrt
from random import Random
from typing import Any, Protocol

from cplib.mathematics._tree_input import tree_case_counts

_Word = tuple[Any, ...]


class WordSearchLimits(Protocol):
    """Resolved bounds shared by the trial scheduler and the active learner."""

    @property
    def max_length(self) -> int: ...

    @property
    def max_nodes(self) -> int: ...

    @property
    def max_cases(self) -> int: ...

    @property
    def max_dimension(self) -> int: ...

    @property
    def max_degree(self) -> int: ...

    @property
    def max_weight_degree(self) -> int: ...

    @property
    def probes(self) -> int: ...


@dataclass(frozen=True)
class Trial:
    method: str
    length: int
    degree: int
    count: int
    nodes: tuple[int, ...] = ()
    probe_weights: tuple[int, ...] = ()

    def covers(self, word: _Word, grid: set[Any]) -> bool:
        if self.method == 'tree':
            return len(word) <= 2*self.length+1
        return len(word) <= self.length and (not grid or all(x in grid for x in word))


def trial_schedule(methods: tuple[str, ...], alphabet: _Word, ops: _Word,
                   opt: WordSearchLimits) -> list[Trial]:
    trials: list[Trial] = []
    for method in methods:
        if method == 'tree':
            for n, total in tree_case_counts(len(alphabet), len(ops), opt.max_nodes, opt.max_cases):
                if n >= 2:
                    trials.append(Trial(method, n, 0, total))
            continue
        degree_limit = min(opt.max_degree, len(alphabet)-1) if method == 'weights' else 0
        if method == 'fps':
            degree_limit = opt.max_degree
        for degree in range(degree_limit+1):
            b = degree+1 if method == 'weights' else len(alphabet)
            total = 1
            for length in range(1, opt.max_length+1):
                total = total*b + 1
                if total > opt.max_cases:
                    break
                if length >= 2:
                    trials.append(Trial(method, length, degree, total))
    return sorted(trials, key=lambda t: (t.count, t.length, t.degree))


def validation_words(
    trial: Trial, alphabet: _Word, ops: _Word, opt: WordSearchLimits, rng: Random,
) -> Iterator[_Word]:
    if trial.method == 'weighted_fps':
        # Give unseen weights priority, even at the maximum word length.
        outside = trial.probe_weights
        for w in outside:
            for c in alphabet:
                yield ((c, w),)
                yield ((c, w), (c, w))
                yield ((alphabet[0], trial.nodes[0]), (c, w))
        values = trial.nodes + outside
        for _ in range(opt.probes):
            yield tuple((rng.choice(alphabet), rng.choice(values))
                        for _ in range(min(opt.max_length, trial.length+1)))
        return
    if trial.method == 'weights':
        # A low-degree interpolant always agrees at the nodes themselves.
        for x in alphabet[trial.degree+1:trial.degree+1+max(1, opt.probes//4)]:
            yield (x,)
            yield (alphabet[0], x)
    if trial.method == 'tree':
        n = trial.length + 1
        if n > opt.max_nodes:
            return
        x, op = alphabet[0], ops[0]
        yield (x,)*(n+1) + (op,)*n
        yield (x,) + (x, op)*n
        for _ in range(opt.probes):
            forest: list[_Word] = [(rng.choice(alphabet),) for _ in range(n+1)]
            while len(forest) > 1:
                i = rng.randrange(len(forest)-1)
                forest[i:i+2] = [forest[i]+forest[i+1]+(rng.choice(ops),)]
            yield forest[0]
        return
    # Keep probes near the fitted length. A single much longer call to
    # an exponential oracle could exhaust the entire soft time budget.
    for length in range(trial.length+1, min(opt.max_length, trial.length+2)+1):
        for x in alphabet[:max(2, opt.probes//3)]:
            yield (x,)*length
        if len(alphabet) == 1:
            continue
        for a, b in ((alphabet[0], alphabet[-1]), (alphabet[-1], alphabet[0])):
            yield ((a, b)*length)[:length]
            yield (a,)*(length//2) + (b,)*(length-length//2)
        for _ in range(opt.probes//2):
            yield tuple(rng.choice(alphabet) for _ in range(length))


def weighted_trials(
    alphabet: _Word, weights: Iterable[int] | None, checks: list[tuple[_Word, Any]],
    opt: WordSearchLimits, prime: int, automatic: bool,
) -> tuple[list[Trial], tuple[int, ...]]:
    # A large range need not be materialized. Even length two already
    # costs more than max_cases beyond this finite alphabet size.
    if weights is None:
        weights = range(min(prime, opt.max_weight_degree+3))
    cap = max(opt.max_weight_degree+1+max(1, opt.probes//4),
              isqrt(opt.max_cases)//len(alphabet))
    xs = tuple(islice(weights, cap+1))
    if not xs or any(type(x) is not int for x in xs):
        raise ValueError('expected integer weights')
    labels = set(alphabet)
    for word, _ in checks:
        for c, w in word:
            if c not in labels or type(w) is not int:
                raise ValueError('invalid weighted check')
    complete = len(xs) <= cap and all(w in xs for word, _ in checks for _, w in word)
    nodes = xs[:cap]
    if len({x % prime for x in nodes}) != len(nodes):
        raise ValueError('expected distinct weights modulo the prime')
    agenda: list[Trial] = []
    for size in range(1, min(len(nodes), opt.max_weight_degree+1)+1):
        if (size*len(alphabet))**2 > opt.max_cases:
            break
        if automatic and complete and size == len(xs):
            break
        grid = tuple(product(alphabet, nodes[:size]))
        for trial in trial_schedule(('fps',), grid, (), opt):
            agenda.append(replace(trial, method='weighted_fps', nodes=nodes[:size],
                                  probe_weights=nodes[size:]))
    if automatic and complete and (len(xs)*len(alphabet))**2 <= opt.max_cases:
        agenda.extend(trial_schedule(('fps',), tuple(product(alphabet, xs)), (), opt))
    return sorted(agenda, key=lambda t: (t.count, t.length, t.degree)), nodes
