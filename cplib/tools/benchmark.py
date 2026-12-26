"""Sequential Python solution benchmarks with fixed input files."""

from __future__ import annotations

import math
import os
import signal
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from cplib.tools.tester import Result


@dataclass(frozen=True)
class BenchmarkTarget:
    """One solution and interpreter pair.

    Space Complexity:
        O(1) excluding paths.
    """

    solution: str = 'main.py'
    python_executable: str = sys.executable

    def measure(self, path: str | Path, *, repeat_id: int = 0, timeout: float = 2.0) -> Measurement:
        """Run one trial on a fixed input file and discard the output.

        Args:
            path: Input file.
            repeat_id: Trial index recorded in the measurement.
            timeout: Positive wall-clock seconds per trial including interpreter startup.

        Returns:
            A measurement with verdict UNCHECKED on success, TLE on timeout or RE on failure.

        Time Complexity:
            One process execution including interpreter startup.
        """
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError('timeout must be positive and finite')
        path = Path(path)

        def wait(proc: subprocess.Popen[bytes]) -> tuple[float, int | None]:
            # Only this thread reaps the process. RUSAGE_CHILDREN would also include
            # previously measured solutions and cannot provide an independent peak.
            if sys.platform in ('darwin', 'linux') and hasattr(os, 'wait4'):
                _, status, usage = os.wait4(proc.pid, 0)
                proc.returncode = os.waitstatus_to_exitcode(status)
                rss = usage.ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
                return time.perf_counter(), rss
            proc.wait()
            return time.perf_counter(), None

        with path.open('rb') as source, ThreadPoolExecutor(max_workers=1) as waiter:
            start = time.perf_counter()
            try:
                proc = subprocess.Popen(
                    [self.python_executable, '--', self.solution],
                    stdin=source,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    start_new_session=os.name == 'posix',
                )
            except OSError as exc:
                return Measurement(path, repeat_id, Result.RE, diagnostic=str(exc))
            future = waiter.submit(wait, proc)
            try:
                end, rss = future.result(timeout=max(0.0, timeout - (time.perf_counter() - start)))
            except BaseException as exc:
                try:
                    if os.name == 'posix':
                        os.killpg(proc.pid, signal.SIGKILL)
                    else:
                        proc.kill()
                except ProcessLookupError:
                    pass
                future.result()
                if isinstance(exc, TimeoutError):
                    return Measurement(path, repeat_id, Result.TLE)
                raise
            if end - start > timeout:
                return Measurement(path, repeat_id, Result.TLE)
            if proc.returncode:
                return Measurement(path, repeat_id, Result.RE, diagnostic=f'exit {proc.returncode}')
            return Measurement(path, repeat_id, Result.UNCHECKED, end - start, rss)


@dataclass(frozen=True)
class Measurement:
    """One trial. A successful execution has verdict UNCHECKED.

    Space Complexity:
        O(1) excluding paths and diagnostics.
    """

    input_path: Path
    repeat_id: int
    verdict: Result
    elapsed: float | None = None
    peak_rss_bytes: int | None = None
    diagnostic: str | None = None


@dataclass(frozen=True)
class BenchmarkReport:
    """Measurements and successful-trial statistics in seconds and bytes.

    Space Complexity:
        O(N + P) for N trials and P percentiles.
    """

    target: BenchmarkTarget
    trials: list[Measurement]
    successes: int
    minimum: float | None
    maximum: float | None
    mean: float | None
    median: float | None
    percentiles: dict[float, float | None]
    peak_rss_bytes: int | None


def benchmark(
    targets: Iterable[BenchmarkTarget],
    inputs: Iterable[str | Path],
    *,
    repeat: int = 1,
    timeout: float = 2.0,
    percentiles: Iterable[float] = (90, 95, 99),
) -> list[BenchmarkReport]:
    """Run targets sequentially on the same unmodified files.

    Args:
        targets: Solution and interpreter pairs, in execution order.
        inputs: Fixed input files read once per trial.
        repeat: Processes per target and input.
        timeout: Positive wall-clock seconds per trial including interpreter startup.
        percentiles: Points from 0 to 100 with linear interpolation at (N-1) p/100.

    Returns:
        One report per target. Only successful executions contribute to timing
        and peak RSS. Unavailable metrics are None. Output is discarded.

    Time Complexity:
        Trial execution plus O(N log N + P) per target for N trials and P percentiles.

    Examples:
        >>> targets = [BenchmarkTarget(), BenchmarkTarget('other.py', 'pypy3')]
        >>> reports = benchmark(targets, ['case.in'], repeat=3)  # doctest: +SKIP
    """
    if repeat <= 0 or not math.isfinite(timeout) or timeout <= 0:
        raise ValueError('repeat and timeout must be positive and finite')
    points = tuple(percentiles)
    if any(not 0 <= p <= 100 for p in points):
        raise ValueError('percentiles must be in [0, 100]')
    paths = tuple(Path(name) for name in inputs)
    if not paths or not all(path.is_file() for path in paths):
        raise ValueError('provide one or more input files')

    def summarize(target: BenchmarkTarget, trials: list[Measurement]) -> BenchmarkReport:
        good = [t for t in trials if t.verdict == Result.UNCHECKED]
        times = sorted(t.elapsed for t in good if t.elapsed is not None)
        memory = (t.peak_rss_bytes for t in good if t.peak_rss_bytes is not None)

        def percentile(p: float) -> float | None:
            if not times:
                return None
            index = (len(times) - 1) * (p / 100)
            lower = int(index)
            return times[lower] + (index - lower) * (times[math.ceil(index)] - times[lower])

        return BenchmarkReport(
            target,
            trials,
            len(good),
            min(times, default=None),
            max(times, default=None),
            statistics.fmean(times) if times else None,
            statistics.median(times) if times else None,
            {p: percentile(p) for p in points},
            max(memory, default=None),
        )

    reports: list[BenchmarkReport] = []
    for target in targets:
        trials = [
            target.measure(path, repeat_id=index, timeout=timeout)
            for path in paths for index in range(repeat)
        ]
        reports.append(summarize(target, trials))
    return reports
