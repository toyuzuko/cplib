"""Independent tests of DP transformations and evaluators."""

from itertools import combinations, product
import unittest

from cplib.tools.auto_dp import auto_dp
from test.atcoder.abc104d import auto as abc
from test.atcoder.abc473f import auto as insertion
from test.atcoder.arc156a import auto as flips


class DPProductsTest(unittest.TestCase):
    def test_sums(self):
        r = abc.fit()
        self.assertEqual(r.sum_choices('A?C?BC', choices={'?': iter('ABC')}),
                         sum(abc.naive('A'+x+'C'+y+'BC') for x in 'ABC' for y in 'ABC'))
        self.assertEqual(r.sum_choices(['AA', 'B', 'BC']), 2)
        self.assertEqual(r.sum_choices(['A', '', 'C']), 0)
        self.assertEqual(r.expectation([{'A': 2, 'B': 1}, {'B': 1}, {'C': 3}]),
                         2*pow(3, -1, 10**9+7) % (10**9+7))
        with self.assertRaises(ValueError):
            r.expectation([{}])
        self.assertEqual(r.sum_all(5), sum(abc.naive(''.join(t)) for t in product('ABC', repeat=5)))
        self.assertEqual(r.sum_subsequences('ABACBC'),
                         sum(abc.naive(''.join(t)) for k in range(7) for t in combinations('ABACBC', k)))
        self.assertEqual(r.evaluate_runs([('A', 10**15), ('B', 2), ('C', 1)]), 2*10**15 % (10**9+7))
        with self.assertRaises(ValueError):
            r.evaluate_runs([('A', -1)])

    def test_trees(self):
        for result, s in [(abc.fit(), 'AABACBC'), (insertion.fit(), 'AABBABB'), (flips.fit(), '0011010')]:
            tree = result.segment_tree(s)
            for i, c in enumerate(s[::-1]):
                tree.set(i, c)
                s = s[:i]+c+s[i+1:]
                self.assertEqual(tree.evaluate_all(), result.evaluate(s))
                for j in range(i, len(s)+1):
                    self.assertEqual(tree.evaluate(i, j), result.evaluate(s[i:j]))
            runs = [(s[0], 2), (s[-1], 3)]
            self.assertEqual(result.evaluate_runs(runs), result.evaluate(s[0]*2+s[-1]*3))
        with self.assertRaises(ValueError):
            auto_dp(lambda i: i, order_bound=2).segment_tree('a')


class DigitsTest(unittest.TestCase):
    def test_pairs(self):
        from test.atcoder.abc138f import auto
        r = auto.fit()
        self.assertEqual(r.status, 'PROVEN')
        for l, u in [(0, 0), (2, 3), (0, 19), (10, 100)]:
            self.assertEqual(r.sum_ranges((l, u), (l, u)),
                             sum(auto.naive(x, y) for x in range(l, u+1) for y in range(l, u+1)))
        self.assertEqual(r.sum_ranges((1, 10**18), (1, 10**18)), 68038601)
        self.assertTrue(r.validate([((3, 3), 1), ((0, 0), 0)]))
        self.assertEqual(r.evaluate((0, 8)), 0)

    def test_zero(self):
        r = auto_dp(lambda x: x+1, base=3, kind='digits', checks=[(100, 101)])
        for l in range(10):
            for u in range(l, 40):
                self.assertEqual(r.sum_ranges((l, u)), sum(range(l+1, u+2)))
        with self.assertRaises(ValueError):
            r.sum_ranges((-1, 1))


class StateTest(unittest.TestCase):
    def test_tiling(self):
        from test.atcoder.abc204f import auto
        self.assertEqual(auto.fit(1).evaluate(6), 13)
        self.assertEqual(auto.fit(2).evaluate(3), 22)
        self.assertEqual(auto.fit(3).evaluate(3), 131)
        self.assertEqual(auto.fit(6).status, 'PROVEN')

    def test_transitions(self):
        from cplib.tools.auto_dp import DPSearchOptions
        for n in (2, 4, 7):
            for horizon in (2, 1000):
                r = auto_dp(lambda i: (i+1, i+1), initial=0, kind='states', max_n=horizon,
                            canonicalize=lambda i: i % n, accept=lambda i: int(i == 0), mod=101)
                self.assertEqual(r.status, 'PROVEN')
                for i in range(horizon+1):
                    self.assertEqual(r.evaluate(i), 0 if i % n else pow(2, i, 101))
        self.assertEqual(auto_dp(lambda i: (i+1,), initial=0, kind='states',
                                 options=DPSearchOptions(max_cases=10)).status, 'FAILED')

    def test_simulation(self):
        from cplib.tools.auto_dp import DPSearchOptions
        r = auto_dp(lambda s: (s[1], s[0]+1), initial=(0, 0), kind='simulation', affine=True)
        self.assertEqual(r.evaluate(10**18+1), [5*10**17, 5*10**17+1])
        r = auto_dp(lambda s: ((s[0]+1) % 5,), initial=(0,), kind='simulation')
        self.assertEqual(r.evaluate(101), [1])
        self.assertEqual(auto_dp(lambda s: (s[0]+1,), initial=(0,), kind='simulation',
                                 options=DPSearchOptions(max_cases=4)).status, 'FAILED')


