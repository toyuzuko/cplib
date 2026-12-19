from itertools import combinations
from random import Random
import unittest

from cplib.optimization import SetCoverResult, WeightedSetCover


class WeightedSetCoverTests(unittest.TestCase):
    def test_against_enumeration(self):
        rng = Random(142)
        for _ in range(200):
            n = rng.randrange(6)
            universe = set(range(n))
            model = WeightedSetCover(n)
            sets = []
            costs = []
            for i in range(rng.randrange(9)):
                elements = {j for j in range(n) if rng.randrange(2)}
                cost = rng.randrange(-4, 9)
                self.assertEqual(model.add_set(elements, cost), i)
                sets.append(elements)
                costs.append(cost)

            feasible_costs = [
                sum(costs[i] for i in chosen)
                for size in range(len(sets) + 1)
                for chosen in combinations(range(len(sets)), size)
                if set().union(*(sets[i] for i in chosen)) == universe
            ]
            result = model.solve()
            if not feasible_costs:
                self.assertIsNone(result)
                continue
            self.assertIsNotNone(result)
            self.assertEqual(result.cost, min(feasible_costs))
            chosen = result.selected
            self.assertEqual(chosen, sorted(set(chosen)))
            self.assertTrue(all(0 <= i < len(sets) for i in chosen))
            self.assertEqual(set().union(*(sets[i] for i in chosen)), universe)
            self.assertEqual(sum(costs[i] for i in chosen), result.cost)

    def test_overlap_and_repeated_solves(self):
        huge = 10**80
        model = WeightedSetCover(3)
        model.add_set([0, 1, 1], huge)
        self.assertIsNone(model.solve())
        model.add_set([1, 2], huge)
        self.assertEqual(model.solve(), SetCoverResult(2 * huge, [0, 1]))
        model.add_set(range(3))
        model.add_set([], -2)
        self.assertEqual(model.solve(), SetCoverResult(-1, [2, 3]))
        self.assertEqual(model.solve(), SetCoverResult(-1, [2, 3]))

    def test_empty_universe(self):
        model = WeightedSetCover(0)
        self.assertEqual(model.solve(), SetCoverResult(0, []))
        model.add_set([], -5)
        model.add_set([], 7)
        self.assertEqual(model.solve(), SetCoverResult(-5, [0]))

    def test_validation(self):
        with self.assertRaises(ValueError):
            WeightedSetCover(-1)
        model = WeightedSetCover(2)
        for invalid in (-1, 2):
            with self.assertRaises(IndexError):
                model.add_set([0, invalid])
        with self.assertRaises(TypeError):
            model.add_set([1], 1.5)
        self.assertEqual(model.add_set([0, 1], 0), 0)
        self.assertEqual(model.solve(), SetCoverResult(0, [0]))
