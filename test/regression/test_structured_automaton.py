from itertools import product
from math import comb
from random import Random
import unittest

from cplib.mathematics import (
    ConvolutionMod, FormalPowerSeriesMod as FPS, FPSAutomaton, MaxPlusAutomaton,
    TreeAutomaton, find_fps_automaton, find_max_plus_automaton, find_tree_automaton,
    postfix_tree_layers, set_convolution_mod,
)


class StructuredAutomatonTest(unittest.TestCase):
    def test_tree_labels_and_order(self):
        def naive(tree):
            stack = []
            for c in tree:
                if c in 'ab':
                    stack.append(1 if c == 'a' else 2)
                else:
                    y, x = stack.pop(), stack.pop()
                    stack.append(x-y if c == '-' else x*y)
            return stack[0]

        self.assertEqual(list(map(len, postfix_tree_layers('ab', 2, operations='-*'))), [2, 8, 64])
        m = find_tree_automaton(naive, 'ab', 3, operations='-*', mod=101)
        self.assertEqual(m.dimension, 2)
        for tree in postfix_tree_layers('ab', 4, operations='-*', max_trees=10000)[4]:
            self.assertEqual(m.evaluate(tree), naive(tree) % 101)
        self.assertEqual(m.output(m.combine(m.leaves['a'], m.leaves['b'], '-')), 100)
        for invalid in ('', 'a-', 'ab', 'ab+'):
            with self.assertRaises(ValueError):
                m.evaluate(invalid)
        self.assertIsNone(find_tree_automaton(naive, 'ab', 3, operations='-*', max_dimension=1))

    def test_rooted_tree_order(self):
        # f starts at one and becomes 2*f + child, so swapping siblings matters.
        def naive(parent):
            self.assertEqual(parent[0], -1)
            f = [1]*len(parent)
            for v in range(len(parent)-1, -1, -1):
                for u in range(v+1, len(parent)):
                    if parent[u] == v:
                        f[v] = 2*f[v]+f[u]
            return f[0]

        m = find_tree_automaton(naive, tree_format='parent', max_nodes=5)
        self.assertEqual(m.evaluate([-1, 0, 1, 0]), 11)
        self.assertEqual(m.evaluate([3, 0, 3, -1]), 11)
        self.assertEqual(m.evaluate([-1, 0, 0, 2]), 9)
        self.assertEqual(m.evaluate('xxx**x*', tree_format='postfix'), 11)
        edges = [(1, 0), (3, 0), (2, 1)]
        self.assertEqual(m.evaluate(iter(edges), tree_format='edges'), 11)
        self.assertEqual(m.evaluate(reversed(edges), tree_format='edges'), 9)
        adj = [[3, 1], [2, 0], [1], [0]]
        self.assertEqual(m.evaluate(map(iter, adj), tree_format='adjacency'), 9)
        self.assertEqual(m.evaluate(adj, tree_format='adjacency', root=3), 7)
        self.assertEqual(m.evaluate(edges, tree_format='edges', root=2), 7)
        self.assertEqual(m.evaluate(range(-1, 9999)), 19999)
        for fmt, single in [('edges', []), ('adjacency', [[]]), ('parent', [-1])]:
            self.assertEqual(m.evaluate(single, tree_format=fmt), 1)

    def test_invalid_graph_trees(self):
        m = find_tree_automaton(len, tree_format='parent', max_nodes=4)
        for fmt, bad in [
            ('parent', [[], [0], [-1, -1], [-1, 2, 1], [1, -1, 3], [-1, -2]]),
            ('adjacency', [[], [[1], []], [[1], [0, 0]], [[], []], [[-1]], [[0]], [[1]]]),
            ('edges', [[(0, 2)], [(0, 1), (1, 0)], [(1, 2), (2, 1)], [(0,)], [(0, 'a')]]),
        ]:
            for tree in bad:
                with self.subTest(fmt=fmt, tree=tree), self.assertRaises(ValueError):
                    m.evaluate(tree, tree_format=fmt)
        for fmt, tree, root in [('parent', [-1, 0], 1), ('edges', [], -1), ('postfix', 'x', 0)]:
            with self.assertRaises(ValueError):
                m.evaluate(tree, tree_format=fmt, root=root)
        with self.assertRaises(ValueError):
            find_tree_automaton(self.fail, tree_format='unknown')

    def test_labelled_tree_order_and_root(self):
        def naive(parent, labels):
            self.assertIsInstance(labels, tuple)
            self.assertEqual(parent[0], (-1, None))
            value = list(labels)
            for u in reversed(range(len(parent))):
                for v, (p, w) in enumerate(parent):
                    if p == u:
                        value[u] = 2*value[u] + value[v] + w
            return value[0]

        m = find_tree_automaton(naive, iter([0, 1]), operations=iter([0, 1]),
                                tree_format='parent', max_nodes=2)
        self.assertEqual(m.dimension, 2)
        labels = [1, 0, 1]
        edges = [(1, 0, 0), (2, 0, 1)]
        adj = [[(1, 0), (2, 1)], [(0, 0)], [(0, 1)]]
        self.assertEqual(m.evaluate([(-1, None), (0, 0), (0, 1)], labels=labels), 6)
        self.assertEqual(m.evaluate((map(iter, adj), iter(labels)), tree_format='adjacency'), 6)
        self.assertEqual(m.evaluate(iter(edges), labels=labels, tree_format='edges'), 6)
        self.assertEqual(m.evaluate(reversed(edges), labels=labels, tree_format='edges'), 8)
        self.assertEqual(m.evaluate(edges, labels=labels, tree_format='edges', root=1), 4)
        self.assertEqual(m.evaluate([(1, 0), (-1, None), (0, 1)], labels=labels), 4)
        self.assertEqual(m.output(m.combine(m.leaves[1], m.leaves[1], 1)), 4)
        with self.assertRaisesRegex(ValueError, 'disjoint'):
            m.evaluate([1, 0, 1], tree_format='postfix')

    def test_invalid_tree_labels(self):
        m = find_tree_automaton(lambda e, s: s.count('x'), 'xy', operations='+-',
                                tree_format='edges', max_trees=80)
        self.assertEqual(m.evaluate('xy+', tree_format='postfix'), 1)
        self.assertEqual(m.evaluate([], labels='x'), 1)
        for fmt, tree, labels in [
            ('edges', [], None), ('edges', [], ''), ('edges', [], 'xy'), ('edges', [], 'z'),
            ('edges', [(0, 1)], 'xx'), ('edges', [(0, 1, '*')], 'xx'),
            ('adjacency', [[(1, '+')], [(0, '-')]], 'xy'),
            ('adjacency', [[(1, '+')], []], 'xy'),
            ('parent', [(-1, '+')], 'x'), ('parent', [(-1, None), (0, '*')], 'xx'),
            ('postfix', 'xy+', 'xy'),
        ]:
            with self.subTest(fmt=fmt, tree=tree, labels=labels), self.assertRaises(ValueError):
                m.evaluate(tree, tree_format=fmt, labels=labels)

    def test_tree_zero_and_deep(self):
        m = find_tree_automaton(lambda t: 0, max_dimension=0)
        self.assertEqual(m.dimension, 0)
        self.assertEqual(m.evaluate('xx*'), 0)
        m = find_tree_automaton(lambda t: t.count('x'), mod=17)
        self.assertEqual(m.evaluate('x'*10000 + '*'*9999), 10000 % 17)
        self.assertIsNone(find_tree_automaton(lambda t: int(len(t) == 9), max_nodes=4))

    def test_max_plus_unreachable(self):
        def naive(w):
            return -w.count('a')*10**30 if w.count('b') % 2 else None

        m = find_max_plus_automaton(naive, 'ab', 4)
        self.assertEqual(m.dimension, 2)
        for w in ('', 'aaaa', 'bbba'*9, 'a'*500+'b'):
            self.assertEqual(m.evaluate(w), naive(w))
        self.assertIsNone(find_max_plus_automaton(naive, 'ab', 4, max_dimension=1))
        self.assertIsNone(find_max_plus_automaton(lambda w: None, 'a').evaluate('aa'))

    def test_max_plus_split(self):
        def naive(w):
            return max(w[:i].count('a') + w[i:].count('b') for i in range(len(w)+1))

        m = find_max_plus_automaton(naive, 'ab')
        for letters in product('ab', repeat=9):
            w = ''.join(letters)
            self.assertEqual(m.evaluate(w), naive(w))

    def test_fps_shift_and_power(self):
        self.addCleanup(set_convolution_mod, ConvolutionMod.get_mod())
        self.addCleanup(FPS.set_mod, FPS.get_mod())
        FPS.set_mod(17)
        set_convolution_mod(97)
        mod = 998244353

        def naive(w):
            a = w.count('a')
            return [0]*(len(w)-a+1) + [comb(a, i) for i in range(a+1)] + [0]

        m = find_fps_automaton(naive, 'ab', 4, mod=mod)
        self.assertEqual(m.dimension, 1)
        self.assertEqual(m.evaluate('aba'), [0, 0, 1, 2, 1])
        self.assertEqual(m.evaluate_repeated('ab', 0), [0, 1])
        self.assertEqual(m.evaluate('aba', precision=0), [])
        self.assertEqual(m.evaluate('', precision=1), [])
        self.assertEqual(m.evaluate_repeated('a', 1000), [0] + [comb(1000, i) % mod for i in range(1001)])
        self.assertEqual(m.evaluate_repeated('a', 10**10, precision=6),
                         [0] + [comb(10**10, i) % mod for i in range(5)])
        with self.assertRaises(KeyError):
            m.evaluate('?')
        self.assertEqual((FPS.get_mod(), ConvolutionMod.get_mod()), (17, 97))

    def test_fps_noncommuting(self):
        # Count independent subsets of positions marked 1 by cardinality.
        def naive(w):
            counts = [1] + [0]*len(w)
            for mask in range(1, 1 << len(w)):
                if not mask & (mask << 1) and all(c == '1' or not mask >> i & 1 for i, c in enumerate(w)):
                    counts[mask.bit_count()] += 1
            while counts[-1] == 0:
                counts.pop()
            return counts

        m = find_fps_automaton(naive, '01', 5)
        self.assertEqual(m.dimension, 2)
        random = Random(42)
        for _ in range(20):
            w = ''.join(random.choices('01', k=11))
            self.assertEqual(m.evaluate(w), naive(w))
        self.assertIsNone(find_fps_automaton(naive, '01', 5, max_degree=0, max_dimension=2))
        self.assertEqual(find_fps_automaton(lambda w: [], 'a').evaluate('aaaa'), [])

    def test_invalid_models_and_caps(self):
        for f in (lambda: TreeAutomaton({'x': [1]}, {'x': [[[1]]]}, [1]),
                  lambda: MaxPlusAutomaton([0], {'a': [[]]}, [0]),
                  lambda: FPSAutomaton({'ab': [[]]}, [[1]]),
                  lambda: find_tree_automaton(len, 'xy', max_trees=100),
                  lambda: find_tree_automaton(len, mod=15),
                  lambda: find_max_plus_automaton(len, 'aa'),
                  lambda: find_fps_automaton(lambda w: [0], 'a', max_degree=-1)):
            with self.assertRaises(ValueError):
                f()

    def test_postfix_iterables(self):
        layers = postfix_tree_layers(iter([1, 2, 1]), 1, operations={-1})
        self.assertEqual(layers, [[(1,), (2,)], [(1, 1, -1), (1, 2, -1), (2, 1, -1), (2, 2, -1)]])
        self.assertEqual(postfix_tree_layers([1], 1)[1], [(1, 1, '*')])
        self.assertEqual(postfix_tree_layers('x', 1), [['x'], ['xx*']])
        with self.assertRaises(ValueError):
            postfix_tree_layers([1, 2], 2, operations=[2])

        def naive(tree):
            stack = []
            self.assertIsInstance(tree, tuple)
            for c in tree:
                if c == -1:
                    y = stack.pop()
                    stack[-1] -= y
                else:
                    stack.append(c)
            return stack[0]

        m = find_tree_automaton(naive, iter([1, 2]), 3, operations=iter([-1]))
        self.assertEqual(m.evaluate(iter([2, 1, 2, -1, -1])), 3)
        self.assertEqual(m.output(m.combine(m.leaves[2], m.leaves[1], -1)), 1)

    def test_mixed_symbols(self):
        # Sorting the edge keys would require comparisons between unrelated types.
        types = [7, None, ('skip', 1), 'value']
        m = find_max_plus_automaton(lambda w: -w.count(None), iter(types), 3)
        self.assertEqual(m.evaluate(iter(types*5)), -5)
        self.assertEqual(m.output(m.step(m.initial, None)), -1)
        m = find_fps_automaton(lambda w: [0]*w.count('red') + [1], iter(['red', 'blue']), 3)
        self.assertEqual(m.evaluate(iter(['red', 'blue'])), [0, 1])
        self.assertEqual(m.evaluate_repeated(iter(['blue', 'red']), 2), [0, 0, 1])
        self.assertEqual(m.evaluate(iter(())), [1])
