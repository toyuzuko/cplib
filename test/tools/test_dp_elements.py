from contextlib import redirect_stdout
from io import StringIO
from itertools import accumulate
from math import prod
import unittest
from unittest.mock import patch

from cplib.tools.auto_dp import DPSearchOptions, auto_dp
from test.tools._dp_codegen import solver_body


class PerElementTest(unittest.TestCase):
    def check_solver(self, result, data, expected):
        for minimal in (False, True):
            with self.subTest(minimal=minimal):
                source = solver_body(self, result, minimal=minimal)
                with patch('builtins.input', return_value=data), redirect_stdout(StringIO()) as out:
                    exec(source, {})
                self.assertEqual(out.getvalue(), ' '.join(map(str, expected))+'\n')

    def test_word_two_sides(self):
        def score(w):
            return [w[:i].count('a')-w[i+1:].count('b') for i in range(len(w))]

        check = 'aababbab'*4
        for strategy in ('exhaustive', 'active', 'auto'):
            seen = set()

            def naive(w):
                self.assertIsInstance(w, str)
                self.assertNotIn(w, seen)
                seen.add(w)
                return iter(score(w))

            with self.subTest(strategy=strategy):
                r = auto_dp(naive, 'ab', output='per_element', strategy=strategy, mod=17,
                            checks=[(check, iter(score(check))), (check, score(check))])
                self.assertEqual((r.method, r.status, r.oracle_calls), ('word', 'VALIDATED', len(seen)), r.report())
                self.assertIn('left=2 right=2', r.report())
                self.assertIn('', seen)
                self.assertEqual(r.evaluate(''), [])
                self.assertEqual(r.evaluate(iter('abb')), [15, 0, 1])
                self.assertTrue(r.validate([('abb', [-2, 0, 1])]))
                self.assertFalse(r.validate([('abb', [-2, 0])]))
                self.check_solver(r, 'abb', [15, 0, 1])
                self.check_solver(r, '', [])

    def test_active_alphabet(self):
        def prefix(w):
            # Single letters give no information about earlier letters.
            return [sum(w[:i]) for i in range(len(w))]

        r = auto_dp(prefix, range(20), kind='word', output='per_element',
                    options=DPSearchOptions(max_cases=1000, max_length=7))
        self.assertIn('active per_element', r.report())
        self.assertLessEqual(r.oracle_calls, 1000)
        self.assertEqual(r.evaluate([11, 2, 3, 7]), [0, 11, 13, 16])
        self.check_solver(r, '11 2 3 7', [0, 11, 13, 16])
        with self.assertRaises(ValueError):
            r.evaluate([1], root=0)
        with self.assertRaises(ValueError):
            r.generate_code(operation='sum_choices')

    def test_weight_prefix(self):
        seen = set()
        buffer = []

        def prefix(w):
            self.assertNotIn(w, seen)
            seen.add(w)
            buffer[:] = accumulate(w)
            return buffer

        r = auto_dp(prefix, kind='weights', output='per_element', mod=17,
                    options=DPSearchOptions(nodes=(0, -2, 3, 5)))
        self.assertEqual(r.oracle_calls, len(seen))
        self.assertIn('left=2 right=1', r.report())
        self.assertEqual(r.evaluate([]), [])
        self.assertEqual(r.evaluate(iter([9, -11, 2])), [9, 15, 0])
        self.check_solver(r, '9 -11 2', [9, 15, 0])
        self.check_solver(r, '', [])
        r = auto_dp(accumulate, output='per_element', dimension_bound=2, degree_bound=1)
        self.assertEqual((r.status, r.evaluate([2, 3, 4])), ('PROVEN', [2, 5, 9]))

    def test_weight_domain_and_certificates(self):
        seen = set()

        def others(w):
            self.assertNotIn(w, seen)
            seen.add(w)
            self.assertTrue(all(0 < a < b for a, b in zip(w, w[1:])))
            return [sum(w)-x for x in w]

        r = auto_dp(others, output='per_element', degree_bound=1, dimension_bound=2,
                    domain='increasing', checks=[((2, 4, 5), [9, 7, 6])])
        self.assertEqual((r.method, r.status, r.oracle_calls), ('weights', 'PROVEN', len(seen)), r.report())
        self.assertEqual(r.evaluate([2, 5, 9]), [14, 11, 7])
        r = auto_dp(lambda w: [sum(x*x for x in w)-v*v for v in w], output='per_element')
        self.assertEqual(r.evaluate([-2, 3, 4]), [25, 20, 13])
        r = auto_dp(lambda w: [x*x for x in w], output='per_element', degree_bound=2, dimension_bound=1)
        self.assertEqual((r.status, r.evaluate([5, -4])), ('PROVEN', [25, 16]))

    def test_rerooting(self):
        def distances(parent):
            n = len(parent)
            sizes = [1]*n
            for i in range(n-1, 0, -1):
                sizes[parent[i]] += sizes[i]
            ans = [sum(sizes)-n]
            for i in range(1, n):
                ans.append(ans[parent[i]]+n-2*sizes[i])
            return ans

        # Vertex numbers differ from preorder, including the root.
        parent = [2, 3, -1, 2, 3]
        expected = [9, 8, 6, 5, 8]
        r = auto_dp(distances, tree_format='parent', output='per_element',
                    checks=iter([(parent, expected)]), dimension_bound=3)
        self.assertEqual(r.status, 'PROVEN', r.report())
        self.assertEqual(r.evaluate([-1]), [0])
        self.assertEqual(r.evaluate(parent), expected)
        self.assertEqual(r.evaluate([(2, 3), (1, 3), (3, 4), (2, 0)], tree_format='edges', root=4), expected)
        self.assertTrue(r.validate([(parent, expected)]))
        self.check_solver(r, repr(parent), expected)
        n = 3000
        self.assertEqual(r.evaluate(range(-1, n-1)), [i*(i+1)//2+(n-1-i)*(n-i)//2 for i in range(n)])

    def test_tree_labels(self):
        for fmt, tree, score in [
            ('edges', [(0, 2, -1), (2, 1, 1)], lambda e: prod(x for _, _, x in e)),
            ('adjacency', [[(2, -1)], [(2, 1)], [(0, -1), (1, 1)]],
             lambda g: prod(x for u, row in enumerate(g) for v, x in row if u < v)),
            ('parent', [(2, -1), (2, 1), (-1, None)], lambda p: prod(x for u, x in p if u >= 0)),
        ]:
            with self.subTest(fmt=fmt):
                labels = [1, 1, -1]
                expected = [16, 16, 1]
                checks = [((tree, labels), expected)]
                r = auto_dp(lambda t, x: [a*score(t) for a in x], [-1, 1], operations=[-1, 1],
                            tree_format=fmt, output='per_element', checks=iter(checks), mod=17)
                self.assertTrue(r.validate(checks), r.report())
                self.assertEqual(r.evaluate(tree, labels=labels), expected)
                self.check_solver(r, repr((tree, labels)), expected)

    def test_depth_with_small_tree_budget(self):
        def depth(parent):
            ans = []
            for u in parent:
                ans.append(0 if u < 0 else ans[u]+1)
            return ans

        r = auto_dp(depth, tree_format='parent', output='per_element', options=DPSearchOptions(max_nodes=4))
        self.assertIn('inside=1 marked=2', r.report())
        self.assertEqual(r.evaluate([2, 3, -1, 2, 3]), [1, 2, 0, 1, 2])

    def test_postfix_conventions(self):
        leaves = auto_dp(lambda w: list(range(w.count('x'))), kind='tree', output='per_element')
        self.assertEqual(leaves.evaluate('xx*xx**'), [0, 1, 2, 3])
        self.check_solver(leaves, 'xx*xx**', [0, 1, 2, 3])
        tokens = auto_dp(lambda w: list(range(len(w))), kind='tree', output='per_element')
        self.assertEqual(tokens.evaluate('xx*xx**'), list(range(7)))
        self.check_solver(tokens, 'xx*xx**', list(range(7)))
        with self.assertRaises(ValueError):
            tokens.evaluate('xx')

    def test_zero_and_limits(self):
        for opts, x in [(dict(kind='tree'), 'xx*x*'), (dict(kind='weights', degree_bound=0), [2, 3]),
                        (dict(kind='word', alphabet='ab'), 'abba')]:
            with self.subTest(opts=opts):
                r = auto_dp(lambda w: [0]*len(w), output='per_element', dimension_bound=0, **opts)
                self.assertEqual((r.status, r.evaluate(x)), ('PROVEN', [0]*len(x)))
                r = auto_dp(lambda w: [1]*len(w), output='per_element', dimension_bound=0,
                            options=DPSearchOptions(max_dimension=0, max_nodes=3, max_length=3), **opts)
                self.assertEqual(r.status, 'FAILED')
                r = auto_dp(lambda w: [0]*len(w), output='per_element', checks=[(x, [1]*len(x))],
                            options=DPSearchOptions(max_length=4, max_nodes=4), **opts)
                self.assertEqual(r.status, 'FAILED')
                r = auto_dp(lambda w: [0]*len(w), output='per_element',
                            options=DPSearchOptions(max_cases=2), **opts)
                self.assertEqual(r.status, 'FAILED')
                self.assertLessEqual(r.oracle_calls, 2)

    def test_invalid_shapes(self):
        for opts in (dict(kind='word', alphabet='ab'), dict(kind='weights'), dict(kind='tree'),
                     dict(tree_format='parent')):
            with self.subTest(opts=opts):
                for naive in (len, lambda w: [0], lambda w: [0.5]*len(w)):
                    with self.assertRaisesRegex(ValueError, 'per_element'):
                        auto_dp(naive, output='per_element', **opts)
        with self.assertRaises(ValueError):
            auto_dp(self.fail, 'ab', output='per_element', checks=[('a', [])])
        with self.assertRaises(ValueError):
            auto_dp(self.fail, tree_format='edges', output='per_element', checks=[([(0, 1)], [1])])
        with self.assertRaises(ValueError):
            auto_dp(self.fail, 'ab', output='per_element', checks=[('a', [1]), ('a', [2])])
        for opts in (dict(kind='digits'), dict(kind='sequence'), dict(mod=4), dict(subsets=True),
                     dict(kind='word', alphabet='ab', objective='min')):
            with self.assertRaises(ValueError):
                auto_dp(self.fail, output='per_element', **opts)
