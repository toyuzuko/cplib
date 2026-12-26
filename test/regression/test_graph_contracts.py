from collections.abc import Iterator, Sequence
from itertools import combinations
import random
import unittest

from cplib.graph import (
    DilworthResult, KruskalReconstructionTree, boruvka, dilworth, earliest_reachability,
    strongly_connected_components_csr, strongly_connected_components_raw_csr,
)
from cplib.graph.base import Capacity, Node, Weight
from cplib.graph.core import CSRGraph, Graph, Tree
from cplib.graph.flow import BipartiteMatching, MaximumFlow, MinimumCostBFlow
from cplib.graph.matching import BipartiteMaximumMatching, MatchingSuccess
from cplib.graph.tree import TreeHashContext, tree_diameter


class GraphContractsTest(unittest.TestCase):
    def test_earliest_reachability_against_prefix_search(self) -> None:
        rng = random.Random(287)
        for n in range(10):
            for _ in range(15):
                g = Graph(n, is_directed=rng.choice([True, False]))
                for i in range(n):
                    for j in range(n):
                        if rng.randrange(6) == 0:
                            g.add_edge(Node(i), Node(j))
                masks = [sum(1 << v for v in {v for v, _ in adj}) for adj in g.graph]
                before = masks.copy()
                order = rng.sample(range(n), n)
                queries = [(u, v) for u in range(n) for v in range(n)]
                queries += queries[:5]
                active: set[int] = set()
                first: dict[tuple[int, int], int] = {}
                for step, v in enumerate(order, 1):
                    active.add(v)
                    for s in active:
                        stack, reached = [s], {s}
                        while stack:
                            u = stack.pop()
                            first.setdefault((s, u), step)
                            for t, _ in g.graph[u]:
                                if t in active and t not in reached:
                                    stack.append(t)
                                    reached.add(t)
                expected = [first.get(pair, -1) for pair in queries]
                for graph in (g, CSRGraph.from_graph(g), masks):
                    self.assertEqual(earliest_reachability(graph, queries, order=order), expected)
                self.assertEqual(masks, before)
        for invalid in ([2], [-1]):
            with self.assertRaises(ValueError):
                earliest_reachability(invalid, [])
        for bad_order in ([1], [0, 0], [0, -1], [0, 2]):
            with self.assertRaises(ValueError):
                earliest_reachability([0, 0], [], order=bad_order)
        with self.assertRaises(IndexError):
            earliest_reachability([0], [(0, -1)])

    def test_boruvka_against_kruskal_forest(self) -> None:
        rng = random.Random(250)
        for n in range(17):
            for _ in range(12):
                g = Graph(n)
                edges: list[tuple[int, int, int]] = []
                for _ in range(rng.randrange(3 * n + 1)):
                    u, v, w = rng.randrange(n), rng.randrange(n), rng.randrange(-3, 4)
                    edges.append((u, v, w))
                    g.add_edge(Node(u), Node(v), Weight(w))
                tree = KruskalReconstructionTree(g)

                def cheapest(component: Sequence[int]) -> Iterator[tuple[int, int, int]]:
                    for root in set(component):
                        leaving = [(u, v, w) for u, v, w in edges
                                   if (component[u] == root) != (component[v] == root)]
                        if leaving:
                            yield min(leaving, key=lambda e: e[2])

                for result in (boruvka(n, cheapest), boruvka(n, lambda component: edges)):
                    self.assertEqual(len(result), len(tree.edges))
                    self.assertEqual(sum(w for _, _, w in result), sum(g.wt[e] for e in tree.edges))
                    self.assertTrue(all(edge in edges for edge in result))
                    labels = list(range(n))
                    for u, v, _ in result:
                        self.assertNotEqual(labels[u], labels[v])
                        labels = [labels[v] if x == labels[u] else x for x in labels]
                    self.assertTrue(all(labels[u] == labels[v] for u, v, _ in edges))
        with self.assertRaises(ValueError):
            boruvka(-1, lambda component: [])
        with self.assertRaises(IndexError):
            boruvka(2, lambda component: [(0, 2, 1)])

    def test_scc_from_raw_csr(self) -> None:
        self.assertEqual(strongly_connected_components_raw_csr(0, [0], []), (0, []))
        edges = [(Node(0), Node(1)), (Node(1), Node(0)), (Node(1), Node(2))]
        graph = CSRGraph(3, edges, is_directed=True)
        components = strongly_connected_components_raw_csr(graph.n, graph.start, graph.to)
        self.assertEqual(components, (2, [0, 0, 1]))
        self.assertEqual(components, strongly_connected_components_csr(graph))
        with self.assertRaises(ValueError):
            strongly_connected_components_csr(CSRGraph(3, edges, is_directed=False))

    def test_csr_from_single_pass_edges(self) -> None:
        edges = [(Node(1), Node(0)), (Node(1), Node(1), Weight(-2)), (Node(1), Node(0), Weight(4))]
        for directed in (False, True):
            expected = CSRGraph(3, edges, is_directed=directed)
            graph = CSRGraph(3, iter(edges), is_directed=directed)
            self.assertEqual(graph.m, len(edges))
            self.assertEqual(graph.edges, expected.edges)
            self.assertEqual(graph.edge_weight, [1, -2, 4])
            for v in map(Node, range(3)):
                self.assertEqual(list(graph.weighted_neighbor_edges(v)), list(expected.weighted_neighbor_edges(v)))
        empty = CSRGraph(2, iter(()))
        self.assertEqual((empty.m, empty.start), (0, [0, 0, 0]))

    def test_vertex_validation_before_mutation(self) -> None:
        with self.assertRaises(ValueError):
            MinimumCostBFlow(-1)
        for cls in (Graph, Tree, MaximumFlow):
            with self.subTest(cls=cls.__name__):
                with self.assertRaises(ValueError):
                    cls(-1)
                graph = cls(2)
                for u, v in [(-1, 0), (0, -1), (2, 0), (0, 2)]:
                    with self.assertRaises(IndexError):
                        graph.add_edge(Node(u), Node(v), 1)
                    self.assertEqual(graph.m, 0)
                    self.assertEqual(graph.edges, [])
        with self.assertRaises(ValueError):
            CSRGraph(-1, [])
        for vertex in (-1, 2):
            with self.assertRaises(IndexError):
                CSRGraph(2, [(Node(vertex), Node(0))])
            csr = CSRGraph(2, [])
            for query in (csr.adjacent_range, csr.out_degree, csr.neighbors, csr.neighbor_edges, csr.weighted_neighbor_edges):
                with self.assertRaises(IndexError):
                    result = query(Node(vertex))
                    if not isinstance(result, int):
                        list(result)
        tree = Tree(2)
        tree.add_edge(Node(0), Node(1))
        for vertex in (-1, 2):
            with self.assertRaises(IndexError):
                tree.build(Node(vertex))
            self.assertEqual(tree.root, -1)
            with self.assertRaises(IndexError):
                TreeHashContext().rooted_tree_id(tree, Node(vertex))

    def test_invalid_flow_queries_preserve_flow(self) -> None:
        graph = MaximumFlow(2)
        graph.add_edge(Node(0), Node(1), Capacity(3))
        self.assertEqual(graph.solve(Node(0), Node(1), Capacity(1)).flow, 1)
        before = graph.get_edges()
        for source, target, limit, error in [(0, 0, None, ValueError), (-1, 1, None, IndexError), (0, 2, None, IndexError), (0, 1, -1, ValueError)]:
            for send in (graph.solve, graph.augment):
                with self.assertRaises(error):
                    send(Node(source), Node(target), limit)
                self.assertEqual(graph.get_edges(), before)
        for source in (-1, 2):
            with self.assertRaises(IndexError):
                graph.reachable(Node(source))
        with self.assertRaises(ValueError):
            graph.add_edge(Node(0), Node(1), Capacity(-1))
        self.assertEqual(graph.get_edges(), before)
        for edge in (-1, 1):
            with self.assertRaises(IndexError):
                graph.get_edge(edge)
        self.assertEqual(graph.solve(Node(0), Node(1), Capacity(0)).flow, 0)
        self.assertEqual(graph.get_edges(), before)
        self.assertEqual(graph.solve(Node(0), Node(1)).flow, 2)

    def test_augment_reroutes_after_insertions(self) -> None:
        graph = MaximumFlow(6)
        s, t = Node(0), Node(5)
        self.assertEqual(graph.reachable(s), [True, False, False, False, False, False])
        for u, v in [(0, 1), (1, 3), (3, 5)]:
            graph.add_edge(Node(u), Node(v), Capacity(1))
        first = graph.solve(s, t)
        self.assertEqual(first.flow, 1)
        self.assertEqual(graph.reachable(t), [True, True, False, True, False, True])
        for u, v in [(0, 2), (2, 3), (1, 4), (4, 5)]:
            graph.add_edge(Node(u), Node(v), Capacity(1))
        # The new path needs the reverse of the original 1 -> 3 edge.
        self.assertTrue(graph.reachable(s)[t])
        self.assertEqual(graph.augment(s, t), 1)
        self.assertFalse(graph.reachable(s)[t])
        self.assertEqual(graph.flow, [1, 0, 1, 1, 1, 1, 1])
        self.assertEqual(first.edges[1].flow, 1)
        final = graph.solve(s, t)
        self.assertEqual(final.flow, 0)
        self.assertEqual(final.edges, graph.get_edges())

    def test_blocking_flow_shared_path_and_limit(self) -> None:
        graph = MaximumFlow(2048)
        s, t = Node(0), Node(graph.n - 1)
        for i in range(1, 33):
            graph.add_edge(s, Node(i), Capacity(3))
            graph.add_edge(Node(i), Node(33), Capacity(3))
        for i in range(33, t):
            graph.add_edge(Node(i), Node(i + 1), Capacity(100))
        self.assertEqual(graph.augment(s, t, flow_limit=Capacity(50)), 50)
        self.assertTrue(graph.reachable(s)[t])
        self.assertEqual(graph.flow[-1], 50)
        result = graph.solve(s, t)
        self.assertEqual(result.flow, 46)
        self.assertEqual(result.edges[-1].flow, 96)
        self.assertFalse(graph.reachable(s)[t])

    def test_repeated_flow_against_minimum_cut(self) -> None:
        rng = random.Random(0)
        for _ in range(80):
            n = rng.randrange(2, 8)
            graph = MaximumFlow(n)
            edges = [(rng.randrange(n), rng.randrange(n), rng.randrange(6)) for _ in range(20)]
            for u, v, capacity in edges:
                graph.add_edge(Node(u), Node(v), Capacity(capacity))
            expected = min(sum(c for u, v, c in edges if mask >> u & 1 and not mask >> v & 1)
                           for mask in range(1 << n) if mask & 1 and not mask >> (n - 1) & 1)
            total = 0
            for limit in (0, 1, 2, 3, None):
                result = graph.solve(Node(0), Node(n - 1), limit)
                total += result.flow
                balance = [0] * n
                for edge in result.edges:
                    self.assertLessEqual(0, edge.flow)
                    self.assertLessEqual(edge.flow, edge.capacity)
                    balance[edge.source] -= edge.flow
                    balance[edge.target] += edge.flow
                self.assertEqual(balance, [-total] + [0] * (n - 2) + [total])
            self.assertEqual(total, expected)
            reachable = graph.reachable(Node(0))
            self.assertFalse(reachable[-1])
            self.assertEqual(sum(c for u, v, c in edges if reachable[u] and not reachable[v]), expected)
            self.assertEqual(graph.solve(Node(0), Node(n - 1)).flow, 0)
            graph.add_edge(Node(0), Node(n - 1), Capacity(4))
            self.assertEqual(graph.solve(Node(0), Node(n - 1)).flow, 4)

    def test_repeated_matching_with_insertions(self) -> None:
        rng = random.Random(0)
        for n1, n2 in [(0, 0), (0, 3), (3, 0), (1, 1), (3, 5), (5, 3)]:
            solver = BipartiteMatching(n1, n2)
            reference = BipartiteMaximumMatching(n1, n2)
            edges: set[tuple[int, int]] = set()
            for _ in range(25):
                if n1 and n2:
                    u, v = rng.randrange(n1), rng.randrange(n2)
                    solver.add_edge(Node(u), Node(v))
                    reference.add_edge(u, v)
                    edges.add((u, v))
                expected = reference.solve().weight
                for _ in range(2):
                    result = solver.solve()
                    self.assertEqual(result.weight, expected)
                    self.assertEqual(result.weight, len(result.edges))
                    self.assertEqual(len({u for u, _ in result.edges}), expected)
                    self.assertEqual(len({v for _, v in result.edges}), expected)
                    self.assertTrue(set(result.edges) <= edges)
                    self.assertEqual(sum(solver.mf.flow[:n1]), expected)
                    self.assertFalse(solver.mf.reachable(solver.source)[solver.target])

    def test_matching_validation_and_empty_success(self) -> None:
        for n1, n2 in [(-1, 2), (2, -1)]:
            with self.assertRaises(ValueError):
                BipartiteMatching(n1, n2)
        solver = BipartiteMatching(1, 1)
        for u, v in [(-1, 0), (0, -1), (1, 0), (0, 1)]:
            with self.assertRaises(IndexError):
                solver.add_edge(Node(u), Node(v))
        result = solver.solve()
        self.assertEqual(result, MatchingSuccess(0, [], True))
        self.assertTrue(result.success)
        self.assertFalse(bool(result))

    def test_diameter_weight_domain(self) -> None:
        tree = Tree(3)
        tree.add_edge(Node(0), Node(1), Weight(-10))
        tree.add_edge(Node(1), Node(2), Weight(5))
        with self.assertRaises(ValueError):
            tree_diameter(tree)
        tree = Tree(3)
        tree.add_edge(Node(0), Node(1), Weight(0))
        tree.add_edge(Node(1), Node(2), Weight(5))
        self.assertEqual(tree_diameter(tree).distance, 5)
        self.assertEqual(tree_diameter(Tree(1)).distance, 0)


