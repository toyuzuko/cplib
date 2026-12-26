import random
import unittest
from operator import add, neg

from cplib.graph.base import Node, Weight
from cplib.graph.core import Tree
from cplib.graph.tree import tree_distance_frequency_table
from cplib.graph.treedecomp import CentroidDecomposition, HeavyLightDecomposition, LinearTimeLCA, SparseTableLCA
from cplib.graph.treequery import RangeContourAdd, RangeContourSum


class TreeDecompositionTest(unittest.TestCase):
    def test_sibling_order_and_heavy_child_ties(self) -> None:
        tree = Tree(8)
        for u, v in [(4, 2), (2, 0), (3, 4), (5, 3), (1, 4), (4, 6), (1, 7)]:
            tree.add_edge(Node(u), Node(v))
        tree.build(Node(4))

        # Three equally large children. The first is heavy, the rest are
        # visited in reverse adjacency order, unlike the ordinary Euler tour.
        hld = HeavyLightDecomposition(tree)
        self.assertEqual(hld.nxt, [-1, 7, 0, 5, 2, -1, -1, -1])
        self.assertEqual(hld.top, [4, 1, 4, 3, 4, 3, 6, 1])
        self.assertEqual(hld.rev, [4, 2, 0, 6, 1, 7, 3, 5])
        self.assertEqual(hld.id, [2, 4, 1, 6, 0, 7, 3, 5])
        self.assertEqual(hld.subtree_range(Node(1)), (4, 6))
        self.assertEqual(hld.convert_array(list(range(8))), hld.rev)
        self.assertEqual(list(hld.path_ranges(Node(7), Node(5), edge_query=True)), [(6, 8), (4, 6), (1, 1)])

        linear = LinearTimeLCA(tree)
        self.assertEqual(linear.euler, [4, 2, 0, 2, 4, 3, 5, 3, 4, 1, 7, 1, 4, 6, 4])
        self.assertEqual(linear.depths, [tree.dep[v] for v in linear.euler])
        self.assertEqual(linear.first, [2, 9, 1, 5, 0, 6, 13, 10])
        self.assertEqual(SparseTableLCA(tree).first, linear.first)

    def test_lca_against_parent_walk(self) -> None:
        rng = random.Random(42)
        # Include the empty parent table and several partial final blocks.
        for n in (1, 2, 8, 17, 32, 33, 64, 129):
            tree = Tree(n)
            edges = [(i, rng.randrange(i)) for i in range(1, n)]
            rng.shuffle(edges)
            for u, v in edges:
                tree.add_edge(Node(u), Node(v), Weight(rng.randrange(-10, 11)))
            tree.build(Node(rng.randrange(n)))
            queries = HeavyLightDecomposition(tree), SparseTableLCA(tree), LinearTimeLCA(tree)
            for u in range(n):
                for v in range(n):
                    a, b = u, v
                    while a != b:
                        if tree.dep[a] >= tree.dep[b]:
                            a = tree.par_v[a]
                        else:
                            b = tree.par_v[b]
                    hops = tree.dep[u] + tree.dep[v] - 2 * tree.dep[a]
                    distance = tree.cost[u] + tree.cost[v] - 2 * tree.cost[a]
                    for query in queries:
                        self.assertEqual(query.lca(Node(u), Node(v)), a)
                        self.assertEqual(query.hops(Node(u), Node(v)), hops)
                        self.assertEqual(query.dist(Node(u), Node(v)), distance)

    def test_jump_against_explicit_paths(self) -> None:
        rng = random.Random(267)
        for n in (1, 5, 32):
            tree = Tree(n)
            for i in range(1, n):
                tree.add_edge(Node(i), Node(rng.randrange(i)), Weight(rng.randrange(-7, 8)))
            tree.build(Node(n // 2))
            hld = HeavyLightDecomposition(tree)
            for u in map(Node, range(n)):
                stack = [(u, [u])]
                while stack:
                    v, path = stack.pop()
                    for k, expected in enumerate([*path, -1]):
                        self.assertEqual(hld.jump(u, v, k), expected)
                        if v == tree.root:
                            self.assertEqual(hld.kth_ancestor(u, k), expected)
                    for w, _ in tree.tree[v]:
                        if w not in path:
                            stack.append((w, path + [w]))
            for k in (-1, -10):
                with self.assertRaises(ValueError):
                    hld.jump(tree.root, Node(0), k)
                with self.assertRaises(ValueError):
                    hld.kth_ancestor(Node(0), k)
            for bad in (Node(-1), Node(n)):
                with self.assertRaises(IndexError):
                    hld.jump(tree.root, bad, 0)
                with self.assertRaises(IndexError):
                    hld.kth_ancestor(bad, 0)

    def test_centroid_ancestors_and_lca(self) -> None:
        tree = Tree(6)
        for i in range(5):
            tree.add_edge(Node(i), Node(i + 1))
        tree.build(Node(5))
        cd = CentroidDecomposition(tree)
        self.assertEqual(cd.root, 2)
        self.assertEqual(list(cd.ancestors(cd.root)), [2])
        self.assertEqual(list(cd.ancestors(Node(3))), [3, 4, 2])
        self.assertEqual(cd.centroid_lca(Node(0), Node(5)), 2)
        self.assertEqual(cd.centroid_lca(Node(3), Node(5)), 4)
        for u in map(Node, range(tree.n)):
            path = set(cd.ancestors(u))
            for v in map(Node, range(tree.n)):
                c = cd.centroid_lca(u, v)
                self.assertEqual(c, next(a for a in cd.ancestors(v) if a in path))
                self.assertEqual(abs(u - v), abs(u - c) + abs(c - v))
        with self.assertRaises(IndexError):
            list(cd.ancestors(Node(-1)))
        with self.assertRaises(IndexError):
            cd.centroid_lca(Node(0), Node(tree.n))

    def test_optional_callbacks_and_partial_parent_links(self) -> None:
        tree = Tree(3)
        tree.add_edge(Node(1), Node(0))
        tree.add_edge(Node(1), Node(2))
        tree.build()
        intervals: list[tuple[int, int, int, int]] = []
        children: list[tuple[int, int, int, int]] = []
        parents: list[list[Node]] = []

        def visit(cd: CentroidDecomposition, c: Node) -> None:
            self.assertEqual(cd.root, 1)
            if c == cd.root:
                self.assertEqual(cd.cdpar, [-1, -1, -1])
            bounds = cd.subtree_idx
            for l, r in zip(bounds, bounds[1:]):
                intervals.append((c, cd.dfs_order[l], l, r))

        def child(cd: CentroidDecomposition, c: Node, a: Node, l: int, r: int) -> None:
            children.append((c, a, l, r))
            parents.append(cd.cdpar.copy())

        build = CentroidDecomposition.build_with_callbacks
        expected = build(tree).cdpar
        self.assertEqual(build(tree, process_centroid=visit).cdpar, expected)
        self.assertEqual(build(tree, process_child=child).cdpar, expected)
        self.assertEqual(intervals, children)
        self.assertEqual(parents, [[-1, -1, -1], [1, -1, -1]])

    def test_centroid_callbacks_with_two_possible_centroids(self) -> None:
        tree = Tree(6)
        for i in range(5):
            tree.add_edge(Node(i), Node(i + 1))
        # The first centroid is always 2, even when the tree is rooted at 5.
        expected = [1, 2, -1, 4, 2, 4]
        for root in (None, 0, 5):
            before = None
            if root is not None:
                tree.build(Node(root))
                before = tree.par_v.copy(), tree.size.copy()
            components: list[list[Node]] = []
            children: list[tuple[int, int, int, int]] = []

            def visit(cd: CentroidDecomposition, v: Node) -> None:
                components.append(cd.dfs_order.copy())
                self.assertEqual(cd.dfs_order[0], v)
                self.assertEqual(cd.par[v], -1)
                self.assertEqual(cd.dep[v], 0)
                self.assertEqual(cd.size[v], len(cd.dfs_order))
                self.assertEqual(cd.subtree_idx[-1], len(cd.dfs_order))
                for a in cd.dfs_order[1:]:
                    self.assertEqual(cd.dep[a], cd.dep[cd.par[a]] + 1)

            def child(cd: CentroidDecomposition, v: Node, a: Node, start: int, end: int) -> None:
                children.append((v, a, start, end))
                self.assertEqual(cd.dfs_order[start], a)
                self.assertEqual(cd.size[a], end - start)

            cd = CentroidDecomposition.build_with_callbacks(tree, visit, child)
            self.assertEqual(cd.cdpar, expected)
            self.assertEqual(CentroidDecomposition(tree).cdpar, expected)
            self.assertEqual(components, [[2, 1, 0, 3, 4, 5], [4, 3, 5], [5], [3], [1, 0], [0]])
            self.assertEqual(children, [(2, 1, 1, 3), (2, 3, 3, 6), (4, 3, 1, 2), (4, 5, 2, 3), (1, 0, 1, 2)])
            if before is not None:
                self.assertEqual((tree.par_v, tree.size), before)


class RangeContourTest(unittest.TestCase):
    def test_nearby_ancestor_above_a_distant_one(self) -> None:
        tree = Tree(13)
        for i in range(12):
            tree.add_edge(Node(i), Node(i + 1))
        tree.build()
        query = RangeContourSum(tree, list(range(13)), add, neg, 0)
        # From 5, centroid ancestors 4, 3, 6 are at distances 1, 2, 1.
        self.assertEqual(query.aggregate(5, 1, 2), 4 + 6)
        query.add(4, -10)
        query.set(6, 100)
        self.assertEqual(query.aggregate(5, 1, 2), -6 + 100)
        self.assertEqual(query.aggregate(5, -2, 1), 5)
        self.assertEqual(query.aggregate(5, 2, 2), 0)

        updates = RangeContourAdd(tree, list(range(13)), add, neg, 0)
        updates.add(5, 1, 2, 100)
        updates.add(5, -2, 1, -5)
        updates.add(5, 2, 2, 1000)
        self.assertEqual([updates.get(i) for i in range(13)],
                         [0, 1, 2, 3, 104, 0, 106, 7, 8, 9, 10, 11, 12])

    def test_group_updates_against_distances(self) -> None:
        def combine(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
            return a[0] + b[0], a[1] ^ b[1]

        def inverse(a: tuple[int, int]) -> tuple[int, int]:
            return -a[0], a[1]

        rng = random.Random(402)
        for n in (1, 2, 8, 31, 80):
            tree = Tree(n)
            for i in range(1, n):
                p = 0 if n == 8 else rng.randrange(i)
                tree.add_edge(Node(i), Node(p), Weight(i - 4))
            tree.build(Node(n - 1))
            values = [(i, 2 * i) for i in range(n)]
            query = RangeContourSum(tree, values.copy(), combine, inverse, (0, 0))
            expected_points = values.copy()
            updates = RangeContourAdd(tree, values.copy(), combine, inverse, (0, 0))
            for step in range(150):
                v = rng.randrange(n)
                delta = rng.randrange(-20, 21), rng.randrange(32)
                if step % 4 == 0:
                    query.set(v, delta)
                    values[v] = delta
                elif step % 4 == 1:
                    query.add(v, delta)
                    values[v] = combine(values[v], delta)
                self.assertEqual(query.get(v), values[v])
                l, r = rng.randrange(-2, 7), rng.randrange(-1, 12)
                updates.add(v, l, r, delta)
                expected = (0, 0)
                queue = [(v, -1, 0)]
                for x, p, d in queue:
                    if l <= d < r:
                        expected = combine(expected, values[x])
                        expected_points[x] = combine(expected_points[x], delta)
                    for y, _ in tree.tree[x]:
                        if y != p:
                            queue.append((y, x, d + 1))
                self.assertEqual(query.aggregate(v, l, r), expected)
                self.assertEqual([updates.get(i) for i in range(n)], expected_points)


class TreeDistanceFrequencyTest(unittest.TestCase):
    def check_distances(self, tree: Tree) -> None:
        expected = [0] * tree.n
        for u in range(tree.n):
            queue = [(u, -1, 0)]
            for v, parent, d in queue:
                if u < v:
                    expected[d] += 1
                for w, _ in tree.tree[v]:
                    if w != parent:
                        queue.append((w, v, d + 1))
        self.assertEqual(tree_distance_frequency_table(tree), expected)

    def test_random_and_degenerate_trees(self) -> None:
        rng = random.Random(819)
        for n in (1, 2, 3, 10, 51, 128):
            for shape in ('line', 'star', 'random'):
                tree = Tree(n)
                for i in range(1, n):
                    parent = i - 1 if shape == 'line' else 0 if shape == 'star' else rng.randrange(i)
                    tree.add_edge(Node(i), Node(parent))
                self.check_distances(tree)
                tree.build(Node(n - 1))
                self.check_distances(tree)

    def test_long_branches(self) -> None:
        # The first two arms exercise either a sliding sum or an exact
        # convolution, depending on whether they have side branches.
        for extra in (0, 1, 2):
            tree = Tree(1 + 90 + 80 + 70 + extra)
            v = 0
            for length in (90, 80, 70):
                parent = 0
                for _ in range(length):
                    v += 1
                    tree.add_edge(Node(parent), Node(v))
                    parent = v
            for i in range(extra):
                tree.add_edge(Node(v + i + 1), Node(91 + 80 * i))
            self.check_distances(tree)

    def test_invalid_tree_before_degree_shortcuts(self) -> None:
        disconnected = Tree(4)
        for u, v in [(0, 1), (1, 2), (2, 0)]:
            disconnected.add_edge(Node(u), Node(v))
        for tree in (Tree(0), Tree(2), disconnected):
            with self.assertRaises(ValueError):
                tree_distance_frequency_table(tree)


if __name__ == '__main__':
    unittest.main()
