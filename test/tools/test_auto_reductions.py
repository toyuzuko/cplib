"""Exact reductions from pair scores and local binary objectives."""

from itertools import combinations, product
from random import Random
import unittest

from cplib.mathematics import (
    ConvolutionLargeIntegers, ConvolutionMod, compile_pair_sum, cross_correlation,
    integer_outer_products, pair_sum, set_convolution_mod,
)
from cplib.optimization import minimize_binary_quadratic
from cplib.string import hamming_distances, wildcard_pattern_matching
from cplib.tools.auto_qubo import auto_qubo
from test.tools._auto_dp_example import run_example


class CorrelationTest(unittest.TestCase):
    def test_empty_and_direct(self):
        f = lambda x, y: x - y
        self.assertEqual(cross_correlation([], [], f), [0])
        self.assertEqual(cross_correlation([1, 2], [], f), [0, 0, 0])
        self.assertEqual(cross_correlation([1], [2, 3], f), [])
        self.assertEqual(cross_correlation([7, 1, 4], [4, 5], f), [-1, -4])
        with self.assertRaises(TypeError):
            cross_correlation('a', 'b', lambda x, y: 1.5)
        calls = 0

        def count(x, y):
            nonlocal calls
            calls += 1
            return x == y

        scores = cross_correlation(range(1000), range(990), count)
        self.assertEqual(scores.method, 'direct')
        self.assertEqual(calls, 990 * 11)

    def test_integer_default(self):
        x, y = list(range(-200, 200)), list(range(-20, 100))
        scores = cross_correlation(x, y)
        self.assertEqual((scores.method, scores.products), ('convolution', 1))
        self.assertEqual(scores, [sum(x[i+j]*v for j, v in enumerate(y)) for i in range(281)])
        self.assertEqual(cross_correlation([1], []), [0, 0])
        self.assertEqual(cross_correlation([], [1]), [])

    def test_integer_outer_products(self):
        rng = Random(15)
        for n, m in product(range(6), repeat=2):
            matrix = [[rng.randrange(-9, 10) for _ in range(m)] for _ in range(n)]
            before = [row[:] for row in matrix]
            terms = list(integer_outer_products(matrix))
            self.assertEqual(matrix, before)
            self.assertLessEqual(len(terms), min(n, m))
            for i, j in product(range(n), range(m)):
                self.assertEqual(sum(u[i]*v[j] for u, v in terms), matrix[i][j])
        with self.assertRaises(ValueError):
            list(integer_outer_products([[1], [1, 2]]))

    def test_fast_paths(self):
        s, t = '01101' * 91, '0110' * 33
        result = cross_correlation(s, t, lambda x, y: x != y)
        self.assertEqual((result.products, result.status), (1, 'PROVEN'))
        self.assertEqual(result, hamming_distances(s, t))
        self.assertEqual(int(run_example('abc196f', s, t, script='correlation').stdout), min(result))
        s, t = 'aab*b' * 60, 'b*aa' * 21
        scores = cross_correlation(s, t, lambda x, y: x != y and '*' not in (x, y))
        self.assertEqual([v == 0 for v in scores], wildcard_pattern_matching(s, t))
        xs, ys = list(range(8)) * 50, list(range(6)) * 20
        for f, count in ((lambda x, y: 5*x - 2*y, 0),
                         (lambda x, y: (2*x-1)*(y+7) - 2*x, 1)):
            scores = cross_correlation(xs, ys, f)
            self.assertEqual(scores.products, count)
            self.assertEqual(scores, [sum(f(xs[i+j], y) for j, y in enumerate(ys))
                                      for i in range(len(xs)-len(ys)+1)])

    def test_asymmetric_and_signed_crt(self):
        rng = Random(196)
        old = ConvolutionMod.get_mod()
        try:
            set_convolution_mod(17)
            for a, b in ((3, 5), (5, 3), (4, 4)):
                s, t = [rng.randrange(a) for _ in range(221)], [rng.randrange(b) for _ in range(83)]
                for scale in (1, 10**14, 10**33, 10**60):
                    table = [[rng.randint(-10, 10) * scale for _ in range(b)] for _ in range(a)]
                    scores = cross_correlation(s, t, lambda x, y: table[x][y])
                    self.assertEqual(scores, [sum(table[x][y] for x, y in zip(s[i:], t))
                                              for i in range(len(s)-len(t)+1)])
            self.assertEqual(ConvolutionMod.get_mod(), 17)
        finally:
            set_convolution_mod(old)
        dot = ConvolutionLargeIntegers.middle_product
        self.assertEqual(dot([7], []), [0, 0])
        with self.assertRaises(ValueError):
            dot([], [7])
        for k in (1, 499122177, 10**12, 10**22, 10**50):
            self.assertEqual(dot([-k, k, k], [k, -k]), [-2*k*k, 0])


