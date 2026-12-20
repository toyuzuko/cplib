import csv
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from scripts import compare_heuristic as compare


def ok(score, digest='same'):
    return dict(status='OK', score=score, digest=digest, elapsed=0.5,
                stats={'total': {'attempts': 100, 'accepted': 7}})


class ComparisonTest(unittest.TestCase):
    def test_numbered_input_skips_generator(self):
        solve = Mock(return_value='answer')
        score = Mock(return_value=123)
        modules = {
            'benchmark': SimpleNamespace(solve=solve),
            'scenario': None,
            'score': SimpleNamespace(validate_and_score=score),
        }
        with (tempfile.TemporaryDirectory() as folder, patch.dict(sys.modules, modules),
              patch.object(sys, 'path', sys.path.copy())):
            (Path(folder) / '0007.txt').write_text('case 7\n')
            result = compare.solve_one(folder, 'beam', 7, 42, 20, None, input_dir=folder)
        self.assertEqual(result['score'], 123)
        self.assertEqual(solve.call_args.args[:4], ('case 7\n', 'beam', 42, 20))
        score.assert_called_once_with('case 7\n', 'answer')

    def test_paired_scores_and_direction(self):
        pairs = [
            [ok(1), ok(8)], [ok(5), ok(4)], [ok(2), ok(2)], [ok(10), ok(12)],
            [ok(500), dict(status='TLE')], [dict(status='RE'), ok(900)],
            [ok(100), ok(1, 'different')],
        ]
        report = compare.summarize(pairs, minimize=False)
        self.assertEqual(report['compared'], 4)
        self.assertEqual((report['wins'], report['ties'], report['losses']), (2, 1, 1))
        self.assertEqual(report['mean_gain'], 2)
        self.assertEqual(report['baseline']['worst'], 1)
        self.assertEqual(report['candidate']['mean'], 6.5)
        self.assertEqual(report['candidate']['median'], 6)
        self.assertEqual(report['candidate']['attempts_per_second'], 200)
        self.assertEqual(report['candidate']['statuses']['TLE'], 1)
        report = compare.summarize(pairs, minimize=True)
        self.assertEqual((report['wins'], report['ties'], report['losses']), (1, 1, 2))
        self.assertEqual(report['mean_gain'], -2)
        self.assertEqual(report['candidate']['worst'], 12)

    def test_no_valid_pairs(self):
        report = compare.summarize([[dict(status='WA'), dict(status='TLE')]], False)
        self.assertEqual(report['compared'], 0)
        self.assertIsNone(report['mean_gain'])
        self.assertNotIn('mean', report['baseline'])

    def test_report_fields(self):
        pair = [dict(ok(3), variant='old', case_seed=2, solver_seed=123),
                dict(status='WA', variant='new', case_seed=2, solver_seed=123, error='bad output')]
        with tempfile.TemporaryDirectory() as td:
            directory = Path(td)
            summary = compare.write_report(directory, dict(minimize=False), [pair])
            report = json.loads((directory / 'results.json').read_text())
            self.assertEqual(report['summary'], summary)
            self.assertEqual(report['cases'], [pair])
            with (directory / 'cases.csv').open() as f:
                first, second = csv.DictReader(f)
            self.assertEqual((first['score'], first['attempts'], first['solver_seed']), ('3', '100', '123'))
            self.assertEqual((second['score'], second['error']), ('', 'bad output'))

    def test_guard_busy_retry_and_timeout(self):
        with (patch.object(compare, 'wait_for_guard') as check,
              patch.object(compare.subprocess, 'Popen') as launch):
            launch.side_effect = [Mock(wait=lambda: 75), Mock(wait=lambda: 124)]
            result = compare.run_case({'variant': 'a'}, 'python', 3.5)
        self.assertEqual(result['status'], 'TLE')
        self.assertEqual(check.call_count, 3)
        for call in launch.call_args_list:
            self.assertEqual(call.args[0][:6], [*compare.GUARD, '--tle', '3.5', '--', 'python'])
