"""Encode nonnegative coordinates and sum a learned word model over boxes."""

from collections.abc import Sequence
from operator import index
from typing import Any, cast

from cplib.mathematics.weighted_automaton import WeightedAutomaton


def encode_digits(point: Any, base: int, arity: int) -> tuple[tuple[int, ...], ...]:
    if arity == 1 and not isinstance(point, (list, tuple)):
        point = (point,)
    values = tuple(index(x) for x in cast(Sequence[Any], point))
    if len(values) != arity or min(values) < 0:
        raise ValueError('expected one nonnegative integer per coordinate')
    columns: list[tuple[int, ...]] = []
    while any(values):
        columns.append(tuple(x % base for x in values))
        values = tuple(x // base for x in values)
    return tuple(reversed(columns))


def decode_digits(word: Sequence[tuple[int, ...]], base: int, arity: int) -> tuple[int, ...]:
    values = [0]*arity
    for digits in word:
        for i, x in enumerate(digits):
            values[i] = values[i]*base+x
    return tuple(values)


def digit_box(machine: WeightedAutomaton[Any], base: int, arity: int,
               bounds: tuple[tuple[int, int], ...]) -> int:
    if len(bounds) != arity or any(l < 0 or l > r for l, r in bounds):
        raise ValueError('expected one nonnegative inclusive interval per coordinate')
    lo = encode_digits(tuple(l for l, _ in bounds), base, arity)
    hi = encode_digits(tuple(r for _, r in bounds), base, arity)
    lo = ((0,)*arity,)*(len(hi)-len(lo))+lo
    # Each bit indicates that a coordinate still matches that endpoint.
    full = (1 << arity)-1
    dp = {(full, full): list(machine.initial)}
    for lower, upper in zip(lo, hi):
        nxt: dict[tuple[int, int], list[int]] = {}
        for digits in machine.alphabet:
            lt = gt = eq_l = eq_r = 0
            for i, x in enumerate(digits):
                lt |= (x < lower[i]) << i
                gt |= (x > upper[i]) << i
                eq_l |= (x == lower[i]) << i
                eq_r |= (x == upper[i]) << i
            for (a, b), row in dp.items():
                if a & lt or b & gt:
                    continue
                dest = nxt.setdefault((a & eq_l, b & eq_r), [0]*machine.dimension)
                for j, value in enumerate(machine.step(row, digits)):
                    dest[j] = (dest[j]+value) % machine.mod
        dp = nxt
    return sum(machine.output(row) for row in dp.values()) % machine.mod
