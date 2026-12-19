"""Shared finite alphabets for word and tree inference."""

from collections.abc import Callable, Hashable, Iterable
from typing import TypeVar, cast

Symbol = TypeVar('Symbol', bound=Hashable)
Result = TypeVar('Result')


def distinct_symbols(alphabet: Iterable[Symbol]) -> tuple[Symbol, ...]:
    symbols = tuple(dict.fromkeys(alphabet))
    if not symbols or (isinstance(alphabet, str) and len(symbols) != len(alphabet)):
        raise ValueError('expected a nonempty alphabet or a string of distinct characters')
    return symbols


def tuple_oracle(
    naive: Callable[[str], Result] | Callable[[tuple[Symbol, ...]], Result], text: bool,
) -> Callable[[tuple[Symbol, ...]], Result]:
    # Keep concatenation and slicing in tuple space. Only the original
    # string API joins the individual characters at the oracle boundary.
    if text:
        string_oracle = cast(Callable[[str], Result], naive)
        return lambda word: string_oracle(''.join(cast(tuple[str, ...], word)))
    return cast(Callable[[tuple[Symbol, ...]], Result], naive)


def tree_layers(
    leaves: tuple[Symbol, ...], operations: tuple[Symbol, ...], max_nodes: int, max_trees: int,
) -> list[list[tuple[Symbol, ...]]]:
    if set(leaves).intersection(operations) or max_nodes < 0 or max_trees < len(leaves):
        raise ValueError('invalid tree labels or enumeration limits')
    layers: list[list[tuple[Symbol, ...]]] = [[(c,) for c in leaves]]
    total = len(leaves)
    for n in range(1, max_nodes + 1):
        total += len(operations) * sum(len(layers[i])*len(layers[n-1-i]) for i in range(n))
        if total > max_trees:
            raise ValueError('tree enumeration exceeds max_trees')
        layers.append([a+b+(c,) for i in range(n) for a in layers[i]
                       for b in layers[n-1-i] for c in operations])
    return layers
