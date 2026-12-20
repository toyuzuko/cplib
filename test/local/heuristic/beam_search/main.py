from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass

import config
from cplib.heuristic.beam_search import BeamSearch, Trace
from scenario import Case


@dataclass(frozen=True, slots=True)
class State:
    path: Trace[int] | None
    score: int


def solve_case(case: Case) -> list[int]:
    def expand(state: State) -> Iterator[State]:
        path = state.path
        index = 0 if path is None else path.depth
        for color in range(case.color_count):
            gain = case.position_scores[index][color]
            if path is not None:
                gain += case.transition_scores[path.action][color]
            yield State(Trace(color, path), state.score + gain)

    def evaluate(state: State) -> float:
        return float(state.score)

    solver = BeamSearch[State](
        expand=expand,
        evaluate=evaluate,
        beam_width=config.BEAM_WIDTH,
    )
    result = solver.search(
        initial_states=[State(None, 0)],
        max_depth=case.length,
        return_last=True,
    )
    path = result.best_state.path
    return [] if path is None else path.to_list()


def solve(inp: str) -> str:
    tokens = list(map(int, inp.split()))
    position = 0
    length = tokens[position]
    position += 1
    color_count = tokens[position]
    position += 1
    position_scores: list[tuple[int, ...]] = []
    for _ in range(length):
        row = tuple(tokens[position : position + color_count])
        position += color_count
        position_scores.append(row)
    transition_scores: list[tuple[int, ...]] = []
    for _ in range(color_count):
        row = tuple(tokens[position : position + color_count])
        position += color_count
        transition_scores.append(row)
    case = Case(
        length=length,
        color_count=color_count,
        position_scores=tuple(position_scores),
        transition_scores=tuple(transition_scores),
    )
    answer = solve_case(case)
    return ' '.join(map(str, answer)) + '\n'


if __name__ == '__main__':
    import sys

    sys.stdout.write(solve(sys.stdin.read()))
