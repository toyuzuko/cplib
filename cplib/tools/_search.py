"""Shared accounting for the bounded searches in cplib.tools."""

from collections.abc import Sequence
from math import isfinite
import sys
from time import perf_counter
from typing import Literal

SearchStatus = Literal['PROVEN', 'VALIDATED', 'CONJECTURED', 'AMBIGUOUS', 'FAILED']


class SearchDeadline(Exception):
    pass


class SearchRun:
    def __init__(self, seconds: float, verbose: bool) -> None:
        if not isfinite(seconds) or seconds <= 0:
            raise ValueError('time_limit must be finite and positive')
        self.start = perf_counter()
        self.deadline = self.start + seconds
        self.verbose = verbose
        self.calls = 0
        self.history: list[str] = []

    def elapsed(self) -> float:
        return perf_counter() - self.start

    def log(self, message: str) -> None:
        self.history.append(message)
        if self.verbose:
            print(message, file=sys.stderr)

    def tick(self) -> None:
        if perf_counter() >= self.deadline:
            raise SearchDeadline

    def affordable(self, remaining_calls: int) -> bool:
        # Estimate from observed end-to-end cost, including fits.
        self.tick()
        now = perf_counter()
        return (self.calls < 8 or remaining_calls <= 0
                or (now-self.start)*remaining_calls <= (self.deadline-now)*self.calls)


def search_report(status: SearchStatus, method: str | None, elapsed: float, calls: int,
                  history: Sequence[str], detail: str = '') -> str:
    summary = f'{status}  method={method}  time={elapsed:.4f}s  oracle calls={calls}'
    return '\n'.join([summary, *history, *([detail] if detail else [])])
