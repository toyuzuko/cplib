from cplib.mathematics.rational import Rational
from itertools import product
from math import hypot, sqrt
from random import Random
import unittest

from cplib.optimization import (
    ExactCover, LinearProgramming, MaxSatSolver, discrete_convex_minimize,
    fibonacci_search, geometric_median, golden_section_search,
    linear_programming_3d, ternary_search,
)


class OptimizationExtensionsTest(unittest.TestCase):
    def test_integer_search(self):
        for n in range(1, 70):
            for i in range(n):
                for j in (i, min(i + 3, n - 1), n - 1):
                    def f(x):
                        self.assertTrue(-10 <= x < n - 10)
                        return max(i - x - 10, x + 10 - j, 0)
                    self.assertEqual(fibonacci_search(f, -10, n - 11), i - 10)
                    self.assertEqual(fibonacci_search(lambda x: -f(x), -10, n - 11, maximize=True), i - 10)
                    self.assertEqual(discrete_convex_minimize(f, -10, n - 11), i - 10)
        for search in (fibonacci_search, discrete_convex_minimize):
            self.assertEqual(search(lambda x: (x - 10**30)**2, -10**50, 10**50), 10**30)
            with self.assertRaises(ValueError):
                search(abs, 1, 0)

    def test_real_search(self):
        for search in (ternary_search, golden_section_search):
            self.assertAlmostEqual(search(lambda x: abs(x + 0.7), -3, 4), -0.7)
            self.assertAlmostEqual(search(lambda x: -abs(x - 1), -8, 2, maximize=True), 1)
            self.assertAlmostEqual(search(lambda x: -x, -1, 4), 4)
            self.assertAlmostEqual(search(lambda x: x, -1, 4), -1)
            self.assertEqual(search(abs, 1, 1), 1)
            self.assertLess(abs(search(abs, -1e308, 1e308) / 1e308), 1e-12)
            with self.assertRaises(ValueError):
                search(abs, 0, float('inf'))
        probes = []
        golden_section_search(lambda x: probes.append(x) or abs(x), -10, 10, iterations=20)
        self.assertLessEqual(len(probes), 21)

    def test_exact_cover(self):
        rng = Random(51)
        for _ in range(180):
            n, m = rng.randrange(7), rng.randrange(9)
            primary = rng.randrange(n + 1)
            rows = [[j for j in range(n) if rng.randrange(3) == 0] for _ in range(m)]
            solver = ExactCover(primary, secondary=n - primary)
            for i, row in enumerate(rows):
                self.assertEqual(solver.add_row(row), i)
            expected = []
            for mask in range(1 << m):
                selected = [i for i in range(m) if mask >> i & 1]
                counts = [sum(j in rows[i] for i in selected) for j in range(n)]
                if all(int(j < primary) <= count <= 1 for j, count in enumerate(counts)):
                    expected.append(selected)
            self.assertEqual(sorted(sorted(ids) for ids in solver.solutions()), sorted(expected))
            self.assertEqual(solver.count(), len(expected))
            self.assertEqual(solver.solve() is None, not expected)
        with self.assertRaises(IndexError):
            ExactCover(2).add_row([2])

    def test_eight_queens(self):
        n = 8
        cover = ExactCover(2 * n, 4 * n - 2)
        for i in range(n):
            for j in range(n):
                cover.add_row([i, n + j, 2 * n + i + j, 5 * n - 2 + i - j])
        self.assertEqual(cover.count(), 92)
        self.assertEqual(len(cover.solve()), 8)

    def test_maxsat(self):
        rng = Random(712)
        for _ in range(300):
            n = rng.randrange(8)
            solver = MaxSatSolver(n)
            hard, soft = [], []
            for _ in range(rng.randrange(18)):
                clause = [(rng.randrange(n), bool(rng.randrange(2))) for _ in range(rng.randrange(5) if n else 0)]
                if rng.randrange(4):
                    weight = rng.randrange(9)
                    solver.add_soft_clause(clause, weight)
                    soft.append((clause, weight))
                else:
                    solver.add_hard_clause(clause)
                    hard.append(clause)

            def score(bits):
                def ok(clause):
                    return any(bits[i] == v for i, v in clause)
                if all(map(ok, hard)):
                    return sum(w for clause, w in soft if ok(clause))
                return -1

            best = max(map(score, product([False, True], repeat=n)))
            result = solver.solve()
            self.assertEqual(result, solver.solve())
            self.assertEqual(bool(result), best >= 0)
            self.assertEqual(result.value, None if best < 0 else best)
            if result:
                self.assertEqual(score(result.assignment), best)
        solver = MaxSatSolver(2)
        solver.add_soft_clause([(0, True)], 10**50)
        solver.add_hard_clause([(0, False)])
        solver.add_soft_clause([(1, True), (1, False)], 3)
        self.assertEqual(solver.solve().value, 3)
        solver.add_hard_clause([(0, True)])
        self.assertIsNone(solver.solve().assignment)
        with self.assertRaises(ValueError):
            solver.add_soft_clause([], -1)

    def test_lp3_against_simplex(self):
        rng = Random(829)
        for case in range(300):
            rows = [tuple(rng.randint(-3, 3) for _ in range(4)) for _ in range(rng.randrange(12))]
            lp = LinearProgramming(3, exact=True)
            for i in range(3):
                lp.set_bounds(i, None, None)
                if case % 2:
                    for sign in (-1, 1):
                        rows.append(tuple(sign if i == j else 0 for j in range(3)) + (5,))
            for a, b, c, d in rows:
                lp.add_leq([a, b, c], d)
            obj = tuple(rng.randint(-2, 2) for _ in range(3))
            minimize = bool(case % 3)
            expected = (lp.minimize if minimize else lp.maximize)(obj)
            actual = linear_programming_3d(rows, obj, minimize=minimize, seed=case)
            self.assertEqual(actual[:2], expected[:2], (rows, obj))
            if actual.solution is not None:
                x, y, z = actual.solution
                self.assertTrue(all(a*x + b*y + c*z <= d for a, b, c, d in rows))
                self.assertEqual(obj[0]*x + obj[1]*y + obj[2]*z, actual.value)

    def test_lp3_degenerate(self):
        for seed in range(6):
            for rows, obj, status in [
                ([], (0, 0, 0), 'OPTIMAL'), ([], (1, 1, 1), 'UNBOUNDED'),
                ([(0, 0, 0, -1)], (0, 1, 0), 'INFEASIBLE'),
                ([(1, 1, 1, 0), (-1, -1, -1, 0)], (1, 1, 1), 'OPTIMAL'),
                ([(1, 1, 1, 0), (-1, -1, -1, 0)], (1, 0, 1), 'UNBOUNDED'),
            ]:
                self.assertEqual(linear_programming_3d(rows, obj, seed=seed).status, status)
            rows = [(0.5, 0, 0, 1), (0, 1, 0, Rational(1, 3)), (0, 0, 1, 10**30)]
            self.assertEqual(linear_programming_3d(rows, (1, 1, 1), seed=seed).value, 10**30 + Rational(7, 3))

    def test_geometric_median(self):
        self.assertEqual(geometric_median([(7, 9)]), (7, 9))
        x, y = geometric_median([(0, 0), (2, 0), (1, sqrt(3))])
        self.assertAlmostEqual(x, 1)
        self.assertAlmostEqual(y, 1 / sqrt(3))
        x, y = geometric_median([(0, 0), (2, 0), (0, 2)])
        self.assertAlmostEqual(x, 1 - 1 / sqrt(3))
        self.assertAlmostEqual(x, y)
        for points, weights in [
            ([(0, 0), (2, 0), (0, 1)], [5, 1, 1]),
            ([(0, 0), (0, 0), (1, 2)], None),
            ([(0, 0), (0, 10)], [1, 0]),
            ([(0, 0), (0, 1), (0, 2), (0, 3), (0, -6)], None),
        ]:
            x, y = geometric_median(points, weights=weights)
            self.assertLess(hypot(x, y - (1 if len(points) == 5 else 0)), 1e-7)
        for height in (1 / sqrt(3), 1 / sqrt(3) + 1e-5, 0.5):
            x, y = geometric_median([(-1, 0), (1, 0), (0, height)])
            self.assertAlmostEqual(y, min(height, 1 / sqrt(3)), places=7)
        # Centroid coincides with a nonoptimal data point.
        x, y = geometric_median([(0, 0), (1, 0), (1, 1), (1, -1), (-3, 0)])
        self.assertAlmostEqual(x, 1 - 1/sqrt(3))
        self.assertAlmostEqual(y, 0)
        with self.assertRaises(ValueError):
            geometric_median([])
        with self.assertRaises(ValueError):
            geometric_median([(0, 0)], weights=[0])
