from contextlib import redirect_stdout
from io import StringIO
from itertools import count, repeat
from math import comb
import unittest
from unittest.mock import patch

from cplib.mathematics import ConvolutionMod, FormalPowerSeriesMod as FPS, set_convolution_mod
from cplib.tools.auto_dp import (
    auto_guess, auto_guess_fps, auto_guess_max_plus, auto_guess_tree, auto_guess_weights, auto_guess_word,
    auto_guess_weighted_fps,
)
from test.tools._dp_codegen import solver_body


def trees():
    # ABC222 H. Enumerate ordered pairs of child slots by size.
    a, slots = [0], [1]
    yield 0
    for i in count(1):
        a.append(sum(slots[j] * slots[i-1-j] for j in range(i)))
        slots.append(3 * a[i] + sum(a[j] * a[i-j] for j in range(1, i)))
        yield a[i]


class AutoDPTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_convolution_mod, ConvolutionMod.get_mod())
        self.addCleanup(FPS.set_mod, FPS.get_mod())

    def check_solver(self, result, n, value):
        for minimal in (False, True):
            with self.subTest(minimal=minimal):
                source = solver_body(self, result, minimal=minimal)
                self.assertNotIn('auto_guess', source)
                stdout = StringIO()
                with patch('builtins.input', return_value=str(n)), redirect_stdout(stdout):
                    exec(source, {})
                self.assertEqual(stdout.getvalue(), f'{value}\n')

    def test_abc222h_adaptive_search(self):
        stream = trees()
        r = auto_guess(stream, checks=[(222, 987355927), (222222, 675337738)],
                       max_n=10**7, max_degree=3)
        self.assertEqual((r.status, r.method), ('VALIDATED', 'polynomial'))
        self.assertEqual(r.external_checks, 2)
        self.assertGreater(r.training_terms, 16)
        self.assertIn('order=3 degree=3', r.report())
        self.assertNotIn('675337738', r.generate_code())
        self.assertTrue(r.validate([(222, 987355927)]))
        self.assertEqual(r.evaluate(r.training_terms + r.validation_terms), next(stream) % r.mod)
        self.check_solver(r, 222222, 675337738)

    def test_periodic_polynomials(self):
        seq = (i // 3 for i in count())
        n = 10**18
        r = auto_guess(seq, checks=iter([(n, n//3), (n, n//3 + 17)]), mod=17)
        self.assertEqual((r.status, r.method), ('VALIDATED', 'quasipolynomial'))
        self.assertEqual(r.external_checks, 1)
        self.assertEqual(next(seq), (r.training_terms + r.validation_terms)//3)
        self.assertEqual(r.evaluate(n+2), ((n+2)//3) % 17)
        self.assertFalse(r.validate([(n, 0)]))
        self.check_solver(r, n, (n//3) % 17)

    def test_fibonacci(self):
        a = [0, 1]
        for _ in range(30):
            a.append(a[-1] + a[-2])
        r = auto_guess(a, checks=[(4, 3)])
        self.assertEqual((r.status, r.method), ('CONJECTURED', 'linear'))
        self.assertEqual(r.external_checks, 0)
        self.assertEqual(r.evaluate(40), 102334155)
        self.assertTrue(r.validate([(10, 55), (40, 102334155)]))
        self.check_solver(r, 40, 102334155)

    def test_proof_and_bad_bounds(self):
        r = auto_guess(iter([1, -1, 1]), mod=17, order_bound=2)
        self.assertEqual((r.status, r.method), ('PROVEN', 'linear'))
        self.assertEqual(r.evaluate(10**16+1), 16)
        self.check_solver(r, 7, 16)
        self.assertEqual(auto_guess([1, 1, 2], order_bound=1).status, 'FAILED')
        self.assertEqual(auto_guess([0, 1, 1], order_bound=2).status, 'FAILED')
        self.assertEqual(auto_guess(count(), order_bound=2, checks=[(99, 1)]).status, 'FAILED')
        self.assertEqual(auto_guess(repeat(0), order_bound=3).evaluate(100), 0)

    def test_external_check_rejects_false_constant_and_triggers_retry(self):
        # The first 20 terms are zero. A trusted distant value forces more input.
        stream = (int(i % 25 == 24) for i in count())
        r = auto_guess(stream, checks=[(9999, 1)], max_terms=100)
        self.assertEqual(r.status, 'VALIDATED')
        self.assertGreater(r.training_terms, 20)
        self.assertEqual(r.evaluate(10**18-1), 1)
        self.assertEqual(r.evaluate(10**18), 0)

    def test_conflicting_data_and_insufficient_terms(self):
        for r in (auto_guess([]), auto_guess([0]), auto_guess([1]*20 + [2]),
                  auto_guess([1]*30, checks=[(5, 2)]),
                  auto_guess(repeat(0), checks=[(10**18, 1)], max_terms=24)):
            self.assertEqual(r.status, 'FAILED', r.report())
            self.assertIsNone(r.method)
            with self.assertRaises(ValueError):
                r.generate_code()
            with self.assertRaises(ValueError):
                r.evaluate(2)

    def test_budget_and_finite_tail(self):
        stream = count()
        r = auto_guess(stream, max_terms=12)
        self.assertEqual(r.training_terms + r.validation_terms, 12)
        self.assertEqual(next(stream), 12)
        r = auto_guess(iter(range(12)))
        self.assertEqual(r.evaluate(30), 30)
        with self.assertRaises(ValueError):
            r.evaluate(-1)

    def test_disagreement(self):
        # Both a period-two quadratic and an order-four BM fit predict a[8].
        seq = [0, 0, 0, 1, 0, 4, 0, 4, 0]
        r = auto_guess(seq, mod=5, max_degree=2, max_order=1, validation_terms=1)
        self.assertEqual(r.status, 'AMBIGUOUS')
        self.assertIn('disagree at n=9', r.report())
        with self.assertRaises(ValueError):
            r.generate_code()
        r = auto_guess(seq, mod=5, max_degree=2, max_order=1, validation_terms=1, checks=[(9, 1)])
        self.assertEqual((r.status, r.method), ('VALIDATED', 'quasipolynomial'))

    def test_singular_range_and_algebraic_diagnostic(self):
        cat = [comb(2*i, i)//(i+1) for i in range(20)]
        r = auto_guess(cat, mod=101, max_n=99, max_power=2)
        self.assertEqual(r.method, 'polynomial')
        self.assertEqual(r.algebraic_relation, [[1], [100], [0, 1]])
        self.assertEqual(r.evaluate(99), comb(198, 99)//100 % 101)
        self.check_solver(r, 0, 1)
        self.check_solver(r, 99, r.evaluate(99))
        with patch('builtins.input', return_value='100'), self.assertRaises(ValueError):
            exec(solver_body(self, r, minimal=True), {})
        with self.assertRaises(ValueError):
            r.evaluate(100)
        for args in (dict(max_n=100), dict(checks=[(100, 1)])):
            r = auto_guess(cat, mod=101, max_power=2, **args)
            self.assertEqual(r.status, 'FAILED')
            self.assertIn('singular', r.report())
            self.assertIsNotNone(r.algebraic_relation)

    def test_restore_modulus_on_success_and_failure(self):
        FPS.set_mod(12)
        set_convolution_mod(17)
        r = auto_guess((pow(2, i) for i in count()), mod=101)
        self.assertEqual(r.evaluate(101), 2)
        self.assertEqual((FPS.get_mod(), ConvolutionMod.get_mod()), (12, 17))

        def broken():
            yield 1
            raise RuntimeError('broken iterator')

        with self.assertRaisesRegex(RuntimeError, 'broken iterator'):
            auto_guess(broken(), mod=7)
        self.assertEqual((FPS.get_mod(), ConvolutionMod.get_mod()), (12, 17))

    def test_invalid_arguments(self):
        for args in (dict(mod=12), dict(max_n=-1), dict(max_terms=0), dict(validation_terms=0),
                     dict(max_degree=-1), dict(max_order=0), dict(max_period=0),
                     dict(max_power=-1), dict(order_bound=0), dict(checks=[(-1, 0)]),
                     dict(checks=[(1, 2), (1, 3)])):
            with self.subTest(args=args), self.assertRaises(ValueError):
                auto_guess(count(), **args)

    def test_digit_inference(self):
        r = auto_guess((i.bit_count() for i in count()), checks=[(2**100-1, 100)])
        self.assertEqual((r.status, r.method), ('VALIDATED', 'regular'))
        self.assertIn('base=2', r.report())
        self.check_solver(r, 2**120+1, 2)
        r = auto_guess((sum(map(int, str(i))) for i in count()), checks=[(10**30-1, 270)])
        self.assertEqual(r.method, 'regular')
        self.check_solver(r, 10**18+123, 7)
        with self.assertRaises(ValueError):
            auto_guess(count(), bases=(1,))

    def test_word_inference(self):
        calls = set()
        def oracle(w):
            self.assertNotIn(w, calls)
            calls.add(w)
            return w.count('a')
        r = auto_guess_word(oracle, 'ab', max_length=4, checks=[('a', 1), ('babaaba', 4)])
        self.assertEqual((r.training_words, r.validation_words, r.external_checks), (15, 16, 1))
        self.assertEqual(len(calls), 31)
        self.assertEqual(r.status, 'VALIDATED')
        self.assertTrue(r.validate([('aaa', 3)]))
        self.assertEqual(r.automaton.evaluate_repeated('ab', 25), 25)
        self.check_solver(r, 'aabbaa', 4)
        self.assertEqual(auto_guess_word(len, 'ab', dimension_bound=2).status, 'PROVEN')
        self.assertEqual(auto_guess_word(len, 'ab', dimension_bound=3).status, 'PROVEN')
        self.assertEqual(auto_guess_word(len, 'ab', checks=[('', 0)]).status, 'CONJECTURED')

    def test_word_failure(self):
        for r in (auto_guess_word(lambda w: int(len(w) == 4), 'ab', max_length=4),
                  auto_guess_word(len, 'ab', checks=[('a'*40, 0)]),
                  auto_guess_word(len, 'ab', dimension_bound=10),
                  auto_guess_word(len, 'ab', dimension_bound=1),
                  auto_guess_word(len, 'ab', max_dimension=1)):
            self.assertEqual(r.status, 'FAILED', r.report())
            with self.assertRaises(ValueError):
                r.generate_code()
            with self.assertRaises(ValueError):
                r.evaluate('a')
        for args in (dict(max_words=126), dict(max_length=1), dict(checks=[('c', 0)]),
                     dict(checks=[('b', 1), ('b', 2)])):
            with self.assertRaises(ValueError):
                auto_guess_word(lambda w: self.fail('unexpected oracle call'), 'ab', **args)

    def test_abc222h_from_short_prefix(self):
        r = auto_guess(trees(), max_power=4, max_degree=3, max_terms=20,
                       checks=[(222, 987355927), (222222, 675337738)])
        self.assertEqual(r.status, 'VALIDATED', r.report())
        self.assertEqual(r.training_terms, 16)
        self.assertIn('certified for the guessed equation', r.report())
        self.assertEqual(r.evaluate(222), 987355927)
        self.check_solver(r, 222222, 675337738)
        self.assertEqual(auto_guess(trees(), max_degree=3, max_terms=20).status, 'FAILED')
        eq = [[0, 1], [-1, 6], [0, 11], [0, 6], [0, 1]]
        r = auto_guess([0], equation=eq, max_degree=3, max_order=3)
        self.assertEqual(r.status, 'PROVEN')
        self.assertEqual(r.evaluate(222222), 675337738)
        self.assertEqual(auto_guess([0, 2], equation=eq).status, 'FAILED')

    def test_trusted_branch(self):
        eq = [[1], [-1], [0, 1]]
        r = auto_guess(iter([1]), equation=eq, mod=101, max_n=99)
        self.assertEqual(r.status, 'PROVEN')
        self.assertEqual(r.evaluate(20), comb(40,20)//21 % 101)
        self.assertEqual(auto_guess([1], equation=eq, mod=101, max_n=100).status, 'FAILED')
        self.assertEqual(auto_guess([1], equation=eq, checks=[(10, 0)]).status, 'FAILED')
        self.assertEqual(auto_guess([1], equation=eq, max_degree=0).status, 'FAILED')
        self.assertEqual(auto_guess([0], equation=[[0],[0],[1]]).status, 'FAILED')
        with self.assertRaises(ValueError):
            auto_guess([1], equation=eq, order_bound=3)

    def test_known_formula_codegen(self):
        def answer(n):
            return (n*n+4*n+1) * comb(2*n, n) // (n+1)
        r = auto_guess([answer(i) for i in range(15)], max_order=1, max_degree=2,
                       known_sequences=('catalan',), checks=[(100,answer(100))])
        self.assertEqual((r.method, r.status), ('known', 'VALIDATED'))
        self.assertIn('catalan', r.report())
        self.check_solver(r, 100, answer(100) % r.mod)
        r = auto_guess([1, 1, 2, 6, 24, 120, 720, 5040, 40320], known_sequences=())
        self.assertIn('hypergeometric', r.report())
        self.assertEqual(r.evaluate(10), 3628800)

    def test_weighted_search_and_export(self):
        def f(xs):
            return sum(x*x for x in xs)
        r = auto_guess_weights(f, 2, nodes=[0, 1, -1], checks=[([9, 2], 85)])
        self.assertEqual(r.status, 'VALIDATED', r.report())
        self.assertTrue(r.validate([([-30],900)]))
        self.check_solver(r, '2 3 4 5', 54)
        r = auto_guess_weights(f, 2, dimension_bound=2)
        self.assertEqual(r.status, 'PROVEN')
        for r in (auto_guess_weights(f, 1, checks=[([2],4)]),
                  auto_guess_weights(lambda x: int(len(x)==5), 1, max_length=5),
                  auto_guess_weights(f, 2, dimension_bound=1)):
            self.assertEqual(r.status, 'FAILED', r.report())
            with self.assertRaises(ValueError):
                r.generate_code()
        with self.assertRaises(ValueError):
            auto_guess_weights(lambda w: self.fail('oracle called'), 1, max_words=126)

    def test_weighted_fps(self):
        def naive(word):
            return [sum(x if c == 'a' else -x for c, x in word)]

        r = auto_guess_weighted_fps(naive, 'ab', max_length=4, checks=[([('b', 5)], [-5, 0])])
        self.assertEqual((r.status, r.external_checks), ('VALIDATED', 1))
        self.assertEqual((r.training_cases, r.validation_cases), (85, 256))
        self.assertTrue(r.validate([([('a', 8), ('b', 7)], [1])]))
        self.check_solver(r, "[('b', 4), ('a', 9)]", 5)
        r = auto_guess_weighted_fps(naive, 'a', mod=17, checks=[([('a', 18)], [1])])
        self.assertEqual(r.status, 'CONJECTURED')
        r = auto_guess_weighted_fps(naive, 'a', checks=[([('a', 2)], [4])])
        self.assertEqual(r.status, 'FAILED')
        r = auto_guess_weighted_fps(lambda word: [int(len(word)==4)], 'a', max_length=4)
        self.assertEqual(r.status, 'FAILED')
        with self.assertRaises(ValueError):
            auto_guess_weighted_fps(self.fail, 'ab', max_length=4, max_words=340)

    def test_tree_search(self):
        calls = []
        result = auto_guess_tree(lambda t: calls.append(t) or t.count('x'), max_nodes=5,
                                 checks=[('x'*12+'*'*11, 12)], dimension_bound=2)
        self.assertEqual((result.status, result.training_cases, result.validation_cases), ('PROVEN', 23, 42))
        self.assertEqual(len(set(calls)), len(calls))
        self.assertTrue(result.validate([('xx*', 998244355)]))
        self.check_solver(result, 'xxxx***', 4)
        self.assertEqual(auto_guess_tree(len, dimension_bound=3).status, 'FAILED')
        self.assertEqual(auto_guess_tree(len, checks=[('xx*', 0)]).status, 'FAILED')

    def test_tree_graph_formats(self):
        for fmt, naive, tree, sample in [
            ('adjacency', lambda g: len(g[0]), [[1], [0, 2], [1]], [list(range(1, 8))] + [[0]]*7),
            ('edges', lambda e: sum(u == 0 for u, _ in e), [(1, 2), (1, 0)], [(i, 0) for i in range(1, 8)]),
            ('parent', lambda p: p.count(0), [2, 0, -1], [-1] + [0]*7),
        ]:
            with self.subTest(fmt=fmt):
                r = auto_guess_tree(naive, tree_format=fmt, max_nodes=5, checks=[(sample, 7)])
                self.assertEqual((r.status, r.external_checks), ('VALIDATED', 1))
                self.assertTrue(r.validate([(tree, 1)]))
                self.assertEqual(r.automaton.evaluate(tree), 1)
                self.assertEqual(r.evaluate('xx*x*', tree_format='postfix'), 2)
                self.check_solver(r, repr(tree), 1)
        with self.assertRaisesRegex(ValueError, 'conflicting checks'):
            auto_guess_tree(len, tree_format='edges', max_nodes=5,
                            checks=[([(1, 0)], 1), ([(0, 1)], 2)])
        r = auto_guess_tree(len, [3], operations=[4], tree_format='parent', max_nodes=5)
        self.assertEqual(r.evaluate([3, 3, 4], tree_format='postfix'), 2)
        self.check_solver(r, '[-1, 0, 1]', 3)

    def test_tree_edge_labels(self):
        for fmt, naive, tree in [
            ('edges', lambda e: sum(w == 'r' for _, _, w in e), [(0, 1, 'b'), (1, 2, 'r')]),
            ('adjacency', lambda g: sum(w == 'r' for row in g for _, w in row)//2,
             [[(1, 'b')], [(0, 'b'), (2, 'r')], [(1, 'r')]]),
            ('parent', lambda p: sum(w == 'r' for _, w in p), [(-1, None), (0, 'b'), (1, 'r')]),
        ]:
            with self.subTest(fmt=fmt):
                r = auto_guess_tree(naive, operations='rb', tree_format=fmt, max_nodes=5,
                                    checks=[(tree, 1)], dimension_bound=2)
                self.assertEqual(r.status, 'PROVEN')
                self.assertEqual(r.evaluate(tree), 1)
                self.assertEqual(r.evaluate('xxxrb', tree_format='postfix'), 1)
                self.assertEqual(r.evaluate([], tree_format='edges'), 0)
                self.check_solver(r, repr(tree), 1)

    def test_tree_label_checks(self):
        edges = [(0, 1), (0, 2), (0, 3), (0, 4)]
        r = auto_guess_tree(lambda e, s: s.count('#'), '.#', tree_format='edges', max_trees=110,
                            checks=[((edges, '#...#'), 2)])
        self.assertEqual((r.status, r.external_checks), ('VALIDATED', 1))
        self.assertTrue(r.validate([((edges, '.#.#.'), 2)]))
        self.assertEqual(r.evaluate(edges, labels='.#...'), 1)
        self.assertEqual(r.evaluate([-1], tree_format='parent', labels='#'), 1)
        self.check_solver(r, repr((edges, '#####')), 5)

    def test_max_plus_search(self):
        result = auto_guess_max_plus(lambda s: -len(s) if 'b' in s else None, 'ab',
                                     checks=[('b'*20, -20), ('a'*20, None)])
        self.assertEqual((result.status, result.external_checks), ('VALIDATED', 2))
        self.assertTrue(result.validate([('', None), ('ab', -2)]))
        self.check_solver(result, 'aaa', None)
        self.check_solver(result, 'abb', -3)
        with self.assertRaises(ValueError):
            auto_guess_max_plus(len, 'a', checks=[('a', 1), ('a', None)])

    def test_fps_search(self):
        result = auto_guess_fps(lambda w: [0]*len(w) + [1], 'a', mod=17,
                                checks=[('a'*10, [0]*10 + [18, 0])])
        self.assertEqual(result.status, 'VALIDATED')
        self.assertIn('dimension=1', result.report())
        self.assertEqual(result.evaluate('a'), [0, 1])
        self.check_solver(result, 'aa', '0 0 1')
        self.assertFalse(result.validate([('a', [1])]))
        self.assertEqual(auto_guess_fps(lambda w: [], 'a').status, 'CONJECTURED')

    def test_structured_holdout_and_caps(self):
        for result in [auto_guess_max_plus(lambda w: int(len(w) == 6), 'a'),
                       auto_guess_fps(lambda w: [int(len(w) == 6)], 'a'),
                       auto_guess_tree(lambda t: int(len(t) == 9), max_nodes=4)]:
            self.assertEqual(result.status, 'FAILED')
            self.assertIn('holdout', result.reason)
            with self.assertRaises(ValueError):
                result.evaluate('x')
            with self.assertRaises(ValueError):
                result.generate_code()
        with self.assertRaises(ValueError):
            auto_guess_tree(self.fail, max_nodes=10)
        with self.assertRaises(ValueError):
            auto_guess_max_plus(self.fail, 'abc', max_words=100)
        with self.assertRaises(ValueError):
            auto_guess_fps(self.fail, 'abc', max_words=100)

    def test_array_word(self):
        calls = []

        def naive(w):
            self.assertIsInstance(w, tuple)
            calls.append(w)
            return sum(w)

        r = auto_guess_word(naive, iter([5, 1, 5]), max_length=4, max_words=31,
                            checks=[([5]*6, 30), (iter([5]*6), 30)])
        self.assertEqual((r.status, r.training_words, r.validation_words, r.external_checks),
                         ('VALIDATED', 15, 16, 1))
        self.assertEqual(len(set(calls)), 31)
        self.assertEqual(r.evaluate(iter([5, 1])), 6)
        self.assertTrue(r.validate([([1, 5], 6), (iter([5, 5]), 10)]))
        self.check_solver(r, '5 1 5', 11)
        self.check_solver(r, '', 0)
        for checks in [[([5], 5), ((5,), 0)], [(iter([2]), 2)]]:
            with self.assertRaises(ValueError):
                auto_guess_word(self.fail, {5, 1}, checks=checks)

    def test_array_structured(self):
        tree = auto_guess_tree(lambda t: t.count(0), iter([0, 0]), operations=iter([1]),
                               max_nodes=5, dimension_bound=2, checks=[([0, 0, 1], 2)])
        self.assertEqual(tree.status, 'PROVEN')
        self.assertEqual(tree.evaluate(iter([0, 0, 1])), 2)
        self.check_solver(tree, '0 0 0 1 1', 3)
        score = auto_guess_max_plus(lambda w: -sum(w), range(2), checks=[(iter([1]*10), -10)])
        self.assertEqual(score.status, 'VALIDATED')
        self.assertTrue(score.validate([([0, 1], -1)]))
        self.check_solver(score, '0 1 1 1', -3)
        fps = auto_guess_fps(lambda w: [1, w.count('x')], iter(['x', 'y']),
                             checks=[(['x']*8, [1, 8])])
        self.assertEqual(fps.status, 'VALIDATED')
        self.check_solver(fps, "['y', 'x', 'x']", '1 2')
        with self.assertRaises(ValueError):
            auto_guess_max_plus(len, range(2), checks=[([0, 1], 2), ((0, 1), 3)])

    def test_tuple_symbol_export(self):
        pairs = [(0, 1), (1, 0)]
        r = auto_guess_word(lambda w: sum(x for x, _ in w), pairs, max_length=4)
        self.assertEqual(r.evaluate(zip([0, 1], [1, 0])), 1)
        self.check_solver(r, [(1, 0), (0, 1)], 1)
        key = object()
        r = auto_guess_word(len, [key])
        self.assertEqual(r.evaluate([key]*4), 4)
        with self.assertRaisesRegex(ValueError, 'literal'):
            r.generate_code()
