"""Exact optimization of sums of local tables on a tree decomposition."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import combinations
from math import prod
from operator import index
from typing import Literal

from cplib.graph.treewidth import TreeDecomposition, tree_decomposition

_Factor = tuple[tuple[int, ...], Sequence[int]]


@dataclass(frozen=True)
class EliminationResult:
    """An optimum, one attaining assignment, the decomposition and total bag states.

    Space Complexity:
        O(n (w+1)) for n variables and width w.
    """

    value: int
    assignment: list[int]
    decomposition: TreeDecomposition
    states: int


def variable_elimination(
    domain_sizes: Sequence[int], factors: Iterable[tuple[Sequence[int], Sequence[int]]], *,
    objective: Literal['min', 'max'] = 'min', decomposition: TreeDecomposition | None = None,
    max_width: int = 12, max_states: int = 1 << 22,
) -> EliminationResult | None:
    """Optimize a sum of integer tables over finite-domain variables and recover a witness.

    Variable i ranges from zero through domain_sizes[i]-1. Each factor is
    (scope, table) with distinct variable IDs and scores in itertools.product
    order, last variable varying fastest. An empty scope gives a constant.

    Each scope induces a clique for automatic tree decomposition. To reuse a
    decomposition, every scope must fit in a bag. Return None if the width or
    total number of bag assignments exceeds the limits. A returned optimum
    is exact even when the elimination order was chosen heuristically.

    Time Complexity:
        Besides decomposition, O(L + sum over bags of (1+f) (b+s)) expected,
        for input size L, bag size b, bag states s and f factors processed
        there, including messages from children.

    Space Complexity:
        O(L + sum of bag sizes and bag states).

    Examples:
        >>> r = variable_elimination([2, 3], [((0, 1), [5, 3, 7, 4, 6, -2])])
        >>> r.value, r.assignment
        (-2, [1, 2])
    """

    def add_table(
        scores: list[int], bag: tuple[int, ...], sizes: list[int],
        scope: tuple[int, ...], table: Sequence[int],
    ) -> None:
        # Map every assignment of the bag to a table index. A missing axis has
        # stride zero, so its values all use the same slice of the factor.
        strides: dict[int, int] = {}
        stride = 1
        for v in reversed(scope):
            strides[v] = stride
            stride *= sizes[v]
        offsets = [0]
        for v in reversed(bag):
            step = strides.get(v, 0)
            block = len(offsets)
            for x in range(1, sizes[v]):
                start = x * step
                for j in range(block):
                    offsets.append(start + offsets[j])
        for i, offset in enumerate(offsets):
            scores[i] += table[offset]

    if objective not in ('min', 'max') or min(max_width, max_states) < 0:
        raise ValueError('invalid objective or elimination limits')
    sizes = list(map(index, domain_sizes))
    n = len(sizes)
    if any(d <= 0 for d in sizes):
        raise ValueError('expected positive domain sizes')
    terms: list[_Factor] = []
    constant = 0
    for variables, values in factors:
        scope = tuple(map(index, variables))
        if any(not 0 <= v < n for v in scope):
            raise IndexError('variable outside [0,n)')
        if len(set(scope)) != len(scope) or len(values) != prod(sizes[v] for v in scope):
            raise ValueError('invalid factor scope or table length')
        if not scope:
            constant += index(values[0])
            continue
        # Every factor must fit in at least one bag. Reject a large lazy
        # sequence (e.g. range) before making a copy of the table.
        if len(scope) > max_width+1 or len(values) > max_states:
            return None
        terms.append((scope, tuple(map(index, values))))

    if decomposition is None:
        edges = (edge for scope, _ in terms for edge in combinations(scope, 2))
        decomposition = tree_decomposition(n, edges, max_width=max_width)
        if decomposition is None:
            return None
    bags = decomposition.bags
    if len(bags) != n:
        raise ValueError('decomposition size differs from variable count')
    if decomposition.width > max_width:
        return None

    # Refuse oversized tables before allocating any exponential workspace.
    states = 0
    for bag in bags:
        states += prod(sizes[v] for v in bag)
        if states > max_states:
            return None
    pos = [0] * n
    for i, bag in enumerate(bags):
        pos[bag[0]] = i
    buckets: list[list[_Factor]] = [[] for _ in bags]
    for scope, table in terms:
        i = min(pos[v] for v in scope)
        if not set(scope).issubset(bags[i]):
            raise ValueError('factor not covered by decomposition')
        buckets[i].append((scope, table))

    choices: list[list[int]] = []
    minimize = objective == 'min'
    for i, bag in enumerate(bags):
        v, separator = bag[0], bag[1:]
        count = prod(sizes[u] for u in separator)
        scores = [0] * (sizes[v] * count)
        for scope, table in buckets[i]:
            add_table(scores, bag, sizes, scope, table)
        buckets[i].clear()
        best = scores[:count]
        choice = [0] * count
        for x in range(1, sizes[v]):
            start = x * count
            for j in range(count):
                value = scores[start+j]
                if (value < best[j] if minimize else value > best[j]):
                    best[j] = value
                    choice[j] = x
        choices.append(choice)
        if separator:
            buckets[decomposition.parent[i]].append((separator, best))
        else:
            constant += best[0]

    assignment = [0] * n
    for i in reversed(range(n)):
        offset = 0
        for u in bags[i][1:]:
            offset = sizes[u] * offset + assignment[u]
        assignment[bags[i][0]] = choices[i][offset]
    return EliminationResult(constant, assignment, decomposition, states)