class DilworthTest(unittest.TestCase):
    def test_checking_the_input_relation(self) -> None:
        # Paths from both sources to both sinks share vertex 2. Requiring
        # consecutive chain elements to be adjacent would give three chains.
        graph = Graph(5, is_directed=True)
        for u, v in [(0, 2), (1, 2), (2, 3), (2, 4), (0, 2)]:
            graph.add_edge(Node(u), Node(v))
        result = dilworth(graph)
        self.assertIsInstance(result, DilworthResult)
        self.assertEqual(result.width, 2)
        with self.assertRaisesRegex(ValueError, 'missing transitive edge'):
            dilworth(graph, require_transitive=True)
        for i in (0, 1):
            for j in (3, 4):
                graph.add_edge(Node(i), Node(j))
        self.assertEqual(dilworth(graph, require_transitive=True).width, 2)

    def test_reject_invalid_orders(self) -> None:
        with self.assertRaises(ValueError):
            dilworth(Graph(3))
        for n in (1, 2, 7):
            graph = Graph(n, is_directed=True)
            for v in range(n):
                graph.add_edge(Node(v), Node((v + 1) % n))
            for check in (True, False):
                with self.assertRaises(ValueError):
                    dilworth(graph, require_transitive=check)

    def test_random_orders_and_witnesses(self) -> None:
        rng = random.Random(237)
        for n in range(10):
            for _ in range(40):
                g = Graph(n, is_directed=True)
                labels = list(range(n))
                rng.shuffle(labels)
                reach = [[False] * n for _ in range(n)]
                for u, v in combinations(labels, 2):
                    if rng.randrange(3) == 0:
                        g.add_edge(Node(u), Node(v))
                        reach[u][v] = True
                for k in range(n):
                    for i in range(n):
                        for j in range(n):
                            reach[i][j] |= reach[i][k] and reach[k][j]

                width, chains, antichain = dilworth(g)
                self.assertEqual(sorted(x for c in chains for x in c), list(range(n)))
                self.assertEqual(len(chains), width)
                self.assertEqual(len(antichain), width)
                self.assertEqual(len(set(antichain)), width)
                for chain in chains:
                    self.assertTrue(chain)
                    self.assertEqual(len(set(chain).intersection(antichain)), 1)
                    self.assertTrue(all(reach[u][v] for u, v in combinations(chain, 2)))
                self.assertFalse(any(reach[u][v] or reach[v][u] for u, v in combinations(antichain, 2)))
                best = 0
                for mask in range(1 << n):
                    if mask.bit_count() <= best:
                        continue
                    chosen = [v for v in range(n) if mask >> v & 1]
                    if not any(reach[u][v] or reach[v][u] for u, v in combinations(chosen, 2)):
                        best = len(chosen)
                self.assertEqual(width, best)


