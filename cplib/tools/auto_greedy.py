"""Eliminate greedy rules by comparison with exact small solutions."""

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import islice
from operator import index
from typing import Any, Generic, TypeVar, cast, overload

from cplib.datastructure.queue import KeyedPriorityQueue
from cplib.tools._search import SearchDeadline, SearchRun, SearchStatus, search_report

_T = TypeVar('_T')
_A = TypeVar('_A')
_Rule = Callable[[Sequence[_T]], int]


@dataclass(frozen=True)
class GreedyPriority(Generic[_T]):
    """A candidate priority shared by all decisions in a simulation.

    Choose the smallest key by default or the largest with reverse=True.
    Ties favor the first available action.

    Space Complexity:
        O(1) besides the key function.
    """

    key: Callable[[_T], Any]
    reverse: bool = False

    @overload
    def choose(self, actions: Iterable[_T]) -> _T: ...

    @overload
    def choose(self, actions: Iterable[_A], *, features: Callable[[_A], _T]) -> _A: ...

    def choose(self, actions: Iterable[_A], *, features: Callable[[_A], _T] | None = None) -> _A:
        """Choose an action by recomputing priorities in the current state.

        By default actions have the same form as the training items. To
        choose among other objects, map each to such an item with features.
        An empty iterable raises ValueError.

        Time Complexity:
            O(k) key evaluations for k actions.
        """
        pick = max if self.reverse else min
        if features is None:
            return pick(actions, key=cast(Callable[[_A], Any], self.key))
        return pick(actions, key=lambda a: self.key(features(a)))

    def queue(self, items: Iterable[_T] = ()) -> KeyedPriorityQueue[_T]:
        """Build a stable priority queue that snapshots keys on insertion.

        Time Complexity:
            O(n) key evaluations and comparisons for n initial items.
        """
        return KeyedPriorityQueue(items, key=self.key, ascending=not self.reverse)


@dataclass(frozen=True)
class GreedyResult(Generic[_T]):
    """Surviving rules and the first counterexample for each rejected rule.

    A unique generated rule exposes its reusable priority. For a custom
    rule or an unresolved search, priority is None.

    Space Complexity:
        O(k m) for k rules and maximum counterexample length m.
    """

    status: SearchStatus
    candidates: tuple[str, ...]
    counterexamples: dict[str, tuple[_T, ...]]
    fit: _Rule[_T] | None
    tested: int
    elapsed: float
    oracle_calls: int
    timed_out: bool
    history: tuple[str, ...]
    priority: GreedyPriority[_T] | None = None

    @property
    def method(self) -> str | None:
        """Return the unique surviving rule, if any."""
        return self.candidates[0] if self.fit is not None else None

    def report(self) -> str:
        """Show evidence and the remaining proof obligation."""
        detail = (f'candidates={self.candidates} tested={self.tested} rejected={self.counterexamples}\n'
                  'Prove the rule separately, e.g. by an exchange argument.')
        return search_report(self.status, self.method, self.elapsed, self.oracle_calls, self.history, detail)

    def validate(self, checks: Iterable[tuple[Sequence[_T], int]]) -> bool:
        """Check fresh cases without resuming the search."""
        if self.fit is None:
            raise ValueError(self.report())
        return all(index(self.fit(items)) == index(y) for items, y in checks)

    def evaluate(self, items: Sequence[_T]) -> int:
        """Apply the unique survivor. Ambiguity or failure raises ValueError."""
        if self.fit is None:
            raise ValueError(self.report())
        return self.fit(items)


