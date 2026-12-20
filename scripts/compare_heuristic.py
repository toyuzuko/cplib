"""Compare two local solvers, running every (case, solver) in its own guard.

The problem directory supplies scenario.generate_case(rng), benchmark.solve(
case, variant, seed, iterations, timer, stats, **parameters) and score.validate_and_score(
case, solution). With --input-dir the worker reads NNNN.txt as the case
string instead of calling scenario.generate_case. Examples in
test/local/heuristic include simulated_annealing (iterations count proposals),
grid_beam (iterations count path steps), ahc001 and ahc002.
"""

from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import csv
from dataclasses import asdict
from datetime import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import pickle
import random
import signal
from statistics import mean, median
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
GUARD = [sys.executable, str(ROOT / 'scripts/run_guard.py')]
DEFAULT_PYTHON = ROOT / '.venv/bin/python'


def solve_one(problem, variant, case_seed, solver_seed, iterations, seconds, parameters=None, input_dir=None):
    """Called in a fresh guarded process. Only the solver contributes to elapsed."""
    sys.path[:0] = [str(ROOT), str(problem)]
    from cplib.heuristic import SearchStats, TimeManager
    import benchmark
    import score

    if input_dir is None:
        import scenario
        case = scenario.generate_case(random.Random(case_seed))
    else:
        case = (Path(input_dir) / f'{case_seed:04d}.txt').read_text(encoding='utf-8')
    digest = hashlib.sha256(pickle.dumps(case, protocol=4)).hexdigest()
    # Keep the grader's input intact even for a solver that reuses the board.
    original = deepcopy(case)
    stats = SearchStats()
    start = time.perf_counter()
    timer = None if seconds is None else TimeManager(seconds, start_time=start)
    solution = benchmark.solve(case, variant, solver_seed, iterations, timer, stats, **(parameters or {}))
    elapsed = time.perf_counter() - start
    row = dict(elapsed=elapsed, digest=digest, stats=asdict(stats))
    try:
        value = score.validate_and_score(original, solution)
        if not math.isfinite(value):
            raise ValueError('Non-finite score')
    except ValueError as exc:
        return dict(row, status='WA', error=str(exc))
    return dict(row, status='OK', score=value)


def wait_for_guard():
    """Check also after failures. A competing launcher may win the next lock."""
    if 'CPLIB_CASE_GROUPS' in os.environ:
        raise SystemExit('run this command directly, as it acquires the guard for each case')
    while True:
        result = subprocess.run([*GUARD, '--status'], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        if result.returncode != 75:
            if result.returncode:
                raise RuntimeError(result.stderr.decode(errors='replace'))
            return
        time.sleep(0.5)


def run_case(params, python, tle):
    with tempfile.TemporaryDirectory(prefix='cplib-compare-') as tmp:
        output = Path(tmp) / 'result.json'
        log = Path(tmp) / 'run.log'
        cmd = [*GUARD, '--tle', str(tle), '--', python, str(Path(__file__).resolve()),
               '--worker', json.dumps(params), str(output)]
        while True:
            wait_for_guard()
            with log.open('wb') as out:
                proc = subprocess.Popen(cmd, cwd=ROOT, env=dict(os.environ, PYTHONHASHSEED='0'),
                                        stdin=subprocess.DEVNULL, stdout=out, stderr=out)
                try:
                    code = proc.wait()
                except KeyboardInterrupt:
                    proc.send_signal(signal.SIGINT)
                    proc.wait()
                    wait_for_guard()
                    raise
            if code != 75:
                break
        if code or not output.exists():
            wait_for_guard()
            if code in (130, 143):
                raise KeyboardInterrupt
            with log.open('rb') as f:
                f.seek(max(0, log.stat().st_size - 1500))
                error = f.read().decode(errors='replace').strip()
            return dict(status='TLE' if code == 124 else 'RE', error=error)
        row = json.loads(output.read_text())
        if row['status'] != 'OK':
            wait_for_guard()
        return row


def summarize(pairs, minimize):
    """Use only matching successful pairs for all score and timing comparisons."""
    valid = [p for p in pairs if all(row['status'] == 'OK' for row in p)
             and p[0]['digest'] == p[1]['digest']]
    gains = [(a['score'] - b['score'] if minimize else b['score'] - a['score']) for a, b in valid]
    summary = dict(pairs=len(pairs), compared=len(valid),
                   wins=sum(x > 0 for x in gains), ties=gains.count(0),
                   losses=sum(x < 0 for x in gains), mean_gain=mean(gains) if gains else None)
    for i, role in enumerate(('baseline', 'candidate')):
        metrics = dict(statuses=dict(Counter(pair[i]['status'] for pair in pairs)))
        if valid:
            scores = [pair[i]['score'] for pair in valid]
            elapsed = [pair[i]['elapsed'] for pair in valid]
            attempts = sum(pair[i]['stats']['total']['attempts'] for pair in valid)
            metrics.update(mean=mean(scores), median=median(scores),
                           worst=(max if minimize else min)(scores), mean_seconds=mean(elapsed),
                           attempts_per_second=attempts/sum(elapsed) if attempts and sum(elapsed) else None)
        summary[role] = metrics
    return summary


def write_report(directory, config, pairs):
    summary = summarize(pairs, config['minimize'])
    data = dict(config=config, summary=summary, cases=pairs)
    (directory / 'results.json').write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
    with (directory / 'cases.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['case_seed', 'solver_seed', 'variant', 'status', 'score', 'elapsed',
                         'attempts', 'accepted', 'improvements', 'best_updates', 'error'])
        for pair in pairs:
            for row in pair:
                counts = row.get('stats', {}).get('total', {})
                writer.writerow([row['case_seed'], row['solver_seed'], row['variant'], row['status'],
                                 row.get('score'), row.get('elapsed'), counts.get('attempts'),
                                 counts.get('accepted'), counts.get('improvements'),
                                 counts.get('best_updates'), row.get('error')])
    return summary


