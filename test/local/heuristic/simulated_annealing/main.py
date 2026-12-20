from __future__ import annotations

from dataclasses import dataclass

import config
from cplib.heuristic import Annealer, AnnealingRng, Neighborhood, XorShift
from scenario import Case


@dataclass(slots=True)
class Flip:
    vertices: tuple[int, ...]
    adj: list[list[tuple[int, int]]]
    delta: int = 0

    def apply(self, state: list[int]) -> None:
        self.delta = 0
        for u in self.vertices:
            # For two flips, the second sees the first. Their shared edge cancels.
            for v, weight in self.adj[u]:
                self.delta += weight if state[u] == state[v] else -weight
            state[u] ^= 1

    def revert(self, state: list[int]) -> None:
        for u in reversed(self.vertices):
            state[u] ^= 1

    def score_delta(self) -> float:
        return self.delta


def solve_case(case: Case) -> list[int]:
    n = case.vertex_count
    rng = XorShift(n + len(case.edges))
    initial = [rng.randrange(2) for _ in range(n)]
    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    score = 0
    for u, v, weight in case.edges:
        adj[u].append((v, weight))
        adj[v].append((u, weight))
        if initial[u] != initial[v]:
            score += weight

    def generate_move(state: list[int], rng: AnnealingRng) -> Flip:
        i = rng.randrange(n)
        if n >= 2 and rng.random() < 0.2:
            j = rng.randrange(n - 1)
            return Flip((i, j + (j >= i)), adj)
        return Flip((i,), adj)

    annealer = Annealer(config.START_TEMP, config.END_TEMP, rng=rng)
    result = annealer.run_moves(
        Neighborhood(initial, score),
        generate_move,
        iterations=max(1, config.ITERATIONS_PER_VERTEX * n),
        copy_state=lambda state: state.copy(),
    )
    return result.best_state


def solve(inp: str) -> str:
    tokens = list(map(int, inp.split()))
    position = 0
    vertex_count = tokens[position]
    position += 1
    edge_count = tokens[position]
    position += 1
    edges: list[tuple[int, int, int]] = []
    for _ in range(edge_count):
        u = tokens[position] - 1
        v = tokens[position + 1] - 1
        weight = tokens[position + 2]
        position += 3
        edges.append((u, v, weight))
    case = Case(vertex_count=vertex_count, edges=tuple(edges))
    answer = solve_case(case)
    return ' '.join(map(str, answer)) + '\n'


if __name__ == '__main__':
    import sys

    sys.stdout.write(solve(sys.stdin.read()))
