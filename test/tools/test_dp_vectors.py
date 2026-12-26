from contextlib import redirect_stdout
from io import StringIO
from itertools import count
from math import prod
import unittest
from unittest.mock import patch

from cplib.tools.auto_dp import DPSearchOptions, auto_dp
from test.tools._dp_codegen import solver_body


class VectorSearchTest(unittest.TestCase):
    def check_solver(self, result, data, expected):
        for minimal in (False, True):
            with self.subTest(minimal=minimal):
                source = solver_body(self, result, minimal=minimal)
                with patch('builtins.input', return_value=data), redirect_stdout(StringIO()) as out:
                    exec(source, {})
                self.assertEqual(out.getvalue(), ' '.join(map(str, expected))+'\n')

    def test_tree_shared_rank(self):
        seen = set()
        buffer = [0, 0, 0, 0]

        def scores(t):
            self.assertNotIn(t, seen)
            seen.add(t)
            buffer[1:3] = [1, -t.count('x')]
            return buffer

        r = auto_dp(scores, kind='tree', output='vector', mod=17, dimension_bound=2,
                    options=DPSearchOptions(max_nodes=4, max_cases=23))
        self.assertEqual((r.status, r.method, r.oracle_calls), ('PROVEN', 'tree', len(seen)))
        self.assertIn('dimension=2 outputs=4', r.report())
        self.assertTrue(r.validate([('x', (0, 1, -1, 0))]))
        self.assertFalse(r.validate([('x', (0, 1, -1))]))
        self.assertEqual(r.evaluate(iter('xxx**x*')), [0, 1, 13, 0])
        self.assertEqual(r.automaton.dimension, 2)
        self.assertEqual(r.automaton.evaluate('xxx**x*'), 0)
        self.check_solver(r, 'xxx**x*', [0, 1, 13, 0])

    def test_tree_graph_labels(self):
        # The two output columns already span the state space on leaves.
        for fmt, tree, score in [
            ('edges', [(0, 1, -1), (1, 2, 1)], lambda e: prod(x for _, _, x in e)),
            ('adjacency', [[(1, -1)], [(0, -1), (2, 1)], [(1, 1)]],
             lambda g: prod(x for u, row in enumerate(g) for v, x in row if u < v)),
            ('parent', [(-1, None), (0, -1), (1, 1)], lambda p: prod(x for u, x in p if u >= 0)),
        ]:
            with self.subTest(fmt=fmt):
                labels = [-1, 1, 1]
                checks = [((tree, labels), [1, -1, 0])]
                r = auto_dp(lambda t, x: (x[0]*score(t), score(t), 0), [-1, 1],
                            operations=[-1, 1], tree_format=fmt, output='vector',
                            checks=iter(checks), mod=17)
                self.assertTrue(r.validate(checks), r.report())
                self.assertEqual(r.evaluate(tree, labels=labels), [1, 16, 0])
                self.assertEqual(r.evaluate([(0, 1, -1), (1, 2, 1)], tree_format='edges',
                                            labels=labels, root=2), [16, 16, 0])
                self.check_solver(r, repr((tree, labels)), [1, 16, 0])

    def test_tree_and_weight_rank_limits(self):
        # Each component has rank one, but the pair has rank two.
        for kind, score, opts in [
            ('tree', lambda t: [1, (-1)**t.count('x')], {}),
            ('weights', lambda w: [1, prod(w)], dict(degree_bound=1)),
        ]:
            with self.subTest(kind=kind):
                r = auto_dp(score, kind=kind, output='vector', dimension_bound=2, **opts)
                self.assertEqual(r.status, 'PROVEN', r.report())
                r = auto_dp(score, kind=kind, output='vector', dimension_bound=1,
                            options=DPSearchOptions(max_dimension=1, max_nodes=5, max_length=4), **opts)
                self.assertEqual((r.status, r.fit), ('FAILED', None))
        r = auto_dp(lambda t: [1, 0], kind='tree', output='vector', dimension_bound=2,
                    options=DPSearchOptions(max_nodes=3))
        self.assertEqual(r.status, 'FAILED')
        self.assertIn('observed tree rank', r.report())

    def test_hidden_coordinate(self):
        # Only a nonempty context or suffix reveals the constant coordinate.
        tree = auto_dp(lambda t: (0, t.count(0), 0), [0], operations=[1], kind='tree',
                       output='vector', dimension_bound=2)
        self.assertEqual(tree.status, 'PROVEN', tree.report())
        self.assertEqual(tree.evaluate([0, 0, 1, 0, 1]), [0, 3, 0])
        self.check_solver(tree, '0 0 1 0 1', [0, 3, 0])
        weights = auto_dp(lambda w: (0, sum(w), 0), degree_bound=1, dimension_bound=2,
                          output='vector')
        self.assertEqual(weights.status, 'PROVEN', weights.report())
        self.assertEqual(weights.evaluate([10, -2, -4]), [0, 4, 0])

    def test_weights_interpolation(self):
        seen = set()

        def score(w):
            self.assertNotIn(w, seen)
            seen.add(w)
            return (1, sum(w), sum(x*x for x in w), 0)

        r = auto_dp(score, output='vector', mod=101, checks=[([9, -2], [1, 7, 85, 0])],
                    options=DPSearchOptions(nodes=(0, 1, -1, 3)))
        self.assertEqual((r.method, r.status, r.oracle_calls), ('weights', 'VALIDATED', len(seen)))
        self.assertEqual(r.evaluate([]), [1, 0, 0, 0])
        self.assertEqual(r.evaluate(iter([-8, 3])), [1, 96, 73, 0])
        self.assertFalse(r.validate([([-8, 3], [1, -5, 74, 0])]))
        self.check_solver(r, '-8 3', [1, 96, 73, 0])
        with self.assertRaises(ValueError):
            r.evaluate([0], root=0)

    def test_weight_domain(self):
        seen = set()

        def score(w):
            self.assertNotIn(w, seen)
            self.assertTrue(all(0 < x < y for x, y in zip(w, w[1:])))
            seen.add(w)
            return [1, sum(w), prod(w)]

        r = auto_dp(score, kind='weights', output='vector', domain='increasing',
                    checks=[((1, 2), [1, 3, 2]), ((101, 103), [1, 204, 10403])])
        self.assertEqual(r.evaluate([4, 7, 10]), [1, 21, 280])
        self.assertIn((1, 2), seen)
        self.assertEqual((r.status, r.fit.external_checks), ('VALIDATED', 1))
        self.assertEqual(r.oracle_calls, len(seen))

    def test_zero_and_checks(self):
        for kind, sample, opts in [('tree', 'xxx**', {}), ('weights', (0, 0), dict(degree_bound=0))]:
            with self.subTest(kind=kind):
                r = auto_dp(lambda _: [0, 0], kind=kind, output='vector', dimension_bound=0, **opts)
                self.assertEqual((r.status, r.evaluate(sample)), ('PROVEN', [0, 0]))
                r = auto_dp(lambda _: [1], kind=kind, output='vector', checks=[(sample, [1])], **opts)
                self.assertEqual((r.status, r.evaluate(sample)), ('CONJECTURED', [1]))
                r = auto_dp(lambda _: [1, 0], kind=kind, output='vector', checks=[(sample, [1, 1])],
                            options=DPSearchOptions(max_nodes=3, max_length=3), **opts)
                self.assertEqual(r.status, 'FAILED')
                with self.assertRaises(ValueError):
                    r.generate_code()

    def test_shape_and_budget(self):
        for kind in ('tree', 'weights'):
            for naive in (lambda w: [], len, lambda w: [0] if len(w) < 2 else [0, 0]):
                with self.subTest(kind=kind), self.assertRaises(ValueError):
                    auto_dp(naive, kind=kind, output='vector')
            with self.assertRaises(ValueError):
                auto_dp(self.fail, kind=kind, output='vector', mod=15)
            r = auto_dp(self.fail, kind=kind, output='vector', options=DPSearchOptions(max_cases=2))
            self.assertEqual((r.status, r.oracle_calls), ('FAILED', 0))

    def test_one_shot_sequence(self):
        stream = ((n, 2**n, 0) for n in count())
        r = auto_dp(stream, output='vector', order_bound=2, mod=101)
        self.assertEqual((r.status, r.oracle_calls, next(stream)), ('PROVEN', 4, (4, 16, 0)))
        self.assertEqual(r.evaluate(1234), [1234 % 101, pow(2, 1234, 101), 0])
        self.check_solver(r, '9', [9, 7, 0])
        r = auto_dp(lambda n: [n, int(n % 25 == 24)], kind='sequence', output='vector',
                    checks=[(23, [23, 0])], options=DPSearchOptions(max_terms=100))
        self.assertEqual(r.status, 'CONJECTURED', r.report())
        self.assertTrue(r.validate([(9999, [9999, 1]), (10000, [10000, 0])]))
        r = auto_dp([(n*n, -n) for n in range(40)], output='vector', mod=0,
                    checks=[(100, [10000, -100])])
        self.assertEqual((r.status, r.evaluate(300)), ('VALIDATED', [90000, -300]))
        self.check_solver(r, '12', [144, -12])

    def test_vector_accept(self):
        for size, horizon, method in [(10, 3, 'direct'), (2, None, 'matrix'), (5, None, 'linear')]:
            seen = set()

            def step(i):
                self.assertNotIn(i, seen)
                seen.add(i)
                return [(i+1) % size]*2

            with self.subTest(method=method):
                r = auto_dp(step, initial=0, kind='states', output='vector', max_n=horizon,
                            accept=lambda i: (1, -i, 0), checks=[(1, [2, -2, 0])], mod=101)
                self.assertEqual((r.status, r.method, r.oracle_calls), ('PROVEN', method, len(seen)))
                n = horizon or 43
                expected = [pow(2, n, 101), -(n % size)*2**n % 101, 0]
                self.assertEqual(r.evaluate(n), expected)
                self.check_solver(r, str(n), expected)
                if horizon:
                    with self.assertRaises(ValueError):
                        r.evaluate(horizon+1)

    def test_indexed_shape_and_checks(self):
        with self.assertRaises(ValueError):
            auto_dp([[1], [1, 2]], output='vector')
        with self.assertRaises(ValueError):
            auto_dp([[1]], output='vector', equation=[[-1], [1]])
        with self.assertRaises(ValueError):
            auto_dp(self.fail, kind='states', initial=0, output='vector')
        with self.assertRaises(ValueError):
            auto_dp(lambda i: [1], kind='states', initial=0, accept=lambda i: [1]*(i+1), output='vector')
        r = auto_dp(lambda i: [0], kind='states', initial=0, accept=lambda i: [1, 0],
                    output='vector', checks=[(12, [1, 1])])
        self.assertEqual(r.status, 'FAILED')
