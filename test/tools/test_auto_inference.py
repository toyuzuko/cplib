"""Holdouts, counterexamples and contest scripts for the finite searches."""

from collections import Counter
from itertools import combinations, permutations, product
from math import comb
from pathlib import Path
from random import Random
from runpy import run_path
import unittest
from unittest.mock import patch

from cplib.mathematics import count_primes, count_squarefrees, sum_of_primes
from cplib.sequence import max_subarray_sum, range_frequency_sums
from cplib.tools.auto_dp import (
    DPSearchOptions, DPSearchResult, FrequencyFit, MultisetTracker, RangeResult, RangeTree,
    auto_dp, auto_range, auto_sequence,
)
from cplib.tools.auto_greedy import GreedyPriority, auto_greedy
from test.tools._auto_dp_example import int_answer, run_example
from test.tools._dp_codegen import solver_body


class SearchInterfaceTest(unittest.TestCase):
    def test_shared_results(self):
        for r, x, expected in (
            (auto_sequence(lambda n: n*n), 80, 6400),
            (auto_dp(lambda n: n*n, kind='sequence', mod=0), 80, 6400),
            (auto_range(sum), [1, 2], 3),
            (auto_range(lambda a: len(set(a))), [2, 2], 1),
            (auto_range(len, 'ab', mod=101), 'ab', 2),
            (auto_greedy(min, [(2, 1)], score=lambda a: a[0]), [2, 1], 1),
        ):
            self.assertIsNotNone(r.fit, r.report())
            self.assertGreater(r.oracle_calls, 0)
            self.assertGreaterEqual(r.elapsed, 0)
            self.assertFalse(r.timed_out)
            self.assertTrue(r.history)
            self.assertTrue(r.validate([(x, expected)]))
            self.assertFalse(r.validate([(x, expected+1)]))
            self.assertEqual(r.evaluate(x), expected)
            self.assertIn(r.method, r.report())

    def test_time_limit(self):
        for search in (auto_sequence, auto_range, lambda f, **kw: auto_greedy(f, [[1]], rules={'r': len}, **kw)):
            now = [0]

            def slow(_):
                now[0] += 1
                return 1

            with patch('cplib.tools._search.perf_counter', side_effect=lambda: now[0]):
                r = search(slow, time_limit=1)
            self.assertEqual((r.status, r.timed_out, r.oracle_calls), ('FAILED', True, 1))
            self.assertIsNone(r.fit)
            with self.assertRaises(ValueError):
                r.validate([])
            with self.assertRaises(ValueError):
                search(slow, time_limit=0)


class MultisetTest(unittest.TestCase):
    def test_tracker_and_mo(self):
        rng = Random(293)
        a = [rng.randrange(-8, 8) for _ in range(50)]
        queries = [(i, j) for i in range(51) for j in range(i, 51)]
        rng.shuffle(queries)
        for f in (lambda a: len(set(a)),
                  lambda a: sum(comb(k, 3) for k in Counter(a).values()),
                  lambda a: sum(x != y for x, y in combinations(a, 2)),
                  lambda a: 4 + len(a)**2 - sum(k**4 for k in Counter(a).values())):
            r = auto_range(f, kind='multiset', checks=[(a, f(a))])
            self.assertEqual(r.status, 'VALIDATED', r.report())
            self.assertIsInstance(r.fit, FrequencyFit)
            self.assertEqual(r.solve(a, queries), [f(a[i:j]) for i, j in queries])
            tracker = r.tracker()
            self.assertIsInstance(tracker, MultisetTracker)
            for i, x in enumerate(a):
                self.assertEqual(tracker.add(x), f(a[:i+1]))
            for i, x in enumerate(a):
                self.assertEqual(tracker.remove(x), f(a[i+1:]))
            self.assertEqual(tracker.value, f([]))
            with self.assertRaises(KeyError):
                tracker.remove(1)
        self.assertEqual(range_frequency_sums([], [(0, 0)], []), [0])
        with self.assertRaises(ValueError):
            range_frequency_sums([1, 2], [(0, 1)], [1])

    def test_reject(self):
        for f in (sum, lambda a: a[0] if a else 0, lambda a: len(a)**5):
            result = auto_range(f, kind='multiset')
            self.assertEqual(result.status, 'FAILED')
            self.assertIsNotNone(result.counterexample)
            with self.assertRaises(ValueError):
                result.tracker()
        self.assertEqual(auto_range(len, kind='multiset', checks=[([], 0)]).status, 'CONJECTURED')
        self.assertEqual(auto_range(len, kind='multiset', checks=[([1]*11, 12)]).status, 'FAILED')

    def test_triple_index(self):
        self.assertEqual(run_example('abc293g', (10, 4), (2, 7, 1, 8, 2, 8, 1, 8, 2, 8),
                                     (1, 10), (1, 9), (2, 10), (5, 5)).stdout, '5\n2\n4\n0\n')


