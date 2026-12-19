from itertools import product
from random import Random
import unittest

from cplib.optimization import ProjectSelection, ProjectSelectionResult


class ProjectSelectionTests(unittest.TestCase):
    def test_against_enumeration(self):
        rng = Random(326)
        for _ in range(200):
            n = rng.randrange(1, 8)
            model = ProjectSelection(n)
            profits = [rng.randrange(-8, 9) for _ in range(n)]
            for i, value in enumerate(profits):
                model.add_profit(i, value)

            requires = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randrange(12))]
            penalties = [(rng.randrange(n), rng.randrange(n), rng.randrange(6)) for _ in range(rng.randrange(12))]
            for i, j in requires:
                model.imply(i, j)
            for i, j, cost in penalties:
                model.add_disagreement_cost(i, j, cost)

            def score(bits):
                return (sum(v for v, chosen in zip(profits, bits) if chosen)
                        - sum(cost for i, j, cost in penalties if bits[i] != bits[j]))

            feasible = [bits for bits in product((False, True), repeat=n)
                        if all(not bits[i] or bits[j] for i, j in requires)]
            best = max(map(score, feasible))
            optimal = [bits for bits in feasible if score(bits) == best]
            result = model.solve()
            self.assertEqual(result.value, best)
            self.assertIn(tuple(result.selected), optimal)
            self.assertEqual(result.selected, [all(bits[i] for bits in optimal) for i in range(n)])

    def test_large_capacities_and_repeated_solves(self):
        huge = 10**80
        model = ProjectSelection(2)
        model.add_profit(0, 2 * huge)
        model.add_profit(1, -huge)
        model.imply(0, 1)
        self.assertEqual(model.solve(), ProjectSelectionResult(huge, [True, True]))
        model.add_profit(1, -huge)
        self.assertEqual(model.solve(), ProjectSelectionResult(0, [False, False]))
        self.assertEqual(ProjectSelection(0).solve(), ProjectSelectionResult(0, []))

    def test_validation(self):
        with self.assertRaises(ValueError):
            ProjectSelection(-1)
        model = ProjectSelection(1)
        with self.assertRaises(IndexError):
            model.add_profit(-1, 1)
        with self.assertRaises(IndexError):
            model.imply(0, 1)
        with self.assertRaises(ValueError):
            model.add_disagreement_cost(0, 0, -1)
