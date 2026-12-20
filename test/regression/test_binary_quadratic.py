"""Compare partially minimized costs and restored assignments with enumeration."""

from itertools import product
from random import Random
import unittest

from cplib.optimization import reduce_binary_quadratic


class BinaryQuadraticTest(unittest.TestCase):
    def test_all_conditional_minima(self):
        rng = Random(251)
        for n in range(8):
            for _ in range(18):
                linear = [rng.randrange(-7, 8) for _ in range(n)]
                terms = [(rng.randrange(n), rng.randrange(n), rng.randrange(-7, 8))
                         for _ in range(rng.randrange(n*n + 1))]
                reduced = reduce_binary_quadratic(linear, iter(terms))

                def cost(bits):
                    return sum(a*x for a, x in zip(linear, bits)) + sum(
                        w*bits[i]*bits[j] for i, j, w in terms)

                best = {}
                for bits in product(range(2), repeat=n):
                    key = tuple(bits[i] for i in reduced.variables)
                    value = cost(bits)
                    best[key] = min(best.get(key, value), value)
                for key, minimum in best.items():
                    value = reduced.constant + sum(a*x for a, x in zip(reduced.linear, key))
                    value += sum(w*key[i]*key[j] for i, j, w in reduced.quadratic)
                    self.assertEqual(value, minimum)
                    restored = reduced.restore(key)
                    self.assertEqual(tuple(restored[i] for i in reduced.variables), key)
                    self.assertEqual(cost(restored), minimum)

    def test_contracts(self):
        with self.assertRaises(IndexError):
            reduce_binary_quadratic([0], [(0, -1, 1)])
        r = reduce_binary_quadratic([0]*4, [(i, j, 1) for i in range(4) for j in range(i)])
        with self.assertRaises(ValueError):
            r.restore([])
        with self.assertRaises(ValueError):
            r.restore([0, 1, -1, 0])