def auto_greedy(
    naive: _Rule[_T], cases: Iterable[Sequence[_T]], *,
    score: _Rule[_T] | None = None,
    simulate: Callable[[Sequence[_T], GreedyPriority[_T]], int] | None = None,
    keys: Mapping[str, Callable[[_T], Any]] | None = None,
    rules: Mapping[str, _Rule[_T]] | None = None, checks: Iterable[tuple[Sequence[_T], int]] = (),
    max_cases: int = 512, max_size: int = 7, time_limit: float = 10.0, verbose: bool = False,
) -> GreedyResult[_T]:
    """Search stable orders, repeated greedy choices and named candidate solvers.

    Give an exact small oracle and one or more of score, simulate and rules.
    For score, sort the items once. For simulate(items, priority), supply
    the available actions, state updates and stopping condition. Use
    priority.choose for fresh decisions or priority.queue for incremental
    insertions and removals. Each simulation must terminate for every rule.

    Both modes try both directions for each key. Default keys use integers
    or the coordinates, sums and differences of integer tuples. Checks
    outside training can give VALIDATED. A separate proof is still required.

    Time Complexity:
        At most max_cases oracle calls plus one evaluation per surviving rule per case.
        Sorting takes O(n log(n+1)) comparisons. Simulation cost depends on the callback.

    Examples:
        >>> r = auto_greedy(min, [(2, 1), (1, 2)], score=lambda a: a[0])
        >>> r.method, r.evaluate([8, 5, 9])
        ('value asc', 5)
        >>> def merge(items, priority):
        ...     q = priority.queue(items)
        ...     cost = 0
        ...     while len(q) > 1:
        ...         size = q.pop() + q.pop()
        ...         cost += size
        ...         q.push(size)
        ...     return cost
        >>> r = auto_greedy(lambda a: 2*sum(a)-max(a), [(1, 2, 4)], simulate=merge)
        >>> r.method, r.evaluate([1, 2, 4, 8])
        ('value min', 25)
    """

    def candidate_keys(item: Any) -> dict[str, Callable[[Any], int]]:
        if isinstance(item, int):
            return {'value': index}
        keys: dict[str, Callable[[Any], int]] = {}
        for i in range(len(item)):
            keys[f'x[{i}]'] = lambda x, i=i: x[i]
            for j in range(i):
                keys[f'x[{j}]+x[{i}]'] = lambda x, i=i, j=j: x[j] + x[i]
                keys[f'x[{j}]-x[{i}]'] = lambda x, i=i, j=j: x[j] - x[i]
        return keys

    if max_cases < 1 or max_size < 0:
        raise ValueError('invalid case limits')
    run = SearchRun(time_limit, verbose)
    training: list[tuple[_T, ...]] = []
    for case in islice(cases, max_cases):
        if len(case) > max_size:
            raise ValueError('case exceeds max_size')
        training.append(tuple(case))
    if not training:
        raise ValueError('need nonempty training data within max_size')
    active: dict[str, _Rule[_T]] = dict(rules or {})
    priorities: dict[str, GreedyPriority[_T]] = {}

    def register(label: str, priority: GreedyPriority[_T], rule: _Rule[_T]) -> None:
        if label in active:
            raise ValueError(f'duplicate candidate {label}')
        active[label] = rule
        priorities[label] = priority

    if score is not None or simulate is not None:
        if keys is None:
            sample = next((case[0] for case in training if case), None)
            if sample is None:
                raise ValueError('need a nonempty case to infer keys')
            keys = candidate_keys(sample)
        for name, key in keys.items():
            for reverse in (False, True):
                priority = GreedyPriority(key, reverse)
                if score is not None:
                    register(name + (' desc' if reverse else ' asc'), priority,
                             lambda a, p=priority: score(sorted(a, key=p.key, reverse=p.reverse)))
                if simulate is not None:
                    register(name + (' max' if reverse else ' min'), priority,
                             lambda a, p=priority: simulate(a, p))
    elif keys is not None:
        raise ValueError('keys require score or simulate')
    if not active:
        raise ValueError('supply score, simulate or rules')
    rejected: dict[str, tuple[_T, ...]] = {}

    def test(case: tuple[_T, ...], expected: int) -> None:
        for name, rule in list(active.items()):
            run.tick()
            if index(rule(case)) != expected:
                rejected[name] = case
                del active[name]

    tested = 0
    external = False
    run.log(f'training cases={len(training)} candidates={len(active)}')
    try:
        for case in training:
            if not active:
                break
            run.tick()
            expected = index(naive(case))
            run.calls += 1
            test(case, expected)
            tested += 1
        for items, expected in checks:
            if not active:
                break
            case = tuple(items)
            test(case, index(expected))
            external |= case not in training
            tested += 1
        run.tick()
    except SearchDeadline:
        run.log('time limit reached before completing validation')
        return GreedyResult('FAILED', tuple(active), rejected, None, tested, run.elapsed(),
                            run.calls, True, tuple(run.history))
    fit = next(iter(active.values())) if len(active) == 1 else None
    status: SearchStatus
    if fit is not None:
        status = 'VALIDATED' if external else 'CONJECTURED'
    else:
        status = 'AMBIGUOUS' if active else 'FAILED'
    run.log(f'surviving rules={tuple(active)}')
    return GreedyResult(status, tuple(active), rejected, fit, tested, run.elapsed(),
                        run.calls, False, tuple(run.history),
                        priorities.get(next(iter(active))) if fit is not None else None)
