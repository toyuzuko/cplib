import random
import unittest
from operator import add, neg

from cplib.graph.base import EdgeNum, Node
from cplib.graph.core import Tree
from cplib.graph.treedp import FixedRootTreeDP, rerooting_dp


class TreeDPTest(unittest.TestCase):
    def test_rerooting_visits_both_directions_once(self) -> None:
        tree = Tree(8)
        for a, b in [(1, 2), (1, 3), (4, 1), (4, 5), (3, 0), (1, 6), (4, 7)]:
            tree.add_edge(Node(a), Node(b))
        for root in range(tree.n):
            tree.build(Node(root))
            seen: list[list[int]] = [[] for _ in tree.edges]

            def put_edge(mask: int, edge: EdgeNum) -> int:
                seen[edge].append(mask)
                return mask

            full = (1 << tree.n) - 1
            answers = rerooting_dp(tree, 0, add, put_edge, lambda mask, v: mask + (1 << v))
            self.assertEqual(answers, [full] * tree.n)
            for masks in seen:
                self.assertEqual(len(masks), 2)
                self.assertEqual(masks[0] ^ masks[1], full)

    @staticmethod
    def affine(tree: Tree, values: list[int], edges: list[tuple[int, int]]) -> FixedRootTreeDP[int, tuple[int, int], int, tuple[int, int]]:
        def transform(_value: int, base: int, _v: Node, edge: tuple[int, int] | None, e: EdgeNum | None) -> tuple[int, int]:
            if edge is None:
                assert e is None
                return 0, base
            assert e is not None
            return edge[0], base + edge[1] + e

        return FixedRootTreeDP(
            tree, values, edges, 0, add, neg,
            put_vertex=lambda value, v: value + v,
            put_edge=lambda x, edge, e: edge[0] * x + edge[1] + e,
            transform_identity=(1, 0),
            compose=lambda a, b: (a[0] * b[0], a[0] * b[1] + a[1]),
            apply=lambda a, x: a[0] * x + a[1],
            make_transform=transform,
        )

    def test_fixed_root_validation(self) -> None:
        tree = Tree(1)
        with self.assertRaises(ValueError):
            self.affine(tree, [1], [])
        tree.build()
        with self.assertRaises(ValueError):
            self.affine(tree, [], [])
        with self.assertRaises(ValueError):
            self.affine(tree, [1], [(1, 0)])

    def test_all_subtrees_after_affine_updates(self) -> None:
        rng = random.Random(151)
        for n in (1, 2, 9, 32, 67):
            tree = Tree(n)
            pairs = [(v, rng.randrange(v)) for v in range(1, n)]
            rng.shuffle(pairs)
            for a, b in pairs:
                tree.add_edge(Node(a), Node(b))
            tree.build(Node(rng.randrange(n)))
            values = [rng.randrange(-10, 11) for _ in range(n)]
            edges = [(rng.randrange(4), rng.randrange(-10, 11)) for _ in range(n - 1)]
            dp = self.affine(tree, values, edges)
            for step in range(101):
                if step and (n == 1 or step % 2):
                    v = rng.randrange(n)
                    values[v] = rng.randrange(-10, 11)
                    dp.set_vertex(v, values[v])
                    self.assertEqual(dp.get_vertex(v), values[v])
                elif step:
                    e = rng.randrange(n - 1)
                    edges[e] = rng.randrange(4), rng.randrange(-10, 11)
                    dp.set_edge(e, edges[e])
                    self.assertEqual(dp.get_edge(e), edges[e])
                expected = [value + v for v, value in enumerate(values)]
                for child in reversed(tree.ord[1:]):
                    edge = tree.par_e[child]
                    a, b = edges[edge]
                    expected[tree.par_v[child]] += a * expected[child] + b + edge
                self.assertEqual(dp.tree_value(), expected[tree.root])
                self.assertEqual([dp.subtree_value(v) for v in range(n)], expected)

    def test_unchanged_light_contribution_keeps_new_subtree_value(self) -> None:
        tree = Tree(5)
        for a, b in [(0, 1), (1, 2), (0, 3), (3, 4)]:
            tree.add_edge(Node(a), Node(b))
        tree.build()
        dp = self.affine(tree, [0] * 5, [(1, 0), (1, 0), (0, 0), (1, 0)])
        before = dp.tree_value()
        dp.set_vertex(4, 5)
        self.assertEqual(dp.tree_value(), before)
        self.assertEqual(dp.subtree_value(3), 15)
        dp.set_edge(2, (2, 0))
        self.assertEqual(dp.tree_value(), before + 30)

    def test_logarithmic_composition_count_on_nested_heavy_paths(self) -> None:
        # Double the tree at each step. The previous tree becomes a light
        # subtree next to a heavy path of exactly the same size.
        n = (1 << 13) - 1
        tree = Tree(n)
        root, size = 0, 1
        while size < n:
            for v in range(size, 2 * size):
                tree.add_edge(Node(v), Node(v + 1))
            tree.add_edge(Node(size), Node(root))
            root, size = size, 2 * size + 1
        tree.build(Node(root))
        calls = 0

        def compose(a: int, b: int) -> int:
            nonlocal calls
            calls += 1
            return a + b

        dp = FixedRootTreeDP(
            tree, [1] * n, [0] * (n - 1), 0, add, neg,
            lambda x, v: x, lambda x, w, e: x + w, 0, compose, add,
            lambda x, base, v, w, e: base + (w or 0),
        )
        calls = 0
        dp.set_vertex(0, 9)
        self.assertEqual(dp.tree_value(), n + 8)
        self.assertLessEqual(calls, 3 * n.bit_length())
        calls = 0
        self.assertEqual(dp.subtree_value(root), n + 8)
        self.assertEqual(calls, 0)


if __name__ == '__main__':
    unittest.main()
