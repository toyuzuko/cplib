"""Run the AtCoder scripts with isolated input and inspect their learned models."""

from collections.abc import Sequence
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace
from unittest.mock import patch

from cplib.tools.fastio import FastIO

ATCODER = Path(__file__).resolve().parents[1] / 'atcoder'
Line = str | int | Sequence[str | int]


def run_example(problem: str, *lines: Line, script: str = 'auto') -> SimpleNamespace:
    """Supply one line per argument, separating the elements of a row by spaces."""
    data = '\n'.join(str(row) if isinstance(row, (str, int)) else ' '.join(map(str, row))
                     for row in lines) + '\n'

    # FastIO uses file descriptors directly. Give each script private buffers
    # and prevent a read past the case from reaching the test runner's stdin.
    class CaseIO(FastIO):
        ibuf = data.encode('ascii')
        pil = 0
        pir = len(ibuf)
        sb = type(FastIO.sb)()
        registered = True

        @classmethod
        def load(cls) -> None:
            raise EOFError('unexpected end of example input')

    path = ATCODER / problem / f'{script}.py'
    with (patch('sys.stdin', StringIO(data)), redirect_stdout(StringIO()) as out,
          patch('cplib.tools.fastio.FastIO', CaseIO)):
        namespace = run_path(str(path))
    return SimpleNamespace(stdout=out.getvalue() + CaseIO.sb.build(), **namespace)


def int_answer(problem: str, *lines: Line) -> int:
    return int(run_example(problem, *lines).stdout)
