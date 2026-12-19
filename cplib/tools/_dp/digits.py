"""Encode nonnegative coordinates and sum a learned word model over boxes."""

from collections.abc import Sequence
from operator import index
from typing import Any, cast

from cplib.mathematics.weighted_automaton import WeightedAutomaton


def _digits(value: int | str, base: int) -> tuple[int, ...]:
    """Most significant digit first. Zero has the empty representation."""
    if isinstance(value, str):
        if not value or not value.isascii() or base > 36:
            raise ValueError('expected a nonempty ASCII digit string in base 2..36')
        # Parse one digit at a time, even for bounds with thousands of digits.
        return tuple(int(c, base) for c in value.lstrip('0'))
    n = index(value)
    if n < 0:
        raise ValueError('expected a nonnegative integer')
    digits: list[int] = []
    while n:
        n, digit = divmod(n, base)
        digits.append(digit)
    return tuple(reversed(digits))


def _columns(rows: Sequence[tuple[int, ...]], width: int) -> tuple[tuple[int, ...], ...]:
    return tuple(zip(*((0,)*(width-len(row))+row for row in rows)))


def encode_digits(point: Any, base: int, arity: int) -> tuple[tuple[int, ...], ...]:
    if isinstance(point, str) or (arity == 1 and not isinstance(point, (list, tuple))):
        point = (point,)
    rows = tuple(_digits(x, base) for x in cast(Sequence[int | str], point))
    if len(rows) != arity:
        raise ValueError('expected one nonnegative value per coordinate')
    return _columns(rows, max(map(len, rows)))


def decode_digits(word: Sequence[tuple[int, ...]], base: int, arity: int) -> tuple[int, ...]:
    values = [0]*arity
    for digits in word:
        for i, x in enumerate(digits):
            values[i] = values[i]*base+x
    return tuple(values)


def exclusive_mask(inclusive: object, arity: int) -> int:
    if isinstance(inclusive, bool):
        return 0 if inclusive else (1 << arity)-1
    if not isinstance(inclusive, Sequence):
        raise ValueError('inclusive must be a bool or a sequence of bools')
    flags = cast(Sequence[object], inclusive)
    if len(flags) != arity or not all(isinstance(flag, bool) for flag in flags):
        raise ValueError('expected one bool per coordinate')
    return sum(1 << i for i, closed in enumerate(flags) if not closed)


def digit_box_state(machine: WeightedAutomaton[Any], base: int, arity: int,
                    bounds: tuple[tuple[int | str, int | str], ...],
                    inclusive: bool | Sequence[bool] = False) -> list[int]:
    """Sum the states over a product of ranges before applying the output map."""
    if len(bounds) != arity or any(isinstance(pair, str) for pair in bounds):
        raise ValueError('expected one (l, r) pair per coordinate')
    exclusive = exclusive_mask(inclusive, arity)
    pairs = [(_digits(l, base), _digits(r, base)) for l, r in bounds]
    if any((len(l), l) > (len(r), r) for l, r in pairs):
        raise ValueError('expected one interval with 0 <= l <= r per coordinate')
    if any(l == r and exclusive & (1 << i) for i, (l, r) in enumerate(pairs)):
        return [0]*machine.dimension
    width = max(len(r) for _, r in pairs)
    lo = _columns([l for l, _ in pairs], width)
    hi = _columns([r for _, r in pairs], width)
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
    # Exclude exact upper-bound matches only on the requested axes.
    # This also works for zero and avoids arithmetic on digit strings.
    rows = [row for (_, b), row in dp.items() if not b & exclusive]
    return [sum(col) % machine.mod for col in zip(*rows)]
