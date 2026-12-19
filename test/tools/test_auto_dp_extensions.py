"""Independent tests of DP transformations and evaluators."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, product
import unittest
from unittest.mock import patch

from cplib.tools.auto_dp import auto_dp
from test.tools._auto_dp_example import int_answer, run_example
from test.tools._dp_codegen import solver_body


class DPProductsTest(unittest.TestCase):
    def test_wildcards_without_search_hints(self):
        abc = run_example('abc104d', 'A??C')
        self.assertEqual(int(abc.stdout), 8)
        r = auto_dp(abc.naive, alphabet='ABC', kind='word', mod=10**9+7)
        self.assertEqual(r.status, 'CONJECTURED')
        self.assertEqual(r.evaluate('ABC'), 1)
        self.assertEqual(r.evaluate('AABBC'), 4)
        self.assertEqual(r.sum_choices('A??C', choices={'?': 'ABC'}), 8)
        self.assertTrue(r.equivalent(abc.result))
        self.assertLess(r.oracle_calls, 500)
        certified = auto_dp(abc.naive, 'ABC', mod=10**9+7, dimension_bound=4)
        self.assertEqual(certified.status, 'PROVEN')
        self.assertTrue(certified.equivalent(r))
        self.assertLess(certified.oracle_calls, r.oracle_calls)

    def test_integer_subsequences_without_search_hints(self):
        abc = run_example('abc104d', 'ABC')
        seen = set()

        def naive(w):
            self.assertNotIn(w, seen)
            seen.add(w)
            return offset + abc.naive(''.join('ABC'[x] for x in w))

        for offset in (0, 1):
            seen.clear()
            r = auto_dp(naive, range(3), mod=10**9+7)
            self.assertEqual((r.method, r.oracle_calls), ('word', len(seen)))
            self.assertEqual(r.evaluate([0, 0, 1, 1, 2]), 4+offset)

    def test_sums(self):
        abc = run_example('abc104d', 'A?C?BC')
        r = abc.result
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
        abc = run_example('abc104d', 'AABACBC')
        insertion = run_example('abc473f', 2, 'AB', 3, (2, 1, 2), (1, 1, 'B'), (2, 1, 2))
        self.assertEqual(insertion.stdout, 'Yes\nNo\n')
        flips = run_example('arc156a', 1, 7, '0011010')
        for result, s in [(abc.result, 'AABACBC'), (insertion.result, 'AABBABB'), (flips.result, '0011010')]:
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
    def test_padded_probe_is_not_an_external_check(self):
        from cplib.tools.auto_dp import DPSearchOptions

        for answer in (1, [1]):
            seen = set()

            def constant(x):
                seen.add(x)
                return answer

            # The active learner skips the check "11" but probes "011".
            options = DPSearchOptions(max_length=3)
            checks = [(3, answer)]
            r = auto_dp(constant, kind='digits', strategy='active', checks=checks, options=options)
            self.assertIn(3, seen)
            self.assertEqual(r.status, 'CONJECTURED', r.report())
            checks.append((8, answer))
            r = auto_dp(constant, kind='digits', strategy='active', checks=checks, options=options)
            self.assertNotIn(8, seen)
            self.assertEqual(r.status, 'VALIDATED', r.report())
            if answer == 1:
                self.assertEqual(r.fit.word.external_checks, 1)

    def test_leading_zeros_share_oracle_answers(self):
        seen = set()
        buffer = [0, 0]

        def scores(x, y):
            self.assertNotIn((x, y), seen)
            seen.add((x, y))
            buffer[:] = x, y
            return buffer

        r = auto_dp(scores, kind='digits', arity=2, dimension_bound=3)
        self.assertEqual(r.status, 'PROVEN', r.report())
        self.assertEqual(r.oracle_calls, len(seen))
        self.assertEqual(r.evaluate(('00101', '000')), [5, 0])
        for strategy in ('auto', 'active', 'exhaustive'):
            seen.clear()
            r = auto_dp(lambda x: scores(x, 0)[0], kind='digits', strategy=strategy,
                        dimension_bound=2)
            self.assertEqual(r.oracle_calls, len(seen))
            self.assertEqual(r.evaluate('00101'), 5)

    def test_pairs(self):
        auto = run_example('abc138f', (2, 3))
        self.assertEqual(int(auto.stdout), 3)
        r = auto.result
        self.assertEqual(r.status, 'PROVEN')
        for l, u in [(0, 0), (2, 3), (0, 19), (10, 100)]:
            expected = sum(auto.naive(x, y) for x in range(l, u+1) for y in range(l, u+1))
            self.assertEqual(r.sum_ranges((l, u+1), (l, u+1)), expected)
            self.assertEqual(r.sum_ranges((l, u), (l, u), inclusive=True), expected)
            self.assertEqual(r.sum_ranges((format(l, 'b'), u), (l, format(u, 'b')), inclusive=True),
                             expected)
        self.assertEqual(r.sum_ranges((1, 10**18+1), (1, 10**18+1)), 68038601)
        self.assertTrue(r.validate([((3, 3), 1), ((0, 0), 0)]))
        self.assertEqual(r.evaluate((0, 8)), 0)

    def test_zero(self):
        r = auto_dp(lambda x: x+1, base=3, kind='digits', checks=[(100, 101)])
        for l in range(10):
            for u in range(l, 40):
                self.assertEqual(r.sum_ranges((l, u)), sum(range(l+1, u+1)))
        with self.assertRaises(ValueError):
            r.sum_ranges((-1, 1))
        with self.assertRaises(ValueError):
            r.sum_ranges((2, 1))
        with self.assertRaises(ValueError):
            r.sum_ranges()

    def test_string_bounds(self):
        r = auto_dp(lambda x: x+1, kind='digits', base=2, checks=[('00101', 6)])
        self.assertEqual(r.evaluate('0101'), 6)
        self.assertTrue(r.validate([('0', 1), ('111', 8)]))
        for l in (0, 1, 4, 8, 13):
            for u in range(l, 18):
                for closed in (False, True):
                    expected = sum(x+1 for x in range(l, u+closed))
                    self.assertEqual(r.sum_ranges((format(l, '06b'), format(u, 'b')), inclusive=closed),
                                     expected)
                    self.assertEqual(r.sum_ranges((l, format(u, '07b')), inclusive=(closed,)), expected)
        h = auto_dp(lambda x: x, kind='digits', base=16, dimension_bound=2)
        self.assertEqual(h.sum_ranges(('00a', 'F'), inclusive=True), sum(range(10, 16)))

    def test_long_decimal_bounds(self):
        mod = 10**9+7
        r = auto_dp(lambda x: 1, kind='digits', base=10, dimension_bound=1, mod=mod)
        n = '1'+'0'*10000
        self.assertEqual(r.sum_ranges((1, n), inclusive=True), pow(10, 10000, mod))
        self.assertEqual(r.sum_ranges(('9'*10000, n)), 1)
        self.assertEqual(r.sum_ranges((n, '00'+n)), 0)
        self.assertEqual(r.sum_ranges((n, n), inclusive=True), 1)

    def test_invalid_bounds(self):
        r = auto_dp(lambda x: 1, kind='digits', base=2)
        for s in ('', '-1', '+1', '2', '0b1', '1_0', ' 1', '０'):
            with self.subTest(s=s), self.assertRaises(ValueError):
                r.sum_ranges((0, s))
        for flags in ((), (True, False), (1,), 1, 'Y'):
            with self.subTest(flags=flags), self.assertRaises(ValueError):
                r.sum_ranges((0, 1), inclusive=flags)
        with self.assertRaises(ValueError):
            r.sum_ranges(('10', '0001'), inclusive=True)
        with self.assertRaises(ValueError):
            r.sum_ranges(('11', 2))

    def test_digit_sum(self):
        for k, d, answer in [(30, 4, 6), (1000000009, 1, 2),
                             (98765432109876543210, 58, 635270834), (99, 100, 0)]:
            case = run_example('dps', k, d)
            self.assertEqual(int(case.stdout), answer)
            r = case.result
            self.assertEqual((r.method, r.status), ('digits', 'PROVEN'))
            counts = r.sum_ranges((1, str(k)), inclusive=True)
            self.assertEqual((len(counts), counts[0]), (d, answer))
            self.assertEqual(counts, r.sum_ranges((1, k+1)))
            self.assertEqual(sum(counts) % (10**9+7), k % (10**9+7))
            self.assertEqual(r.evaluate(0), [1]+[0]*(d-1))
            self.assertEqual(r.sum_ranges((0, 1)), r.evaluate(0))
            self.assertEqual(r.sum_ranges((0, 0)), [0]*d)
            self.assertEqual(r.sum_ranges(('000', 0), inclusive=True), r.evaluate(0))
            expected = [0]*d
            for x in range(23, 137):
                expected[sum(map(int, str(x))) % d] += 1
            self.assertEqual(r.sum_ranges((23, 137)), expected)

    def test_digit_dimension_budget(self):
        from cplib.tools.auto_dp import DPSearchOptions

        def naive(x):
            row = [0]*58
            row[sum(map(int, str(x))) % 58] = 1
            return row

        for opt, status in [(DPSearchOptions(max_length=8, max_cases=581), 'PROVEN'),
                            (DPSearchOptions(max_dimension=32), 'FAILED'),
                            (DPSearchOptions(max_cases=580), 'FAILED'),
                            (DPSearchOptions(max_length=7), 'FAILED')]:
            r = auto_dp(naive, kind='digits', base=10, dimension_bound=58, options=opt)
            self.assertEqual(r.status, status)
            self.assertIn(f'max_dimension={opt.max_dimension or 58}', r.report())
            self.assertLessEqual(r.oracle_calls, opt.max_cases)
        self.assertEqual(auto_dp(lambda _: [0], kind='digits', dimension_bound=0,
                                 options=DPSearchOptions(max_dimension=0)).status, 'PROVEN')

    def test_vector_pairs(self):
        def scores(x, y):
            return (x-y, x+y, x*y, 1)

        for strategy in ('auto', 'active'):
            r = auto_dp(scores, kind='digits', base=3, arity=2, mod=17, strategy=strategy,
                        checks=[((77, 12), scores(77, 12))])
            self.assertEqual(r.evaluate((0, 4)), [13, 4, 0, 1])
            self.assertTrue(r.validate([((99, 5), scores(99, 5))]))
            self.assertFalse(r.validate([((0, 0), [0]*4)]))
            for a, b in [(0, 0), (0, 1), (0, 3), (5, 11), (8, 27)]:
                for c, e in [(0, 0), (5, 6), (2, 11), (17, 41)]:
                    for f, g in product((False, True), repeat=2):
                        values = [scores(x, y) for x in range(a, b+f) for y in range(c, e+g)]
                        expected = [sum(row[i] for row in values) % 17 for i in range(4)]
                        self.assertEqual(r.sum_ranges((a, b), (c, e), inclusive=(f, g)), expected)
            self.assertEqual(r.sum_ranges(('01', '10'), (0, '2'), inclusive=[False, True]),
                             r.sum_ranges((1, 3), (0, 3)))
            self.assertEqual(r.evaluate(('10', 2)), r.evaluate((3, 2)))
            with self.assertRaises(ValueError):
                r.sum_ranges((0, 0), (5, 4))

    def test_vector_shape_and_checks(self):
        for naive in (lambda x: [], lambda x: [1] if x == 0 else [1, 2]):
            with self.assertRaises(ValueError):
                auto_dp(naive, kind='digits')
        with self.assertRaises(ValueError):
            auto_dp(lambda x: [x], kind='digits', strategy='exhaustive')
        self.assertEqual(auto_dp(lambda x: [x], kind='digits', checks=[(0, [1])]).status, 'FAILED')
        r = auto_dp(lambda x: [0, 0], kind='digits')
        self.assertEqual(r.sum_ranges((0, 100)), [0, 0])
        self.assertEqual(r.evaluate(12), [0, 0])


class StateTest(unittest.TestCase):
    def test_tiling(self):
        self.assertEqual(int_answer('abc204f', (1, 6)), 13)
        self.assertEqual(int_answer('abc204f', (2, 3)), 22)
        self.assertEqual(int_answer('abc204f', (3, 3)), 131)
        self.assertEqual(run_example('abc204f', (6, 1)).result.status, 'PROVEN')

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
        r = auto_dp(sum, subsets=True)
        self.assertEqual(r.evaluate(a), expected)
        for k in range(len(a)+1):
            r = auto_dp(sum, size=len(a), choose=k)
            self.assertEqual(r.evaluate(a), expected[k])
            with self.assertRaises(ValueError):
                r.evaluate(a[:2])

    def test_fps_fallback(self):
        from math import prod, comb
        r = auto_dp(prod, size=100, choose=10,
                    checks=[([1]*100, comb(100, 10))])
        self.assertEqual(r.method, 'weighted_fps')
        self.assertEqual(r.evaluate([2]*100), (2**10)*comb(100, 10) % 998244353)

    def test_moments(self):
        r = auto_dp(lambda s: s.count('a'), 'ab', moments=2, dimension_bound=3)
        self.assertEqual(r.status, 'PROVEN')
        self.assertEqual(r.evaluate('abaa'), [1, 3, 9])
        self.assertEqual(r.sum_choices(['ab', 'ab']), [4, 4, 6])
        self.assertEqual(r.expectation([{'a': 1, 'b': 1}]*2), [1, 1, 499122178])
        r = auto_dp(lambda w: (w.count(0), w.count(1)), [0, 1], output='vector')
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


class CompactCodeTest(unittest.TestCase):
    def check_program(self, source: str, data: str, expected: int | list[int]) -> None:
        self.assertNotIn('cplib.tools', source)
        with patch('builtins.input', return_value=data), redirect_stdout(StringIO()) as out:
            exec(source, {})
        values = expected if isinstance(expected, list) else [expected]
        self.assertEqual(out.getvalue(), ' '.join(map(str, values))+'\n')

    def test_abc104d(self) -> None:
        r = run_example('abc104d', 'ABC').result
        self.assertIn('from cplib', r.generate_code())
        with patch('subprocess.run', side_effect=AssertionError('unnecessary expansion')):
            source = r.generate_code(standalone=True, minimal=True, operation='sum_choices',
                                     choices={'?': iter('ABC')})
        self.assertLess(len(source.encode()), 1024)
        for text, answer in [('A??C', 8), ('ABCBC', 3), ('????C?????B??????A???????', 979596887),
                             ('', 0), ('?'*100, r.sum_choices('?'*100, choices={'?': 'ABC'}))]:
            self.check_program(source, text, answer)
        self.check_program(r.generate_code(operation='sum_choices'), '["A", "ABC", "B", "C"]', 5)
        self.assertEqual(r.sum_all(4), 12)  # Code generation preserves the learned alphabet.

    def test_scalar_operations(self) -> None:
        from cplib.tools.auto_dp import auto_guess_word
        r = auto_dp(lambda s: 3+s.count('a'), 'ab', kind='word', dimension_bound=2, mod=17)
        for w in ('', 'b', 'abaa', 'abb'*30):
            self.check_program(r.generate_code(minimal=True), w, r.evaluate(w))
            self.check_program(r.generate_code(operation='sum_subsequences'), w, r.sum_subsequences(w))
            self.check_program(r.generate_code(operation='sum_substrings'), w, r.sum_substrings(w))
        # Replacements are simultaneous. Empty and repeated options are meaningful.
        table = {'a': 'b', 'b': 'aaa', '?': '', 'x': 'aaabb'}
        source = r.generate_code(operation='sum_choices', choices=table)
        for w in ('', 'abax', 'x?', 'bb'*20):
            self.check_program(source, w, r.sum_choices(w, choices=table))
        zero = auto_dp(lambda _: 0, 'a', kind='word', dimension_bound=0)
        self.check_program(zero.generate_code(minimal=True), 'a', 0)
        guessed = auto_guess_word(len, 'ab', dimension_bound=2)
        self.check_program(guessed.generate_code(minimal=True), 'abab', 4)

    def test_multiple_outputs_and_symbol_types(self) -> None:
        r = auto_dp(lambda w: [w.count(1), w.count(2)], [1, 2], output='vector')
        self.check_program(r.generate_code(minimal=True), '2 2 1', [1, 2])
        code = r.generate_code(operation='sum_choices', choices={0: [1, 2]})
        self.check_program(code, '1 0 0', [8, 4])
        self.check_program(r.generate_code(operation='sum_choices'), '[[1], []]', [0, 0])
        m = auto_dp(lambda w: w.count('a'), 'ab', moments=2)
        self.check_program(m.generate_code(operation='sum_choices', choices={'?': 'ab'}), '??', [4, 4, 6])
        pairs = auto_dp(lambda w: sum(x for x, _ in w), [(1, 0), (2, 0)], kind='word')
        self.check_program(pairs.generate_code(minimal=True), '[(1, 0), (2, 0)]', 3)

    def test_generated_ranges(self) -> None:
        r = run_example('dps', 30, 3).result
        closed = r.generate_code(operation='sum_ranges', inclusive=True)
        self.check_program(closed, '1 30', [10, 10, 10])
        self.check_program(closed, '0 00', [1, 0, 0])
        with patch('builtins.input', return_value='10 9'), self.assertRaises(ValueError):
            exec(closed, {})
        self.check_program(r.generate_code(operation='sum_ranges'), '0 0', [0, 0, 0])
        count = auto_dp(lambda x: 1, kind='digits', base=10, dimension_bound=1)
        self.check_program(count.generate_code(operation='sum_ranges'), '0 1'+'0'*5000,
                           pow(10, 5000, 998244353))
        r = auto_dp(lambda x, y: (x-y, x*y, 1), kind='digits', base=3, arity=2, mod=17)
        for inc in (False, True, (True, False), (False, True)):
            # Stdin is decimal even when the fitted radix is three.
            src = r.generate_code(standalone=True, operation='sum_ranges', inclusive=inc)
            for l, h, a, b in ((0, 0, 0, 0), (0, 0, 1, 12), (2, 18, 0, 27), (3, 4, 7, 7)):
                self.check_program(src, f'{l} {h} {a} {b}', r.sum_ranges((l, h), (a, b), inclusive=inc))

    def test_generated_products(self) -> None:
        from math import comb, prod

        modulus = 10**9+7
        seq = run_example('abc204f', (6, 1)).result
        code = solver_body(self, seq, minimal=True)
        self.assertIn('evaluate_linear_recurrence', code)
        self.check_program(code, '1000000000000', seq.evaluate(10**12))
        r = auto_dp(prod, subsets=True, mod=modulus)
        code = solver_body(self, r, minimal=True)
        self.assertIn('WeightedFPSAutomaton', code)
        self.check_program(code, '', [1])
        self.check_program(code, '0 0 0', [1, 0, 0, 0])
        self.check_program(code, ' '.join(['-1']*128),
                           [(-1)**i*comb(128, i) % modulus for i in range(129)])
        r = auto_dp(prod, size=100, choose=10)
        self.assertEqual(r.method, 'weighted_fps')
        self.check_program(solver_body(self, r, minimal=True), ' '.join(['2']*100), r.evaluate([2]*100))

    def test_generated_cycles_and_states(self) -> None:
        r = auto_dp(lambda x: (1,) if x == (0,) else (3-x[0],), kind='simulation', initial=(0,))
        for n in (0, 1, 2, 10**12):
            self.check_program(r.generate_code(minimal=True), str(n), r.evaluate(n))
        r = auto_dp(lambda x: (1-x, 1-x), kind='states', initial=0, accept=lambda x: x)
        self.assertEqual(r.method, 'matrix')
        for n in (0, 1, 2, 10**12+1):
            self.check_program(r.generate_code(minimal=True), str(n), r.evaluate(n))

    def test_invalid_requests(self) -> None:
        r = run_example('abc104d', 'ABC').result
        with self.assertRaises(ValueError):
            r.generate_code(choices={'?': 'ABC'})
        with self.assertRaises(ValueError):
            r.generate_code(operation='sum_choices', choices={'?': 'AX'})
        with self.assertRaises(ValueError):
            r.generate_code(operation='sum_choices', choices={'aa': 'A'})
        with self.assertRaises(ValueError):
            r.generate_code(operation='unknown')
        with self.assertRaises(ValueError):
            auto_dp(len, 'ab', moments=2).generate_code(operation='sum_substrings')
        with self.assertRaises(ValueError):
            auto_dp(range(10), order_bound=2).generate_code(operation='sum_choices')
        with self.assertRaises(ValueError):
            r.generate_code(operation='sum_ranges')
        digits = auto_dp(lambda x: x, kind='digits')
        for kwargs in (dict(inclusive=True), dict(operation='sum_choices'),
                       dict(operation='sum_ranges', choices={}),
                       dict(operation='sum_ranges', inclusive=[False, True])):
            with self.assertRaises(ValueError):
                digits.generate_code(**kwargs)


class ExtraChecksTest(unittest.TestCase):
    def test_generated_evaluators(self):
        cases = [
            ((auto_dp(lambda w: w.count('a'), 'ab', kind='word')**2).minimize(), 'aba', [4]),
            (auto_dp(lambda w: sum(i*x for i, x in enumerate(w)), [1, 2], kind='word').reverse(),
             '1 2', [1]),
            (auto_dp(lambda x, y: x+y, kind='digits', arity=2), '15 8', [23]),
            (auto_dp(lambda x, y: [x+y, x*y], kind='digits', arity=2), '15 8', [23, 120]),
            (auto_dp(lambda x: x, kind='digits', base=10), '1'+'0'*5000, [pow(10, 5000, 998244353)]),
            (auto_dp(lambda i: [i, i], kind='states', initial=0), '12', [4096]),
            (auto_dp(lambda i: [i, i], kind='states', initial=0, max_n=1), '1', [2]),
            (auto_dp(lambda s: (s[0]+3,), kind='simulation', initial=(1,), affine=True), '10', [31]),
            (auto_dp(len, 'ab', moments=2), 'abba', [1, 4, 16]),
            (auto_dp(sum, subsets=True), '1 2 3', [0, 6, 12, 6]),
            (auto_dp(sum, size=3, choose=2), '1 2 3', [12]),
        ]
        for r, arg, expected in cases:
            for minimal in (False, True):
                with self.subTest(kind=r.method, minimal=minimal), patch('builtins.input', return_value=arg), redirect_stdout(StringIO()) as out:
                    exec(solver_body(self, r, minimal=minimal), {})
                    self.assertEqual(list(map(int, out.getvalue().split())), expected)

    def test_bad_options(self):
        for options in [dict(kind='digits', base=1), dict(kind='states'), dict(kind='simulation', initial=()),
                        dict(size=5), dict(size=0, choose=1),
                        dict(kind='sequence', domain='positive'), dict(output='vector', alphabet='ab'),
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
            r = auto_dp(lambda w: (len(w), 1), 'ab', output='vector', options=opt)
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