class TransformTest(unittest.TestCase):
    def test_normalized(self):
        from math import factorial
        mod = 998244353
        for sign in (-1, 1):
            def term(n):
                return (2**n+3**n+4**n+5**n)*pow(factorial(n), sign, mod) % mod
            r = auto_dp([term(i) for i in range(20)], checks=[(30, term(30))])
            self.assertIn('n!', r.report())
            self.assertEqual(r.evaluate(100), term(100))

    def test_domains(self):
        def score(values):
            self.assertTrue(all(0 < a < b for a, b in zip(values, values[1:])))
            return sum(values)**2
        for domain in ('increasing', lambda i, n: range(1+i*n, 1+(i+1)*n)):
            r = auto_dp(score, domain=domain, dimension_bound=3, degree_bound=2)
            self.assertEqual(r.evaluate([1, 2, 9, 500]), 512**2)
        self.assertEqual(auto_dp(score, domain='increasing').evaluate([3, 7, 12]), 484)

    def test_subsets(self):
        a = [1, 3, 4, 7, 20, 100]
        expected = [sum(sum(c) for c in combinations(a, k)) for k in range(len(a)+1)]
        r = auto_dp(sum, kind='subsets')
        self.assertEqual(r.evaluate(a), expected)
        for k in range(len(a)+1):
            r = auto_dp(sum, kind='subsets', size=len(a), choose=k)
            self.assertEqual(r.evaluate(a), expected[k])
            with self.assertRaises(ValueError):
                r.evaluate(a[:2])

    def test_fps_fallback(self):
        from math import prod, comb
        r = auto_dp(prod, kind='subsets', size=100, choose=10,
                    checks=[([1]*100, comb(100, 10))])
        self.assertEqual(r.method, 'weighted_fps')
        self.assertEqual(r.evaluate([2]*100), (2**10)*comb(100, 10) % 998244353)

    def test_moments(self):
        r = auto_dp(lambda s: s.count('a'), 'ab', kind='moments', moments=2, dimension_bound=3)
        self.assertEqual(r.status, 'PROVEN')
        self.assertEqual(r.evaluate('abaa'), [1, 3, 9])
        self.assertEqual(r.sum_choices(['ab', 'ab']), [4, 4, 6])
        self.assertEqual(r.expectation([{'a': 1, 'b': 1}]*2), [1, 1, 499122178])
        r = auto_dp(lambda w: (w.count(0), w.count(1)), [0, 1], kind='vector')
        self.assertEqual(r.evaluate([1, 0, 1, 1]), [1, 3])
        self.assertEqual(r.evaluate([]), [0, 0])

    def test_active(self):
        from cplib.tools.auto_dp import DPSearchOptions
        r = auto_dp(lambda s: int('ab' in s), 'abc', strategy='active', dimension_bound=3)
        self.assertIn('counterexample', r.report())
        self.assertLess(r.oracle_calls, 400)
        self.assertEqual(r.status, 'PROVEN')
        for w in product('abc', repeat=6):
            self.assertEqual(r.evaluate(w), int('ab' in ''.join(w)))
        self.assertEqual(auto_dp(len, 'abcd', strategy='active', checks=[('a'*20, 0)]).status, 'FAILED')
        self.assertEqual(auto_dp(len, 'abcd', strategy='active', options=DPSearchOptions(max_cases=2)).status,
                         'FAILED')


