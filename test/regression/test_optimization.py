from cplib.mathematics.rational import Rational
from itertools import combinations, product
import random
import unittest

from cplib.optimization import BoundedIntegerTwoSatSolver, IntegerProgramming, LinearProgramming, linear_programming_2d


class OptimizationTest(unittest.TestCase):
    def test_bounded_integer_two_sat(self) -> None:
        rng = random.Random(277)
        for m in range(5):
            for _ in range(80):
                solver = BoundedIntegerTwoSatSolver(3, m)
                possible = list(product(range(m + 1), repeat=3))
                for _ in range(5):
                    i, j = rng.randrange(3), rng.randrange(3)
                    sign = rng.choice((-1, 1))
                    bounds = [None, *range(-m - 1, 2 * m + 2)]
                    lo, hi = rng.choice(bounds), rng.choice(bounds)
                    if sign == 1:
                        solver.add_sum(i, j, lo, hi)
                    else:
                        solver.add_difference(i, j, lo, hi)
                    possible = [x for x in possible
                                if (lo is None or lo <= x[i] + sign * x[j])
                                and (hi is None or x[i] + sign * x[j] <= hi)]
                    answer = solver.solve()
                    if possible:
                        self.assertIsNotNone(answer)
                        self.assertIn(tuple(answer), possible)
                    else:
                        self.assertIsNone(answer)
        self.assertEqual(BoundedIntegerTwoSatSolver(0, 0).solve(), [])
        solver = BoundedIntegerTwoSatSolver(1, 5)
        solver.add_sum(0, 0, 3, 3)
        self.assertIsNone(solver.solve())
        with self.assertRaises(ValueError):
            BoundedIntegerTwoSatSolver(1, -1)
        with self.assertRaises(IndexError):
            solver.add_difference(0, -1, upper=1)

    def test_compatibility(self):
        from cplib import algorithm, optimization
        from cplib.algorithm.greedy import fractional_knapsack
        from cplib.algorithm.knapsack import KnapsackItem
        from cplib.algorithm.sat import TwoSatSolver

        self.assertIs(algorithm.knapsack, optimization.knapsack)
        self.assertIs(KnapsackItem, optimization.KnapsackItem)
        self.assertIs(fractional_knapsack, optimization.fractional_knapsack)
        self.assertIs(TwoSatSolver, optimization.TwoSatSolver)

    def test_status_and_reuse(self):
        for model in (LinearProgramming(2), LinearProgramming(2, exact=True), IntegerProgramming(2)):
            self.assertEqual(model.maximize([1, 2]).status, 'UNBOUNDED')
            model.set_bounds(0, None, None)
            model.add_eq([1, 1], -4)
            self.assertEqual(model.minimize([1, 0]).status, 'UNBOUNDED')
            self.assertEqual(model.maximize([1, 0]).solution, [-4, 0])
            model.set_bounds(1, 2, 5)
            self.assertEqual(model.minimize([1, 0]).value, -9)
            self.assertEqual(model.maximize([1, 0]).value, -6)
            model.add_geq([1, 0], -5)
            self.assertEqual(model.maximize([1, 0]).status, 'INFEASIBLE')
        lp = LinearProgramming(0)
        self.assertEqual(lp.minimize([]).solution, [])
        lp.add_leq([], -1)
        self.assertEqual(lp.maximize([]).status, 'INFEASIBLE')
        with self.assertRaises(ValueError):
            lp.add_leq([1], 0)
        with self.assertRaises(IndexError):
            lp.set_bounds(-1, 0, 1)
        with self.assertRaises(ValueError):
            lp.add_geq([], float('nan'))

    def test_rational_coefficients_and_results(self):
        tiny = Rational(1, 10**400)
        for model in (LinearProgramming(1, exact=True), IntegerProgramming(1, integer_variables=[])):
            model.add_eq([0.125], tiny)
            result = model.maximize([1])
            self.assertIsInstance(result.value, Rational)
            self.assertEqual(result.value, Rational(8, 10**400))
            self.assertEqual(result.solution, [result.value])
        for model in (LinearProgramming(1), LinearProgramming(1, exact=True), IntegerProgramming(1)):
            with self.assertRaises(ValueError):
                model.add_leq([1], Rational(1, 0))

    def test_degeneracy(self):
        # Beale's cycling example.
        for exact in (False, True):
            lp = LinearProgramming(4, exact=exact)
            lp.add_leq([1, -11, -5, 18], 0)
            lp.add_leq([1, -3, -1, 2], 0)
            lp.add_leq([1, 0, 0, 0], 1)
            self.assertEqual(lp.maximize([10, -57, -9, -24]).value, 1)

    def test_mixed(self):
        ip = IntegerProgramming(2, integer_variables=[0])
        ip.set_bounds(0, None, None)
        ip.add_leq([2, 1], -3)
        ip.add_leq([0, 2], 3)
        self.assertEqual(ip.maximize([2, 1]).value, -3)
        self.assertEqual(ip.maximize([1, 3]).value, Rational(3, 2))
        ip.set_integer(1)
        self.assertEqual(ip.maximize([1, 3]).value, 1)
        ip.set_integer(0, False)
        ip.set_binary(1)
        self.assertEqual(ip.maximize([1, 0]).value, Rational(-3, 2))
        ip.set_bounds(0, 0, None)
        self.assertEqual(ip.maximize([1, 0]).status, 'INFEASIBLE')

    def test_integer_unbounded_and_limit(self):
        for b, expected in [(1, 'INFEASIBLE'), (2, 'UNBOUNDED')]:
            ip = IntegerProgramming(2)
            ip.add_eq([2, 0], b)
            self.assertEqual(ip.maximize([0, 1]).status, expected)
        ip = IntegerProgramming(2, node_limit=1)
        ip.add_leq([2, 1], 3)
        self.assertEqual(ip.maximize([1, 0]).status, 'LIMIT')
        ip.node_limit = 2
        self.assertEqual(ip.maximize([1, 0]).value, 1)
        ip = IntegerProgramming(2, node_limit=1)
        ip.add_eq([2, -2], 1)
        self.assertEqual(ip.maximize([1, 1]).status, 'INFEASIBLE')
        ip.set_integer(1, False)
        self.assertEqual(ip.maximize([1, 1]).status, 'LIMIT')
        ip.node_limit = 5
        self.assertEqual(ip.maximize([1, 1]).status, 'UNBOUNDED')
        ip = IntegerProgramming(1)
        ip.add_leq([10**30], 7 * 10**30 - 1)
        self.assertEqual(ip.maximize([1]).solution, [6])

    def test_integer_against_enumeration(self):
        rng = random.Random(18)
        for _ in range(180):
            n = rng.randint(1, 4)
            ip = IntegerProgramming(n)
            for i in range(n):
                ip.set_bounds(i, -2, 2)
            c = [rng.randint(-5, 5) for _ in range(n)]
            rows = [([rng.randint(-5, 5) for _ in range(n)], rng.randint(-6, 6))
                    for _ in range(rng.randrange(7))]
            for a, b in rows:
                ip.add_leq(a, b)
            def dot(a, x):
                return sum(u * v for u, v in zip(a, x))
            possible = [x for x in product(range(-2, 3), repeat=n) if all(dot(a, x) <= b for a, b in rows)]
            for solve, choose in [(ip.maximize, max), (ip.minimize, min)]:
                result = solve(c)
                if not possible:
                    self.assertEqual(result.status, 'INFEASIBLE')
                else:
                    self.assertEqual(result.status, 'OPTIMAL')
                    self.assertIn(tuple(result.solution), possible)
                    self.assertEqual(result.value, choose(dot(c, x) for x in possible))
                    self.assertEqual(result.value, dot(c, result.solution))

    def test_plane_status(self):
        for rows, objective, status in [
            ([], (0, 1), 'UNBOUNDED'), ([], (0, 0), 'OPTIMAL'),
            ([(0, 0, -1)], (0, 0), 'INFEASIBLE'),
            ([(2, 0, -3), (-1, 0, 2)], (1, 0), 'OPTIMAL'),
            ([(1, 1, -1), (-1, -1, 2)], (1, 0), 'UNBOUNDED'),
            ([(1, 1, -1), (-1, -1, 0)], (1, 0), 'INFEASIBLE'),
        ]:
            self.assertEqual(linear_programming_2d(rows, objective, seed=4).status, status)
        self.assertEqual(linear_programming_2d([(3, 0, -1)], (1, 0)).value, Rational(-1, 3))

    def test_against_vertices(self):
        rng = random.Random(413)
        for _ in range(160):
            rows = [(1, 0, 5), (0, 1, 5), (-1, 0, 5), (0, -1, 5)]
            rows += [tuple(rng.randint(-5, 5) for _ in range(3)) for _ in range(rng.randrange(8))]
            p, q = rng.randint(-5, 5), rng.randint(-5, 5)
            values = []
            for (a, b, c), (u, v, w) in combinations(rows, 2):
                d = a * v - b * u
                if d:
                    x, y = Rational(c * v - b * w, d), Rational(a * w - c * u, d)
                    if all(i * x + j * y <= k for i, j, k in rows):
                        values.append(p * x + q * y)
            minimize = rng.choice([True, False])
            results = [linear_programming_2d(rows, (p, q), minimize=minimize, seed=9)]
            for exact in (True, False):
                lp = LinearProgramming(2, exact=exact)
                for i in range(2):
                    lp.set_bounds(i, None, None)
                for a, b, c in rows:
                    lp.add_leq([a, b], c)
                results.append((lp.minimize if minimize else lp.maximize)([p, q]))
            for result in results:
                if not values:
                    self.assertEqual(result.status, 'INFEASIBLE')
                    continue
                self.assertEqual(result.status, 'OPTIMAL')
                expected = (min if minimize else max)(values)
                if isinstance(result.value, float):
                    self.assertAlmostEqual(result.value, float(expected))
                else:
                    self.assertEqual(result.value, expected)
                x, y = result.solution
                self.assertAlmostEqual(float(p * x + q * y), float(expected))
                self.assertTrue(all(float(a * x + b * y) <= c + 1e-8 for a, b, c in rows))