class RangeTest(unittest.TestCase):
    def test_static_dispatch(self):
        a = [3, 5, 3, -7, -7, 0]
        queries = [(0, 6), (4, 4), (3, 5), (1, 3), (0, 2)]
        for naive, method in ((sum, 'sum'), (lambda x: max(x, default=0), 'max'),
                              (lambda x: len(set(x)), 'frequency_polynomial')):
            seen = set()

            def count_calls(x):
                self.assertNotIn(x, seen)
                seen.add(x)
                return naive(x)

            result = auto_range(count_calls)
            self.assertEqual(result.method, method, result.report())
            self.assertEqual(result.oracle_calls, len(seen))
            self.assertEqual(result.solve(a, queries), [naive(a[l:r]) for l, r in queries])
            with self.assertRaises(ValueError):
                result.solve(a, [(-1, 3)])
        word = auto_range(lambda s: s.count('ab'), 'ab', mod=101)
        self.assertIsInstance(word, RangeResult)
        self.assertIsInstance(word.fit, DPSearchResult)
        self.assertIsInstance(word.segment_tree('ab'), RangeTree)
        self.assertEqual(word.solve('abbbab', queries), [2, 0, 0, 0, 1])
        self.assertTrue(word.validate([('ab', 102)]))

    def test_bounds_and_model_types(self):
        self.assertEqual(auto_range(sum, options=DPSearchOptions(max_cases=1)).status, 'FAILED')
        self.assertEqual(auto_range(lambda a: len(set(a)), update='set').status, 'FAILED')
        self.assertEqual(auto_range(lambda a: len(a)**2).evaluate([1]*10), 100)
        self.assertEqual(auto_range(lambda a: int(10 in Counter(a).values())).status, 'FAILED')
        r = auto_range(lambda a: int(16 in Counter(a).values()), options=DPSearchOptions(max_length=16))
        self.assertEqual(r.status, 'FAILED')
        self.assertEqual(r.counterexample, (1,)*16)
        short = auto_range(len, kind='multiset', options=DPSearchOptions(max_length=4))
        self.assertEqual(short.evaluate([1]*10), 10)
        with self.assertRaises(ValueError):
            auto_range(sum).tracker()
        with self.assertRaises(ValueError):
            auto_range(len, kind='multiset').segment_tree([1])
        with self.assertRaises(ValueError):
            auto_range(len, kind='multiset', update='swap')
        with self.assertRaises(ValueError):
            auto_range(len, kind='word')

    def test_integers(self):
        rng = Random(223)
        for f in (sum, lambda a: max(a, default=0), lambda a: min(a, default=0),
                  lambda a: max_subarray_sum(a) if a else 0,
                  lambda a: min(sum(a[i:]) for i in range(len(a)+1)),
                  lambda a: max(sum(a[:i]) for i in range(len(a)+1))):
            a = [rng.randrange(-9, 9) for _ in range(41)]
            result = auto_range(f, checks=[(a, f(a))])
            self.assertEqual(result.status, 'VALIDATED', result.report())
            tree = result.segment_tree(a)
            for _ in range(100):
                i, j = rng.sample(range(len(a)), 2)
                tree.swap(i, j)
                a[i], a[j] = a[j], a[i]
                v = rng.randrange(-100, 100)
                tree.set(j, v)
                a[j] = v
                l, r = sorted(rng.choices(range(len(a)+1), k=2))
                self.assertEqual(tree.evaluate(l, r), f(a[l:r]))
                self.assertEqual(tree.evaluate(0, len(a)), result.evaluate(a))
            with self.assertRaises(IndexError):
                tree.swap(-1, 2)
            with self.assertRaises(ValueError):
                tree.evaluate(5, 3)
        r = auto_range(lambda a: len(a)**2, update='set')
        self.assertEqual(r.status, 'FAILED')
        with self.assertRaises(ValueError):
            r.segment_tree([])
        self.assertEqual(auto_range(sum, checks=[([2], 42)]).status, 'FAILED')

    def test_words_and_swaps(self):
        result = auto_range(lambda s: s.count('ab'), 'ab', dimension_bound=3)
        self.assertEqual(result.status, 'PROVEN', result.report())
        tree = result.segment_tree('aabb')
        tree.swap(1, 2)
        self.assertEqual(tree.evaluate(0, 4), 2)
        tree.set(2, 'b')
        self.assertEqual(tree.evaluate(1, 4), 0)
        self.assertEqual(tree.evaluate(0, 0), 0)
        self.assertEqual(run_example('abc223f', (5, 3), '(())(', (2, 1, 4), (1, 1, 4), (2, 1, 4)).stdout,
                         'Yes\nNo\n')


