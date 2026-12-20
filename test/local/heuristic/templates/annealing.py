"""Submission template for reversible moves. Example input is a binary target."""

from __future__ import annotations

from dataclasses import dataclass
import sys

from cplib.heuristic import Annealer, AnnealingRng, Neighborhood, TimeManager, XorShift


# Replace the state, initial score, and move below for the contest problem.
@dataclass(slots=True)
class Flip:
    index: int
    delta: int

    def apply(self, state: list[int]) -> None:
        state[self.index] ^= 1

    def revert(self, state: list[int]) -> None:
        state[self.index] ^= 1

    def score_delta(self) -> int:
        return self.delta


def solve(target: list[int], timer: TimeManager) -> list[int]:
    if not target:
        return []
    current = Neighborhood([0] * len(target), target.count(0))

    def propose(state: list[int], rng: AnnealingRng) -> Flip:
        i = rng.randrange(len(target))
        return Flip(i, -1 if state[i] == target[i] else 1)

    # Use a deep enough snapshot for the chosen state representation.
    solver = Annealer(2.0, 0.01, rng=XorShift(42))
    result = solver.run_moves(
        current, propose, timer=timer, check_interval=32,
        copy_state=lambda state: state.copy(),
    )
    return result.best_state


if __name__ == '__main__':
    timer = TimeManager(1.8)
    target = list(map(int, sys.stdin.readline().strip()))
    print(''.join(map(str, solve(target, timer))))
