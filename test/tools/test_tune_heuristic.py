"""Check the CLI and selection rules without launching benchmark processes."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import compare_heuristic as compare
from scripts import tune_heuristic as tune


def row(score, seed):
    return dict(score=score, digest=str(seed), status='OK', stats={'total': {'attempts': 1}}, elapsed=.1)


class TuneTest(unittest.TestCase):
    def test_missing_validation_file_detected_before_first_run(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(compare, 'run_case') as worker:
            root = Path(folder)
            (root / '0003.txt').touch()
            grid = root / 'grid.json'
            grid.write_text('{"width": [1, 2]}')
            error = StringIO()
            with self.assertRaises(SystemExit), redirect_stderr(error):
                tune.main(['test/local/heuristic/ahc002', '--variant', 'beam', '--grid', str(grid),
                           '--input-dir', folder, '--case-seed', '3', '--cases', '1', '--iterations', '5',
                           '--validation-cases', '1', '--output', str(root / 'out')])
            worker.assert_not_called()
            self.assertIn('0004.txt', error.getvalue())

    def test_settings_in_product_order_and_sample(self):
        grid = {'width': [2, 3], 'temp': [1, 2, 3]}
        all_settings = list(tune.settings(grid))
        self.assertEqual(all_settings, [dict(width=w, temp=t) for w in (2, 3) for t in (1, 2, 3)])
        sampled = list(tune.settings(grid, 4, 42))
        self.assertEqual(sampled, list(tune.settings(grid, 4, 42)))
        self.assertEqual(len({all_settings.index(params) for params in sampled}), 4)
        self.assertEqual(sampled, sorted(sampled, key=all_settings.index))
        # The sample size determines allocation even for a large search space.
        self.assertEqual(len(list(tune.settings({f'p{k}': [1, 2] for k in range(40)}, 3))), 3)

    def test_invalid_grid(self):
        for grid in ({}, {'x': []}, {'x': 4}, {'x': [[0]]}, {'x': [1, 1]}):
            with self.assertRaises(ValueError):
                list(tune.settings(grid))
        for count in (0, -1, 3):
            with self.assertRaises(ValueError):
                list(tune.settings({'x': [0, 1]}, count))

    def test_direction_and_invalid_trials(self):
        cases = [[dict(row(score, i), parameters={'n': j}) for j, score in enumerate(scores)]
                 for i, scores in enumerate(((0, 4, 8, 1000), (8, 4, 1, 2)))]
        cases[1][3]['status'] = 'TLE'
        for minimize, expected in ((True, [0, 1, 2, 3]), (False, [2, 0, 1, 3])):
            ranking = tune.rank(cases, minimize)
            self.assertEqual([r['index'] for r in ranking], expected)
            self.assertEqual(ranking[-1]['statuses'], {'OK': 1, 'TLE': 1})
            self.assertNotIn('mean', ranking[-1])

    def test_tune_validate_and_replay(self):
        calls = []

        def worker(params, python, tle):
            value = params['parameters'].get('width', 0)
            seed = params['case_seed']
            calls.append((seed, value, params['solver_seed'], params['variant']))
            return row(value if seed < 12 else -value, seed)

        with tempfile.TemporaryDirectory() as tmp, patch.object(compare, 'run_case', worker), redirect_stdout(StringIO()):
            tmp = Path(tmp)
            grid = tmp / 'grid.json'
            grid.write_text('{"width": [1, 2]}')
            out = tmp / 'tune'
            shared = ['test/local/heuristic/simulated_annealing', '--iterations', '5', '--cases', '2',
                      '--case-seed', '10', '--solver-seed', '7']
            code = tune.main([*shared, '--variant', 'hybrid', '--grid', str(grid), '--output', str(out),
                              '--validation-cases', '2', '--baseline', 'fixed'])
            self.assertEqual(code, 0)
            self.assertEqual(calls[:4], [(10, 1, 7, 'hybrid'), (10, 2, 7, 'hybrid'),
                                        (11, 2, 7, 'hybrid'), (11, 1, 7, 'hybrid')])
            self.assertEqual(calls[4:], [(12, 0, 7, 'fixed'), (12, 2, 7, 'hybrid'),
                                        (13, 2, 7, 'hybrid'), (13, 0, 7, 'fixed')])
            self.assertEqual(json.loads((out / 'best.json').read_text()), {'width': 2})
            self.assertEqual(json.loads((out / 'validation/results.json').read_text())['summary']['losses'], 2)
            self.assertIn('width', (out / 'ranking.csv').read_text())
            calls.clear()
            result = compare.main([*shared, '--baseline', 'fixed', '--candidate', 'hybrid',
                                   '--candidate-params', str(out / 'best.json'), '--output', str(tmp / 'replay')])
            self.assertEqual(result, 0)
            self.assertEqual([call[1] for call in calls], [0, 2, 2, 0])

    def test_mismatch_never_publishes_winner(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(StringIO()):
            grid = Path(tmp) / 'grid.json'
            grid.write_text('{"n": [0, 1]}')
            out = Path(tmp) / 'bad'
            with patch.object(compare, 'run_case', side_effect=[row(2, 0), row(3, 1)]):
                code = tune.main(['test/local/heuristic/grid_beam', '--variant', 'test', '--grid', str(grid),
                                  '--cases', '1', '--seconds', '0.1', '--output', str(out)])
            self.assertNotEqual(code, 0)
            self.assertFalse((out / 'best.json').exists())
            report = json.loads((out / 'results.json').read_text())
            self.assertIsNone(report['best'])
            self.assertEqual(report['ranking'][0]['statuses'], {'MISMATCH': 1})


if __name__ == '__main__':
    unittest.main()