class ExtraChecksTest(unittest.TestCase):
    def test_generated_evaluators(self):
        from io import StringIO
        from unittest.mock import patch
        from contextlib import redirect_stdout
        cases = [
            ((auto_dp(lambda w: w.count('a'), 'ab', kind='word')**2).minimize(), 'aba', [4]),
            (auto_dp(lambda w: sum(i*x for i, x in enumerate(w)), [1, 2], kind='word').reverse(),
             '1 2', [1]),
            (auto_dp(lambda x, y: x+y, kind='digits', arity=2), '15 8', [23]),
            (auto_dp(lambda i: [i, i], kind='states', initial=0), '12', [4096]),
            (auto_dp(lambda i: [i, i], kind='states', initial=0, max_n=1), '1', [2]),
            (auto_dp(lambda s: (s[0]+3,), kind='simulation', initial=(1,), affine=True), '10', [31]),
            (auto_dp(len, 'ab', kind='moments'), 'abba', [1, 4, 16]),
            (auto_dp(sum, kind='subsets'), '1 2 3', [0, 6, 12, 6]),
            (auto_dp(sum, kind='subsets', size=3, choose=2), '1 2 3', [12]),
        ]
        for r, arg, expected in cases:
            with self.subTest(kind=r.method), patch('builtins.input', return_value=arg), redirect_stdout(StringIO()) as out:
                exec(r.generate_code(), {})
                self.assertEqual(list(map(int, out.getvalue().split())), expected)

    def test_bad_options(self):
        for options in [dict(kind='digits', base=1), dict(kind='states'), dict(kind='simulation', initial=()),
                        dict(kind='subsets', size=5), dict(kind='subsets', size=0, choose=1),
                        dict(kind='sequence', domain='positive'), dict(kind='vector', alphabet='ab'),
                        dict(kind='word', alphabet='ab', affine=True)]:
            with self.assertRaises((ValueError, TypeError)):
                auto_dp(len, **options)
        r = auto_dp(lambda i: [0], kind='states', initial=0, checks=[(30, 2)])
        self.assertEqual(r.status, 'FAILED')

    def test_larger_alphabet(self):
        from string import ascii_lowercase
        r = auto_dp(lambda s: s.count('a')+s.count('z'), ascii_lowercase, kind='word',
                    dimension_bound=2)
        self.assertIn('active dimension', r.report())
        self.assertEqual(r.evaluate('abcdefghijklmnopqrstuvwxyz'*10), 20)
        self.assertLess(r.oracle_calls, 1000)


class SearchReviewTest(unittest.TestCase):
    def test_legal_domain_validation(self):
        calls = set()

        def score(w):
            self.assertTrue(all(x < y for x, y in zip(w, w[1:])))
            self.assertNotIn(w, calls)
            calls.add(w)
            return len(w) + ((w[0]-1)*w[-1] if len(w) > 1 else 0)

        r = auto_dp(score, domain='increasing', checks=[((1, 2, 3), 3)])
        self.assertEqual(r.evaluate([2, 3, 4, 5]), 9)
        self.assertEqual(r.oracle_calls, len(calls))
        self.assertIn((1, 2, 3), calls)
        self.assertEqual(r.status, 'CONJECTURED')
        r = auto_dp(len, domain='increasing', checks=[(tuple(range(1, 21)), 20)])
        self.assertEqual(r.status, 'VALIDATED')

    def test_auto_active(self):
        from string import ascii_lowercase
        for mod in (None, 998244353):
            seen = set()

            def length(s):
                self.assertNotIn(s, seen)
                seen.add(s)
                return len(s)

            r = auto_dp(length, ascii_lowercase, mod=mod)
            self.assertEqual(r.evaluate('word'), 4)
            self.assertEqual(r.oracle_calls, len(seen))
            self.assertIn('active dimension', r.report())

    def test_holdout_budget(self):
        from cplib.tools.auto_dp import DPSearchOptions
        for probes in (0, 12):
            opt = DPSearchOptions(max_cases=64, probes=probes)
            r = auto_dp(len, 'ab', strategy='active', options=opt)
            self.assertEqual(r.evaluate('abababa'), 7)
            self.assertLessEqual(r.oracle_calls, 64)
            if not probes:
                self.assertLess(r.oracle_calls, 32)
            r = auto_dp(lambda w: (len(w), 1), 'ab', kind='vector', options=opt)
            self.assertEqual(r.evaluate('abababa'), [7, 1])
            r = auto_dp(lambda x: x+1, kind='digits', strategy='active', options=opt)
            self.assertEqual(r.evaluate(100), 101)

    def test_short_horizon(self):
        from cplib.tools.auto_dp import DPSearchOptions
        for horizon in (0, 1, 80):
            r = auto_dp(lambda i: [(i+1) % 500], kind='states', initial=0,
                        accept=lambda i: i, max_n=horizon, options=DPSearchOptions(max_cases=100))
            self.assertEqual(r.evaluate(horizon), horizon)
            self.assertEqual(r.oracle_calls, horizon)
            with self.assertRaises(ValueError):
                r.evaluate(horizon+1)
        r = auto_dp(lambda i: [i+1], kind='states', initial=0, max_n=1, checks=[(5, 0)])
        self.assertEqual(r.status, 'FAILED')
