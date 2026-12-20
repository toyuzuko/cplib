"""Max-Cut variants. Iterations count local proposals, excluding construction."""

from __future__ import annotations

from collections.abc import Iterator

import config
from cplib.heuristic import (
    Annealer, AnnealingResult, AnnealingRng, BeamSearch, MultiStart, Neighborhood,
    NeighborhoodSelector, SearchStats, TimeManager, XorShift, hybrid_search,
)
from main import Flip
from scenario import Case


def beam_cut(
    case: Case,
    adj: list[list[tuple[int, int]]],
    initial: list[int],
    width: int,
    timer: TimeManager | None,
) -> Neighborhood[list[int]]:
    """Assign heavy vertices first, keeping the random suffix on timeout."""
    order = sorted((v for v, edges in enumerate(adj) if edges),
                   key=lambda v: -sum(w for _, w in adj[v]))
    earlier: list[list[tuple[int, int]]] = []
    seen: set[int] = set()
    for u in order:
        earlier.append([(1 << v, w) for v, w in adj[u] if v in seen])
        seen.add(u)

    # A candidate stores prefix length, the set of ones, and the cut so far.
    def expand(node: tuple[int, int, int]) -> Iterator[tuple[int, int, int]]:
        depth, mask, score = node
        zero = one = 0
        for bit, weight in earlier[depth]:
            if mask & bit:
                zero += weight
            else:
                one += weight
        yield depth + 1, mask, score + zero
        if depth:  # Complementing the whole cut preserves its score.
            yield depth + 1, mask | (1 << order[depth]), score + one

    beam = BeamSearch[tuple[int, int, int]](expand, lambda node: node[2], width)
    result = beam.search([(0, 0, 0)], len(order), timer=timer, return_last=True)
    length, mask, _ = result.best_state
    for u in order[:length]:
        initial[u] = (mask >> u) & 1
    score = sum(w for u, v, w in case.edges if initial[u] != initial[v])
    return Neighborhood(initial, score)


def solve(
    case: Case,
    variant: str,
    seed: int,
    iterations: int | None,
    timer: TimeManager | None,
    stats: SearchStats,
    *,
    beam_width: int = 4,
    construction_ratio: float = 0.3,
    start_temp: float = config.START_TEMP,
    end_temp: float = config.END_TEMP,
    pair_weight: float = 1,
) -> list[int]:
    """Use the same random bits and local moves for fixed and hybrid runs."""
    if variant not in ('fixed', 'adaptive', 'multi', 'beam', 'hybrid'):
        raise ValueError(f'unknown variant: {variant}')
    n = case.vertex_count
    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for u, v, weight in case.edges:
        adj[u].append((v, weight))
        adj[v].append((u, weight))

    def single(state: list[int], rng: AnnealingRng) -> Flip:
        return Flip((rng.randrange(n),), adj)

    def pair(state: list[int], rng: AnnealingRng) -> Flip:
        i = rng.randrange(n)
        j = rng.randrange(n - 1)
        return Flip((i, j + (j >= i)), adj)

    def run(start_seed: int, limit: int | None, phase: TimeManager | None) -> AnnealingResult[list[int]]:
        rng = XorShift(start_seed)
        initial = [rng.randrange(2) for _ in range(n)]
        moves = NeighborhoodSelector[list[int]](
            {'single': (4, single), 'pair': (pair_weight, pair)},
            adapt_interval=256 if variant == 'adaptive' else 0,
        )
        solver = Annealer(start_temp, end_temp, rng=rng)
        if variant == 'hybrid':
            return hybrid_search(
                lambda t: beam_cut(case, adj, initial, beam_width, t),
                solver, moves, limit, timer=phase, construction_ratio=construction_ratio,
                check_interval=32, copy_state=lambda state: state.copy(), stats=stats,
            )
        score = sum(w for u, v, w in case.edges if initial[u] != initial[v])
        return solver.run_moves(
            Neighborhood(initial, score), moves, limit, timer=phase, check_interval=32,
            copy_state=lambda state: state.copy(), stats=stats,
        )

    if variant == 'beam':
        rng = XorShift(seed)
        return beam_cut(case, adj, [rng.randrange(2) for _ in range(n)], beam_width, timer).state
    starts = 4 if variant == 'multi' else 1
    result = MultiStart(starts, seed=seed).run(run, iterations, timer=timer)
    return [0] * n if result is None else result.best_state