def load_parameters(path):
    try:
        params = json.loads(Path(path).read_text(encoding='utf-8'))
        json.dumps(params, allow_nan=False)
    except (OSError, ValueError) as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc
    if not isinstance(params, dict) or any(not name.isidentifier() for name in params):
        raise argparse.ArgumentTypeError('expected a JSON object of keyword arguments')
    return params


def parse_common(parser, argv):
    parser.add_argument('problem', type=Path)
    parser.add_argument('--cases', type=int, default=10)
    parser.add_argument('--case-seed', type=int, default=0, help='First input seed, incremented per case')
    parser.add_argument('--input-dir', type=Path, help='Read numbered inputs starting at the case seed (0000.txt, ...)')
    parser.add_argument('--solver-seed', type=int, default=0, help='Same solver seed for all settings')
    budget = parser.add_mutually_exclusive_group(required=True)
    budget.add_argument('--iterations', type=int, help='Work limit per case in the units defined by the solver')
    budget.add_argument('--seconds', type=float, help='Soft solver time budget per case')
    parser.add_argument('--tle', type=float, default=10, help='Hard limit including setup and scoring')
    parser.add_argument('--minimize', action='store_true')
    parser.add_argument('--python', default=str(DEFAULT_PYTHON) if DEFAULT_PYTHON.exists() else sys.executable)
    parser.add_argument('--output', type=Path, help='New directory for the run report')
    args = parser.parse_args(argv)
    if args.cases <= 0 or (args.iterations is not None and args.iterations <= 0):
        parser.error('cases and iterations must be positive')
    if not math.isfinite(args.tle) or args.tle <= 0:
        parser.error('tle must be positive and finite')
    if args.seconds is not None and not 0 < args.seconds < args.tle:
        parser.error('seconds must be positive and below tle')
    problem = args.problem.resolve()
    for filename in ('benchmark.py', 'score.py'):
        if not (problem / filename).is_file():
            parser.error(f'missing {problem / filename}')
    if args.input_dir is None:
        if not (problem / 'scenario.py').is_file():
            parser.error('supply --input-dir for problems without scenario.py')
    else:
        count = args.cases + getattr(args, 'validation_cases', 0)
        for i in range(args.case_seed, args.case_seed + count):
            path = args.input_dir / f'{i:04d}.txt'
            if not path.is_file():
                parser.error(f'missing {path}')
        args.input_dir = str(args.input_dir.resolve())
    args.problem = str(problem)
    args.output = str(args.output or ROOT / 'output/heuristic' / datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    return args


def run_variants(args, seed, variants, offset):
    """Rotate execution order but return each row at its original index."""
    rows = [None] * len(variants)
    for i in range(len(variants)):
        index = (offset + i) % len(variants)
        variant, parameters = variants[index]
        params = dict(problem=args.problem, variant=variant, case_seed=seed, solver_seed=args.solver_seed,
                      iterations=args.iterations, seconds=args.seconds, parameters=parameters, input_dir=args.input_dir)
        row = run_case(params, args.python, args.tle)
        rows[index] = dict(row, variant=variant, case_seed=seed, solver_seed=args.solver_seed,
                           parameters=parameters)
    if len({row['digest'] for row in rows if row['status'] == 'OK'}) > 1:
        for row in rows:
            if row['status'] == 'OK':
                row.update(status='MISMATCH', error='Generated inputs differ')
    print(seed, *(row['score'] if row['status'] == 'OK' else row['status'] for row in rows), flush=True)
    return rows


def run_pairs(args, first_seed, count, baseline, candidate):
    pairs = []
    for i in range(count):
        pairs.append(run_variants(args, first_seed + i, [baseline, candidate], i))
    return pairs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True)
    parser.add_argument('--candidate', required=True)
    parser.add_argument('--baseline-params', type=load_parameters, default={}, help='JSON file of solver parameters')
    parser.add_argument('--candidate-params', type=load_parameters, default={}, help='JSON file of solver parameters')
    args = parse_common(parser, argv)
    directory = Path(args.output)
    directory.mkdir(parents=True, exist_ok=False)
    pairs = run_pairs(args, args.case_seed, args.cases, (args.baseline, args.baseline_params),
                      (args.candidate, args.candidate_params))
    summary = write_report(directory, vars(args), pairs)
    print(json.dumps(summary, indent=2))
    print(directory)
    return int(summary['compared'] != args.cases)


if __name__ == '__main__':
    if sys.argv[1:2] == ['--worker']:
        if 'CPLIB_CASE_GROUPS' not in os.environ:
            sys.exit('Worker requires run_guard.py')
        try:
            result = solve_one(**json.loads(sys.argv[2]))
        except SystemExit as exc:
            raise RuntimeError('Solver exited before validation') from exc
        Path(sys.argv[3]).write_text(json.dumps(result, allow_nan=False))
    else:
        sys.exit(main())
