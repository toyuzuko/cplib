"""Check knapsack constraints against exhaustive selection and block orders."""

from itertools import permutations
from random import Random
import unittest

from cplib.optimization import KnapsackItem, knapsack
from test.atcoder.dpd.knapsack import solve as pack_weight
from test.atcoder.dpe.knapsack import solve as pack_value
from test.atcoder.dpx.knapsack import solve as tower
from test.atcoder.tdpch.knapsack import solve as pack_colors


class KnapsackConstraintsTest(unittest.TestCase):
    def test_knapsack(self):
        items = [(3, 30), (4, 50), (5, 60)]
        self.assertEqual(pack_weight(8, items), 90)
        self.assertEqual(pack_value(8, items), 90)
        self.assertEqual(pack_weight(100, [(2, 10**9)]*100), 50*10**9)
        self.assertEqual(pack_value(10**9, [(2*10**7, 10)]*100), 500)
        self.assertEqual(pack_colors(5, 2, [(1, 10, 1), (1, 20, 2), (1, 30, 3), (10, 100, 4)]), 50)

    def test_tower(self):
        rng = Random(200)
        for n in range(1, 8):
            blocks = [(rng.randrange(1, 6), rng.randrange(1, 10), rng.randrange(1, 15))
                      for _ in range(n)]
            expected = 0
            for order in permutations(blocks):
                total = score = 0
                for w, s, v in order:
                    if total > s:
                        break
                    total += w
                    score += v
                expected = max(expected, score)
            self.assertEqual(tower(blocks), expected)

    def test_constraints(self):
        rng = Random(50)
        for n in range(9):
            for _ in range(8):
                items = [(rng.randrange(5), rng.randrange(-3, 10)) for _ in range(n)]
                limit = rng.randrange(10)
                bounds = [rng.randrange(7) for _ in items]
                labels = [rng.randrange(4) for _ in items]
                k = rng.randrange(5)
                for kwargs in [{}, dict(limits=bounds), dict(groups=labels, max_groups=k)]:
                    feasible = []
                    for mask in range(1 << n):
                        chosen = [i for i in range(n) if mask >> i & 1]
                        if sum(items[i][0] for i in chosen) > limit:
                            continue
                        if 'limits' in kwargs and any(sum(items[j][0] for j in chosen if j < i)
                                                      > bounds[i] for i in chosen):
                            continue
                        if 'groups' in kwargs and len({labels[i] for i in chosen}) > k:
                            continue
                        feasible.append((sum(items[i][1] for i in chosen), chosen))
                    expected = max(v for v, _ in feasible)
                    data = [KnapsackItem(w, v) for w, v in items]
                    self.assertEqual(knapsack(data, limit, **kwargs), expected)
                    value, counts = knapsack(data, limit, restore=True, **kwargs)
                    self.assertEqual(len(counts), n)
                    self.assertTrue(all(c in (0, 1) for c in counts))
                    self.assertIn((value, [i for i, c in enumerate(counts) if c]), feasible)
                    self.assertEqual(value, expected)

    def test_dimensions(self):
        for w, v in [(1, 1000), (1000, 1)]:
            items = [KnapsackItem(w, v)]*100
            answer, counts = knapsack(items, 50*w, restore=True)
            self.assertEqual((answer, sum(counts)), (50*v, 50))

    def test_errors(self):
        for kwargs in [dict(limits=[]), dict(limits=[-1]), dict(groups='a'), dict(max_groups=0),
                       dict(groups='a', max_groups=-1), dict(groups='ab', max_groups=1),
                       dict(groups='a', max_groups=1, limits=[0])]:
            with self.assertRaises(ValueError):
                knapsack([KnapsackItem(1, 3)], 3, **kwargs)
        with self.assertRaises(ValueError):
            knapsack([KnapsackItem(-1, 1)], 3, limits=[0])
        for count in (-1, 0, 2):
            with self.assertRaises(ValueError):
                knapsack([KnapsackItem(1, 1, count)], 3, groups='a', max_groups=1)
