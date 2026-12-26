"""Fixed-width scores for shared tree and polynomial transition models."""

from collections.abc import Callable, Iterable, Iterator, Sequence
from dataclasses import dataclass
from itertools import product
from operator import index
from typing import Any

from cplib.mathematics import PolynomialTransition, TreeAutomaton
from cplib.mathematics._alphabet import tree_layers
from cplib.mathematics._hankel import Columns, interpolate_transitions, tree_candidates, word_candidates
from cplib.mathematics._tree_input import TreeFormat
from cplib.tools._dp.codegen import fold_source
from cplib.tools._dp.trials import Trial, WordSearchLimits
from cplib.tools._search import SearchStatus

_Word = tuple[Any, ...]
_Vector = tuple[int, ...]


class VectorShape:
    """Normalize answers and checks together, copying any reused output buffer."""

    def __init__(self, mod: int):
        self.mod = mod
        self.width = 0

    def normalize(self, word: _Word, values: Iterable[int]) -> _Vector:
        return self(values)

    def __call__(self, values: Iterable[int]) -> _Vector:
        try:
            row = tuple(index(x) % self.mod if self.mod else index(x) for x in values)
        except TypeError as exc:
            raise ValueError('expected a vector of integers') from exc
        if not row or (self.width and len(row) != self.width):
            raise ValueError('expected nonempty outputs of constant width')
        self.width = len(row)
        return row


def project(state: Sequence[int], outputs: Sequence[_Vector], mod: int) -> list[int]:
    return [sum(x*y for x, y in zip(state, col)) % mod for col in outputs]


@dataclass(frozen=True)
class FoldFit:
    model: TreeAutomaton[Any] | PolynomialTransition
    outputs: Columns
    text: bool
    status: SearchStatus = 'CONJECTURED'
    external_checks: int = 0
    reason: str = 'finite samples agree'

    def evaluate(self, word: Iterable[Any], *, tree_format: TreeFormat | None = None,
                 root: int | None = None, labels: Iterable[Any] | None = None) -> list[int]:
        if isinstance(self.model, TreeAutomaton):
            state = self.model.fold(word, tree_format=tree_format, root=root, labels=labels)
        else:
            if tree_format is not None or root is not None or labels is not None:
                raise ValueError('tree options require a tree automaton')
            state = self.model.fold(word)
        return project(state, self.outputs, self.model.mod)

    def validate(self, checks: Iterable[tuple[Any, Iterable[int]]]) -> bool:
        return all(self.evaluate(w) == [index(x) % self.model.mod for x in y] for w, y in checks)

    def report(self) -> str:
        return (f'dimension={self.model.dimension} outputs={len(self.outputs)} '
                f'external checks={self.external_checks}\n{self.reason}')

    def generate_code(self, *, standalone: bool = False, minimal: bool = False) -> str:
        return fold_source(self.model, self.text, self.outputs, standalone, minimal)


def _weight_candidates(
    samples: dict[_Word, _Vector], nodes: tuple[int, ...], mod: int, limit: int,
) -> Iterator[FoldFit]:
    values = [x for y in samples.values() for x in y]
    for initial, matrices, outputs in word_candidates(values, nodes, 1, mod, limit, len(samples[()])):
        coefficients = interpolate_transitions(nodes, list(matrices.values()), mod)
        yield FoldFit(PolynomialTransition(initial, coefficients, outputs[0], mod), outputs, False)


def fit_fold(
    trial: Trial, oracle: Callable[[_Word], _Vector], symbols: _Word, ops: _Word, text: bool,
    mod: int, opt: WordSearchLimits,
) -> FoldFit | None:
    # Leave the largest layer out of basis selection, just as for scalar fits.
    n = trial.length
    if trial.method == 'tree':
        layers = tree_layers(symbols, ops, n, opt.max_cases)
        samples = {t: oracle(t) for layer in layers[:-1] for t in layer}
        bases = tree_candidates(samples, layers[:-1], symbols, ops, mod, opt.max_dimension)
        candidates = (FoldFit(TreeAutomaton(leaves, tensors, outputs[0], mod), outputs, text)
                      for leaves, tensors, outputs in bases)
        holdout = layers[-1]
    else:
        assert trial.method == 'weights'
        nodes = symbols[:trial.degree+1]
        samples = {w: oracle(w) for i in range(n) for w in product(nodes, repeat=i)}
        candidates = _weight_candidates(samples, nodes, mod, opt.max_dimension)
        holdout = product(nodes, repeat=n)
    for fit in candidates:
        if all(tuple(fit.evaluate(w)) == y for w, y in samples.items()):
            return fit if all(tuple(fit.evaluate(w)) == oracle(w) for w in holdout) else None
    return None
