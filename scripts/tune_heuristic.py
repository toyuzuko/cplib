r"""Tune keyword arguments of benchmark.solve on shared inputs and fresh validation cases.

Run from the repository root, for example with the Max-Cut benchmark:

    python3 scripts/tune_heuristic.py test/local/heuristic/simulated_annealing \
        --variant hybrid --grid test/local/heuristic/simulated_annealing/hybrid.json \
        --cases 8 --validation-cases 8 --baseline fixed --iterations 5000

Each grid key maps to a nonempty list of values. The objective is the mean
raw score on all tuning inputs. Failed settings cannot win. Ties favor the
first setting in grid order. Validation only runs after selection.
Read ranking.csv for the settings, results.json for per-case results and
best.json for the selected parameters. A failed setting makes the command
exit with a nonzero status even when other settings succeeded.
"""

from __future__ import annotations

import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
from random import Random
from statistics import mean, median

if __package__:
    from . import compare_heuristic as compare
else:
    import compare_heuristic as compare


def settings(grid, trials=None, seed=0):
    """Enumerate the product or sample without materializing a large grid."""
    if not grid or any(not isinstance(values, list) or not values for values in grid.values()):
        raise ValueError('each parameter needs a nonempty list of choices')
    if any(isinstance(value, (dict, list)) for values in grid.values() for value in values):
        raise ValueError('grid choices must be JSON scalars')
    if any(len(set(values)) != len(values) for values in grid.values()):
        raise ValueError('duplicate choices for the same parameter')
    pools = tuple(grid.values())
    size = math.prod(map(len, pools))
    if trials is not None and not 1 <= trials <= size:
        raise ValueError(f'trials must be between 1 and {size}')
    indices = range(size) if trials is None else sorted(Random(seed).sample(range(size), trials))
    for index in indices:
        values = []
        for options in reversed(pools):
            index, j = divmod(index, len(options))
            values.append(options[j])
        yield dict(zip(grid, reversed(values)))


def rank(cases, minimize):
    """Require a successful score for every input, retaining failed runs for diagnosis."""
    results = []
    for index, rows in enumerate(zip(*cases, strict=True)):
        statuses = Counter(row['status'] for row in rows)
        item = dict(index=index, parameters=rows[0]['parameters'], statuses=dict(statuses))
        if statuses['OK'] == len(rows):
            scores = [row['score'] for row in rows]
            item.update(mean=mean(scores), median=median(scores), worst=(max if minimize else min)(scores),
                        mean_seconds=mean(row['elapsed'] for row in rows))
        results.append(item)
    results.sort(key=lambda r: (r['mean'] if minimize else -r['mean']) if 'mean' in r else math.inf)
    return results


def write_results(directory, args, cases, ranking):
    best = ranking[0]['parameters'] if 'mean' in ranking[0] else None
    report = dict(config=vars(args), ranking=ranking, best=best, cases=cases)
    (directory / 'results.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    with (directory / 'ranking.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['index', 'mean', 'median', 'worst', 'mean_seconds', 'statuses', 'parameters'])
        for item in ranking:
            writer.writerow([item['index'], item.get('mean'), item.get('median'), item.get('worst'),
                             item.get('mean_seconds'), json.dumps(item['statuses']), json.dumps(item['parameters'])])
    if best is not None:
        (directory / 'best.json').write_text(json.dumps(best, indent=2, allow_nan=False) + '\n')
    return best


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--variant', required=True)
    parser.add_argument('--grid', required=True, type=compare.load_parameters, help='JSON file of parameter choices')
    parser.add_argument('--trials', type=int, help='Sample this many settings without replacement')
    parser.add_argument('--sampling-seed', type=int, default=0)
    parser.add_argument('--validation-cases', type=int, default=0, help='Compare on subsequent, unused case seeds')
    parser.add_argument('--baseline', help='Validation baseline, defaults to the unmodified variant')
    args = compare.parse_common(parser, argv)
    if args.validation_cases < 0:
        parser.error('validation-cases must be non-negative')
    if args.baseline and not args.validation_cases:
        parser.error('supply a positive --validation-cases count with --baseline')
    try:
        variants = [(args.variant, params) for params in settings(args.grid, args.trials, args.sampling_seed)]
    except (ValueError, OverflowError) as exc:
        parser.error(str(exc))
    directory = Path(args.output)
    directory.mkdir(parents=True, exist_ok=False)
    print(directory, flush=True)
    cases = [compare.run_variants(args, args.case_seed + i, variants, i) for i in range(args.cases)]
    ranking = rank(cases, args.minimize)
    best = write_results(directory, args, cases, ranking)
    if best is None:
        print('No setting succeeded on all inputs.')
        return 1
    print('Best mean', ranking[0]['mean'], json.dumps(best), flush=True)
    failed = sum('mean' not in entry for entry in ranking)
    if failed:
        print('Excluded incomplete settings', failed)
    if args.validation_cases:
        validation = directory / 'validation'
        validation.mkdir()
        start = args.case_seed + args.cases
        baseline = args.baseline or args.variant
        pairs = compare.run_pairs(args, start, args.validation_cases, (baseline, {}), (args.variant, best))
        config = dict(vars(args), baseline=baseline, candidate=args.variant, candidate_params=best,
                      output=str(validation), cases=args.validation_cases, case_seed=start)
        summary = compare.write_report(validation, config, pairs)
        print(json.dumps(summary, indent=2))
        if summary['compared'] != args.validation_cases:
            return 1
    return int(bool(failed))


if __name__ == '__main__':
    raise SystemExit(main())
