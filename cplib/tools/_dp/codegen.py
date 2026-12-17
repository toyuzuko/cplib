"""Input expressions and standalone source expansion for fitted models."""

from ast import literal_eval
from collections.abc import Iterable
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from cplib.mathematics import WeightedAutomaton
from cplib.mathematics._alphabet import Symbol


def word_input(symbols: Iterable[Symbol], text: bool) -> tuple[str, str]:
    # Return optional setup code and the expression for a single input word.
    if text:
        return '', 'input()'
    keys = tuple(symbols)
    if all(type(c) is int for c in keys):
        return '', 'map(int, input().split())'
    try:
        if literal_eval(repr(keys)) != keys:
            raise ValueError
    except (SyntaxError, ValueError) as exc:
        raise ValueError('code generation requires literal symbols') from exc
    return 'from ast import literal_eval\n', "literal_eval(input() or '[]')"


def automaton_source(machine: WeightedAutomaton[Symbol], digits: bool, text: bool = True) -> str:
    prelude, word = word_input(machine.matrices, text)
    expr = 'evaluate_index(int(input()))' if digits else f'evaluate({word})'
    return (prelude + 'from cplib.mathematics import WeightedAutomaton\n\n'
            f'machine = WeightedAutomaton({machine.initial!r}, {machine.matrices!r}, '
            f'{machine.final!r}, {machine.mod})\nprint(machine.{expr})\n')


def export_dp_source(source: str, standalone: bool) -> str:
    if not standalone:
        return source
    expander = Path(__file__).resolve().parents[3] / 'expander.sh'
    with TemporaryDirectory() as directory:
        main = Path(directory) / 'main.py'
        main.write_text(source, encoding='utf-8')
        return subprocess.run([str(expander), str(main), '-'], check=True,
                              stdout=subprocess.PIPE, text=True).stdout
