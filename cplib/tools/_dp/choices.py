"""Optimize a path through ordered positions with learned word constraints."""

from collections.abc import Callable, Iterable, Mapping, Sequence
from operator import index
from typing import Any

from cplib.mathematics.structured_automaton import MaxPlusAutomaton


class ChoiceOracle:
    """Query the legality of a plan using an additive optimization oracle."""

    def __init__(
        self, solve: Callable[[list[list[int]]], int | None], symbols: tuple[Any, ...],
        scores: tuple[int, int], minimize: bool, checks: Iterable[tuple[Any, Any]],
    ) -> None:
        low, high = map(index, scores)
        if low >= high:
            raise ValueError('choice_scores requires low < high')
        self.low, self.high = low, high
        self.solve = solve
        self.symbols = symbols
        self.good, self.other = (low, high) if minimize else (high, low)
        # Keep the tables for retries, but count a table as external only
        # while the learner has never sent it to the optimization oracle.
        self.checks: list[tuple[tuple[Mapping[Any, int] | Sequence[int], ...], int | None]] = []
        self.external: set[tuple[tuple[int | None, ...], ...]] = set()
        for rows, y in checks:
            table: tuple[Mapping[Any, int] | Sequence[int], ...] = tuple(rows)
            self.checks.append((table, y))
            self.external.add(tuple(
                tuple(row.get(c) for c in symbols) if isinstance(row, Mapping) else tuple(row)
                for row in table
            ))

    def __call__(self, plan: Iterable[Any]) -> int | None:
        rows = [[self.good if c == a else self.other for a in self.symbols] for c in plan]
        if self.external:
            self.external.discard(tuple(map(tuple, rows)))
        n = len(rows)
        answer = self.solve(rows)
        if answer is None:
            return None
        value = index(answer)
        if not self.low*n <= value <= self.high*n or (value-self.low*n) % (self.high-self.low):
            raise ValueError('expected the sum of one choice score per row')
        # Only the proposed plan can attain the preferred score in every row.
        return 0 if value == self.good*n else None


def choice_steps(steps: Mapping[Any, int] | None) -> dict[Any, int] | None:
    if steps is None:
        return None
    jumps = {a: index(d) for a, d in steps.items()}
    if any(d < 1 for d in jumps.values()):
        raise ValueError('steps must be positive')
    return jumps


def choice_edges(machine: MaxPlusAutomaton[Any]) -> dict[Any, list[tuple[int, int, int]]]:
    return {
        c: [(i, j, w) for i, row in enumerate(mat) for j, w in enumerate(row) if w is not None]
        for c, mat in machine.matrices.items()
    }


def choice_optimum(
    machine: MaxPlusAutomaton[Any], minimize: bool,
    rows: Iterable[Mapping[Any, int] | Sequence[int]], steps: Mapping[Any, int] | None,
    restore: bool = False,
) -> int | tuple[int, list[Any]] | None:
    # The min-plus learner already negated its initial, transition and final
    # weights. Negate the external costs too, then undo the sign exactly once.
    sign = -1 if minimize else 1
    jumps = choice_steps(steps)
    width = 1 if jumps is None else max(jumps.values(), default=1)
    initial = list(machine.initial)
    edges = choice_edges(machine)
    trace: list[list[tuple[int, Any, int] | None]] = []
    history = [initial]
    pos = 0
    for pos, row in enumerate(rows, 1):
        options: Iterable[tuple[Any, int]]
        if isinstance(row, Mapping):
            options = row.items()
        else:
            options = zip(edges, row, strict=True)
        nxt: list[int | None] = [None]*len(initial)
        if restore:
            trace.append([None]*len(initial))
        for action, score in options:
            if action not in edges:
                raise ValueError(f'unknown action {action!r}')
            if jumps is not None and action not in jumps:
                raise ValueError(f'missing step for {action!r}')
            distance = 1 if jumps is None else jumps[action]
            extra = sign*index(score)
            if distance > pos:
                continue
            prev = history[(pos-distance) % width]
            for i, j, weight in edges[action]:
                x = prev[i]
                if x is None:
                    continue
                candidate = x+weight+extra
                old = nxt[j]
                if old is None or candidate > old:
                    nxt[j] = candidate
                    if restore:
                        trace[-1][j] = i, action, distance
        # Wait until the row is complete before overwriting pos - width.
        if pos < width:
            history.append(nxt)
        else:
            history[pos % width] = nxt
    last = history[pos % width]
    best = max(((x+y, j) for j, (x, y) in enumerate(zip(last, machine.final))
                if x is not None and y is not None), default=None)
    if best is None:
        return None
    value, j = best
    if not restore:
        return sign*value
    plan: list[Any] = []
    while pos:
        link = trace[pos-1][j]
        assert link is not None
        j, action, distance = link
        plan.append(action)
        pos -= distance
    plan.reverse()
    return sign*value, plan
