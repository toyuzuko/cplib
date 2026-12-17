from itertools import product
from math import comb
from random import Random
import unittest

from cplib.mathematics import (
    ConvolutionMod, FormalPowerSeriesMod as FPS, FPSAutomaton, WeightedFPSAutomaton,
    find_weighted_fps_automaton, order_statistic_terms, set_convolution_mod, sum_order_statistics, sum_polynomial_powers, sum_shifted_binomials,
)
from test.atcoder.abc481g.weighted_fps import solve


class WeightedFPSTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_convolution_mod, ConvolutionMod.get_mod())
        self.addCleanup(FPS.set_mod, FPS.get_mod())
        FPS.set_mod(998244353)

    def test_shared_basis(self):
        def naive(word):
            a = []
            for op, w in word:
                if op == 0:
                    if not a:
                        a = [0]
                    a[0] += w*w + 1
                else:
                    a = [0] + [x * (w+1) for x in a]
            a = [x % 101 for x in a]
            while a and not a[-1]:
                a.pop()
            return a

        nodes = (-3, 1, 7)
        m = find_weighted_fps_automaton(naive, iter([0, 1]), 2, 3, nodes=nodes, mod=101)
        self.assertEqual(m.dimension, 2)
        word = [(0, 3), (1, 98), (0, -8), (1, 5)]
        self.assertEqual(m.evaluate(iter(word)), naive(word))
        self.assertEqual(m.evaluate_repeated(word, 2, precision=3), naive(word*2)[:3])
        self.assertEqual(m.evaluate([(0, 1), (1, -1)]), [])
        self.assertEqual(m.evaluate([], precision=0), [])
        with self.assertRaises(ValueError):
            m.evaluate([(8, 4)])
        self.assertEqual(FPS.get_mod(), 998244353)
        self.assertEqual(ConvolutionMod.get_mod(), 998244353)
        self.assertIsNone(find_weighted_fps_automaton(naive, [0, 1], 2, 3, max_dimension=1))

    def test_interpolation_limits(self):
        for args in (dict(weight_degree=-1), dict(nodes=[1]), dict(nodes=[0, 17], mod=17),
                     dict(weight_degree=17, mod=17), dict(max_words=30)):
            with self.assertRaises(ValueError):
                find_weighted_fps_automaton(self.fail, 'a', **args)
        with self.assertRaises(ValueError):
            WeightedFPSAutomaton({('a', 1): [[[1]]], ('a', 18): [[[1]]]}, [[1]], 17)
        self.assertIsNone(find_weighted_fps_automaton(
            lambda word: [sum(w*w for _, w in word)], 'a', checks=[([('a', 3)], [9])]))
        m = find_weighted_fps_automaton(lambda word: [0]*(2*len(word))+[1], 'a', 0, max_degree=2)
        self.assertEqual(m.evaluate([('a', 100)]), [0, 0, 1])

    def test_scalar_products(self):
        m = WeightedFPSAutomaton({('a', 0): [[[1]]], ('a', 1): [[[1, 1]]]}, [[3, 1]], 17)
        letters = [('a', -1), ('a', 3)]
        self.assertEqual(m.factors(letters), [[1, 16], [1, 3]])
        terms = [(1, (0, 0)), (7, (0, 1)), (-3, (2, 3))]
        expected = [0]*7
        for c, (a, b) in terms:
            for j, v in enumerate(m.evaluate([letters[0]]*a + [letters[1]]*b)):
                expected[j] = (expected[j]+c*v) % 17
        for k in (0, 1, 3, None):
            answer = expected[:k]
            while answer and not answer[-1]:
                answer.pop()
            self.assertEqual(m.sum_products(iter(letters), iter(terms), precision=k), answer)
        with self.assertRaises(ValueError):
            m.sum_products(letters, [(1, [1])])
        self.assertEqual(FPS.get_mod(), 998244353)
        m2 = FPSAutomaton({'x': [[[1], [1]], [[], [1]]]}, [[], [1]])
        with self.assertRaises(ValueError):
            m2.factors('x')

    def test_power_sums(self):
        rng = Random(481)
        for mod in (998244353, 17, 12):
            FPS.set_mod(mod)
            for _ in range(30):
                bases = [[rng.randrange(-3, 4) for _ in range(rng.randrange(5))]
                         for _ in range(rng.randrange(5))]
                terms = [(rng.randrange(-9, 10), [rng.randrange(5) for _ in bases])
                         for _ in range(rng.randrange(14))]
                expected = FPS([])
                for c, es in terms:
                    value = FPS([c])
                    for b, e in zip(bases, es):
                        for _ in range(e):
                            value *= FPS(b)
                    expected += value
                for limit in (None, 0, 5):
                    self.assertEqual(sum_polynomial_powers(bases, iter(terms), precision=limit),
                                     FPS(expected.coef[:limit]).trimmed().coef)

    def test_binomial(self):
        terms = [(i-6, i % 7, 170-i) for i in range(150)]
        expected = [0]*171
        for c, p, q in terms:
            for j in range(q+1):
                expected[p+j] += c*comb(q, j)
        self.assertEqual(sum_shifted_binomials(terms), [x % FPS.get_mod() for x in expected])
        self.assertEqual(sum_shifted_binomials([(1, 10**10, 2)], precision=4), [])
        self.assertEqual(sum_shifted_binomials([(1, 1, 2), (-1, 1, 2)]), [])
        self.assertEqual(sum_shifted_binomials([]), [])
        self.assertEqual(sum_shifted_binomials([(0, 0, 10**10)]), [])
        with self.assertRaises(TypeError):
            sum_shifted_binomials([(1, 0, 0.5)])
        with self.assertRaises(ValueError):
            sum_polynomial_powers([[1]], [(1, [])])
        with self.assertRaises(ValueError):
            sum_shifted_binomials([(1, -1, 1)])
        with self.assertRaises(ValueError):
            sum_shifted_binomials([], precision=-1)

    def test_order_statistics(self):
        rng = Random(42)
        for k in (1, 2, 3, 4):
            for n in range(6):
                rows = [[rng.randrange(-2, 4) for _ in range(k)] for _ in range(n)]
                columns = zip(*(sorted(t) for t in product(*rows)))
                expected = [sum(x*x-3 for x in col) % 998244353 for col in columns]
                self.assertEqual(sum_order_statistics(map(iter, rows), k, score=[-3, 0, 1]), expected)
                self.assertEqual(sum_order_statistics(rows, k, score=lambda x: x*x-3), expected)
                for _, counts in order_statistic_terms(rows, k):
                    self.assertEqual(sum(counts), n-1)
                    self.assertGreaterEqual(min(counts), 0)
        self.assertEqual(sum_order_statistics([[1, 2]]*3, score=[]), [0]*3)
        with self.assertRaises(ValueError):
            sum_order_statistics([[1]])
        with self.assertRaises(ValueError):
            sum_order_statistics([], 0)
        with self.assertRaises(ValueError):
            sum_order_statistics([], factors=[[1]])

    def test_abc481g(self):
        rng = Random(481)
        for n in range(1, 9):
            for _ in range(8):
                pairs = [tuple(sorted(rng.sample([1, 2, 3, 4, 998244352], 2))) for _ in range(n)]
                columns = zip(*(sorted(values) for values in product(*pairs)))
                self.assertEqual(solve(pairs), [sum(col) % 998244353 for col in columns])
        self.assertEqual(solve([(1, 998244352)]), [0])
