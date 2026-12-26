"""Candidate transitions for scalar and fixed-width word and tree observations."""

from collections.abc import Iterator, Sequence

from cplib.mathematics._alphabet import Symbol
from cplib.mathematics._row_span import RowSpan
from cplib.mathematics.matrix import LinearAlgebraFp

Columns = tuple[tuple[int, ...], ...]


class _HankelMatrix(LinearAlgebraFp):
    """Keep elimination independent of the public matrix modulus."""


def tree_candidates(
    values: dict[tuple[Symbol, ...], tuple[int, ...]], layers: list[list[tuple[Symbol, ...]]],
    leaf_symbols: tuple[Symbol, ...], op_symbols: tuple[Symbol, ...], p: int, max_dimension: int,
) -> Iterator[tuple[dict[Symbol, list[int]], dict[Symbol, list[list[list[int]]]], Columns]]:
    max_nodes = len(layers)-1
    width = len(values[layers[0][0]])
    for r in sorted(range((max_nodes+1)//2), key=lambda i: abs(3*i+1-max_nodes)):
        # Replacing the first leaf type at every possible position enumerates
        # each one-hole context exactly once, including the bare hole.
        contexts = [(t[:i], t[i+1:]) for layer in layers[:max_nodes-2*r]
                    for t in layer for i, c in enumerate(t) if c == leaf_symbols[0]]

        def row(tree: tuple[Symbol, ...]) -> list[int]:
            return [x for a, b in contexts for x in values[a+tree+b]]

        basis: list[tuple[Symbol, ...]] = []
        span = RowSpan(p)
        for layer in layers[:r+1]:
            for tree in layer:
                sample = row(tree)
                if span.solve(sample) is None:
                    if len(basis) == max_dimension:
                        return
                    basis.append(tree)
                    span.add(sample)

        def coords(tree: tuple[Symbol, ...]) -> list[int]:
            result = span.solve(row(tree))
            if result is None:
                raise ArithmeticError
            return result

        try:
            initial = {c: coords((c,)) for c in leaf_symbols}
            tensors = {c: [[coords(a+b+(c,)) for b in basis] for a in basis] for c in op_symbols}
        except ArithmeticError:
            continue
        finals = tuple(tuple(values[t][j] for t in basis) for j in range(width))
        yield initial, tensors, finals


def word_candidates(
    values: list[int], alphabet: Sequence[Symbol], offset: int, mod: int, max_dimension: int, outputs: int,
) -> Iterator[tuple[list[int], dict[Symbol, list[list[int]]], Columns]]:
    """Recover a shared transition basis from flattened outputs in breadth-first order."""
    # Index the prefix tree by child(p,c) = b*p+c+offset. Offset 1 gives
    # breadth-first word order. Offset 0 identifies leading zero digits.
    # Reserve a middle letter for shifted blocks. Try balanced shapes first:
    # the depths needed to see independent prefixes and suffixes can differ.
    b = len(alphabet)
    rows = (len(values)//outputs - offset) // b
    if b == 1 and outputs == 1:
        yield from _fit_block(values, alphabet, offset, mod, max_dimension, (rows+1)//2, rows//2, outputs)
        return
    shapes: list[tuple[int, int, int]] = []
    width = 1
    while rows:
        shapes.append((min(rows, width*outputs), rows, len(shapes)))
        rows = (rows - offset) // b
        width = width*b + 1
    for _, rows, depth in sorted(shapes, reverse=True):
        yield from _fit_block(values, alphabet, offset, mod, max_dimension, rows, depth, outputs)


def _fit_block(
    values: list[int], alphabet: Sequence[Symbol], offset: int, mod: int,
    max_dimension: int, rows: int, depth: int, outputs: int,
) -> Iterator[tuple[list[int], dict[Symbol, list[list[int]]], Columns]]:
    # Each suffix acts by p -> step*p+shift on prefix indices.
    b = len(alphabet)
    layer = [(1, 0)]
    suffixes = layer.copy()
    for _ in range(depth):
        layer = [(step*b, shift*b + c + offset) for step, shift in layer for c in range(b)]
        suffixes.extend(layer)
    # Each (suffix, output component) is one column of the observation table.
    if outputs > 1:
        suffixes = [(step*outputs, shift*outputs+j) for step, shift in suffixes for j in range(outputs)]

    # Select an invertible submatrix by recording the original row and
    # pivot column at each independent row. Never invert the whole table.
    basis: list[tuple[int, list[int]]] = []
    prefixes: list[int] = []
    for i in range(rows):
        row = [values[i*step + shift] for step, shift in suffixes]
        for j, pivot in basis:
            x = row[j]
            if x:
                row = [(a - x*y) % mod for a, y in zip(row, pivot)]
        for j, x in enumerate(row):
            if x:
                if len(basis) == max_dimension:
                    return
                scale = pow(x, -1, mod)
                basis.append((j, [v * scale % mod for v in row]))
                prefixes.append(i)
                break
        if len(basis) == len(suffixes):
            break

    d = len(basis)
    columns = [suffixes[j] for j, _ in basis]

    def sample(i: int) -> list[int]:
        return [values[i*step + shift] for step, shift in columns]

    # Coordinates are coefficients on the prefix basis. Thus A_c = H_c H^-1.
    _HankelMatrix.set_mod(mod, primality_check=False)
    # A row times H^-1 is a solve with H transposed.
    factor = _HankelMatrix(d, d, [sample(i) for i in prefixes]).transpose().factorize()

    def coordinates(i: int) -> list[int]:
        return factor.solve(sample(i))

    matrices = {c: [coordinates(i*b + j + offset) for i in prefixes]
                for j, c in enumerate(alphabet)}
    finals = tuple(tuple(values[i*outputs+j] for i in prefixes) for j in range(outputs))
    yield coordinates(0), matrices, finals


def interpolate_transitions(
    xs: Sequence[int], matrices: Sequence[Sequence[Sequence[int]]], mod: int,
) -> list[list[list[int]]]:
    b, d = len(xs), len(matrices[0])
    _HankelMatrix.set_mod(mod, primality_check=False)
    vandermonde = [[pow(x, j, mod) for j in range(b)] for x in xs]
    factor = _HankelMatrix(b, b, vandermonde).factorize()
    return [[factor.solve([a[i][j] for a in matrices]) for j in range(len(matrices[0][i]))]
            for i in range(d)]
