"""Submission template for constructive search. Example input is a binary target."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
import sys

from cplib.heuristic import BeamSearch, TimeManager, Trace


# Replace the state, transitions and scoring rule for the contest problem.
@dataclass(slots=True)
class State:
    score: int
    path: Trace[str] | None


def solve(target: str, timer: TimeManager) -> str:
    def expand(state: State) -> Iterator[State]:
        i = 0 if state.path is None else state.path.depth
        for action in '01':
            score = state.score + (action == target[i])
            yield State(score, Trace(action, state.path))

    beam = BeamSearch[State](expand, lambda state: state.score, beam_width=32)
    result = beam.search([State(0, None)], len(target), timer=timer, return_last=True)
    path = result.best_state.path
    prefix = '' if path is None else ''.join(path.to_list())
    # Complete a partial solution if the problem requires a fixed length.
    return prefix.ljust(len(target), '0')


if __name__ == '__main__':
    timer = TimeManager(1.8)
    print(solve(sys.stdin.readline().strip(), timer))
