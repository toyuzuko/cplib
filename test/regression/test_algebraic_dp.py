import unittest
from math import comb, factorial
from random import Random

from cplib.mathematics import (
    ConvolutionMod,
    FormalPowerSeriesMod as FPS,
    KnownSequenceRelation,
    PolynomialTransition,
    algebraic_series_prefix,
    algebraic_to_recurrence,
    evaluate_polynomial_recurrence,
    find_hypergeometric_ratio,
    find_known_sequence_relation,
    find_polynomial_transition,
    set_convolution_mod,
    verify_algebraic_recurrence,
    verify_hypergeometric_recurrence,
)


class AlgebraicDPTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_convolution_mod, ConvolutionMod.get_mod())
        self.addCleanup(FPS.set_mod, FPS.get_mod())
        FPS.set_mod(998244353)

    def test_catalan_and_reducible_equation(self):
        cat = [[1], [-1], [0, 1]]
        # Multiply by y+1. The two simple branches at x=0 are 1 and -1.
        product = [[1], [0], [-1, 1], [0, 1]]
        p = FPS.get_mod()
        self.assertEqual(algebraic_series_prefix(product, -1, 50), [p-1]+[0]*49)
        for eq in (cat, product):
            values = algebraic_series_prefix(eq, 1, 128)
            self.assertEqual(values, [comb(2*i, i)//(i+1) % p for i in range(128)])
            fit = algebraic_to_recurrence(eq, 1, 1, 1)
            self.assertEqual(fit, [[p-2, p-4], [2, 1]])
            self.assertTrue(verify_algebraic_recurrence(eq, 1, fit))
            self.assertFalse(verify_algebraic_recurrence(eq, 1, [[-2, -3], [2, 1]]))
            self.assertIsNone(algebraic_to_recurrence(eq, 1, 1, 0))

    def test_random_simple_roots(self):
        rng = Random(2026)
        for p in (2, 7, 101, 998244353):
            FPS.set_mod(p)
            for _ in range(8):
                # F = c + x * (a + bF + dF² + eF³).
                a, b, d, e, c = (rng.randrange(p) for _ in range(5))
                eq = [[c, a], [-1, b], [0, d], [0, e if e else 1]]
                values = [c]
                square = []
                for n in range(64):
                    square.append(sum(values[j] * values[n-j] for j in range(n+1)) % p)
                    cube = sum(square[j] * values[n-j] for j in range(n+1))
                    values.append(((a if n == 0 else 0) + b*values[n] + d*square[n] + (e or 1)*cube) % p)
                self.assertEqual(algebraic_series_prefix(eq, c, len(values)), values)

    def test_delayed_errors_and_bad_equations(self):
        # F = 1 + x^80 defeats a check based on the first few coefficients.
        self.assertFalse(verify_algebraic_recurrence([[1]+[0]*79+[1], [-1]], 1, [[0], [1]]))
        self.assertTrue(verify_algebraic_recurrence([[1], [-1, 1]], 1, [[-1], [1]]))
        for eq, c in (([], 1), ([[0], [0], [1]], 0), ([[1], [-1]], 2)):
            with self.assertRaises(ValueError):
                algebraic_series_prefix(eq, c, 3)
        with self.assertRaises(ValueError):
            verify_algebraic_recurrence([[1], [-1]], 1, [[0], [0]])
        with self.assertRaises(ValueError):
            algebraic_to_recurrence([[1], [-1]], 1, 0)
        self.assertEqual(algebraic_series_prefix([[1], [-1]], 1, 0), [])

    def test_abc222h(self):
        eq = [[0, 1], [-1, 6], [0, 11], [0, 6], [0, 1]]
        coef = algebraic_to_recurrence(eq, 0, 3, 3)
        self.assertTrue(verify_algebraic_recurrence(eq, 0, coef))
        self.assertEqual(evaluate_polynomial_recurrence(coef, [0, 1, 6], 222), 987355927)

    def test_reference_catalog(self):
        p = FPS.get_mod()
        fib = [0, 1]
        for i in range(100):
            fib.append(fib[-1] + fib[-2])
        for name, oracle in (
            ('one', lambda i: 1), ('factorial', factorial),
            ('inverse_factorial', lambda i: pow(factorial(i), -1, p)),
            ('central_binomial', lambda i: comb(2*i, i)),
            ('catalan', lambda i: comb(2*i, i)//(i+1)),
            ('fibonacci', lambda i: fib[i]), ('pow2', lambda i: 2**i), ('pow3', lambda i: 3**i),
        ):
            def term(i):
                return oracle(i) * (i*i+3) * pow(i+7, -1, p) % p
            with self.subTest(name=name):
                fit = find_known_sequence_relation([term(i) for i in range(20)], name, 2)
                self.assertEqual(fit, KnownSequenceRelation(name, [3, 0, 1], [7, 1]))
                self.assertEqual(fit.first_singularity(), p-7)
                self.assertEqual(fit.evaluate(100), term(100))
                with self.assertRaises(ValueError):
                    fit.evaluate(p-7)

    def test_ratios_and_singularities(self):
        seq = [factorial(i) for i in range(12)]
        self.assertEqual(find_hypergeometric_ratio(seq), ([1, 1], [1]))
        self.assertTrue(verify_hypergeometric_recurrence([1, 1], [1], [[-2,-3,-1], [0], [1]]))
        self.assertFalse(verify_hypergeometric_recurrence([1, 1], [1], [[-1,-3,-1], [0], [1]]))
        self.assertTrue(verify_hypergeometric_recurrence([1], [1, 1], [[-1], [], [2,3,1]]))
        self.assertIsNone(find_hypergeometric_ratio([0,1,1,1,1,1]))
        with self.assertRaises(ValueError):
            find_known_sequence_relation(seq, 'invalid')
        FPS.set_mod(7)
        self.assertIsNone(find_known_sequence_relation(seq, 'inverse_factorial'))
        self.assertEqual(KnownSequenceRelation('catalan', [1], [1]).first_singularity(), 6)

    def test_weighted_interpolation_and_progression(self):
        def oracle(xs):
            value = 0
            for x in xs:
                value = ((x*x+1)*value + x) % 998244353
            return value
        model = find_polynomial_transition(oracle, 2, 4, nodes=[-1, 0, 2])
        self.assertEqual(model.dimension, 2)
        self.assertEqual(model.evaluate([10,-1,7]), oracle([10,-1,7]))
        for start, length in ((0,0), (3,4), (-10,150), (35,1000)):
            self.assertEqual(model.evaluate_progression(length, start=start), oracle(range(start, start+length)))
        self.assertIsNone(find_polynomial_transition(oracle, 1, checks=[([2, 4], oracle([2, 4]))]))
        zero = find_polynomial_transition(lambda w: 0, 0)
        self.assertEqual(zero.evaluate_progression(1000), 0)

    def test_weighted_bounds(self):
        for args in (dict(nodes=[1, 8]), dict(max_dimension=-1), dict(max_words=5), dict(max_length=0)):
            with self.assertRaises(ValueError):
                find_polynomial_transition(lambda w: self.fail('oracle called'), 1, mod=7, **args)
        m = PolynomialTransition([1], [[[1, 1]]], [1], mod=17)
        self.assertEqual(m.evaluate([1, 2, 3]), 7)
        with self.assertRaises(ValueError):
            m.evaluate_progression(10)