class KruskalReconstructionTest(unittest.TestCase):
    def test_equal_weights_and_disconnected_components(self) -> None:
        g = Graph(7)
        for u, v in [(3, 4), (1, 2), (0, 1), (4, 5), (5, 3), (0, 1), (0, 0)]:
            g.add_edge(Node(u), Node(v), Weight(-10**30))
        tree = KruskalReconstructionTree(g)
        self.assertEqual(len(tree.children), 9)
        self.assertEqual(sorted(tree.size[r] for r in tree.roots), [1, 3, 3])
        self.assertEqual(tree.component(1, -10**30 - 1), 1)
        node = tree.component(1, -10**30)
        self.assertEqual(sorted(tree.children[node]), [0, 1, 2])
        self.assertEqual(tree.merge_node(2, 0), node)
        self.assertEqual(tree.merge_node(6, 6), 6)
        self.assertIsNone(tree.merge_node(1, 4))
        self.assertEqual(len(tree.edges), 4)
        self.assertEqual(KruskalReconstructionTree(Graph(0)).roots, [])
        with self.assertRaises(ValueError):
            KruskalReconstructionTree(Graph(2, is_directed=True))
        for v in (-1, 7):
            with self.assertRaises(IndexError):
                tree.component(v, 0)
            with self.assertRaises(IndexError):
                tree.merge_node(0, v)
            with self.assertRaises(IndexError):
                tree.merge_node(v, 0)

    def test_deep_tree(self) -> None:
        g = Graph(4000)
        for i in range(1, g.n):
            g.add_edge(Node(0), Node(i), Weight(i))
        tree = KruskalReconstructionTree(g)
        for i in range(1, g.n):
            node = tree.component(0, i)
            self.assertEqual(tree.merge_node(i - 1, i), node)
            self.assertEqual(tree.size[node], i + 1)
            self.assertEqual(tree.weight[node], i)

    def test_against_flood_fill(self) -> None:
        rng = random.Random(235)
        for n in range(1, 13):
            for _ in range(20):
                g = Graph(n)
                for _ in range(rng.randrange(3 * n + 1)):
                    g.add_edge(Node(rng.randrange(n)), Node(rng.randrange(n)), Weight(rng.randrange(-2, 4)))
                tree = KruskalReconstructionTree(g)
                leaves = [{v} for v in range(n)]
                self.assertEqual(len(tree.edges), n - len(tree.roots))
                for p in range(n, len(tree.parent)):
                    group = tree.children[p]
                    self.assertGreaterEqual(len(group), 2)
                    for c in group:
                        self.assertEqual(tree.parent[c], p)
                        self.assertLess(c, p)
                        a, b = tree.weight[c], tree.weight[p]
                        if a is not None and b is not None:
                            self.assertLess(a, b)
                    leaves.append({v for c in group for v in leaves[c]})
                    self.assertEqual(tree.size[p], len(leaves[p]))
                self.assertEqual(sorted(tree.roots), [v for v, p in enumerate(tree.parent) if p == -1])

                for u in range(n):
                    first: dict[int, int] = {}
                    for limit in range(-3, 5):
                        seen = {u}
                        queue = [u]
                        for v in queue:
                            for to, edge in g.graph[v]:
                                if g.wt[edge] <= limit and to not in seen:
                                    seen.add(to)
                                    queue.append(to)
                        node = tree.component(u, limit)
                        self.assertEqual(leaves[node], seen)
                        for x in seen:
                            first.setdefault(x, node)
                    for v in range(n):
                        self.assertEqual(tree.merge_node(u, v), first.get(v))


if __name__ == '__main__':
    unittest.main()
