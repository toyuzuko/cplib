from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from itertools import count, product, repeat
from math import comb, prod
import unittest
from unittest.mock import patch

from cplib.mathematics.weighted_automaton import WeightedAutomaton
from cplib.tools.auto_dp import DPSearchOptions, auto_dp, auto_guess_order_statistics
from test.tools._auto_dp_example import run_example
from test.tools._dp_codegen import solver_body


class DPSearchTest(unittest.TestCase):
    def test_input_objective_and_output(self):
        for objective, method, expected in (
            ('sum', 'word', 998244350), ('max', 'max_plus', -3), ('min', 'min_plus', -3),
        ):
            with self.subTest(objective=objective):
                r = auto_dp(lambda s: -len(s), 'ab', kind='word', objective=objective, output='scalar')
                self.assertEqual((r.method, r.evaluate('aba')), (method, expected))
        self.assertEqual(auto_dp(lambda s: -len(s), 'ab', objective='sum').evaluate('ab'), 998244351)

        def pair(s):
            return [len(s), 0]

        fixed = auto_dp(pair, 'ab', kind='word', output='vector')
        poly = auto_dp(pair, 'ab', kind='word', output='fps')
        self.assertEqual(fixed.evaluate('aba'), [3, 0])
        self.assertEqual(poly.evaluate('aba'), [3])
        self.assertEqual(auto_dp(pair, 'ab', kind='word').method, 'fps')
        with self.assertRaises(ValueError):
            auto_dp(pair, 'ab', output='scalar')
        self.assertEqual(auto_dp(len, 'ab', moments=0).evaluate('aba'), [1])
        self.assertEqual(auto_dp(len, 'ab', moments=3).evaluate('aba'), [1, 3, 9, 27])

    def test_digit_output_and_moments(self):
        r = auto_dp(int.bit_count, kind='digits', moments=2)
        self.assertEqual(r.evaluate(7), [1, 3, 9])
        self.assertEqual(r.sum_ranges((0, 4)), [4, 4, 6])
        vec = auto_dp(lambda n: [1, n], kind='digits', output='vector')
        self.assertEqual(vec.evaluate(7), [1, 7])
        for output, naive in [('vector', int.bit_count), ('scalar', lambda x: [x])]:
            with self.assertRaises(ValueError):
                auto_dp(naive, kind='digits', output=output)

    def test_digit_hankel_refinement(self):
        # Short examples alone suggested a spurious three-dimensional fit.
        def score(n):
            return n if {'0', '1'} <= set(str(n)) else 0

        r = auto_dp(score, kind='digits', base=10)
        self.assertIn('Hankel check', r.report())
        for hi in (104, 1000, 20000):
            self.assertEqual(r.sum_ranges((1, hi), inclusive=True), sum(map(score, range(1, hi + 1))))
        self.assertEqual(r.status, 'CONJECTURED')

    def test_digit_residue_buckets(self):
        # ABC317 F. Each valid bit column updates the three remainders.
        # An invalid XOR column contributes the zero vector forever.
        def residues(x, y, z):
            scores = [0] * (2 * 3 * 5)
            if x ^ y ^ z == 0:
                scores[(x % 2 * 3 + y % 3) * 5 + z % 5] = 1
            return scores

        r = auto_dp(residues, kind='digits', arity=3, base=2, output='vector',
                    dimension_bound=2 * 3 * 5)
        self.assertEqual(r.status, 'PROVEN', r.report())
        for n in (13, 50, 100):
            expected = [0] * 30
            for x in range(1, n + 1):
                for y in range(1, n + 1):
                    z = x ^ y
                    if 1 <= z <= n:
                        expected[(x % 2 * 3 + y % 3) * 5 + z % 5] += 1
            self.assertEqual(r.sum_ranges((1, n), (1, n), (1, n), inclusive=True), expected)

    def test_digit_rank_too_large(self):
        def divisible(n):
            return int(n > 0 and n % sum(map(int, str(n))) == 0)

        def circus(n):
            s = str(n)
            return int((n % 3 == 0) + ('3' in s) + (len(set(s)) == 3) == 1)

        for score, mod in [(divisible, 2**61 - 1), (circus, 998244353)]:
            with self.subTest(score=score.__name__):
                r = auto_dp(score, kind='digits', base=10, mod=mod)
                self.assertEqual(r.status, 'FAILED', r.report())
                self.assertIsNone(r.fit)
                self.assertIn('Hankel', r.report())

    def test_zero_probes_and_limits(self):
        def score(x):
            return int(x.bit_count() == 17)

        r = auto_dp(score, kind='digits', options=DPSearchOptions(max_length=36))
        self.assertIn('zero model', r.report())
        self.assertEqual(r.evaluate((1 << 17) - 1), 1)
        self.assertEqual(r.sum_ranges((0, 1 << 20)), comb(20, 17))
        short = auto_dp(score, kind='digits')
        self.assertIn('no nonzero answer', short.report())
        self.assertEqual(short.status, 'CONJECTURED')
        for strategy in ('auto', 'active', 'exhaustive'):
            seen = set()

            def zero(w):
                self.assertNotIn(w, seen)
                self.assertLessEqual(len(w), 9)
                seen.add(w)
                return 0

            r = auto_dp(zero, 'abc', kind='word', strategy=strategy,
                        options=DPSearchOptions(max_length=9, max_cases=430))
            self.assertLessEqual(len(seen), 430)
            self.assertEqual(r.oracle_calls, len(seen))
            self.assertIn('c' * 9, seen)
            self.assertEqual(r.evaluate('abc'), 0)

    def test_hankel_probe_controls(self):
        no_probes = DPSearchOptions(probes=0)
        for r in (auto_dp(len, 'ab', dimension_bound=2),
                  auto_dp(len, 'ab', options=no_probes),
                  auto_dp(lambda _: 0, 'ab', options=no_probes)):
            self.assertNotIn('Hankel check', r.report())
            self.assertNotIn('zero model: probing', r.report())
        r = auto_dp(lambda n: [1, n], kind='digits', base=10, checks=[(123456789, [1, 123456789])],
                    options=DPSearchOptions(max_length=6))
        self.assertEqual(r.status, 'VALIDATED', r.report())
        self.assertIn('Hankel check', r.report())
        self.assertEqual(r.sum_ranges((0, 100)), [100, 4950])

    def test_selector_conflicts(self):
        for kw in (
            dict(objective='unknown'), dict(output='unknown'), dict(objective='max', mod=17),
            dict(objective='min', output='vector'), dict(objective='max', output='fps'),
            dict(moments=-1), dict(moments=2, output='scalar'), dict(moments=1, weights=[1, 2]),
            dict(output='vector', strategy='exhaustive'), dict(output='fps', dimension_bound=2),
            dict(weights=[1, 2], output='scalar'), dict(subsets=True, kind='word'),
        ):
            with self.subTest(options=kw), self.assertRaises(ValueError):
                auto_dp(self.fail, 'ab', **kw)
        for kind in ('max_plus', 'min_plus', 'fps', 'weighted_fps', 'vector', 'moments',
                     'subsets', 'order_statistics'):
            with self.subTest(kind=kind), self.assertRaisesRegex(ValueError, 'unknown DP kind'):
                auto_dp(self.fail, kind=kind)
        with self.assertRaises(TypeError):
            auto_dp(self.fail, choices=2)

    def test_selected_automaton(self):
        result = auto_dp(len, 'ab', kind='word', dimension_bound=2)
        self.assertIsInstance(result.automaton, WeightedAutomaton)
        self.assertIs(result.automaton, result.fit.automaton)
        self.assertEqual(result.automaton.evaluate('aba'), 3)
        self.assertIsNone(auto_dp(count(), order_bound=2).automaton)
        self.assertIsNone(auto_dp([], kind='sequence').automaton)

    def test_extra_probes_are_not_external_checks(self):
        seen = set()
        def score(word):
            seen.add(word)
            return 1

        result = auto_dp(score, 'ab', objective='max', checks=[('aaa', 1)])
        self.assertIn('aaa', seen)
        self.assertEqual(result.status, 'CONJECTURED', result.report())
        self.assertEqual(result.fit.external_checks, 0)
        result = auto_dp(score, 'ab', objective='max', checks=[('aaa', 1), ('a' * 30, 1)])
        self.assertEqual(result.status, 'VALIDATED', result.report())
        self.assertEqual(result.fit.external_checks, 1)

    def check_solver(self, fit, data, answer):
        for minimal in (False, True):
            with self.subTest(minimal=minimal):
                source = solver_body(self, fit, minimal=minimal)
                self.assertNotIn('auto_dp', source)
                out = StringIO()
                with patch('builtins.input', return_value=data), redirect_stdout(out):
                    exec(source, {})
                self.assertEqual(out.getvalue(), f'{answer}\n')

    def test_sequence_proofs(self):
        stream = count()
        r = auto_dp(stream, order_bound=2, max_n=10**18)
        self.assertEqual((r.method, r.status, next(stream)), ('linear', 'PROVEN', 4))
        self.assertEqual(r.evaluate(10**18), 10**18 % 998244353)
        self.check_solver(r, '123', 123)
        r = auto_dp(iter([1]), equation=[[1], [-1], [0, 1]], max_n=10**5)
        self.assertEqual((r.status, r.oracle_calls, r.evaluate(10)), ('PROVEN', 1, 16796))
        self.assertEqual(auto_dp([1, 1, 2], order_bound=1).status, 'FAILED')

    def test_default_limits_follow_bounds(self):
        options = DPSearchOptions(probes=0)
        period = 129
        r = auto_dp(lambda n: int(n % period == 0), order_bound=period, options=options)
        self.assertEqual((r.status, r.oracle_calls, r.evaluate(1290)), ('PROVEN', 258, 1))
        self.assertIn('max_terms=258', r.report())
        r = auto_dp(lambda w: prod((x+1)**9 for x in w), kind='weights', degree_bound=9,
                    dimension_bound=1, options=options)
        self.assertEqual((r.status, r.evaluate([2, 3])), ('PROVEN', 12**9 % 998244353))
        self.assertIn('max_degree=9', r.report())
        self.assertIn('max_dimension=32', r.report())
        self.assertEqual((options.max_terms, options.max_dimension, options.max_degree), (None, None, None))

    def test_explicit_limits_take_priority(self):
        # Explicitly supplying the historical default must still cap the search.
        r = auto_dp(lambda n: int(n % 129 == 0), order_bound=129,
                    options=DPSearchOptions(max_terms=256))
        self.assertEqual((r.status, r.oracle_calls), ('FAILED', 256))
        for options in (DPSearchOptions(max_degree=6), DPSearchOptions(max_cases=100)):
            r = auto_dp(self.fail, kind='weights', degree_bound=9, dimension_bound=1, options=options)
            self.assertEqual((r.status, r.oracle_calls), ('FAILED', 0))
            self.assertIn('degree_bound=9', r.report())
        with self.assertRaisesRegex(ValueError, 'insufficient nodes'):
            auto_dp(self.fail, kind='weights', degree_bound=9, options=DPSearchOptions(nodes=range(9)))
        for options in (dict(max_dimension=-1), dict(max_terms=0), dict(max_degree=-1)):
            with self.assertRaises(ValueError):
                DPSearchOptions(**options)

    def test_stream_counterexample(self):
        stream = (int(i % 25 == 24) for i in count())
        r = auto_dp(stream, options=DPSearchOptions(max_terms=100))
        self.assertIn('counterexample', r.report())
        self.assertGreater(r.oracle_calls, 24)
        self.assertTrue(r.validate([(9999, 1), (10000, 0)]))
        r = auto_dp(lambda n: n.bit_count(), kind='sequence', checks=[(2**50-1, 50)])
        self.assertEqual((r.method, r.status), ('regular', 'VALIDATED'))
        self.assertEqual(r.evaluate(2**30-1), 30)
        self.assertEqual(auto_dp(count(), checks=[(23, 23)]).status, 'CONJECTURED')
        self.assertEqual(auto_dp(count(), checks=[(23, 24)]).status, 'FAILED')

    def test_short_algebraic(self):
        # ABC222 H, with a prefix too short to fit the polynomial recurrence directly.
        def trees():
            a, slots = [0], [1]
            yield 0
            for i in count(1):
                a.append(sum(slots[j]*slots[i-1-j] for j in range(i)))
                slots.append(3*a[i] + sum(a[j]*a[i-j] for j in range(1, i)))
                yield a[i]

        r = auto_dp(trees(), max_n=10**7, checks=[(222, 987355927)],
                    options=DPSearchOptions(max_terms=20))
        self.assertEqual((r.method, r.status), ('polynomial', 'VALIDATED'))
        self.assertIn('certified for the guessed equation', r.report())
        self.assertEqual(r.evaluate(222222), 675337738)

    def test_word_and_cache(self):
        calls = set()

        def naive(word):
            self.assertIsInstance(word, str)
            self.assertNotIn(word, calls)
            calls.add(word)
            return word.count('a')

        r = auto_dp(naive, 'ab', mod=17, checks=[('a'*40, 6)])
        self.assertEqual((r.method, r.status), ('word', 'VALIDATED'))
        self.assertEqual(r.oracle_calls, len(calls))
        self.assertNotIn('a'*40, calls)
        self.check_solver(r, 'abaa', 3)
        r = auto_dp(lambda w: sum(a ^ b for a, b in w), product(range(2), repeat=2),
                    dimension_bound=2, checks=iter([(iter([(1, 0)]), 1)]))
        self.assertEqual((r.method, r.status), ('word', 'PROVEN'))
        self.assertEqual(r.evaluate(zip([0, 1], [0, 0])), 1)
        self.check_solver(r, '[(1, 0), (1, 1)]', 1)

    def test_zero_word_candidate(self):
        seen = set()

        def zero(word):
            self.assertNotIn(word, seen)
            seen.add(word)
            return 0

        # A zero on every word of length <= 2 can hide a rare nonzero triple.
        options = DPSearchOptions(max_length=3, max_cases=40)
        r = auto_dp(zero, (2, 1, 0), kind='word', options=options)
        self.assertEqual(r.status, 'CONJECTURED')
        self.assertEqual(seen, {w for n in range(4) for w in product(range(3), repeat=n)})
        self.assertEqual(r.oracle_calls, len(seen))

        for options, calls in [(DPSearchOptions(max_length=2), 13),
                               (DPSearchOptions(max_cases=15), 15),
                               (DPSearchOptions(probes=0), 13)]:
            seen.clear()
            r = auto_dp(zero, 'abc', kind='word', options=options)
            self.assertEqual(r.evaluate('abc'), 0)
            self.assertEqual(r.oracle_calls, calls)

    def test_short_layers_survive_active_refinements(self):
        seen = set()

        def rare(word):
            self.assertNotIn(word, seen)
            seen.add(word)
            return int('BACAA' in word)

        check = 'BACAA'*10
        r = auto_dp(rare, 'ABC', kind='word', checks=[(check, 1)])
        self.assertEqual((r.status, r.oracle_calls), ('VALIDATED', len(seen)))
        self.assertNotIn(check, seen)
        self.assertTrue(all(''.join(w) in seen for n in range(6) for w in product('ABC', repeat=n)))
        self.assertEqual(r.evaluate('ABCABACAA'), 1)
        self.assertEqual(r.evaluate('ABCABACAB'), 0)
        self.assertIn('active/exhaustive counterexample length=5', r.report())

    def test_large_alphabet_mixed_probes(self):
        # There is room to test single letters, but not all 10,000 pairs.
        alphabet = tuple(range(100))
        r = auto_dp(lambda w: int(w[:3] == (0, 1, 2)), alphabet,
                    options=DPSearchOptions(max_cases=2000))
        self.assertEqual(r.method, 'word')
        self.assertEqual(r.evaluate([0, 1, 2, 99]), 1)
        self.assertEqual(r.evaluate([99, 0, 1, 2]), 0)
        self.assertLessEqual(r.oracle_calls, 2000)

    def test_hybrid_disagreement_at_budget_limit(self):
        # Both candidates agree on every word through length seven. Replace
        # the second fit with a machine accepting exactly one longer word.
        target = 'baabbaba'
        n = len(target)
        matrices = {c: [[int(j == i+1 and target[i:i+1] == c) for j in range(n+1)]
                        for i in range(n+1)] for c in 'ab'}
        other = WeightedAutomaton([1]+[0]*n, matrices, [0]*n+[1])
        with patch('cplib.tools._dp.active.find_weighted_automaton', return_value=other):
            seen = []
            r = auto_dp(lambda w: seen.append(w) or 0, 'ab', kind='word',
                        options=DPSearchOptions(max_cases=256))
            self.assertEqual((r.status, r.oracle_calls, seen[-1]), ('CONJECTURED', 256, target))
            self.assertEqual(r.evaluate(target), 0)
            for opt in (DPSearchOptions(max_cases=255), DPSearchOptions(max_length=7)):
                r = auto_dp(lambda w: 0, 'ab', kind='word', options=opt)
                self.assertEqual((r.status, r.fit, r.oracle_calls), ('AMBIGUOUS', None, 255))
                r = auto_dp(lambda w: 0, 'ab', kind='word', checks=[(target, 0)], options=opt)
                self.assertEqual((r.status, r.oracle_calls), ('VALIDATED', 255))
            r = auto_dp(lambda w: int(w == target), 'ab', kind='word',
                        options=DPSearchOptions(max_length=20))
            self.assertEqual(r.evaluate(target), 1)
            self.assertTrue(r.fit.automaton.equivalent(other))

    def test_word_strategy_selection(self):
        r = auto_dp(len, 'ab', kind='word', dimension_bound=4)
        self.assertEqual(r.status, 'PROVEN')
        self.assertIn('active and exhaustive models are equivalent', r.report())
        for strategy in ('active', 'exhaustive'):
            other = auto_dp(len, 'ab', kind='word', strategy=strategy)
            self.assertNotIn('combining active and exhaustive', other.report())
            self.assertTrue(r.equivalent(other))
        digits = auto_dp(int.bit_count, kind='digits')
        self.assertIn('combining active and exhaustive', digits.report())
        self.assertEqual(digits.evaluate(2**100-1), 100)

    def test_grid_counterexample_and_bounds(self):
        calls = set()
        def squares(w):
            self.assertNotIn(w, calls)
            calls.add(w)
            return sum(x*x for x in w)

        r = auto_dp(squares, kind='weights', options=DPSearchOptions(nodes=(0, 1, -1, 3)))
        self.assertIn('counterexample', r.report())
        self.assertEqual(r.oracle_calls, len(calls))
        self.assertEqual(r.evaluate([9, 2]), 85)
        self.assertTrue(all(set(w) <= {0, 1, -1, 3} for w in calls))
        self.check_solver(r, '-3 2', 13)
        r = auto_dp(sum, kind='weights', degree_bound=1, dimension_bound=2)
        self.assertEqual(r.status, 'PROVEN')
        r = auto_dp(sum, range(100), checks=[([52, 43], 95)])
        self.assertEqual((r.method, r.status), ('weights', 'VALIDATED'))
        self.assertLess(r.oracle_calls, 500)

    def test_max_plus_and_min_plus(self):
        def split(w):
            return max(w[:i].count(0)+w[i:].count(1) for i in range(len(w)+1))

        r = auto_dp(split, [0, 1], checks=[([1]*8+[0]*8, 8)])
        self.assertEqual((r.method, r.status), ('max_plus', 'VALIDATED'))
        for w in product(range(2), repeat=8):
            self.assertEqual(r.evaluate(w), split(w))

        r = auto_dp(lambda w: w.count('a') if 'b' in w else None, 'ab',
                    objective='min', checks=[('a'*20+'b', 20), ('a'*20, None)])
        self.assertEqual(r.status, 'VALIDATED')
        self.assertTrue(r.validate([('a', None), ('abbba', 2)]))
        self.assertEqual(r.evaluate('abbb'), 1)
        self.check_solver(r, 'abba', 2)
        self.check_solver(r, 'aaa', None)
        r = auto_dp(lambda w: -len(w) if 'a' in w else None, 'ab')
        self.assertEqual(r.method, 'max_plus')
        self.assertEqual(r.evaluate('a'*200), -200)

    def test_fps_and_tree(self):
        r = auto_dp(lambda w: [0]*(2*len(w))+[1], 'a', checks=[('a'*10, [0]*20+[1, 0])])
        self.assertEqual((r.method, r.status), ('fps', 'VALIDATED'))
        self.assertIn('degree=2', r.report())
        self.check_solver(r, 'aa', '0 0 0 0 1')
        r = auto_dp(lambda w: [comb(len(w), i) for i in range(len(w)+1)], [0], output='fps')
        self.assertEqual(r.evaluate([0, 0]), [1, 2, 1])
        r = auto_dp(lambda t: t.count('x'), kind='tree', dimension_bound=2)
        self.assertEqual((r.method, r.status), ('tree', 'PROVEN'))
        self.check_solver(r, 'xxx**', 3)
        r = auto_dp(lambda t: t.count(0), iter([0]), operations={1}, kind='tree')
        self.assertEqual(r.evaluate(iter([0, 0, 1])), 2)

    def test_weighted_fps_search(self):
        calls = set()

        def naive(word):
            self.assertIsInstance(word, tuple)
            self.assertNotIn(word, calls)
            calls.add(word)
            v = 1
            for c, w in word:
                v *= w*w + (1 if c == 'a' else 2)
            return [0]*(2*len(word)) + [v]

        r = auto_dp(naive, 'ab', weights=range(10**9),
                    checks=[([('a', -3), ('b', 5)], [0, 0, 0, 0, 270])])
        self.assertEqual((r.status, r.method), ('VALIDATED', 'weighted_fps'))
        self.assertEqual(r.oracle_calls, len(calls))
        self.assertIn('weight_degree=2', r.report())
        self.assertEqual(r.sum_products([('a', 2)], [(1, [2])]), [0, 0, 0, 0, 25])
        self.assertEqual(r.evaluate([('a', -7)]), [0, 0, 50])
        self.check_solver(r, "[('b', 3)]", '0 0 11')

    def test_weighted_fps_fallback_and_budget(self):
        def naive(word):
            return [0]*len(word) + [1+sum(x for _, x in word)]

        r = auto_dp(naive, 'x', weights=iter([1, 3]))
        self.assertEqual(r.method, 'fps')
        self.assertTrue(r.validate([([('x', 3)]*5, [0]*5+[16])]))
        r = auto_dp(naive, 'x', weights=range(5), output='fps')
        self.assertEqual(r.method, 'weighted_fps')
        self.assertEqual(r.evaluate([('x', 11)]), [0, 12])
        r = auto_dp(naive, 'x', weights=[0, 1, 2], options=DPSearchOptions(max_cases=3))
        self.assertEqual(r.status, 'FAILED')
        self.assertLessEqual(r.oracle_calls, 3)
        r = auto_dp(naive, 'x', weights=[0, 1, 2], options=DPSearchOptions(probes=0))
        self.assertEqual(r.method, 'fps')
        for kw in (dict(weights=[]), dict(weights=[1, 18], mod=17),
                   dict(weights=[1, 2], kind='weights'), dict(weights=[0], checks=[([('y', 2)], [])])):
            with self.assertRaises(ValueError):
                auto_dp(self.fail, 'x', **kw)

    def test_order_statistics(self):
        sample = [(1000, 3000), (5000, 8000), (2000, 9000)]
        case = run_example('abc481g', len(sample), *sample)
        self.assertEqual(case.stdout, '14000\n36000\n62000\n')
        naive = case.naive
        r = auto_guess_order_statistics(naive, choices=2, checks=[(iter(sample), [14000, 36000, 62000])])
        self.assertEqual((r.method, r.status), ('order_statistics', 'VALIDATED'))
        self.assertEqual(r.fit.score, (0, 1))
        self.assertEqual(r.fit.factors, ((2,), (1, 1), (0, 2)))
        self.assertEqual(r.evaluate([(1, 998244352)]), [0])
        self.assertEqual(r.evaluate([]), [])
        self.assertFalse(r.validate([([(1, 998244352)], [])]))
        self.assertIn('choices=2', r.report())
        for minimal in (False, True):
            code = solver_body(self, r, minimal=minimal)
            self.assertIn('sum_order_statistics', code)
            for rows in (sample, [], [(1, 998244352)], [(i+1, i) for i in range(128)]):
                lines = [str(len(rows))] + [f'{x} {y}' for x, y in rows]
                with patch('builtins.input', side_effect=lines), redirect_stdout(StringIO()) as out:
                    exec(code, {})
                self.assertEqual(out.getvalue(), ''.join(f'{x}\n' for x in r.evaluate(rows)))
        for i in range(7):
            rows = [(1, 2)]*i+[(1, 3)]*(6-i)
            self.assertEqual(r.evaluate(rows), naive(rows))

    def test_polynomial_order_statistics(self):
        for k in (1, 2, 3):
            for normalized in (True, False):
                def naive(rows):
                    scale = pow(k, -len(rows), 101) if normalized else 1
                    return [scale*sum(x*x-3*x+5 for x in col) % 101
                            for col in zip(*(sorted(values) for values in product(*rows)))]

                r = auto_guess_order_statistics(naive, choices=k, mod=101)
                self.assertEqual(r.status, 'CONJECTURED')
                self.assertIn('score degree=2', r.report())
                rows = [tuple(range(i, i+k)) for i in range(-4, 3)]
                self.assertTrue(r.validate([(rows, naive(rows))]))
                self.assertEqual(r.evaluate(rows), naive(rows))
        r = auto_guess_order_statistics(lambda rows: [3*2**len(rows)]*len(rows))
        self.assertEqual(r.evaluate([(1, 2)]*5), [96]*5)
        r = auto_guess_order_statistics(lambda rows: [42]*len(rows), choices=3)
        self.assertEqual(r.evaluate([(1, 2, 3)]*10), [42]*10)

    def test_rank_mismatch(self):
        naive = run_example('abc481g', 1, (1, 2)).naive

        def offset(rows):
            return [x+len(rows)-1 for x in naive(rows)]

        def not_independent(rows):
            return [sum(row) for row in rows]

        for oracle in (offset, not_independent, lambda rows: []):
            self.assertEqual(auto_guess_order_statistics(oracle, choices=2).status, 'FAILED')
        self.assertEqual(auto_guess_order_statistics(naive, choices=2, checks=[([(1, 2)], [4])]).status, 'FAILED')
        self.assertEqual(auto_guess_order_statistics(naive, choices=2, options=DPSearchOptions(max_degree=0)).status, 'FAILED')
        r = auto_guess_order_statistics(naive, choices=2, options=DPSearchOptions(max_cases=15))
        self.assertEqual(r.status, 'FAILED')
        self.assertLessEqual(r.oracle_calls, 15)
        for kwargs in (dict(choices=0), dict(choices=3, mod=3), dict(time_limit=0)):
            with self.assertRaises(ValueError):
                auto_guess_order_statistics(self.fail, **kwargs)
        for kwargs in (dict(kind='word'), dict(alphabet='abc'), dict(weights=[0, 1]), dict(max_n=10)):
            with self.assertRaises(TypeError):
                auto_guess_order_statistics(self.fail, choices=2, **kwargs)

    def test_tree_formats(self):
        for fmt, tree, check, naive in [
            ('parent', [-1, 0, 1], [-1]+[0]*20, lambda p: p.count(0)),
            ('edges', [(1, 0), (2, 1)], [(0, i) for i in range(1, 21)], lambda e: sum(a == 0 for a, _ in e)),
            ('adjacency', [[1], [0, 2], [1]], [list(range(1, 21))]+[[0]]*20, lambda g: len(g[0])),
        ]:
            with self.subTest(fmt=fmt):
                r = auto_dp(naive, tree_format=fmt, checks=iter([(check, 20)]))
                self.assertEqual((r.method, r.status), ('tree', 'VALIDATED'))
                self.assertEqual(r.evaluate(tree), 1)
                self.assertEqual(r.evaluate([(0, 1), (1, 2)], tree_format='edges', root=1), 2)
                self.assertTrue(r.validate([(tree, 1)]))
                self.check_solver(r, repr(tree), 1)
        r = auto_dp(len, kind='tree', tree_format='parent', dimension_bound=2)
        self.assertEqual(r.status, 'PROVEN')
        self.assertEqual(r.evaluate([-1]), 1)
        with self.assertRaises(ValueError):
            auto_dp(len, kind='word', tree_format='edges')

    def test_tree_blocked_seats(self):
        def seats(edges, labels):
            self.assertIsInstance(labels, str)
            choices = [(0, 1) if c == '.' else (0,) for c in labels]
            return sum(all(not (x[u] and x[v]) for u, v in edges) for x in product(*choices))

        star = [(0, 1), (0, 2), (0, 3)]
        r = auto_dp(seats, '.#', tree_format='edges', dimension_bound=2,
                    checks=[((star, '.#..'), 5)], mod=10**9+7)
        self.assertEqual((r.status, r.method), ('PROVEN', 'tree'))
        for n in range(1, 6):
            for parents in product(*(range(v) for v in range(1, n))):
                edges = [(u, v) for v, u in enumerate(parents, 1)]
                for bits in product('.#', repeat=n):
                    labels = ''.join(bits)
                    self.assertEqual(r.evaluate(edges, labels=labels), seats(edges, labels))
        self.assertEqual(r.evaluate('..*.*.*', tree_format='postfix'), 9)
        self.assertEqual(r.evaluate(range(-1, 9999), tree_format='parent', labels='#'*10000), 1)
        self.assertTrue(r.validate([((star, '#...'), 8)]))
        self.assertFalse(r.validate([((star, '....'), 8)]))
        self.check_solver(r, repr((star, '#...')), 8)
        with self.assertRaises(ValueError):
            auto_dp(sum, [0, 1], kind='word').evaluate([0], labels=[1])

    def test_tree_vertex_and_edge_labels(self):
        labels = [1, 0, 1]
        for fmt, score, tree in [
            ('edges', lambda e, x: sum(x) + sum(w for _, _, w in e),
             [(0, 1, 1), (1, 2, 0)]),
            ('adjacency', lambda g, x: sum(x) + sum(w for row in g for _, w in row)//2,
             [[(1, 1)], [(0, 1), (2, 0)], [(1, 0)]]),
            ('parent', lambda p, x: sum(x) + sum(w for u, w in p if u >= 0),
             [(-1, None), (0, 1), (1, 0)]),
        ]:
            with self.subTest(fmt=fmt):
                r = auto_dp(score, [0, 1], operations=[0, 1], tree_format=fmt, dimension_bound=2,
                            checks=iter([((tree, labels), 3)]))
                self.assertEqual((r.status, r.method), ('PROVEN', 'tree'))
                self.assertEqual(r.evaluate(tree, labels=labels), 3)
                self.assertEqual(r.evaluate(tree, labels=[0, 1, 0]), 2)
                self.assertTrue(r.validate([((tree, labels), 3)]))
                self.check_solver(r, repr((tree, labels)), 3)

    def test_failure_and_validation(self):
        r = auto_dp(repeat(0), checks=[(99, 3)], options=DPSearchOptions(max_terms=40))
        self.assertEqual((r.status, r.method, r.fit), ('FAILED', None, None))
        with self.assertRaises(ValueError):
            r.generate_code()
        with self.assertRaises(ValueError):
            r.evaluate(0)
        r = auto_dp(len, 'ab', kind='word', checks=[('a'*20, 1)],
                    options=DPSearchOptions(max_length=4))
        self.assertEqual(r.status, 'FAILED')
        for kwargs in (dict(time_limit=0), dict(time_limit=float('nan')), dict(kind='unknown'),
                       dict(kind='word'), dict(kind='weights', dimension_bound=1),
                       dict(objective='min', alphabet='a', mod=17),
                       dict(kind='tree', alphabet=[1], operations=[1])):
            with self.assertRaises(ValueError):
                auto_dp(len, **kwargs)
        with self.assertRaisesRegex(RuntimeError, 'broken'):
            auto_dp(lambda w: (_ for _ in ()).throw(RuntimeError('broken')), 'a')

    def test_caps_and_deadline(self):
        r = auto_dp(len, 'ab', kind='word', options=DPSearchOptions(max_cases=6))
        self.assertEqual((r.status, r.oracle_calls), ('FAILED', 0))
        r = auto_dp(len, 'ab', kind='word', options=DPSearchOptions(max_length=4, max_cases=31))
        self.assertLessEqual(r.oracle_calls, 31)
        self.assertEqual(r.status, 'CONJECTURED')
        now = [0.]
        def slow(w):
            now[0] += 1
            return len(w)
        with patch('cplib.tools._search.perf_counter', side_effect=lambda: now[0]):
            r = auto_dp(slow, 'ab', time_limit=2)
        self.assertTrue(r.timed_out)
        self.assertEqual((r.status, r.oracle_calls, r.elapsed), ('FAILED', 2, 2))
        self.assertIn('time limit', r.report())

    def test_reproducible_probes(self):
        def run(seed):
            seen = []
            out = StringIO()
            with redirect_stderr(out):
                r = auto_dp(lambda w: seen.append(w) or len(w), 'ab', kind='word',
                            seed=seed, verbose=True)
            self.assertEqual(r.oracle_calls, len(set(seen)))
            self.assertIn('extra probes', out.getvalue())
            return seen

        self.assertEqual(run(123), run(123))
        self.assertNotEqual(run(123), run(456))

    def test_domain_selection_and_score_sign(self):
        r = auto_dp(lambda w: -sum(w), [0, 1, 2], checks=[([2]*20, -40)])
        self.assertEqual((r.method, r.evaluate([2, 1])), ('max_plus', -3))
        r = auto_dp(lambda w: -sum(w), [0, 1, 2], mod=17)
        self.assertEqual(r.evaluate([2, 1]), 14)
        r = auto_dp(lambda n: n*n, max_n=10**8)
        self.assertEqual(r.evaluate(50), 2500)
        with self.assertRaises(ValueError):
            auto_dp(len, range(4), checks=[([4], 1)])

    def test_cache_does_not_replace_external_answers(self):
        r = auto_dp(len, 'ab', max_n=None, options=DPSearchOptions(probes=0))
        self.assertEqual(r.status, 'CONJECTURED')
        r = auto_dp(lambda w: int(len(w) == 4), 'ab', kind='word',
                    options=DPSearchOptions(max_length=4))
        self.assertEqual(r.status, 'FAILED')
        self.assertIn('counterexample', r.report())
        r = auto_dp(lambda t: t.count('x'), kind='tree',
                    checks=[('x'*20 + '*'*19, 20)])
        self.assertEqual(r.status, 'VALIDATED')
        self.assertTrue(r.validate([('xx*', 2)]))
