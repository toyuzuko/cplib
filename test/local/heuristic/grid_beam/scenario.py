"""Collect a cell's reward on its first visit, starting in the center."""

from dataclasses import dataclass
from random import Random


@dataclass(frozen=True, slots=True)
class Case:
    side: int
    start: int
    rewards: tuple[int, ...]


def generate_case(rng: Random) -> Case:
    side = 64
    start = (side // 2) * (side + 1)
    rewards = [rng.randrange(100) for _ in range(side * side)]
    rewards[start] = 0
    return Case(side, start, tuple(rewards))