class SequenceTest(unittest.TestCase):
    def test_sequence_entry_points(self):
        for mod in (None, 101):
            terms = [n*n+1 for n in range(50)]
            direct = auto_dp(terms, kind='sequence', mod=mod or 0)
            sequence = auto_sequence(terms, mod=mod)
            self.assertEqual((sequence.status, sequence.method), (direct.status, direct.method))
            self.assertEqual(sequence.evaluate(100), direct.evaluate(100))
            self.assertEqual(sequence.evaluate(100), 10001 if mod is None else 10001 % mod)

    def test_domains(self):
        exact = auto_sequence(lambda n: n//64)
        self.assertIsInstance(exact, DPSearchResult)
        self.assertEqual(exact.evaluate(65535), 1023)
        modular = auto_sequence(lambda n: 2**n, mod=101, order_bound=1)
        self.assertIsInstance(modular, DPSearchResult)
        self.assertEqual(modular.status, 'PROVEN')
        self.assertEqual(modular.evaluate(10000), pow(2, 10000, 101))
        with self.assertRaises(ValueError):
            auto_sequence(lambda n: 2**n, order_bound=1)
        with self.assertRaises(ValueError):
            auto_sequence(range(10), checks=[(0, 1), (0, 2)])
        short = auto_sequence(range(1000), options=DPSearchOptions(max_terms=30))
        self.assertEqual(short.oracle_calls, 30)

    def test_models(self):
        for method, f in (
            ('quasipolynomial', lambda n: (10**20+n*n)*(n%3)-n),
            ('floor_quotients', lambda n: 11 + sum((n//d)**3 - 5*(n//d) for d in range(1, n+1))),
            ('divisors', lambda n: sum(d**2+1 for d in range(1, n+1) if n % d == 0)),
            ('count_primes', count_primes), ('sum_of_primes', sum_of_primes),
            ('count_squarefrees', count_squarefrees),
        ):
            r = auto_sequence(map(f, range(100)), checks=[(101, f(101))])
            self.assertEqual((r.status, r.method), ('VALIDATED', method), r.report())
            for minimal in (False, True):
                source = solver_body(self, r, minimal=minimal)
                with patch('builtins.input', return_value='110'), patch('builtins.print') as output:
                    exec(source, {})
                    output.assert_called_once_with(f(110))
            for n in (0, 37, 69, 110, 1000, 10001):
                self.assertEqual(r.evaluate(n), f(n))
            with self.assertRaises(ValueError):
                r.evaluate(-1)
        self.assertEqual(int_answer('abc230e', 10**10), 231802823220)

    def test_failed_holdout(self):
        self.assertEqual(auto_sequence(lambda n: n*n, checks=[(1, 1)]).status, 'CONJECTURED')
        for r in (auto_sequence([1, 2]), auto_sequence(lambda n: n + (n == 61)),
                  auto_sequence(lambda n: n*n, checks=[(100, -1)])):
            self.assertEqual(r.status, 'FAILED', r.report())
            with self.assertRaises(ValueError):
                r.evaluate(7)


class GreedyTest(unittest.TestCase):
    def test_current_features(self):
        def simulate(values, priority):
            a = list(values)
            for _ in range(3):
                i = priority.choose(range(len(a)), features=a.__getitem__)
                a[i] += 1
            return sum(x*x for x in a)

        r = auto_greedy(lambda a: 5, [(0, 0)], simulate=simulate, checks=[([0, 1, 2], 12)])
        self.assertEqual((r.method, r.status), ('value min', 'VALIDATED'))
        self.assertEqual(r.counterexamples, {'value max': (0, 0)})
        self.assertTrue(r.validate([([3, 3, 3], 48)]))
        self.assertEqual(r.priority.choose(iter([9, 4, 8])), 4)
        with self.assertRaises(ValueError):
            r.priority.choose([])

    def test_competing_rules_and_reuse(self):
        def first(a, priority):
            return priority.choose(a)

        r = auto_greedy(max, [(1, 1)], simulate=first)
        self.assertEqual(r.status, 'AMBIGUOUS')
        self.assertIsNone(r.priority)
        r = auto_greedy(max, [(1, 1)], checks=[((2, 3), 3)], simulate=first,
                        score=sum, rules={'zero': lambda a: 0})
        self.assertEqual((r.method, r.status), ('value max', 'VALIDATED'))
        self.assertEqual(set(r.counterexamples), {'value min', 'zero', 'value asc', 'value desc'})
        self.assertEqual(r.priority.queue([8, 3, 9]).pop(), 9)
        self.assertEqual(r.evaluate([9, 8, 7]), 9)
        r = auto_greedy(sum, [(1, 2)], simulate=first)
        self.assertEqual(r.status, 'FAILED')
        self.assertIsNone(r.priority)
        with self.assertRaises(ValueError):
            auto_greedy(max, [(1, 2)], simulate=first, rules={'value max': max})
        with self.assertRaises(ValueError):
            auto_greedy(max, [(1, 2)], keys={'k': abs})
        with self.assertRaises(ValueError):
            auto_greedy(sum, [()], simulate=first)

    def test_custom_keys_and_ties(self):
        r = auto_greedy(lambda a: max(a, key=abs), [(-4, 1)], keys={'distance': abs},
                        simulate=lambda a, p: p.queue(a).pop())
        self.assertEqual(r.method, 'distance max')
        self.assertEqual(r.evaluate([-8, 8]), -8)
        self.assertEqual(r.priority.choose([8, -8]), 8)
        for reverse in (False, True):
            p = GreedyPriority(len, reverse)
            q = p.queue(['xy', 'ab'])
            q.push('cd')
            self.assertEqual([q.pop(), q.pop(), q.pop()], ['xy', 'ab', 'cd'])

    def test_printing_machine(self):
        r = run_example('abc325d', 5, (1, 1), (1, 1), (2, 1), (1, 2), (1, 4))
        self.assertEqual(r.stdout, '4\n')
        self.assertEqual(r.result.method, 'x[0]+x[1] min')
        self.assertEqual(len(r.result.counterexamples), 7)
        self.assertTrue(r.result.validate([
            ([(1, 1), (10**18, 10**18)], 2),
            ([(4, 1), (1, 2), (1, 4), (3, 2), (5, 1), (5, 1), (4, 1), (2, 1), (4, 1), (2, 4)], 6),
        ]))
        rng = Random(325)
        for _ in range(60):
            jobs = [(rng.randint(1, 5), rng.randint(1, 4)) for _ in range(6)]
            self.assertEqual(r.result.evaluate(jobs), r.naive(jobs))

    def test_bread(self):
        r = run_example('abc252f', (5, 7), (1, 2, 1, 2, 1))
        self.assertEqual(r.stdout, '16\n')
        self.assertEqual(r.result.method, 'value min')
        self.assertEqual(int_answer('abc252f', (3, 10**15), [10**9]*3), 1000005000000000)
        for pieces in product((1, 2, 7), repeat=5):
            self.assertEqual(r.result.evaluate(pieces), r.naive(pieces))

    def test_rules_and_ambiguity(self):
        rules = {'small': min, 'large': max}
        r = auto_greedy(min, [(1, 1)], rules=rules)
        self.assertEqual(r.status, 'AMBIGUOUS')
        with self.assertRaises(ValueError):
            r.evaluate([1, 2])
        r = auto_greedy(min, [(1, 1)], rules=rules, checks=[((1, 2), 1)])
        self.assertEqual((r.status, r.method), ('VALIDATED', 'small'))
        self.assertIsNone(r.priority)
        self.assertEqual(r.counterexamples['large'], (1, 2))
        self.assertEqual(auto_greedy(sum, [(1, 2)], rules=rules).status, 'FAILED')
        with self.assertRaises(ValueError):
            auto_greedy(min, [range(8)], rules=rules)

    def test_megalomania(self):
        example = run_example('abc131d', 5, (2, 4), (1, 9), (1, 8), (4, 9), (3, 12))
        self.assertEqual(example.stdout, 'Yes\n')
        self.assertEqual(example.result.method, 'x[1] asc')
        self.assertEqual(example.result.status, 'CONJECTURED')
        for jobs in product(((1, 5), (2, 4), (1, 2), (3, 7)), repeat=4):
            feasible = any(example.score(order) for order in permutations(jobs))
            self.assertEqual(example.result.evaluate(jobs), feasible)


class LocalExamplesTest(unittest.TestCase):
    def test_samples(self):
        root = Path(__file__).resolve().parents[1] / 'local'
        for problem in ('auto_range/dynamic_ab', 'auto_range/equal_pairs', 'auto_greedy/balance_loads',
                        'auto_qubo/band_max_cut', 'mathematics/positive_squares'):
            directory = root / problem
            statement = (directory / 'problem_statement.md').read_text()
            data, expected = [part.split('```')[0] for part in statement.split('```text\n')[2:]]
            for solver in ('main', 'naive'):
                solve = run_path(str(directory / f'{solver}.py'))['solve']
                self.assertEqual(solve(data), expected, (problem, solver))
