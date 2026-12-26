"""Enumerate a stationary transition graph or a deterministic trajectory."""

from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from operator import index
from typing import Any, Literal

from cplib.mathematics.guessing import AffineCycle, find_affine_cycle
from cplib.mathematics.weighted_automaton import WeightedAutomaton


@dataclass
class _StateGraph:
    edges: list[dict[int, int]]
    final: list[tuple[int, ...]]
    mod: int

    def terms(self) -> Iterator[tuple[int, ...]]:
        n = len(self.edges)
        row = [1]+[0]*(n-1)
        columns = tuple(zip(*self.final))
        while True:
            yield tuple(sum(x * y for x, y in zip(row, col)) % self.mod for col in columns)
            nxt = [0]*n
            for x, edges in zip(row, self.edges):
                if x:
                    for j, weight in edges.items():
                        nxt[j] += x*weight
            row = [x % self.mod for x in nxt]

    def machine(self, component: int) -> WeightedAutomaton[int]:
        n = len(self.edges)
        matrix = [[edges.get(j, 0) for j in range(n)] for edges in self.edges]
        return WeightedAutomaton([1]+[0]*(n-1), {0: matrix}, [y[component] for y in self.final], self.mod)


def state_graph(transitions: Callable[[Any], Iterable[Any]], initial: Any,
                 accept: Callable[[Any], tuple[int, ...]], canonicalize: Callable[[Any], Any] | None,
                 limit: int, mod: int, tick: Callable[[], None],
                 horizon: int | None) -> _StateGraph | None:
    start = initial if canonicalize is None else canonicalize(initial)
    ids = {start: 0}
    queue = [(start, 0)]
    graph = _StateGraph([], [], mod)
    for state, depth in queue:
        tick()
        graph.final.append(accept(state))
        edges: dict[int, int] = {}
        # BFS discovers each state at its earliest possible step. A
        # state first reached on the final step needs no outgoing edges.
        if depth == horizon:
            graph.edges.append(edges)
            continue
        for target in transitions(state):
            tick()
            if canonicalize is not None:
                target = canonicalize(target)
            if target not in ids:
                if len(ids) >= limit:
                    return None
                ids[target] = len(queue)
                queue.append((target, depth+1))
            j = ids[target]
            edges[j] = (edges.get(j, 0)+1) % mod
        graph.edges.append(edges)
    return graph


@dataclass
class StateFit:
    table: list[int]
    mod: int
    matrix: WeightedAutomaton[int] | None = None
    status: Literal['PROVEN'] = 'PROVEN'

    def evaluate(self, n: int) -> int:
        if n < 0:
            raise ValueError('negative step')
        if self.matrix is not None:
            return self.matrix.evaluate_repeated((0,), n)
        if n >= len(self.table):
            raise ValueError('step exceeds the requested horizon')
        return self.table[n]

    def validate(self, checks: Iterable[tuple[int, int]]) -> bool:
        return all(self.evaluate(n) == y % self.mod for n, y in checks)

    def report(self) -> str:
        return 'finite transition matrix' if self.matrix else f'direct DP through {len(self.table)-1}'

    @property
    def expression(self) -> tuple[str, str]:
        m = self.matrix
        if m is None:
            return '', f'{self.table!r}[n]'
        return ('from cplib.mathematics import WeightedAutomaton\n',
                f'WeightedAutomaton({m.initial!r}, {m.matrices!r}, {m.final!r}, {m.mod}).evaluate_repeated((0,), n)')

    def source(self, minimal: bool = False) -> str:
        m = self.matrix
        if m is None:
            return f'table = {self.table!r}\nprint(table[int(input())])\n'
        if minimal:
            return f'''mod = {m.mod}
state = {m.initial!r}
power = {m.matrices[0]!r}
final = {m.final!r}
n = int(input())
while n > 0:
    cols = list(zip(*power))
    if n & 1:
        state = [sum(x * y for x, y in zip(state, col)) % mod for col in cols]
    n >>= 1
    if n:
        power = [[sum(x * y for x, y in zip(row, col)) % mod for col in cols] for row in power]
print(sum(x * y for x, y in zip(state, final)) % mod)
'''
        setup, expr = self.expression
        return setup + f'n = int(input())\nprint({expr})\n'


@dataclass
class CycleFit:
    states: list[tuple[int, ...]]
    cycle: AffineCycle
    status: Literal['PROVEN'] = 'PROVEN'

    def evaluate(self, n: int) -> list[int]:
        i, gain = self.cycle.reduce(n)
        return [x + gain for x in self.states[i]]

    def validate(self, checks: Iterable[tuple[int, Iterable[int]]]) -> bool:
        return all(self.evaluate(n) == list(y) for n, y in checks)

    def report(self) -> str:
        return repr(self.cycle)

    def source(self, minimal: bool = False) -> str:
        if minimal:
            return f'''states = {self.states!r}
start, period, gain = {tuple(self.cycle)!r}
n = int(input())
cycles = 0
if n >= start:
    cycles, offset = divmod(n - start, period)
    n = start + offset
print(*(x + cycles * gain for x in states[n]))
'''
        return ('from cplib.mathematics import AffineCycle\n'
                f'states = {self.states!r}\ni, gain = {self.cycle!r}.reduce(int(input()))\n'
                'print(*(x + gain for x in states[i]))\n')


def simulate_vectors(step: Callable[[tuple[int, ...]], Iterable[int]], initial: Iterable[int], affine: bool,
              limit: int, tick: Callable[[], None]) -> CycleFit | None:
    states: list[tuple[int, ...]] = []

    def trajectory() -> Iterator[tuple[int, ...]]:
        state = tuple(map(index, initial))
        if not state:
            raise ValueError('simulation needs a nonempty integer vector')
        for i in range(limit+1):
            tick()
            states.append(state)
            # A fixed zero coordinate forbids a nonzero common shift.
            yield state if affine else (0,)+state
            if i < limit:
                state = tuple(map(index, step(state)))

    cycle = find_affine_cycle(trajectory())
    return None if cycle is None else CycleFit(states[:-1], cycle)
