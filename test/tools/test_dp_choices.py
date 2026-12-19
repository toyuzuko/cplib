"""Check learned constraints and scored paths by enumerating feasible solutions."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import product
from random import Random
import unittest
from unittest.mock import patch

from cplib.tools.auto_dp import DPSearchOptions, auto_dp


class ChoicesTest(unittest.TestCase):
    def test_unreachable_positions(self):
        r = auto_dp(lambda s: None if 'xx' in s else 0, 'xy', objective='max')
        self.assertEqual(r.best_choices([], restore=True), (0, []))
        self.assertIsNone(r.best_choices([{}]))
        self.assertIsNone(r.best_choices([{'x': 0}], steps={'x': 10**9}, restore=True))
        self.assertEqual(r.best_choices([{}, {'x': -4}], steps={'x': 2}, restore=True),
                         (-4, ['x']))
        self.assertIsNone(r.best_choices([{}, {'x': -4}]*2, steps={'x': 2}, restore=True))

    def test_learned_costs_and_jumps(self):
        rng = Random(10)

        def naive(s):
            return None if 'aa' in s else 3*s.count('b')-len(s)+4

        for objective, opt in [('min', min), ('max', max)]:
            rule = auto_dp(naive, 'ab', objective=objective)
            for steps in ({'a': 1, 'b': 1}, {'a': 2, 'b': 1}, {'a': 2, 'b': 3}):
                for size in range(10):
                    rows = [{c: rng.randrange(-10, 11) for c in 'ab' if rng.randrange(5)}
                            for _ in range(size)]

                    def brute(pos, s, score):
                        if pos == size and (value := naive(s)) is not None:
                            yield score+value, list(s)
                        for c, d in steps.items():
                            end = pos+d
                            if end <= size and c in rows[end-1]:
                                yield from brute(end, s+c, score+rows[end-1][c])

                    feasible = list(brute(0, '', 0))
                    expected = opt((v for v, _ in feasible), default=None)
                    self.assertEqual(rule.best_choices(iter(rows), steps=steps), expected)
                    result = rule.best_choices(rows, steps=steps, restore=True)
                    if expected is None:
                        self.assertIsNone(result)
                    else:
                        self.assertIn(result, feasible)
                        self.assertEqual(result[0], expected)

    def test_table_learning(self):
        for objective, opt in [('max', max), ('min', min)]:
            def naive(rows):
                return opt(sum(row[a] for row, a in zip(rows, plan))
                           for plan in product(range(2), repeat=len(rows))
                           if all(x != y for x, y in zip(plan, plan[1:])))

            rows = [[9, 1], [10, 0], [-3, 100]]
            expected = naive(rows)
            r = auto_dp(naive, iter([42, -7]), objective=objective, choice_scores=(-5, 2),
                        checks=[(iter(rows), expected)])
            self.assertEqual((r.method, r.status), (f'{objective}_plus', 'VALIDATED'), r.report())
            self.assertEqual(r.evaluate(rows), expected)
            self.assertEqual(r.best_choices(rows), expected)
            self.assertTrue(r.validate([(rows, expected), ([], 0)]))
            self.assertFalse(r.validate([(rows, expected+1)]))
            self.assertEqual(r.best_choices([{42: 1}, {-7: -7}], restore=True), (-6, [42, -7]))
            self.assertIsNone(r.evaluate([{42: 1}, {42: -7}]))
            self.check_source(r.generate_code(), rows, expected)
            self.check_source(r.generate_code(minimal=True), [], 0)

    def test_check_and_budget(self):
        r = auto_dp(lambda rows: sum(map(max, rows)), 'ab', choice_scores=(1, 2),
                    checks=[([[1, 2]], 1)], options=DPSearchOptions(max_cases=100))
        self.assertEqual(r.status, 'FAILED')
        self.assertLessEqual(r.oracle_calls, 100)
        self.assertIn('rejected by a choice score table', r.report())

    def test_only_new_tables_count_as_external(self):
        for objective, opt in [('max', max), ('min', min)]:
            def naive(rows):
                return sum(map(opt, rows))

            checks = [([], 0), ([[1, 2]], opt(1, 2)), ([{'b': 1, 'a': 2}], opt(1, 2))]
            r = auto_dp(naive, 'ab', choice_scores=(1, 2), objective=objective, checks=checks)
            self.assertEqual(r.status, 'CONJECTURED', r.report())
            self.assertEqual(r.fit.external_checks, 0)
            checks += [([[3, 7]], opt(3, 7)), ([{'a': 3, 'b': 7}], opt(3, 7))]
            r = auto_dp(naive, 'ab', choice_scores=(1, 2), objective=objective, checks=checks)
            self.assertEqual(r.status, 'VALIDATED', r.report())
            self.assertEqual(r.fit.external_checks, 1)

    def check_source(self, source, rows, expected):
        self.assertNotIn('cplib', source)
        stream = StringIO()
        with patch('builtins.input', return_value=repr(rows)), redirect_stdout(stream):
            exec(source, {})
        self.assertEqual(stream.getvalue(), f'{expected}\n')

    def test_generated_jumps(self):
        r = auto_dp(lambda s: 4-len(s) if 'aa' not in s else None, 'ab', objective='min')
        steps = {'a': 1, 'b': 3}
        code = r.generate_code(operation='best_choices', steps=steps)
        for rows in [[], [[3, 1]]*6, [{}, {}, {'b': -5}], [[3, 1]]*2]:
            self.check_source(code, rows, r.best_choices(rows, steps=steps))
        self.check_source(r.generate_code(operation='best_choices'), [[1, 2]], 4)

    def test_errors(self):
        r = auto_dp(len, 'ab', objective='max')
        with self.assertRaises(ValueError):
            r.best_choices([[1]])
        with self.assertRaises(ValueError):
            r.best_choices([{'z': 4}])
        with self.assertRaises(ValueError):
            r.best_choices([{'a': 4}], steps={})
        with self.assertRaises(ValueError):
            r.generate_code(steps={'a': 1})
        with self.assertRaises(ValueError):
            r.best_choices([], steps={'a': 0})
        with self.assertRaises(ValueError):
            auto_dp(len, 'ab', kind='word').best_choices([])
        with self.assertRaises(ValueError):
            auto_dp(len, 'ab', choice_scores=(1, 1))
        with self.assertRaises(ValueError):
            auto_dp(len, choice_scores=(1, 2))
        with self.assertRaises(ValueError):
            auto_dp(len, 'ab', objective='sum', choice_scores=(1, 2))
        with self.assertRaises(ValueError):
            auto_dp(lambda rows: 1, 'ab', choice_scores=(1, 2))
