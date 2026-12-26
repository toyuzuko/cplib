"""
cplib.tools.tester
==================
Reusable local testing framework.

Functional API:
    ``run_tester(...)`` runs the configured tester.

OO API:
    ``Tester(**kwargs).run()`` runs the configured tester.

Supported non-interactive modes:
    ``random`` generates small randomized inputs, compares ``main.py`` against
    ``naive.py``, and preserves the original random tester behavior.

    ``stress`` generates large inputs with ``generator.generate_max_testcase()``
    when available, otherwise ``generator.generate_testcase()``. It does not run
    a reference solver. If ``judge.is_valid(inp, out)`` exists, the output must
    pass that validity check; otherwise any run that avoids TLE/RE is accepted.

    ``cases`` reads fixed ``*.in`` files from ``cases_dir`` and compares each
    output with the sibling ``*.out`` file. If a matching ``*.out`` is absent,
    that input is treated like stress mode.

Optional local package conventions:
    ``generator.generate_max_testcase() -> str`` builds a maximum-size or
    otherwise stressful input, commonly using bounds from ``config.py``.

    ``judge.is_valid(inp, out) -> bool`` validates an output when no trusted
    expected output is available.

Interactive mode uses judge.InteractiveJudge with init_input, finished,
accepted, and next_input(line). A final reply is sent even when finished becomes
True, then solver stdin is closed. Solver stdout is processed line by line
(including a final unterminated line). EOF before finished gives WA; a nonzero
solver exit gives RE, and judge exceptions give JUDGE_ERROR. A deadline
covers pipe waits, callbacks and solver exit. Optional callback limits run
trusted helpers in separate processes. Without a limit each callback must
return on its own. POSIX process groups are stopped on timeout.

The CLI (``python -m cplib.tools.tester -h``) also provides a case recorder for
building fixed ``cases/*.in`` and ``cases/*.out`` corpora.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import random
import shutil
import signal
import subprocess
import sys
import time
from collections import Counter
from dataclasses import asdict, dataclass, field
from enum import Enum
from math import isfinite
from queue import Empty, Queue
from tempfile import NamedTemporaryFile, mkdtemp
from threading import Thread
from types import ModuleType
from typing import Any, Callable, List, Literal, Optional

from cplib.tools._tester_worker import Helper, Worker
from cplib.tools._tester_worker import load_module as _load_module

# ------------------------- (1) enums / dataclass --------------------


class Result(Enum):
    """
    Outcome of one testcase executed by ``Tester``.

    AC and UNCHECKED count as successful. Only AC confirms correctness.
    WA, RE, TLE and QLE indicate solver failures. GENERATOR_ERROR,
    REFERENCE_ERROR and JUDGE_ERROR identify helper failures.

    Space Complexity:
        O(1)

    Examples:
        >>> Result.TLE.name
        'TLE'
    """

    AC = 0
    WA = 1
    RE = 2
    TLE = 3
    GENERATOR_ERROR = 4
    REFERENCE_ERROR = 5
    JUDGE_ERROR = 6
    UNCHECKED = 7
    QLE = 8


class OutputType(Enum):
    """
    Type of a log fragment captured during testcase execution.

    Input, solver output, expected output, and diagnostics (including stderr)
    are tracked separately. An error log fragment alone does not determine
    whether execution succeeded.
    The enum controls how each fragment is labeled in the log.

    Space Complexity:
        O(1)

    Examples:
        >>> entry = Output(OutputType.error, 'invalid answer')
        >>> entry.type is OutputType.error
        True
    """

    input = 0
    output = 1
    expected = 2
    error = 3


@dataclass
class Output:
    """
    One typed log fragment collected during testcase execution.

    Attributes:
        type: Kind of log fragment.
        value: Raw text written to the log.

    Instances of this class are appended to the per-case log buffer.
    They are later rendered into the saved testcase log.

    Space Complexity:
        O(1)

    Examples:
        >>> entry = Output(OutputType.output, '42')
        >>> entry.type.name, entry.value
        ('output', '42')
    """

    type: OutputType
    value: str


@dataclass
class CaseData:
    """
    One non-interactive testcase input and optional expected output.

    Attributes:
        inp: Input text fed to ``main.py``.
        expected: Trusted expected output, or ``None`` when only validity,
            timeout, and runtime-error checks are available.

    Space Complexity:
        O(N + M), where N is the input length and M is the expected output
        length when present.

    Examples:
        >>> case = CaseData(inp='2 3', expected='5')
        >>> case.expected
        '5'
    """

    inp: str
    expected: Optional[str]


@dataclass
class MainRun:
    """
    Result of one solution subprocess execution.

    Attributes:
        out: Captured stdout, including partial output on failure. Invalid
            UTF-8 is replaced for diagnostics and causes RE on a completed run.
        elapsed: Runtime in seconds, ``timeout`` for TLE, or NaN for RE.
        res: ``AC`` when the subprocess completed before judge classification,
            otherwise ``TLE`` or ``RE``.
        logs: Log fragments produced by the subprocess runner.
        stderr: Captured solver stderr.
        diagnostic: Optional runner diagnostic.

    Space Complexity:
        O(N), where N is the captured output or error length.

    Examples:
        >>> run = MainRun(out='5', elapsed=0.01, res=Result.AC, logs=[])
        >>> run.res is Result.AC and run.out.strip() == '5'
        True
    """

    out: str
    elapsed: float
    res: Result
    logs: List[Output]
    stderr: str = ""
    diagnostic: str | None = None


@dataclass
class CaseResult:
    """One case with its verdict, captured text and optional measurements.

    Times are seconds. None means unavailable. A dialogue is an ordered list
    of (sender, text) pairs. Diagnostics are separate from solver stderr.

    Space Complexity:
        O(L) for L characters of captured text.
    """

    case_id: int
    verdict: Result
    solution: str
    python_executable: str
    mode: str
    random_seed: int
    case_seed: int | None = None
    filename: str | None = None
    elapsed: float | None = None
    input_data: str | None = None
    expected_output: str | None = None
    output: str | None = None
    stderr: str = ''
    stage: str | None = None
    diagnostic: str | None = None
    timed_out: bool = False
    peak_rss_bytes: int | None = None
    query_count: int | None = None
    query_limit: int | None = None
    final_answer: str | None = None
    dialogue: list[tuple[str, str]] = field(default_factory=list[tuple[str, str]])

    @property
    def passed(self) -> bool:
        """Whether execution succeeded, including unchecked stress cases.

        Time Complexity:
            O(1).
        """
        return self.verdict in (Result.AC, Result.UNCHECKED)


@dataclass
class RunReport:
    """Aggregate statistics and retained cases, in execution order.

    Counts include every executed case even when retention is disabled.

    Space Complexity:
        O(1) plus retained case results.
    """

    planned: int
    executed: int = 0
    counts: dict[Result, int] = field(default_factory=lambda: {r: 0 for r in Result})
    cases: list[CaseResult] = field(default_factory=list[CaseResult])
    elapsed: float = 0.0
    slowest_case: int | None = None
    slowest_elapsed: float = 0.0
    stop_reason: str | None = None
    json_dir: str | None = None
    query_cases: int = 0
    query_min: int | None = None
    query_max: int | None = None
    query_mean: float | None = None
    query_total: int = 0

    @property
    def failures(self) -> list[CaseResult]:
        """Return the retained failures.

        Time Complexity:
            O(N) for N retained cases.
        """
        return [case for case in self.cases if not case.passed]

    @property
    def passed(self) -> bool:
        """Return the same success flag as Tester.run().

        Time Complexity:
            O(1).
        """
        return (
            self.stop_reason is None
            and self.executed == self.counts[Result.AC] + self.counts[Result.UNCHECKED]
        )

    def add(self, case: CaseResult, retain: str) -> None:
        """Accumulate one completed case.

        Time Complexity:
            O(1) amortized.
        """
        if case.query_count is not None:
            count = case.query_count
            self.query_min = count if self.query_min is None else min(self.query_min, count)
            self.query_max = count if self.query_max is None else max(self.query_max, count)
            self.query_cases += 1
            self.query_total += count
            self.query_mean = self.query_total / self.query_cases
        self.executed += 1
        self.counts[case.verdict] += 1
        if retain == 'all' or (retain == 'failures' and not case.passed):
            self.cases.append(case)
        if case.elapsed is not None and case.elapsed > self.slowest_elapsed:
            self.slowest_elapsed = case.elapsed
            self.slowest_case = case.case_id


class TesterError(RuntimeError):
    """A failed helper call with its verdict, stage and timeout flag.

    Space Complexity:
        O(L) for a diagnostic of length L.
    """

    def __init__(self, verdict: Result, stage: str, cause: BaseException) -> None:
        super().__init__(f'{stage}: {type(cause).__name__}: {cause}')
        self.verdict = verdict
        self.stage = stage
        self.timed_out = isinstance(cause, (TimeoutError, subprocess.TimeoutExpired))


Comparison = Literal['auto', 'exact', 'tokens', 'numeric', 'unordered_tokens', 'unordered_lines']
_COMPARISONS = ('auto', 'exact', 'tokens', 'numeric', 'unordered_tokens', 'unordered_lines')


def _case_seed(base: int, index: int) -> int:
    data = f'cplib-case-v1:{base}:{index}'.encode('ascii')
    return int.from_bytes(hashlib.sha256(data).digest()[:8], 'big') >> 11


Scope = Literal['all', 'failures', 'none']


Mode = Literal['random', 'stress', 'cases']
RecordWith = Literal['naive', 'main']

# ------------------------- (2) engine (OO) --------------------------


class Tester:
    """Run generated, fixed, or interactive local testcases.

    Helper files contain trusted Python code. File paths are reloaded for
    each suite. Dotted module names use normal Python import caching.
    Callbacks run in the caller by default. Setting a helper deadline
    isolates that helper in a persistent process, including module loading
    on its first call. A timeout discards its state.

    Space Complexity:
        O(L + F) for the largest case log and the list of fixed file paths,
        plus retained reports.

    Examples:
        Run from a directory containing main.py, judge.py and cases/*.in.

        >>> tester = Tester(mode='cases', timeout=3.0, stop_on_failure=True)
        >>> passed = tester.run()  # doctest: +SKIP
    """

    def __init__(
        self,
        *,
        num_of_cases: int = 100,
        solution: str = "main.py",
        python_executable: str = sys.executable,
        timeout: float = 2.0,
        generator_timeout: float | None = None,
        reference_timeout: float | None = None,
        random_seed: int = 0,
        independent_case_seeds: bool = False,
        comparison: Comparison = 'auto',
        abs_tol: float = 1e-9,
        rel_tol: float = 1e-9,
        verbose: bool = False,
        stop_on_failure: bool = False,
        interactive: bool = False,
        generator: str = "generator.py",
        naive: str = "naive.py",
        naive_script: bool = False,
        judge: str = "judge.py",
        judge_timeout: float | None = None,
        log_dir: str = 'log',
        log_format: Literal['text', 'json', 'both'] = 'text',
        log_scope: Scope = 'all',
        mode: Mode = 'random',
        cases_dir: str = 'cases',
    ) -> None:
        """Configure a test run; helper modules are loaded by run().

        Args:
            solution: Python solution path relative to the working directory.
            python_executable: Interpreter for the solution only.
            num_of_cases: Non-negative number of random, stress, or interactive
                cases. Ignored in fixed cases mode, which uses every input file.
            timeout: Positive seconds per solver including startup. In interactive
                mode this includes judge calls, pipe waits and process exit.
            generator_timeout: Optional limit in seconds per generator call.
            reference_timeout: Optional reference limit. Scripts default to timeout.
            judge_timeout: Optional seconds per judge call, capped by the remaining dialogue time.
            independent_case_seeds: Derive a separate seed per generated case.
            comparison: auto uses is_accepted or exact equality. Explicit modes override is_accepted.
            abs_tol: Absolute tolerance for numeric comparison.
            rel_tol: Relative tolerance scaled by the expected magnitude.
            log_dir: Destination for text logs and per-run JSON directories.
            log_format: Save text, json or both.
            log_scope: Save all cases, failures only or none.
            random_seed: Seed for randomized testcase generation.
            verbose: Whether to print logs for accepted cases as well as failures.
            stop_on_failure: Stop on the first failure. UNCHECKED does not stop the run.
            interactive: Whether to use judge.InteractiveJudge instead of mode.
            generator: Generator .py file or dotted module name.
            naive: Reference .py file or dotted module; a script path if naive_script.
            naive_script: Whether to run the reference solver as a subprocess.
            judge: Judge .py file or dotted module name.
            mode: Non-interactive mode: random, stress, or cases.
            cases_dir: Directory of .in files and optional matching .out files.

        Returns:
            None.

        Raises:
            ValueError: If mode is unsupported, num_of_cases is negative, or
                timeout is not finite and positive.

        Time Complexity:
            O(1).

        Space Complexity:
            O(1), excluding referenced strings.
        """
        if mode not in ('random', 'stress', 'cases'):
            raise ValueError(f'Unknown tester mode: {mode}')
        if num_of_cases < 0:
            raise ValueError('num_of_cases must be non-negative')
        if not isfinite(timeout) or timeout <= 0:
            raise ValueError('timeout must be finite and positive')
        for limit in (generator_timeout, reference_timeout, judge_timeout):
            if limit is not None and (not isfinite(limit) or limit <= 0):
                raise ValueError('callback limits must be finite and positive')
        if log_format not in ('text', 'json', 'both') or log_scope not in ('all', 'failures', 'none'):
            raise ValueError('invalid logging options')
        if comparison not in _COMPARISONS or any(t < 0 or not isfinite(t) for t in (abs_tol, rel_tol)):
            raise ValueError('invalid comparison or tolerance')
        self.independent_case_seeds = independent_case_seeds
        self.comparison: Comparison = comparison
        self.abs_tol = abs_tol
        self.rel_tol = rel_tol
        self.generator_timeout = generator_timeout
        self.reference_timeout = reference_timeout
        self.judge_timeout = judge_timeout
        self.log_dir = pathlib.Path(log_dir)
        self.log_format = log_format
        self.log_scope = log_scope
        self.solution = os.fspath(solution)
        self.python_executable = os.fspath(python_executable)
        self.num_of_cases = num_of_cases
        self.timeout = timeout
        self.random_seed = random_seed
        self.verbose = verbose
        self.stop_on_failure = stop_on_failure
        self.interactive = interactive
        self.generator_path = os.fspath(generator)
        self.naive_path = os.fspath(naive)
        self.naive_script = naive_script
        self.judge_path = os.fspath(judge)
        self.mode = mode
        self.cases_dir = os.fspath(cases_dir)

    def run(self) -> bool:
        """Run all cases and print the results. Unchecked runs count as successful.

        Time Complexity:
            Sum of case execution and judging costs.
        """
        report = self.run_report(retain='none', on_case=self._print_case)
        print("\n--- Summary ---")
        for verdict, count in report.counts.items():
            print(f"{verdict.name:4}: {count}")
        if report.query_cases:
            print(f"Queries: min={report.query_min}, max={report.query_max}, mean={report.query_mean}")
        if report.json_dir:
            print(f"JSON: {report.json_dir}")
        if report.slowest_case is not None:
            print(f"Longest execution time: {report.slowest_elapsed:.4f} s  (Case #{report.slowest_case})")
        return report.passed

    def run_report(
        self,
        *,
        retain: Scope = 'all',
        on_case: Callable[[CaseResult], None] | None = None,
    ) -> RunReport:
        """Run the suite and collect results without printing a summary.

        Args:
            retain: Keep all cases, failures only, or none in memory.
            on_case: Receive each result after logging, even without retention.

        Time Complexity:
            Sum of case execution and judging costs.

        Examples:
            >>> report = Tester().run_report(retain='failures')  # doctest: +SKIP
        """
        if retain not in ('all', 'failures', 'none'):
            raise ValueError('unknown retention scope')
        start = time.perf_counter()
        fixed = self.mode == 'cases' and not self.interactive
        paths = self._fixed_paths() if fixed else None
        report = RunReport(len(paths) if paths is not None else self.num_of_cases)
        random.seed(self.random_seed)
        with _Session(self) as session:
            session.prepare()
            random.seed(self.random_seed)
            if self.log_scope != 'none':
                self.log_dir.mkdir(parents=True, exist_ok=True)
                if self.log_format != 'text':
                    report.json_dir = mkdtemp(prefix='run-', dir=self.log_dir)
            try:
                for index in range(report.planned):
                    case = session.execute(index, path=paths[index] if paths is not None else None)
                    report.add(case, retain)
                    if self.log_scope == 'all' or (self.log_scope == 'failures' and not case.passed):
                        self._dump(case, report)
                    if on_case is not None:
                        on_case(case)
                    if self.stop_on_failure and not case.passed:
                        if report.executed < report.planned:
                            report.stop_reason = 'failure'
                        break
            except BaseException:
                report.stop_reason = 'interrupted'
                raise
            finally:
                report.elapsed = time.perf_counter() - start
                if report.json_dir:
                    self._summary(report)
        return report

    def run_case(self, case_id: int = 0, *, case_seed: int | None = None) -> CaseResult:
        """Replay one generated or fixed case without logging or running earlier cases.

        Args:
            case_id: Zero-based case index.
            case_seed: Explicit seed. Otherwise enable independent_case_seeds for generated cases.

        Time Complexity:
            One case plus directory listing for fixed cases.
        """
        if case_id < 0:
            raise ValueError('negative case ID')
        fixed = not self.interactive and self.mode == 'cases'
        if not fixed and case_seed is None and not self.independent_case_seeds:
            raise ValueError('provide case_seed or enable independent_case_seeds')
        path = self._fixed_paths()[case_id] if fixed else None
        random.seed(self.random_seed)
        with _Session(self) as session:
            session.prepare()
            return session.execute(case_id, path=path, seed=case_seed)

    def run_input(self, input_data: str, *, expected_output: str | None = None) -> CaseResult:
        """Judge a saved batch input without generation, reference execution or logging.

        Args:
            input_data: Exact solver input.
            expected_output: Trusted answer. None uses is_valid or UNCHECKED.

        Time Complexity:
            One solver execution and one output check.
        """
        if self.interactive:
            raise ValueError('run_input requires a non-interactive tester')
        with _Session(self) as session:
            return session.execute(0, data=CaseData(input_data, expected_output))

    def run_reference(self, input_data: str) -> str:
        """Return the reference output or raise TesterError on helper failure.

        Time Complexity:
            One reference execution.
        """
        with _Session(self) as session:
            return session.reference(input_data)

    def validate_input(self, input_data: str) -> bool | None:
        """Call generator.is_valid_input, returning None if the hook is absent.

        Time Complexity:
            One input validation.
        """
        with _Session(self) as session:
            return session.validate(input_data)

    def check_output(self, input_data: str, output: str, expected_output: str | None = None) -> bool | None:
        """Check supplied output. Return None for unchecked output or raise TesterError on failure.

        Time Complexity:
            One output check.
        """
        with _Session(self) as session:
            return session.check(input_data, output, expected_output)

    def _fixed_paths(self) -> list[pathlib.Path]:
        path = pathlib.Path(self.cases_dir)
        if not path.is_dir():
            raise FileNotFoundError(f'cases_dir not found: {path}')
        inputs = sorted(p for p in path.glob('*.in') if p.is_file())
        if not inputs:
            raise ValueError(f'No *.in files found in {path}')
        return inputs

    @staticmethod
    def _fragments(case: CaseResult) -> list[Output]:
        parts: list[Output] = []
        if case.mode == 'interactive':
            for sender, text in case.dialogue:
                parts.append(Output(OutputType.output if sender == 'solution' else OutputType.input, text))
        else:
            for kind, value in (
                (OutputType.input, case.input_data),
                (OutputType.expected, case.expected_output),
                (OutputType.output, case.output),
            ):
                if value is not None:
                    parts.append(Output(kind, value))
        if case.stderr:
            parts.append(Output(OutputType.error, case.stderr))
        if case.diagnostic:
            parts.append(Output(OutputType.error, case.diagnostic + '\n'))
        return parts

    def _print_case(self, case: CaseResult) -> None:
        print(f"Case #{case.case_id} [judge]: {case.verdict.name}")
        if self.verbose or not case.passed:
            print(f"Solution: {case.python_executable!r} {case.solution!r}")
            for segment in self._fragments(case):
                print(f"[{segment.type.name}]\n{segment.value}", end="")

    def _summary(self, report: RunReport) -> None:
        assert report.json_dir
        _json(
            pathlib.Path(report.json_dir) / 'summary.json',
            planned=report.planned,
            executed=report.executed,
            stop_reason=report.stop_reason,
            passed=report.passed,
            elapsed=report.elapsed,
            counts={k.name: v for k, v in report.counts.items()},
            query_cases=report.query_cases,
            query_min=report.query_min,
            query_max=report.query_max,
            query_mean=report.query_mean,
            settings=dict(
                solution=self.solution,
                python_executable=self.python_executable,
                timeout=self.timeout,
                mode=self.mode,
                interactive=self.interactive,
                judge=self.judge_path,
                naive=self.naive_path,
                naive_script=self.naive_script,
                generator=self.generator_path,
                cases_dir=self.cases_dir,
                comparison=self.comparison,
                abs_tol=self.abs_tol,
                rel_tol=self.rel_tol,
                judge_timeout=self.judge_timeout,
                reference_timeout=self.reference_timeout,
                generator_timeout=self.generator_timeout,
                independent_case_seeds=self.independent_case_seeds,
                random_seed=self.random_seed,
                num_of_cases=self.num_of_cases,
                stop_on_failure=self.stop_on_failure,
            ),
        )

    def _dump(self, case: CaseResult, report: RunReport) -> None:
        stem = f"case_{case.case_id:0{len(str(report.planned - 1))}d}"
        if report.json_dir:
            payload = asdict(case)
            payload['verdict'] = case.verdict.name
            payload['dialogue'] = [dict(sender=sender, text=text) for sender, text in case.dialogue]
            _json(pathlib.Path(report.json_dir) / (stem + '.json'), **payload)
        if self.log_format != 'json':
            elapsed = case.elapsed if case.elapsed is not None else float('nan')
            header = (
                f"Case #{case.case_id}\nExecution time: {elapsed:.3f} s\nResult: {case.verdict.name}\n"
                f"Solution: {case.python_executable!r} {case.solution!r}\n"
                f"Seed: {case.random_seed} Case seed: {case.case_seed}\n"
            )
            if case.query_count is not None:
                header += f"Queries: {case.query_count} Limit: {case.query_limit}\n"
            if case.stage:
                header += f"Stage: {case.stage}\n"
            body = ''.join(f"[{seg.type.name}]\n{seg.value}" for seg in self._fragments(case))
            _save(self.log_dir / (stem + '.log'), header + body + '\n')


# ------------------------- (3) public functional API ----------------


def run_tester(**kwargs: Any) -> bool:
    """
    Run :class:`Tester` with keyword arguments.

    Args:
        **kwargs: Configuration passed to :class:`Tester`.

    Returns:
        True if all testcases pass, otherwise False.

    Time Complexity:
        Same as :meth:`Tester.run`.

    Space Complexity:
        Same as :meth:`Tester.run`.

    Examples:
        Run in a directory containing main.py, generator.py, naive.py and judge.py.

        >>> passed = run_tester(num_of_cases=20, random_seed=42)  # doctest: +SKIP
    """
    return Tester(**kwargs).run()


def record_cases(
    *,
    num_of_cases: int = 100,
    solution: str = "main.py",
    python_executable: str = sys.executable,
    timeout: float = 2.0,
    generator_timeout: float | None = None,
    reference_timeout: float | None = None,
    random_seed: int = 0,
    independent_case_seeds: bool = False,
    generator: str = 'generator.py',
    naive: str = 'naive.py',
    naive_script: bool = False,
    cases_dir: str = 'cases',
    record_with: RecordWith = 'naive',
    overwrite: bool = False,
) -> None:
    """
    Generate fixed input/output files for ``cases`` mode.

    Args:
        solution: Python solution path relative to the working directory.
        python_executable: Interpreter for the solution only.
        num_of_cases: Non-negative number of cases to record.
        timeout: Per-case timeout in seconds when running script solvers.
        generator_timeout: Optional limit in seconds per generator call.
        reference_timeout: Optional limit in seconds per reference call.
        random_seed: Seed for deterministic generation.
        independent_case_seeds: Derive a separate seed per generated case.
        generator: Generator module path or dotted name. Uses
            generate_max_testcase if present, otherwise generate_testcase.
        naive: Trusted naive solver module path or script path.
        naive_script: Whether ``naive`` should be executed as a script.
        cases_dir: Directory where ``case_*.in`` and ``case_*.out`` are written.
        record_with: Trusted solver, either ``naive`` or ``main``.
        overwrite: Replace a non-empty cases_dir when true. The directory is
            dedicated to this corpus: all previous contents are replaced, but
            only after every new input/output pair has been generated.

    Raises:
        FileExistsError: If ``cases_dir`` exists, is non-empty, and
            ``overwrite`` is false.
        ValueError: If record_with is unsupported, num_of_cases is negative,
            timeout is not finite and positive, or cases_dir is a symbolic
            link or filesystem root. Checked before modifying the output directory.
        NotADirectoryError: If cases_dir exists and is not a directory.
        Exception: Generator/reference errors propagate, leaving any previous
            corpus intact. A failing main.py raises RuntimeError with diagnostics.

    Returns:
        None. Generation uses a sibling staging directory; failed generation
        leaves the previous corpus unchanged. Installation uses two directory
        renames with rollback on an installation error, not a crash-atomic
        directory exchange. If rollback also fails, the previous corpus is
        retained in the staging directory identified in the exception note.
        Do not record concurrently into the same directory.

    Time Complexity:
        Depends on ``num_of_cases`` and on the generator and trusted solver.

    Space Complexity:
        O(N + M), where N is the largest generated input and M is the largest
        generated output. O(total new corpus size) additional disk space is
        used while retaining the previous corpus until successful installation.

    Examples:
        Generate a corpus with generator.py and naive.py, then replay it
        with main.py and judge.py.

        >>> record_cases(num_of_cases=10, cases_dir='samples')  # doctest: +SKIP
        >>> passed = run_tester(mode='cases', cases_dir='samples')  # doctest: +SKIP
    """

    def generate_stress_input(gen_mod: ModuleType) -> str:
        if hasattr(gen_mod, 'generate_max_testcase'):
            return gen_mod.generate_max_testcase()
        if not hasattr(gen_mod, 'generate_testcase'):
            raise AttributeError('generate_testcase not found in generator.py')
        return gen_mod.generate_testcase()

    if record_with not in ('naive', 'main'):
        raise ValueError(f'Unknown trusted solver: {record_with}')
    if num_of_cases < 0:
        raise ValueError('num_of_cases must be non-negative')
    if not isfinite(timeout) or timeout <= 0:
        raise ValueError('timeout must be finite and positive')

    path = pathlib.Path(cases_dir).expanduser()
    if path.is_symlink():
        raise ValueError('cases_dir must not be a symbolic link')
    path = path.resolve()
    if path == path.parent:
        raise ValueError('cases_dir must not be a filesystem root')
    if path.exists() and not path.is_dir():
        raise NotADirectoryError(f'cases_dir is not a directory: {path}')
    if path.exists() and any(path.iterdir()) and not overwrite:
        raise FileExistsError(f'{path} is non-empty; pass --overwrite to replace the recorded cases')
    config = Tester(
        generator=generator,
        naive=naive,
        generator_timeout=generator_timeout,
        reference_timeout=reference_timeout,
        naive_script=naive_script,
        timeout=timeout,
    )
    random.seed(random_seed)
    gen_mod = None if generator_timeout else _load_module(generator, 'generator.py')
    naive_mod = (
        None
        if reference_timeout or naive_script or record_with == 'main'
        else _load_module(naive, 'naive.py')
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = pathlib.Path(mkdtemp(prefix=f'.{path.name}.record-', dir=path.parent))
    backup = temporary / 'previous'
    installed = False
    session = _Session(config)
    try:
        staging = temporary / 'new'
        staging.mkdir()
        width = len(str(max(0, num_of_cases - 1)))
        for case in range(num_of_cases):
            if independent_case_seeds:
                random.seed(_case_seed(random_seed, case))
            inp = generate_stress_input(gen_mod) if gen_mod else session.generate(True)
            if record_with == 'main':
                run = _run_main(inp, timeout, solution, python_executable)
                if run.res is not Result.AC:
                    diagnostics = ''.join(item.value for item in run.logs if item.type is OutputType.error)
                    raise RuntimeError(
                        f'{solution} failed while recording case #{case}: {run.res.name}\n{diagnostics}'
                    )
                out = run.out
            elif naive_script:
                run_script = _run_script(naive, inp, reference_timeout or timeout)
                run_script.check_returncode()
                out = _decode_output(run_script.stdout)
            elif reference_timeout:
                out = session.reference(inp)
            else:
                assert naive_mod is not None
                out = naive_mod.solve(inp)
            stem = f'case_{case:0{width}d}'
            (staging / f'{stem}.in').write_text(inp, encoding='utf-8')
            (staging / f'{stem}.out').write_text(out, encoding='utf-8')

        had_previous = path.exists()
        try:
            if had_previous:
                path.rename(backup)
            staging.rename(path)
            installed = True
        except BaseException:
            if backup.exists() and not path.exists():
                try:
                    backup.rename(path)
                except BaseException as exc:
                    exc.add_note(f'Previous cases are retained at {backup}')
                    raise
            raise
        for case in range(num_of_cases):
            stem = f'case_{case:0{width}d}'
            print(f'Recorded {path / f"{stem}.in"} and {path / f"{stem}.out"}')
    finally:
        session.close()
        if installed or not backup.exists():
            shutil.rmtree(temporary)


# ------------------------- (4) internal engine ----------------------


class _Session:
    def __init__(self, tester: Tester):
        self.args = tester
        self.paths = {
            'generator': tester.generator_path or 'generator.py',
            'naive': tester.naive_path or 'naive.py',
            'judge': tester.judge_path or 'judge.py',
        }
        self.limits = {
            'generator': tester.generator_timeout,
            'naive': tester.reference_timeout,
            'judge': tester.judge_timeout,
        }
        self.helpers: dict[str, Helper] = {}
        self.workers: dict[str, Worker] = {}

    def __enter__(self) -> _Session:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        for worker in self.workers.values():
            worker.close()
        self.workers.clear()
        self.helpers.clear()

    def _helper(self, role: str) -> Helper:
        if role not in self.helpers:
            self.helpers[role] = Helper(_load_module(self.paths[role], role + '.py'))
        return self.helpers[role]

    def prepare(self) -> None:
        if not self.args.interactive and self.args.mode != 'cases':
            if self.args.generator_timeout is None:
                self._helper('generator')
            if (
                self.args.mode == 'random'
                and not self.args.naive_script
                and self.args.reference_timeout is None
            ):
                self._helper('naive')
        if self.args.judge_timeout is None and (self.args.interactive or self.args.comparison == 'auto'):
            self._helper('judge')

    def _call(self, role: str, method: str, *values: str, deadline: float = float('inf')) -> Any:
        limit = self.limits[role]
        try:
            if limit is None:
                return self._helper(role).call(method, *values)
            deadline = min(deadline, time.perf_counter() + limit)
            if role not in self.workers:
                self.workers[role] = Worker(self.paths[role])
            return self.workers[role].call(method, values, deadline)
        except (Exception, SystemExit) as exc:
            if role in self.workers:
                self.workers.pop(role).close()
            verdict = {
                'generator': Result.GENERATOR_ERROR,
                'naive': Result.REFERENCE_ERROR,
                'judge': Result.JUDGE_ERROR,
            }[role]
            raise TesterError(verdict, f'{role}.{method}', exc) from exc

    def generate(self, stress: bool) -> str:
        return self._call('generator', 'generate_max_testcase' if stress else 'generate_testcase')

    def interact(self, case: CaseResult, deadline: float, line: str | None = None) -> dict[str, Any]:
        if line is None:
            state = self._call('judge', 'InteractiveJudge', deadline=deadline)
        else:
            state = self._call('judge', 'next_input', line, deadline=deadline)
        for key in ('query_count', 'query_limit'):
            value = state[key]
            if value is not None and (type(value) is not int or value < 0):
                raise TesterError(Result.JUDGE_ERROR, key, ValueError('expected a non-negative integer'))
        case.query_count = state['query_count']
        case.query_limit = state['query_limit']
        answer = state['final_answer']
        case.final_answer = None if answer is None else str(answer)
        if (
            case.query_limit is not None
            and case.query_count is not None
            and case.query_count > case.query_limit
        ):
            raise TesterError(
                Result.QLE, 'query_limit', ValueError(f'{case.query_count} > {case.query_limit}')
            )
        if state['protocol_error']:
            raise TesterError(Result.WA, 'protocol', ValueError(str(state['protocol_error'])))
        return state

    def reference(self, inp: str) -> str:
        if not self.args.naive_script:
            return self._call('naive', 'solve', inp)
        try:
            run = _run_script(self.args.naive_path, inp, self.args.reference_timeout or self.args.timeout)
            if run.returncode:
                raise RuntimeError(f'exit {run.returncode}: {_decode_output(run.stderr, errors="replace")}')
            return _decode_output(run.stdout)
        except Exception as exc:
            raise TesterError(Result.REFERENCE_ERROR, self.args.naive_path, exc) from exc

    def validate(self, inp: str) -> bool | None:
        return self._call('generator', 'is_valid_input', inp)

    def check(self, inp: str, out: str, exp: str | None) -> bool | None:
        if exp is None:
            return self._call('judge', 'is_valid', inp, out)
        if self.args.comparison != 'auto':
            return self._compare(out, exp)
        return self._call('judge', 'is_accepted', inp, out, exp)

    def execute(
        self,
        index: int,
        *,
        path: pathlib.Path | None = None,
        data: CaseData | None = None,
        seed: int | None = None,
    ) -> CaseResult:
        args = self.args
        mode = 'interactive' if args.interactive else 'input' if data is not None else args.mode
        case = CaseResult(index, Result.RE, args.solution, args.python_executable, mode, args.random_seed)
        if data is None and path is None:
            if seed is None and args.independent_case_seeds:
                seed = _case_seed(args.random_seed, index)
            if seed is not None:
                case.case_seed = seed
                random.seed(seed)
        try:
            if args.interactive:
                run = self._run_interactive(case)
            else:
                if path is not None:
                    case.filename = path.name
                    data = self._read_fixed(path)
                if data is not None:
                    case.input_data, case.expected_output = data.inp, data.expected
                else:
                    case.input_data = self.generate(args.mode == 'stress')
                    if args.mode == 'random':
                        case.expected_output = self.reference(case.input_data)
                run = _run_main(case.input_data, args.timeout, args.solution, args.python_executable)
            case.verdict = run.res
            case.elapsed = run.elapsed if isfinite(run.elapsed) else None
            case.output = run.out
            case.stderr = run.stderr
            case.diagnostic = run.diagnostic
            case.timed_out = case.timed_out or run.res == Result.TLE
            if run.res in (Result.RE, Result.TLE):
                case.stage = 'solution'
            if not args.interactive and run.res == Result.AC:
                assert case.input_data is not None
                accepted = self.check(case.input_data, run.out, case.expected_output)
                case.verdict = Result.UNCHECKED if accepted is None else Result.AC if accepted else Result.WA
        except TesterError as exc:
            case.verdict = exc.verdict
            case.diagnostic = str(exc)
            case.stage = exc.stage
            case.timed_out = exc.timed_out
        return case

    def _compare(self, out: str, exp: str) -> bool:
        mode = self.args.comparison
        if mode == 'exact':
            return out == exp
        if mode == 'unordered_lines':
            return Counter(out.splitlines()) == Counter(exp.splitlines())
        actual, expected = out.split(), exp.split()
        if len(actual) != len(expected):
            return False
        if mode == 'tokens':
            return actual == expected
        if mode == 'unordered_tokens':
            return Counter(actual) == Counter(expected)
        try:
            for a, b in zip(actual, expected):
                x, y = float(a), float(b)
                if not isfinite(x) or not isfinite(y) or abs(x - y) > max(self.args.abs_tol, self.args.rel_tol * abs(y)):
                    return False
        except ValueError:
            return False
        return True

    @staticmethod
    def _read_fixed(path: pathlib.Path) -> CaseData:
        out = path.with_suffix('.out')
        return CaseData(
            path.read_text(encoding='utf-8'), out.read_text(encoding='utf-8') if out.is_file() else None
        )

    def _run_interactive(self, case: CaseResult) -> MainRun:
        """Run one line-based dialogue, with concurrent pipe I/O and a deadline.

        Isolated judge calls also observe the remaining dialogue budget.
        """
        timeout = self.args.timeout
        solution = self.args.solution
        logs: list[Output] = []
        errors: list[str] = []
        diagnostic = None
        events: Queue[tuple[str, str]] = Queue()
        replies: Queue[str | None] = Queue()
        threads: list[Thread] = []
        proc: subprocess.Popen[str] | None = None
        start = time.perf_counter()
        deadline = start + timeout
        result = Result.RE
        elapsed = float('nan')
        try:
            state = self.interact(case, deadline)
            initial = state['message']
            logs.append(Output(OutputType.input, initial))
            proc = subprocess.Popen(
                _command(solution, self.args.python_executable),
                text=True,
                encoding='utf-8',
                bufsize=1,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=os.name == 'posix',
            )
            assert proc.stdin is not None and proc.stdout is not None and proc.stderr is not None
            stdin, stdout, stderr = proc.stdin, proc.stdout, proc.stderr

            def read_output() -> None:
                try:
                    for line in stdout:
                        events.put(('line', line))
                except Exception as exc:
                    events.put(('error', f'Stdout read failed: {exc}\n'))
                finally:
                    events.put(('stdout_eof', ''))

            def read_errors() -> None:
                try:
                    while True:
                        text = stderr.read(65536)
                        if not text:
                            break
                        events.put(('stderr', text))
                except Exception as exc:
                    events.put(('error', f'Stderr read failed: {exc}\n'))
                finally:
                    events.put(('stderr_eof', ''))

            def write_input() -> None:
                try:
                    while True:
                        reply = replies.get()
                        if reply is None:
                            break
                        stdin.write(reply)
                        stdin.flush()
                except BrokenPipeError:
                    # A solver may finish without consuming the final response.
                    pass
                except Exception as exc:
                    events.put(('error', f'Stdin write failed: {exc}\n'))
                finally:
                    try:
                        stdin.close()
                    except BrokenPipeError:
                        pass

            threads = [Thread(target=target, daemon=True) for target in (read_output, read_errors, write_input)]
            for thread in threads:
                thread.start()
            replies.put(initial)
            if state['finished']:
                replies.put(None)
            open_readers = 2
            while open_readers:
                remaining = deadline - time.perf_counter()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired(proc.args, timeout)
                try:
                    kind, text = events.get(timeout=remaining)
                except Empty:
                    raise subprocess.TimeoutExpired(proc.args, timeout) from None
                if kind == 'line':
                    logs.append(Output(OutputType.output, text))
                    if not state['finished']:
                        state = self.interact(case, deadline, text)
                        reply = state['message']
                        if time.perf_counter() >= deadline:
                            raise subprocess.TimeoutExpired(proc.args, timeout)
                        logs.append(Output(OutputType.input, reply))
                        replies.put(reply)
                        if state['finished']:
                            replies.put(None)
                elif kind == 'stderr':
                    errors.append(text)
                    logs.append(Output(OutputType.error, text))
                elif kind == 'error':
                    raise RuntimeError(text)
                else:
                    open_readers -= 1
                    if kind == 'stdout_eof':
                        replies.put(None)
            remaining = deadline - time.perf_counter()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(proc.args, timeout)
            returncode = proc.wait(timeout=remaining)
            elapsed = time.perf_counter() - start
            if elapsed >= timeout:
                raise subprocess.TimeoutExpired(proc.args, timeout)
            if returncode:
                diagnostic = f'{solution} exited with status {returncode}'
                result, elapsed = Result.RE, float('nan')
            else:
                result = Result.AC if state['finished'] and state['accepted'] else Result.WA
        except subprocess.TimeoutExpired:
            result, elapsed = Result.TLE, timeout
            diagnostic = 'Execution timed out'
        except TesterError as exc:
            case.stage = exc.stage
            case.timed_out = exc.timed_out
            result, diagnostic = exc.verdict, str(exc)
            if result in (Result.WA, Result.QLE):
                elapsed = time.perf_counter() - start
        except Exception as exc:
            result = Result.RE
            case.stage = 'solution'
            elapsed = float('nan')
            diagnostic = f'{case.stage}: {type(exc).__name__}: {exc}'
        finally:
            if proc is not None:
                # The POSIX session belongs only to this testcase, including any
                # descendants that inherited its pipes. Never leave a timed-out
                # solver behind or wait indefinitely for those pipes to close.
                readers_alive = any(thread.is_alive() for thread in threads[:2])
                if os.name == 'posix' and (proc.poll() is None or readers_alive):
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                elif proc.poll() is None:
                    proc.kill()
                proc.wait()
                replies.put(None)
                for thread in threads:
                    thread.join(timeout=1.0)
                if all(not thread.is_alive() for thread in threads):
                    for stream in (proc.stdin, proc.stdout, proc.stderr):
                        if stream is not None:
                            stream.close()
                # Preserve diagnostics emitted while the process was being stopped.
                while True:
                    try:
                        kind, text = events.get_nowait()
                    except Empty:
                        break
                    if kind in ('stderr', 'error'):
                        logs.append(Output(OutputType.error, text))
                        if kind == 'stderr':
                            errors.append(text)
                        elif result is Result.AC:
                            diagnostic = text
                            result, elapsed = Result.RE, float('nan')
                    elif kind == 'line':
                        logs.append(Output(OutputType.output, text))
        out = ''.join(item.value for item in logs if item.type is OutputType.output)
        case.dialogue = [
            ('solution' if entry.type == OutputType.output else 'judge', entry.value)
            for entry in logs
            if entry.type != OutputType.error
        ]
        return MainRun(out, elapsed, result, logs, ''.join(errors), diagnostic)


def _run_main(
    inp: str, timeout: float, solution: str = "main.py", python_executable: str = sys.executable
) -> MainRun:
    """
    Run ``main.py`` once and classify subprocess-level failures.

    Args:
        inp: Input text.
        timeout: Per-case timeout in seconds.

    Returns:
        Captured output, elapsed time, subprocess-level result, and log
        fragments.

    Time Complexity:
        Depends on ``main.py`` and the timeout.

    Space Complexity:
        O(N), where N is the captured stdout or stderr length.
    """
    logs: list[Output] = []
    start = time.perf_counter()
    try:
        run = _run_script(solution, inp, timeout, python_executable)
    except subprocess.TimeoutExpired as exc:
        output = exc.output or b''
        error = exc.stderr or b''
        out = _decode_output(output, errors='replace')
        err = _decode_output(error, errors='replace')
        logs.append(Output(OutputType.output, out))
        if err:
            logs.append(Output(OutputType.error, err))
        logs.append(Output(OutputType.error, 'Execution timed out\n'))
        return MainRun(out, timeout, Result.TLE, logs, err, 'Execution timed out')
    except OSError as exc:
        logs.append(Output(OutputType.error, f'{exc}\n'))
        return MainRun('', float('nan'), Result.RE, logs, diagnostic=str(exc))
    elapsed = time.perf_counter() - start
    invalid_output = False
    try:
        out = _decode_output(run.stdout)
    except UnicodeDecodeError:
        out = _decode_output(run.stdout, errors='replace')
        invalid_output = True
    logs.append(Output(OutputType.output, out))
    err = _decode_output(run.stderr, errors='replace')
    if err:
        logs.append(Output(OutputType.error, err))
    before_diagnostics = len(logs)
    if run.returncode or invalid_output:
        if run.returncode:
            logs.append(Output(OutputType.error, f'{solution} exited with status {run.returncode}\n'))
        if invalid_output:
            logs.append(Output(OutputType.error, 'Stdout is not valid UTF-8\n'))
        return MainRun(
            out, float('nan'), Result.RE, logs, err, ''.join(x.value for x in logs[before_diagnostics:])
        )
    return MainRun(out, elapsed, Result.AC, logs, err)


def _decode_output(data: bytes | str | None, errors: Literal['strict', 'replace'] = 'strict') -> str:
    """Decode captured text with the former runner's universal-newline rules."""
    text = data.decode('utf-8', errors=errors) if isinstance(data, bytes) else data or ''
    return text.replace('\r\n', '\n').replace('\r', '\n')


def _command(script: str, executable: str) -> list[str]:
    return [executable, '--', script]


def _run_script(
    script: str, inp: str, timeout: float, executable: str = sys.executable
) -> subprocess.CompletedProcess[bytes]:
    """Run a batch solver and stop its owned POSIX process group on failure.

    Bytes are retained for diagnostics, including incomplete UTF-8 at a timeout.
    Trusted reference failures are left to the caller to classify or propagate.
    """
    start = time.perf_counter()
    with subprocess.Popen(
        _command(script, executable),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=os.name == 'posix',
    ) as proc:
        communication_done = False
        try:
            out, err = proc.communicate(
                inp.encode('utf-8'), timeout=max(0.0, timeout - (time.perf_counter() - start))
            )
            communication_done = True
            if time.perf_counter() - start >= timeout:
                raise subprocess.TimeoutExpired(proc.args, timeout, output=out, stderr=err)
        except BaseException as exc:
            if isinstance(exc, subprocess.TimeoutExpired):
                exc.timeout = timeout
            if os.name == 'posix' and (proc.poll() is None or not communication_done):
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                except PermissionError:
                    # Some sandboxes report EPERM for a process group whose
                    # leader exited between poll() and killpg().
                    if proc.poll() is None:
                        raise
            elif proc.poll() is None:
                proc.kill()
            proc.wait()
            raise
        return subprocess.CompletedProcess(proc.args, proc.wait(), out, err)


def _save(path: pathlib.Path, content: str) -> None:
    with NamedTemporaryFile('w', encoding='utf-8', dir=path.parent, delete=False) as fh:
        temporary = pathlib.Path(fh.name)
        try:
            fh.write(content)
            fh.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def _json(path: pathlib.Path, **data: Any) -> None:
    _save(path, json.dumps(dict(version=1, **data), ensure_ascii=False, allow_nan=False) + '\n')


# -------------------- (5) CLI wrapper --------------------------------


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Run the CP tester as CLI.")
    p.add_argument("-n", "--num-of-cases", type=int, default=100)
    p.add_argument("-t", "--timeout", type=float, default=2.0)
    p.add_argument("-r", "--random-seed", type=int, default=0)
    p.add_argument("-v", "--verbose", action="store_true")
    p.add_argument("-s", "--stop-on-failure", action="store_true")
    p.add_argument("-i", "--interactive", action="store_true")
    p.add_argument("--independent-case-seeds", action="store_true")
    p.add_argument("--comparison", choices=_COMPARISONS, default="auto")
    p.add_argument("--abs-tol", type=float, default=1e-9)
    p.add_argument("--rel-tol", type=float, default=1e-9)
    p.add_argument("--generator-timeout", type=float)
    p.add_argument("--reference-timeout", type=float)
    p.add_argument("--judge-timeout", type=float)
    p.add_argument("--log-dir", default="log")
    p.add_argument("--log-scope", choices=("all", "failures", "none"), default="all")
    p.add_argument("--log-format", choices=("text", "json", "both"), default="text")
    p.add_argument("--solution", default="main.py")
    p.add_argument("--python-executable", default=sys.executable)
    p.add_argument("--generator", default="generator.py")
    p.add_argument("--naive", default="naive.py")
    p.add_argument("--naive-script", action="store_true")
    p.add_argument("--judge", default="judge.py")
    p.add_argument("--mode", choices=("random", "stress", "cases"), default="random")
    p.add_argument("--cases-dir", default="cases")
    p.add_argument("--record", action="store_true")
    p.add_argument("--record-with", choices=("naive", "main"), default="naive")
    p.add_argument("--overwrite", action="store_true")
    ns = p.parse_args()
    options = vars(ns).copy()
    for key in ('record', 'record_with', 'overwrite'):
        options.pop(key)
    if ns.record:
        for key in (
            'interactive',
            'mode',
            'judge',
            'judge_timeout',
            'log_dir',
            'log_scope',
            'log_format',
            'stop_on_failure',
            'verbose',
            'comparison',
            'abs_tol',
            'rel_tol',
        ):
            options.pop(key)
        try:
            record_cases(**options, record_with=ns.record_with, overwrite=ns.overwrite)
        except FileExistsError as exc:
            print(f'Recording aborted: {exc}', file=sys.stderr)
            raise SystemExit(1) from exc
    elif not run_tester(**options):
        raise SystemExit(1)
