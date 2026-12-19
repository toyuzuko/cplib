import math
import unittest
from random import Random

from cplib.mathematics import (
    AffineCycle,
    ConvolutionMod,
    FormalPowerSeriesMod as FPS,
    LinearAlgebraFp,
    evaluate_polynomial_recurrence,
    extrapolate_linear_recurrence,
    find_affine_cycle,
    find_algebraic_generating_function,
    find_linear_recurrence,
    find_polynomial_recurrence,
    find_quasipolynomial,
    find_sequence_relation,
    polynomial_matrix_product,
    polynomial_shift_sampling,
    set_convolution_mod,
)


class GuessingTest(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_convolution_mod, ConvolutionMod.get_mod())
        self.addCleanup(FPS.set_mod, FPS.get_mod())
        FPS.set_mod(998244353)

    def test_bounded_lazy_fit(self):
        rng = Random(61)
        for mod in (2, 17, 998244353):
            FPS.set_mod(mod)
            for _ in range(80):
                bound = rng.randrange(1, 12)
                d = rng.randrange(1, bound + 1)
                coef = [rng.randrange(mod) for _ in range(d)]
                seq = [rng.randrange(mod) for _ in range(d)]
                for i in range(d, 70):
                    seq.append(sum(c * seq[i-j-1] for j, c in enumerate(coef)) % mod)
                degree = len(find_linear_recurrence(seq[:2*bound]))
                stream = iter(seq)
                self.assertEqual(extrapolate_linear_recurrence(stream, 69, order_bound=bound), seq[-1])
                self.assertEqual(list(stream), seq[bound+degree:])
                self.assertEqual(extrapolate_linear_recurrence(seq[:2*bound], 69), seq[-1])

    def test_transients_and_insufficient_prefix(self):
        self.assertEqual(extrapolate_linear_recurrence([0]*6, 10**30, order_bound=6), 0)
        self.assertEqual(extrapolate_linear_recurrence([0, 0, 1, 0, 0, 0], 10**25, order_bound=3), 0)
        self.assertEqual(extrapolate_linear_recurrence([-1, -2], 1, order_bound=9), FPS.get_mod()-2)
        for seq, k, bound in (([], 3, None), ([0, 1, 1], 5, None), ([1, 2], 9, 3),
                              ([1, 1, 2, 3], 9, 0), ([1], -1, None)):
            with self.assertRaises(ValueError):
                extrapolate_linear_recurrence(seq, k, order_bound=bound)

    def test_known_terms_and_contradictory_bounds(self):
        for seq in ([1, 1, 2], (0, 0, 1)):
            self.assertEqual(extrapolate_linear_recurrence(seq, 2, order_bound=1), seq[2])
            with self.assertRaisesRegex(ValueError, 'order_bound'):
                extrapolate_linear_recurrence(seq, 10, order_bound=1)
        # Iterators intentionally stop early, leaving later samples untouched.
        stream = iter([1, 1, 2])
        self.assertEqual(extrapolate_linear_recurrence(stream, 10, order_bound=1), 1)
        self.assertEqual(next(stream), 2)
        FPS.set_mod(12)
        with self.assertRaises(ValueError):
            extrapolate_linear_recurrence([1], 0)

    def test_polynomial_matrix_product_against_iteration(self):
        rng = Random(183)
        for mod in (2, 17, 19, 97, 257, 998244353, 1000000007):
            FPS.set_mod(mod)
            for r in (1, 2, 3):
                for n in (0, 1, 16, 17, 31, 80, 257, 529):
                    start = rng.randrange(-100, 100)
                    a = [[[rng.randrange(-5, 6) for _ in range(rng.randrange(5))]
                          for _ in range(r)] for _ in range(r)]
                    acc = [[int(i == j) for j in range(r)] for i in range(r)]
                    for t in range(start, start+n):
                        mat = [[sum(c * t**j for j, c in enumerate(poly)) % mod
                                for poly in row] for row in a]
                        acc = [[sum(x*y for x, y in zip(row, col)) % mod
                                for col in zip(*acc)] for row in mat]
                    self.assertEqual(polynomial_matrix_product(a, n, start=start), acc)
        self.assertEqual(polynomial_matrix_product([[[3]]], 10**30), [[pow(3, 10**30, mod)]])

    def test_dense_shift_without_native_ntt(self):
        p = 10**9 + 7
        FPS.set_mod(p)
        rng = Random(289)
        poly = [rng.randrange(p) for _ in range(257)]

        def evaluate(x):
            value = 0
            for c in reversed(poly):
                value = (value * x + c) % p
            return value

        samples = [evaluate(i) for i in range(257)]
        actual = polynomial_shift_sampling(257, 550, samples, p - 270)
        self.assertEqual(actual, [evaluate(i) for i in range(-270, 280)])
        # Check the complete block product and its tail against a direct loop.
        expected = 1
        for i in range(1, 100004):
            expected = expected * i % p
        self.assertEqual(polynomial_matrix_product([[[1, 1]]], 100003), [[expected]])
        self.assertEqual(ConvolutionMod.get_mod(), p)

    def test_catalan_and_motzkin(self):
        p = FPS.get_mod()
        cat = [math.comb(2*n, n) // (n+1) for n in range(15)]
        relation = find_polynomial_recurrence(cat, 3, 3)
        self.assertEqual(relation, [[p-2, p-4], [2, 1]])
        self.assertEqual(find_algebraic_generating_function(cat, 3, 2), [[1], [p-1], [0, 1]])
        self.assertEqual(evaluate_polynomial_recurrence(relation, [1], 10000),
                         math.comb(20000, 10000) // 10001 % p)
        motzkin = [1]
        for n in range(150):
            motzkin.append((motzkin[-1] + sum(motzkin[i]*motzkin[n-i-1] for i in range(n))) % p)
        relation = find_polynomial_recurrence(motzkin[:20], 3, 2)
        self.assertEqual(relation, [[p-3, p-3], [p-5, p-2], [4, 1]])
        for start in (2, 3, 11):
            for k in (0, 1, 5, 60, 150):
                self.assertEqual(evaluate_polynomial_recurrence(relation, motzkin[:start], k), motzkin[k])

    def test_singular_restart_and_field_isolation(self):
        matrix_mod = LinearAlgebraFp(0, 0).get_mod()
        FPS.set_mod(7)
        self.assertEqual(find_sequence_relation([[1, 2], [3, 6]]), [[4], [1]])
        self.assertEqual(LinearAlgebraFp(0, 0).get_mod(), matrix_mod)
        self.assertEqual(evaluate_polynomial_recurrence([[-3], [1]], [1], 10**21), pow(3, 10**21, 7))
        self.assertEqual(evaluate_polynomial_recurrence([[-1, -1], [1]], [1], 10**21), 0)
        with self.assertRaises(ValueError):
            evaluate_polynomial_recurrence([[-1], [1, 1]], [1], 7)
        self.assertEqual(evaluate_polynomial_recurrence([[-1], [1, 1]], [0] * 7 + [3], 9), 5)

    def test_singularity_at_last_step_and_after_restart(self):
        FPS.set_mod(7)
        # (n-2) a[n+2] = a[n]. An extra prefix can skip the first singularity.
        coef = [[-1], [0], [-2, 1]]
        self.assertEqual(evaluate_polynomial_recurrence(coef, [4, 1], 3), 6)
        with self.assertRaisesRegex(ValueError, 'n=2.*index 4'):
            evaluate_polynomial_recurrence(coef, [4, 1], 4)
        with self.assertRaisesRegex(ValueError, 'n=9.*index 11'):
            evaluate_polynomial_recurrence(coef, [0]*5, 10**25)
        with self.assertRaises(ValueError):
            evaluate_polynomial_recurrence([[-1], [-4, 0, 1]], [1], 3)

    def test_truncated_series_artifacts(self):
        # x*F or (F-F(0))^2 may vanish only because the prefix ends.
        for seq in ([0, 0, 0, 0, 0, 1], [1, 1, 1, 1, 1, 2], [0, 0, 0, 0, 1, 1]):
            self.assertIsNone(find_algebraic_generating_function(seq, 2, 2))
        self.assertEqual(find_algebraic_generating_function([3]+[0]*5, 2, 2), [[FPS.get_mod()-3], [1]])
        # A genuine order-two relation remains detectable after a delayed start.
        # F = x^2 + F^2.
        seq = [0, 0, 1, 0, 1, 0, 2, 0, 5, 0, 14, 0, 42]
        self.assertEqual(find_algebraic_generating_function(seq, 2, 2),
                         [[0, 0, 1], [FPS.get_mod()-1], [1]])

    def test_late_constraints_on_relations(self):
        # The first square system can have one candidate or many. In both
        # cases every remaining row must be checked before returning a fit.
        self.assertIsNone(find_sequence_relation([[1, 2, 3], [2, 4, 7]]))
        self.assertIsNone(find_sequence_relation([[0, 0, 1, 0], [0, 0, 0, 1]]))
        self.assertEqual(find_sequence_relation([[0, 0, 1, 2], [0, 0, 3, 6]]),
                         [[FPS.get_mod()-3], [1]])
        self.assertIsNone(find_polynomial_recurrence([1, 2, 4, 8, 16, 33], 1, 0))

    def test_relations_and_sample_limits(self):
        values = list(range(12))
        self.assertEqual(find_sequence_relation([values, [1]*12], 1), [[998244352], [0, 1]])
        self.assertIsNone(find_sequence_relation([[1], [2]]))
        self.assertIsNone(find_sequence_relation([[1, 2], [3, 7]]))
        self.assertIsNone(find_polynomial_recurrence([1, 1, 2, 5], 3, 3))
        self.assertIsNone(find_algebraic_generating_function([1, 1, 2, 5], 2, 1))
        self.assertEqual(find_polynomial_recurrence([0]*8, 1, 1), [[0], [1]])

    def test_quasipolynomial(self):
        FPS.set_mod(7)
        def value(i):
            q, r = divmod(i, 3)
            return [q**5 - q, q*q + 3, -1][r]
        fit = find_quasipolynomial([value(i) for i in range(70)], 5, 6)
        self.assertEqual(len(fit.differences), 3)
        FPS.set_mod(17)
        for k in [*range(100), 10**21]:
            self.assertEqual(fit.evaluate(k), value(k) % 7)
        self.assertIsNone(find_quasipolynomial([0, 1, 4], 1, 2))
        self.assertIsNone(find_quasipolynomial([0, 1, 0, 1, 0], 1, 1))
        with self.assertRaises(ValueError):
            fit.evaluate(-1)

    def test_affine_cycle(self):
        states = [[0, 7]]
        for _ in range(80):
            a, b = states[-1]
            states.append([min(a+4, b-1), min(a-2, b+3)])
        cycle = find_affine_cycle(states)
        self.assertIsNotNone(cycle)
        for k, expected in enumerate(states):
            i, gain = cycle.reduce(k)
            self.assertEqual([x+gain for x in states[i]], expected)
        self.assertEqual(find_affine_cycle([[0, 1], [2, 3]]), AffineCycle(0, 1, 2))
        self.assertIsNone(find_affine_cycle([[0, 1], [0, 2]]))
        for seq in ([[]], [[1], [2, 3]]):
            with self.assertRaises(ValueError):
                find_affine_cycle(seq)

    def test_invalid_arguments(self):
        for func, args in [
            (find_sequence_relation, ([],)), (find_sequence_relation, ([[1], []],)),
            (find_quasipolynomial, ([1], 0, 1)), (find_polynomial_recurrence, ([], 0, 1)),
            (find_algebraic_generating_function, ([], 1, -1)),
            (polynomial_matrix_product, ([], 1)), (polynomial_matrix_product, ([[[], []]], 0)),
            (evaluate_polynomial_recurrence, ([[1], [0]], [1], 1)),
            (evaluate_polynomial_recurrence, ([[1], [1]], [], 1)),
        ]:
            with self.assertRaises(ValueError):
                func(*args)
        FPS.set_mod(12)
        with self.assertRaises(ValueError):
            find_sequence_relation([[1, 2], [3, 4]])
        with self.assertRaises(ValueError):
            polynomial_matrix_product([[[1]]], 5)
