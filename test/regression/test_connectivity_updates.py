import random
import unittest
from operator import add, neg
from unittest.mock import patch

from cplib.graph import (
    HDLTOnlineDynamicConnectivity,
    OfflineDynamicConnectivity,
    OnlineDynamicConnectivity,
    SimpleOnlineDynamicConnectivity,
    UndoableDSUWithComponentAggregate,
)
from cplib.graph.eulertourtree import EulerTourTree


class ConnectivityUpdatesTest(unittest.TestCase):
    def test_partial_snapshot_leaves_component_unchanged(self) -> None:
        dsu = UndoableDSUWithComponentAggregate(3, add, neg, 0)
        dsu.merge(0, 1)
        snap = dsu.snapshot()
        self.assertEqual(snap, 2)
        dsu.merge(0, 2)
        dsu.vertex_apply(2, 9)
        with self.assertRaises(ValueError):
            dsu.rollback(1)
        self.assertEqual(dsu.snapshot(), 4)
        self.assertEqual(dsu.component_aggregate(0), 9)
        dsu.rollback(snap)
        self.assertEqual(dsu.component_aggregate(0), 0)
        self.assertEqual(dsu.component_aggregate(2), 9)

    def test_promote_all_tree_edges_before_non_tree_edges(self) -> None:
        g = HDLTOnlineDynamicConnectivity(6, 0, add, [1, 2, 4, 8, 16, 32])
        for edge in [(0, 1), (1, 2), (0, 2), (3, 4), (4, 5), (0, 3), (0, 4)]:
            g.insert_edge(*edge)
        self.assertTrue(g.erase_edge(0, 3))
        self.assertTrue(g.forest[g._level[0, 2]].same(0, 2))
        self.assertEqual(g.component_aggregate(3), 63)
        g.set(1, 8)
        self.assertTrue(g.erase_edge(4, 0))
        self.assertFalse(g.same(0, 4))
        self.assertEqual(g.component_aggregate(2), 13)
        self.assertTrue(g.erase_edge(1, 2))
        self.assertTrue(g.same(1, 2))
        self.assertTrue(g.erase_edge(2, 0))
        self.assertEqual(g.component_aggregate(0), 9)
        self.assertEqual(g.component_size(2), 1)

    def test_forest_cut_needs_no_vertex_scan(self) -> None:
        self.assertIs(OnlineDynamicConnectivity, SimpleOnlineDynamicConnectivity)
        for cls in (SimpleOnlineDynamicConnectivity, HDLTOnlineDynamicConnectivity):
            g = cls(20, 0, add)
            for u in range(19):
                g.insert_edge(u, u + 1)
            with patch.object(EulerTourTree, 'component_vertices', side_effect=AssertionError):
                self.assertTrue(g.erase_edge(9, 10))
            self.assertFalse(g.same(0, 19))

    def test_hdlt_builds_levels_on_demand(self) -> None:
        g = HDLTOnlineDynamicConnectivity(32, 0, add)
        self.assertEqual(len(g.forest), 1)
        for i in range(31):
            g.insert_edge(i, i + 1)
        for v in range(2, 14):
            g.insert_edge(0, v)
        self.assertTrue(g.erase_edge(15, 16))
        self.assertEqual(len(g.forest), 2)
        for v in range(1, 16):
            self.assertTrue(g.forest[1].same(0, v))
            self.assertEqual(g._level[v - 1, v], 1)
        for v in range(2, 14):
            self.assertEqual(g._level[0, v], 1)
        self.assertTrue(g.erase_edge(3, 4))
        self.assertTrue(g.same(0, 15))
        self.assertFalse(g.same(0, 16))
        with patch.object(EulerTourTree, 'set', autospec=True, side_effect=EulerTourTree.set) as update:
            g.set(5, 3)
            update.assert_called_once_with(g.forest[0], 5, 3)
        self.assertEqual(g.component_aggregate(0), 3)

    def test_repeated_triangle_replacement_keeps_only_live_edges(self) -> None:
        g = HDLTOnlineDynamicConnectivity(3, 0, add, [1, 2, 4])
        g.insert_edge(1, 2)
        g.insert_edge(0, 1)
        g.insert_edge(0, 2)
        for i in range(1024):
            v = 1 + i % 2
            self.assertTrue(g.erase_edge(v, 0))
            self.assertFalse(g.insert_edge(0, v))
            self.assertEqual(g.component_aggregate(0), 7)
        self.assertEqual(len(g._level), 3)
        self.assertEqual(sum(map(len, g._tree[0].values())), 4)
        self.assertEqual(sum(map(len, g._non_tree[0].values())), 2)
        with self.assertRaises(ValueError):
            g.insert_edge(2, 1)
        self.assertFalse(g.erase_edge(2, 0))
        with self.assertRaises(ValueError):
            g.erase_edge(0, 2)
        self.assertTrue(g.erase_edge(0, 1))
        self.assertTrue(g.erase_edge(2, 1))
        self.assertEqual(g._level, {})
        self.assertEqual(g._pos, {})
        self.assertEqual(g._tree, [{}])
        self.assertEqual(g._non_tree, [{}])

    def test_hdlt_nested_cuts_and_replacement_at_a_lower_level(self) -> None:
        g = HDLTOnlineDynamicConnectivity(64, 0, add, [1] * 64)
        for v in range(63):
            g.insert_edge(v, v + 1)
        for v in range(2, 14):
            g.insert_edge(0, v)
        self.assertTrue(g.erase_edge(31, 32))
        self.assertFalse(g.insert_edge(1, 30))
        # The level-1 cut promotes the smaller side again. Only level 0
        # contains a crossing edge, so the replacement must stay there.
        self.assertTrue(g.erase_edge(15, 16))
        self.assertEqual(len(g.forest), 3)
        self.assertTrue(g.forest[2].same(0, 15))
        self.assertFalse(g.forest[1].same(1, 30))
        self.assertEqual(g.component_size(0), 32)
        g.set(12, 7)
        self.assertTrue(g.erase_edge(1, 30))
        self.assertEqual(g.component_aggregate(0), 22)
        self.assertEqual(g.component_aggregate(16), 16)
        self.assertTrue(g.erase_edge(0, 1))
        self.assertTrue(g.forest[2].same(0, 1))

    def test_hdlt_exact_levels_and_marks(self) -> None:
        rng = random.Random(42)
        n = 18
        g = HDLTOnlineDynamicConnectivity(n, 0, add)
        edges: set[tuple[int, int]] = set()
        for _ in range(600):
            u, v = sorted(rng.sample(range(n), 2))
            if edges and (rng.random() < 0.46 or (u, v) in edges):
                u, v = rng.choice(sorted(edges))
                tree = (u, v) in g.forest[0].edge_node
                self.assertEqual(g.erase_edge(v, u), tree)
                edges.remove((u, v))
            else:
                g.insert_edge(u, v)
                edges.add((u, v))
            self.assertEqual(set(g._level), edges)
            for i, forest in enumerate(g.forest):
                tree_at_level = set()
                other_at_level = set()
                expected_forest = set()
                for edge, level in g._level.items():
                    tree = edge in g.forest[0].edge_node
                    if level == i:
                        self.assertTrue(forest.same(*edge))
                        (tree_at_level if tree else other_at_level).add(edge)
                    if tree and level >= i:
                        expected_forest.add(edge)
                self.assertEqual(set(forest.edge_node), expected_forest)
                for adj, expected in ((g._tree[i], tree_at_level), (g._non_tree[i], other_at_level)):
                    arcs = {(a, b) for a, row in adj.items() for b in row}
                    self.assertEqual(arcs, expected | {(b, a) for a, b in expected})
                    for a, b in arcs:
                        self.assertEqual(adj[a][g._pos[a * n + b]], b)
                for x in range(n):
                    self.assertLessEqual(forest.component_size(x), n >> i)
                    mark = int(x in g._tree[i]) + g._unit * int(x in g._non_tree[i])
                    self.assertEqual(forest.mark_val[forest.root_node[x]], mark)

    def test_sparse_times_replay_and_same_time_order(self) -> None:
        g = OfflineDynamicConnectivity(4, 10000, [1, 2, 3, 4])
        g.insert_edge(0, 1, 1)
        g.insert_edge(2, 3, 3)
        g.erase_edge(2, 3, 10000)
        g.insert_edge(1, 2, 9)
        g.erase_edge(1, 2, 9)
        self.assertEqual(g.run(), [])
        g.set_query_component_sum(3, 10000)
        g.set_query_component_add(1, 20, 9)
        g.set_query_vertex_set(0, 11, 9)
        g.set_query_vertex_get(0, 9)
        g.set_query_component_sum(1, 9)
        g.set_query_is_same(1, 2, 9)
        g.set_query_vertex_add(3, -7, 10)
        g.set_query_component_add(2, 1, 10)
        g.set_query_component_sum(2, 10)
        self.assertEqual(g.run(), [11, 33, 0, 2, -2])
        g.insert_edge(0, 2, 10)
        for _ in range(2):
            self.assertEqual(g.run(), [11, 33, 0, 37, -2])
            self.assertEqual([g.dsu.vertex_get(i) for i in range(4)], [12, 23, 4, -2])
            self.assertEqual(g.dsu.snapshot(), 0)
            self.assertLessEqual(len(g.seg), 8)


if __name__ == '__main__':
    unittest.main()