class QUBOTest(unittest.TestCase):
    def test_parity(self):
        different = lambda x, y: x != y
        triangle = [(0, 1, different), (1, 2, different), (2, 0, different)]
        r = auto_qubo(3, pairwise=triangle)
        self.assertEqual((r.status, r.method, r.value), ('PROVEN', 'elimination_dp', 2))
        self.assertIn(sum(r.assignment), (1, 2))
        self.assertIsNone(minimize_binary_quadratic([-2]*3, [(i, j, 2) for i, j, _ in triangle]))
        self.assertEqual(auto_qubo(3, pairwise=triangle, fixed={2: 1}).value, 2)
        # The last term cancels an edge before the parity test.
        self.assertEqual(auto_qubo(3, pairwise=triangle + [(1, 0, lambda x, y: x == y)]).value, 3)
        self.assertEqual(minimize_binary_quadratic([1], [(0, 0, -3)]), (-2, [1]))
        self.assertEqual(auto_qubo(0).assignment, [])
        with self.assertRaises(IndexError):
            auto_qubo(2, pairwise=[(0, -1, different)])
        with self.assertRaises(ValueError):
            auto_qubo(2, fixed={0: 3})

    def test_solver_selection(self):
        def clique(n, f):
            return [(i, j, f) for i, j in combinations(range(n), 2)]

        equal = clique(4, lambda x, y: x == y)
        different = clique(4, lambda x, y: x != y)
        r = auto_qubo(4, pairwise=equal)
        self.assertEqual((r.method, r.value, r.remaining), ('min_cut', 6, 4))
        r = auto_qubo(4, pairwise=different, max_sat_variables=0, max_width=3, max_states=30)
        self.assertEqual((r.method, r.value, r.width, r.states), ('treewidth_dp', 4, 3, 30))
        self.assertIn('width=3', r.report())
        self.assertEqual(sum(r.assignment), 2)
        r = auto_qubo(4, pairwise=different, max_states=29, max_sat_variables=4)
        self.assertEqual((r.method, r.value, r.remaining), ('max_sat', 4, 4))
        self.assertEqual(sum(r.assignment), 2)
        for limit in (0, 3):
            r = auto_qubo(4, pairwise=different, max_width=2, max_sat_variables=limit)
            self.assertEqual((r.status, r.method, r.value, r.assignment), ('FAILED', None, None, None))
            self.assertIn('parity', r.report())
        self.assertEqual(auto_qubo(17, pairwise=clique(17, lambda x, y: x != y)).status, 'FAILED')
        with self.assertRaises(ValueError):
            auto_qubo(1, max_sat_variables=-1)

        # Count the reduced core, including when the original variable IDs are sparse.
        pairs = [(i+10, j+10, f) for i, j, f in different]
        pairs.extend((i, i+1, lambda x, y: x != y) for i in range(10))
        r = auto_qubo(14, pairwise=pairs, max_sat_variables=0)
        self.assertEqual((r.method, r.value, r.width), ('treewidth_dp', 14, 3))
        self.assertEqual(sum(r.assignment[i] != r.assignment[j] for i, j, _ in pairs), 14)
        r = auto_qubo(14, pairwise=pairs, max_states=0, max_sat_variables=4)
        self.assertEqual((r.method, r.value, r.remaining), ('max_sat', 14, 4))
        self.assertEqual(sum(r.assignment[i] != r.assignment[j] for i, j, _ in pairs), 14)

    def test_low_width_large_core(self):
        # The third power of a path has consecutive four-vertex bags.
        n = 201
        edges = [(i, j, lambda x, y: x != y) for i in range(n) for j in range(i+1, min(n, i+4))]
        r = auto_qubo(n, pairwise=edges, max_sat_variables=0)
        self.assertEqual((r.method, r.remaining, r.width), ('treewidth_dp', n, 3))
        self.assertEqual(r.states, (n-3)*16 + 14)
        self.assertEqual(r.value, sum(r.assignment[i] != r.assignment[j] for i, j, _ in edges))
        # Independent DP on the last three colors.
        dp = {(): 0}
        for _ in range(n):
            nxt = {}
            for tail, score in dp.items():
                for x in range(2):
                    key = (*tail[-2:], x)
                    nxt[key] = max(nxt.get(key, 0), score + tail.count(1-x))
            dp = nxt
        self.assertEqual(r.value, max(dp.values()))
        for kw in ({'max_states': -1}, {'max_width': -1}):
            with self.assertRaises(ValueError):
                auto_qubo(1, **kw)

    def test_cycle(self):
        r = run_example('abc251e', 5, [2, 5, 3, 2, 5])
        self.assertEqual(r.stdout, '7\n')
        self.assertEqual(r.result.method, 'elimination_dp')
        self.assertEqual(run_example('abc251e', 2, [10, 3]).stdout, '3\n')
        self.assertEqual(run_example('abc251e', 20, [29, 27, 79, 27, 30, 4, 93, 89, 44, 88,
                                                   70, 75, 96, 3, 78, 39, 97, 12, 53, 62]).stdout, '426\n')

    def test_small_optima_and_witnesses(self):
        rng = Random(193)
        for n in range(1, 7):
            for _ in range(35):
                unary = [(i, rng.randint(-7, 7)) for i in range(n)]
                fixed = {i: rng.randrange(2) for i in range(n) if rng.randrange(4) == 0}
                pairs = [(rng.randrange(n), rng.randrange(n), [rng.randint(-8, 8) for _ in range(4)])
                         for _ in range(rng.choice((n+1, n*n)))]

                def score(a):
                    return sum(w*a[i] - 12 for i, w in unary) + sum(
                        table[2*a[i]+a[j]] for i, j, table in pairs)

                feasible = [a for a in product(range(2), repeat=n) if all(a[i] == x for i, x in fixed.items())]
                for goal in ('max', 'min'):
                    r = auto_qubo(n, objective=goal, fixed=fixed,
                                      unary=[(i, lambda x, w=w: w*x - 12) for i, w in unary],
                                      pairwise=[(i, j, lambda x, y, t=t: t[2*x+y]) for i, j, t in pairs])
                    self.assertEqual(r.status, 'PROVEN', r.report())
                    self.assertIn(tuple(r.assignment), feasible)
                    self.assertEqual(score(r.assignment), r.value)
                    self.assertEqual(r.value, (max if goal == 'max' else min)(map(score, feasible)))

    def test_zebraness(self):
        for grid in product('BW?', repeat=4):
            data = (2, ''.join(grid[:2]), ''.join(grid[2:]))
            self.assertEqual(run_example('abc193f', *data).stdout,
                             run_example('abc193f', *data, script='min_cut').stdout)


