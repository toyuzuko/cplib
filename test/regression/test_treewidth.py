"""Check tree decomposition axioms and finite-domain DP against enumeration."""

from itertools import combinations, product
from math import prod
from random import Random
import unittest

from cplib.graph import Graph, TreeDecomposition, tree_decomposition
from cplib.optimization import variable_elimination


class TreeDecompositionTest(unittest.TestCase):
    def check_decomposition(self, n, edges, tree):
        self.assertEqual(sorted(tree.order), list(range(n)))
        self.assertEqual(len(tree.parent), n)
        self.assertEqual(tree.parent.count(-1), int(n > 0))
        for i, p in enumerate(tree.parent):
            if p != -1:
                self.assertTrue(i < p < n)
        for u, v in edges:
            self.assertTrue(any(u in bag and v in bag for bag in tree.bags))
        for v in range(n):
            # A subforest is connected iff it has exactly one fewer edge than vertices.
            nodes = {i for i, bag in enumerate(tree.bags) if v in bag}
            self.assertEqual(sum(tree.parent[i] in nodes for i in nodes), len(nodes) - 1)

    def test_width(self):
        for n, edges, width in (
            (0, [], -1), (3, [(0, 0)], 0),
            (7, [(0, 1), (1, 0), (0, 2), (3, 4)], 1),
            (8, [(i, (i+1) % 8) for i in range(8)], 2),
            (7, list(combinations(range(7), 2)), 6),
        ):
            tree = tree_decomposition(n, iter(edges), max_width=max(0, width))
            self.check_decomposition(n, edges, tree)
            self.assertEqual(tree.width, width)
            if width > 0:
                self.assertIsNone(tree_decomposition(n, edges, max_width=width-1))

    def test_given_order(self):
        graph = Graph(6)
        for v in range(1, 6):
            graph.add_edge(0, v)
        self.assertEqual(tree_decomposition(graph.n, graph.edges).width, 1)
        self.assertIsNone(tree_decomposition(6, graph.edges, order=range(6), max_width=1))
        tree = tree_decomposition(6, graph.edges, order=range(6))
        self.assertEqual(tree.width, 5)
        self.assertEqual(tree.bags[1], (1, 2, 3, 4, 5))
        self.check_decomposition(6, graph.edges, tree)

    def test_running_intersection(self):
        rng = Random(360)
        for n in range(1, 16):
            for _ in range(12):
                edges = [e for e in combinations(range(n), 2) if rng.randrange(4) == 0]
                for order in (None, rng.sample(range(n), n)):
                    tree = tree_decomposition(n, edges, order=order)
                    self.check_decomposition(n, edges, tree)
                    if order is not None:
                        self.assertEqual(list(tree.order), order)

    def test_width_limit_retry(self):
        # Eliminating 5 first makes the remaining graph a clique.
        # Eliminating 0 and 1 first keeps every bag of size <= 5.
        edges = [(i, j) for i in (0, 1, 6) for j in range(2, 6)]
        edges.extend(combinations((2, 3, 4), 2))
        tree = tree_decomposition(7, iter(edges), max_width=4)
        self.check_decomposition(7, edges, tree)
        self.assertEqual(tree.width, 4)

    def test_validation(self):
        for order in ([0], [0, 0], [1, -1], [0, 2]):
            with self.assertRaises(ValueError):
                tree_decomposition(2, [], order=order)
        with self.assertRaises(ValueError):
            tree_decomposition(0, [], max_width=-1)
        with self.assertRaises(IndexError):
            tree_decomposition(3, [(2, 3)])
        with self.assertRaises(ValueError):
            TreeDecomposition(((0, 1, 2), (1,), (2,)), (1, 2, -1))
        with self.assertRaises(ValueError):
            TreeDecomposition(((0,), (1,)), (0, -1))


class VariableEliminationTest(unittest.TestCase):
    def test_mixed_domains(self):
        rng = Random(80)
        for n in range(7):
            for _ in range(24):
                sizes = [rng.randint(1, 3) for _ in range(n)]
                terms = []
                lookups = []
                for _ in range(rng.randrange(12)):
                    scope = rng.sample(range(n), rng.randint(0, min(n, 4)))
                    keys = product(*(range(sizes[v]) for v in scope))
                    table = [rng.randint(-10, 10) for _ in range(prod(sizes[v] for v in scope))]
                    terms.append((scope, table))
                    lookups.append((scope, dict(zip(keys, table))))

                def score(a):
                    return sum(table[tuple(a[v] for v in scope)] for scope, table in lookups)

                scores = {a: score(a) for a in product(*(range(d) for d in sizes))}
                edges = (e for scope, _ in terms for e in combinations(scope, 2))
                custom = tree_decomposition(n, edges, order=reversed(range(n)))
                for tree in (None, custom):
                    for goal, optimum in (('min', min), ('max', max)):
                        r = variable_elimination(sizes, iter(terms), objective=goal, decomposition=tree)
                        self.assertEqual(r.value, optimum(scores.values()))
                        self.assertEqual(r.value, scores[tuple(r.assignment)])
                        if tree is not None:
                            self.assertIs(r.decomposition, tree)

    def test_limits_and_reuse(self):
        empty = variable_elimination([], [((), [17])], max_states=0)
        self.assertEqual((empty.value, empty.assignment, empty.states), (17, [], 0))
        factors = [((1, 0), [9, 3, 7, 1, 2, 6])]
        r = variable_elimination([2, 3], factors, max_states=9)
        self.assertEqual((r.value, r.assignment, r.states), (1, [1, 1], 9))
        self.assertIsNone(variable_elimination([2, 3], factors, max_states=8))
        self.assertIsNone(variable_elimination([2, 3], factors, max_width=0))
        self.assertIsNone(variable_elimination([10**12], []))
        self.assertIsNone(variable_elimination([10**12], [((0,), range(10**12))]))
        self.assertIsNone(variable_elimination([2]*15, [((i, j), range(4))
                                                       for i, j in combinations(range(15), 2)]))
        updated = variable_elimination([2, 3], factors + [((0,), [0, 8])], decomposition=r.decomposition)
        self.assertEqual((updated.value, updated.assignment), (2, [0, 2]))

    def test_validation(self):
        for sizes, factors in (([0], []), ([2], [((0,), [1])]), ([2], [((0, 0), range(4))])):
            with self.assertRaises(ValueError):
                variable_elimination(sizes, factors)
        with self.assertRaises(IndexError):
            variable_elimination([2], [((-1,), [1, 2])])
        for kwargs in ({'objective': 'sum'}, {'max_states': -1}, {'max_width': -1}):
            with self.assertRaises(ValueError):
                variable_elimination([], [], **kwargs)
        tree = tree_decomposition(2, [])
        with self.assertRaises(ValueError):
            variable_elimination([2], [], decomposition=tree)
        with self.assertRaises(ValueError):
            variable_elimination([2, 2], [((0, 1), range(4))], decomposition=tree)
