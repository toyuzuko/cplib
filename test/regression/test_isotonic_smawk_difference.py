from itertools import accumulate
from math import inf
from random import Random
import unittest

from cplib.mathematics.rational import Rational
from cplib.optimization import (
    DifferenceConstraints, IsotonicRegression, isotonic_regression,
    min_plus_convolution_convex, smawk,
)


class IsotonicTests(unittest.TestCase):
    def test_all_block_partitions(self):
        rng = Random(341)
        for increasing in (False, True):
            for _ in range(50):
                n = rng.randint(1, 7)
                values = [rng.randrange(-5, 6) for _ in range(n)]
                weights = [rng.randrange(1, 5) for _ in values]
                best_loss = None
                best_fit = []
                for cuts in range(1 << (n - 1)):
                    fit = []
                    left = 0
                    for right in range(1, n + 1):
                        if right < n and not cuts >> (right - 1) & 1:
                            continue
                        total = sum(values[i] * weights[i] for i in range(left, right))
                        mean = Rational(total, sum(weights[left:right]))
                        fit.extend([mean] * (right - left))
                        left = right
                    if fit != sorted(fit, reverse=not increasing):
                        continue
                    loss = Rational(0, 1)
                    for mean, value, weight in zip(fit, values, weights):
                        delta = mean - value
                        loss += delta * delta * weight
                    if best_loss is None or loss < best_loss:
                        best_loss, best_fit = loss, fit
                self.assertEqual(isotonic_regression(values, weights, increasing=increasing), best_fit)

    def test_online_and_invalid_input(self):
        model = IsotonicRegression()
        self.assertEqual(model.fitted(), [])
        large = 10**80
        self.assertEqual(model.append(Rational(large + 1, 2)), Rational(large + 1, 2))
        snapshot = model.fitted()
        self.assertEqual(model.append(-large, 3), Rational(1 - 5 * large, 8))
        self.assertEqual(snapshot, [Rational(large + 1, 2)])
        for value, weight in [(0, 0), (1, -1), (Rational(-1, 0), 1)]:
            with self.assertRaises(ValueError):
                model.append(value, weight)
        self.assertEqual(model.fitted(), [Rational(1 - 5 * large, 8)] * 2)
        with self.assertRaises(ValueError):
            isotonic_regression([], [1])


class SmawkTests(unittest.TestCase):
    def test_leftmost_argmin_and_linear_evaluations(self):
        rng = Random(421)
        for n, m in [(1, 700), (700, 1), (5, 900), (900, 5), (121, 135)]:
            x = sorted(rng.choices(range(20), k=n))
            y = sorted(rng.choices(range(20), k=m))
            offset = [rng.randrange(-8, 9) for _ in y]
            # Row-wise positive scaling preserves total monotonicity.
            def value(i, j):
                return (1 + i % 7) * ((x[i] - y[j]) ** 2 + offset[j])

            calls = 0
            def counted(i, j):
                nonlocal calls
                calls += 1
                return value(i, j)

            self.assertEqual(smawk(n, m, counted),
                             [min(range(m), key=lambda j: value(i, j)) for i in range(n)])
            self.assertLess(calls, 20 * (m + n))
        self.assertEqual(smawk(25, 63, lambda i, j: 0), [0] * 25)
        self.assertEqual(smawk(0, 0, lambda i, j: 0), [])
        for n, m in [(1, 0), (-1, 2), (0, -1)]:
            with self.assertRaises(ValueError):
                smawk(n, m, lambda i, j: 0)

    def test_convolution_against_pairs(self):
        rng = Random(414)
        for _ in range(250):
            n, m = rng.randrange(1, 20), rng.randrange(1, 20)
            scale = rng.choice([1, 10**80])
            a = [scale * rng.randrange(-9, 10) for _ in range(n)]
            slopes = sorted(scale * rng.randrange(-3, 4) for _ in range(m - 1))
            b = list(accumulate(slopes, initial=rng.randrange(-4, 5)))
            want = [min(a[j] + b[k - j] for j in range(n) if 0 <= k - j < m)
                    for k in range(n + m - 1)]
            self.assertEqual(min_plus_convolution_convex(a, b), want)
        self.assertEqual(min_plus_convolution_convex([1], []), [])
        self.assertEqual(min_plus_convolution_convex([], [1]), [])
        with self.assertRaises(ValueError):
            min_plus_convolution_convex([0], [0, 1, 1])


class DifferenceConstraintsTests(unittest.TestCase):
    def test_against_all_pairs_shortest_paths(self):
        rng = Random(216)
        for _ in range(180):
            n = rng.randint(1, 7)
            model = DifferenceConstraints(n)
            dist = [[0 if i == j else inf for j in range(n)] for i in range(n)]
            edges = []
            for _ in range(rng.randrange(2 * n + 1)):
                u, v, w = rng.randrange(n), rng.randrange(n), rng.randrange(-5, 6)
                model.add_leq(v, u, w)
                edges.append((u, v, w))
                dist[u][v] = min(dist[u][v], w)
            for k in range(n):
                for i in range(n):
                    for j in range(n):
                        dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
            if any(dist[i][i] < 0 for i in range(n)):
                self.assertIsNone(model.solve())
                with self.assertRaises(ValueError):
                    model.upper_bounds(0)
            else:
                solution = model.solve()
                self.assertEqual(solution, list(map(min, zip(*dist))))
                self.assertTrue(all(solution[v] - solution[u] <= w for u, v, w in edges))
                for s in range(n):
                    self.assertEqual(model.upper_bounds(s), [None if d == inf else d for d in dist[s]])

    def test_disconnected_contradiction_and_unbounded_differences(self):
        huge = 10**100
        model = DifferenceConstraints(4)
        model.add_eq(1, 0, huge)
        model.add_geq(2, 1, 7)
        self.assertEqual(model.upper_bounds(0), [0, huge, None, None])
        self.assertEqual(model.upper_bounds(2), [-huge - 7, -7, 0, None])
        with self.assertRaises(IndexError):
            model.add_eq(4, 0, 1)
        with self.assertRaises(IndexError):
            model.upper_bounds(-1)
        model.add_leq(3, 3, -1)
        self.assertIsNone(model.solve())
        with self.assertRaises(ValueError):
            model.upper_bounds(0)
        self.assertEqual(DifferenceConstraints(0).solve(), [])