class EliminationExampleTest(unittest.TestCase):
    def test_vacation(self):
        for days, expected in (
            ([(10, 40, 70), (20, 50, 80), (30, 60, 90)], 210),
            ([(100, 10, 1)], 100),
            ([(6, 7, 8), (8, 8, 3), (2, 5, 2), (7, 8, 6), (4, 6, 8), (2, 3, 4), (7, 5, 1)], 46),
        ):
            r = run_example('dpc', len(days), *days, script='elimination')
            self.assertEqual(int(r.stdout), expected)
            self.assertLessEqual(r.result.decomposition.width, 1)
            actions = r.result.assignment
            self.assertTrue(all(x != y for x, y in zip(actions, actions[1:])))
            self.assertEqual(sum(row[x] for row, x in zip(days, actions)), expected)

    def test_shopping_street(self):
        for slots, profits, expected in (
            (['1101000101'], [[3, 4, 5, 6, 7, 8, 9, -2, -3, 4, -2]], 8),
            (['1111100000', '0000011111'], [[0, -2, -2, -2, -2, -2, -1, -1, -1, -1, -1]] * 2, -2),
            (['1111110011', '0101111010', '1011010101'],
             [[-8, 6, -2, -8, -8, 4, 8, 7, -6, 2, 2],
              [-9, 2, 0, 1, 7, -5, 0, -2, -6, 5, 5],
              [6, -6, 7, -9, 6, -5, 8, 0, -9, -7, -7]], 23),
        ):
            r = run_example('abc080c', len(slots), *map(list, slots), *profits, script='elimination')
            self.assertEqual(int(r.stdout), expected)
            self.assertTrue(any(r.result.assignment))


class PairSumTest(unittest.TestCase):
    def test_symbolic(self):
        for f in (lambda x, y: x == y, lambda x, y: x != y, lambda x, y: x >= y,
                  lambda x, y: abs(x-y), lambda x, y: max(0, y-x)**2,
                  lambda x, y: max(x, y, 0), lambda x, y: (x + 2*y)**3 - x*y + 5,
                  lambda x, y: (3*x <= 2*y-3) * (x+1) + abs(1-2*x+y),
                  lambda x, y: (y < 2) * x**0, lambda x, y: 11):
            plan = compile_pair_sum(f)
            for a in product(range(-2, 3), repeat=4):
                self.assertEqual(plan.evaluate(a), sum(f(x, y) for x, y in combinations(a, 2)))
        self.assertEqual(compile_pair_sum(lambda x, y: max(0, y-x)**2).powers, (0, 1, 2))
        self.assertEqual(compile_pair_sum(lambda x, y: x*y).method, 'prefix')
        self.assertEqual(int(run_example('abc351f', 3, [2, 5, 3], script='pair_sum').stdout), 4)
        self.assertEqual(pair_sum([], lambda x, y: x+y), 0)

    def test_unsupported(self):
        with self.assertRaises(ValueError):
            compile_pair_sum(lambda x, y: x**-1)
        with self.assertRaises(ValueError):
            compile_pair_sum(lambda x, y: abs(x*y))
        with self.assertRaises(ValueError):
            compile_pair_sum(lambda x, y: max(x, y), max_pieces=1)
        with self.assertRaises(TypeError):
            compile_pair_sum(lambda x, y: x // y)
