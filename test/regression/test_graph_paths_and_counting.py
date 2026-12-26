from collections import Counter
from collections.abc import Iterator
import itertools
import random
import unittest

from cplib.graph import multi_source_dijkstra, shortest_cycle_through
from cplib.graph.base import EdgeNum, Node, Weight
from cplib.graph.core import CSRGraph, Graph
from cplib.graph.counting import chromatic_polynomial, count_spanning_trees, induced_subgraph
from cplib.graph.optimization import traveling_salesman_problem
from cplib.graph.shortest import (
    bellman_ford, bfs, dijkstra, dijkstra_with_prev, radix_dijkstra,
    radix_dijkstra_with_prev, report_and_run, shortest_path, simplify_graph,
    update_dist_matrix, warshall_floyd,
)
from cplib.mathematics.convolution import ConvolutionMod, set_convolution_mod
from cplib.mathematics.polynomial import FormalPowerSeriesMod


class GraphPathsAndCountingTest(unittest.TestCase):
    def test_shortest_cycle_against_simple_paths(self) -> None:
        rng = random.Random(308)
        for n in range(1, 7):
            for _ in range(100):
                g = Graph(n)
                for _ in range(rng.randrange(10)):
                    g.add_edge(Node(rng.randrange(n)), Node(rng.randrange(n)), Weight(rng.randrange(6)))
                root = Node(rng.randrange(n))
                for ignore in (None, EdgeNum(rng.randrange(g.m))) if g.m else (None,):
                    def cycles(u: Node, seen: set[Node], used: set[EdgeNum], cost: int) -> Iterator[int]:
                        for v, e in g.graph[u]:
                            if e == ignore or e in used:
                                continue
                            if v == root:
                                yield cost + g.wt[e]
                            elif v not in seen:
                                yield from cycles(v, seen | {v}, used | {e}, cost + g.wt[e])

                    best = min(cycles(root, {root}, set(), 0), default=None)
                    result = shortest_cycle_through(g, root, exclude_edge=ignore)
                    if result is None:
                        self.assertIsNone(best)
                        continue
                    weight, nodes, edges = result
                    self.assertEqual(weight, best)
                    self.assertEqual(weight, sum(g.wt[e] for e in edges))
                    self.assertEqual(nodes[0], root)
                    self.assertEqual(len(nodes), len(edges))
                    self.assertEqual(len(set(nodes)), len(nodes))
                    self.assertEqual(len(set(edges)), len(edges))
                    self.assertNotIn(ignore, edges)
                    for u, v, e in zip(nodes, nodes[1:] + [root], edges):
                        self.assertEqual(set(g.edges[e]), {u, v})
        with self.assertRaises(ValueError):
            shortest_cycle_through(Graph(1, is_directed=True), Node(0))
        g = Graph(1)
        with self.assertRaises(IndexError):
            shortest_cycle_through(g, Node(0), exclude_edge=EdgeNum(0))
        with self.assertRaises(IndexError):
            shortest_cycle_through(g, Node(-1))
        g.add_edge(Node(0), Node(0), Weight(-1))
        with self.assertRaises(ValueError):
            shortest_cycle_through(g, Node(0))

    def test_induced_subgraph_preserves_logical_edges(self) -> None:
        rng = random.Random(0)
        for directed in (False, True):
            for _ in range(80):
                n = rng.randrange(1, 9)
                graph = Graph(n, is_directed=directed)
                for _ in range(rng.randrange(30)):
                    graph.add_edge(Node(rng.randrange(n)), Node(rng.randrange(n)), Weight(rng.randrange(-5, 6)))
                vertices = rng.sample(list(map(Node, range(n))), rng.randrange(n + 1))
                mapping = {v: i for i, v in enumerate(vertices)}
                expected: Counter[tuple[int, int, int]] = Counter()
                for (u, v), w in zip(graph.edges, graph.wt):
                    if u in mapping and v in mapping:
                        a, b = mapping[u], mapping[v]
                        if not directed:
                            a, b = sorted((a, b))
                        expected[a, b, w] += 1
                result = induced_subgraph(graph, vertices)
                actual: Counter[tuple[int, int, int]] = Counter()
                for (u, v), w in zip(result.edges, result.wt):
                    a, b = (u, v) if directed else sorted((u, v))
                    actual[a, b, w] += 1
                self.assertEqual(actual, expected)
                self.assertEqual(result.n, len(vertices))
                self.assertEqual(sum(map(len, result.graph)), result.m * (1 if directed else 2))
        graph = Graph(2)
        graph.add_edge(Node(0), Node(1))
        self.assertEqual(count_spanning_trees(induced_subgraph(graph, [Node(0), Node(1)])), 1)

    def test_tsp_weight_and_forward_tour_against_permutations(self) -> None:
        rng = random.Random(0)
        for directed in (False, True):
            for _ in range(100):
                n = rng.randrange(1, 8)
                graph = Graph(n, is_directed=directed)
                costs: dict[tuple[int, int], int] = {}
                for _ in range(rng.randrange(n * n * 2 + 1)):
                    u, v, w = rng.randrange(n), rng.randrange(n), rng.randrange(-5, 11)
                    graph.add_edge(Node(u), Node(v), Weight(w))
                    costs[u, v] = min(costs.get((u, v), w), w)
                    if not directed:
                        costs[v, u] = costs[u, v]
                optimum: int | None = 0 if n == 1 else None
                for perm in itertools.permutations(range(1, n)):
                    if n == 1:
                        continue
                    tour = (0,) + perm + (0,)
                    arcs = list(zip(tour, tour[1:]))
                    if all(arc in costs for arc in arcs):
                        cost = sum(costs[arc] for arc in arcs)
                        optimum = cost if optimum is None else min(optimum, cost)
                if optimum is None:
                    with self.assertRaises(ValueError):
                        traveling_salesman_problem(graph)
                else:
                    result = traveling_salesman_problem(graph)
                    self.assertEqual(result.weight, optimum)
                    self.assertEqual(result.path[0], 0)
                    self.assertEqual(sorted(result.path), list(range(n)))
                    if n > 1:
                        tour = result.path + [Node(0)]
                        self.assertEqual(sum(costs[u, v] for u, v in zip(tour, tour[1:])), optimum)
        graph = Graph(3, is_directed=True)
        for u in range(3):
            graph.add_edge(Node(u), Node((u + 1) % 3), Weight(1))
        self.assertEqual(traveling_salesman_problem(graph).path, [0, 1, 2])
        with self.assertRaises(ValueError):
            traveling_salesman_problem(Graph(0))

    def test_floyd_negative_cycle_propagation(self) -> None:
        graph = Graph(2, is_directed=True)
        for u, v, w in [(0, 1, 3), (1, 0, 3), (1, 1, -1)]:
            graph.add_edge(Node(u), Node(v), Weight(w))
        self.assertEqual(warshall_floyd(graph), [[-Graph.dst_inf] * 2 for _ in range(2)])
        rng = random.Random(0)
        for _ in range(500):
            n = rng.randrange(1, 8)
            graph = Graph(n, is_directed=bool(rng.randrange(2)))
            for _ in range(rng.randrange(n * n + 1)):
                graph.add_edge(Node(rng.randrange(n)), Node(rng.randrange(n)), Weight(rng.randrange(-4, 8)))
            self.assertEqual(warshall_floyd(graph), [bellman_ford(graph, Node(v)) for v in range(n)])

    def test_distance_matrix_updates_and_atomic_rejection(self) -> None:
        rng = random.Random(0)
        for directed in (False, True):
            for _ in range(70):
                n = rng.randrange(1, 8)
                potential = [rng.randrange(-8, 9) if directed else 0 for _ in range(n)]
                graph = Graph(n, is_directed=directed)
                matrix = warshall_floyd(graph)
                for _ in range(12):
                    u, v = rng.randrange(n), rng.randrange(n)
                    w = Weight(rng.randrange(7) + potential[v] - potential[u])
                    update_dist_matrix(matrix, Node(u), Node(v), w, directed)
                    graph.add_edge(Node(u), Node(v), w)
                    self.assertEqual(matrix, warshall_floyd(graph))
        cases = [([[0, 1], [Graph.dst_inf, 0]], 1, 0, -2, True), ([[0, Graph.dst_inf], [Graph.dst_inf, 0]], 0, 1, -1, False), ([[0]], 0, 0, -1, True), ([[-Graph.dst_inf]], 0, 0, 1, True), ([[0]], 0, 0, Graph.dst_inf, True)]
        for matrix, u, v, w, directed in cases:
            before = [row[:] for row in matrix]
            with self.assertRaises(ValueError):
                update_dist_matrix(matrix, Node(u), Node(v), Weight(w), directed)
            self.assertEqual(matrix, before)

    def test_undirected_insert_into_asymmetric_distances(self) -> None:
        inf = Graph.dst_inf
        # Only the reverse direction improves. The original one-way path stays shorter.
        matrix = [[0, 1, 4], [inf, 0, 3], [inf, inf, 0]]
        update_dist_matrix(matrix, Node(0), Node(1), Weight(2), is_directed=False)
        self.assertEqual(matrix, [[0, 1, 4], [2, 0, 3], [inf, inf, 0]])
        update_dist_matrix(matrix, Node(1), Node(2), Weight(1), is_directed=False)
        self.assertEqual(matrix, [[0, 1, 2], [2, 0, 1], [3, 1, 0]])

    def test_undirected_insert_checks_both_return_paths_before_mutation(self) -> None:
        for u, v in [(0, 1), (1, 0)]:
            matrix = [[0, -2], [Graph.dst_inf, 0]]
            with self.subTest(u=u, v=v):
                with self.assertRaisesRegex(ValueError, 'negative cycle'):
                    update_dist_matrix(matrix, Node(u), Node(v), Weight(1), is_directed=False)
                self.assertEqual(matrix, [[0, -2], [Graph.dst_inf, 0]])

    def test_mixed_insertions_against_recomputation(self) -> None:
        rng = random.Random(129)
        for _ in range(40):
            n = rng.randint(2, 8)
            g = Graph(n, is_directed=True)
            matrix = warshall_floyd(g)
            for _ in range(15):
                u, v = Node(rng.randrange(n)), Node(rng.randrange(n))
                w = Weight(rng.randint(-3, 10))
                directed = bool(rng.randrange(2))
                new = Graph(n, is_directed=True)
                for (a, b), cost in zip(g.edges, g.wt):
                    new.add_edge(a, b, cost)
                new.add_edge(u, v, w)
                if not directed:
                    new.add_edge(v, u, w)
                expected = warshall_floyd(new)
                if any(row[i] < 0 for i, row in enumerate(expected)):
                    with self.assertRaises(ValueError):
                        update_dist_matrix(matrix, u, v, w, directed)
                    self.assertEqual(matrix, warshall_floyd(g))
                else:
                    update_dist_matrix(matrix, u, v, w, directed)
                    self.assertEqual(matrix, expected)
                    g = new

    def test_bfs_and_unit_weight_paths(self) -> None:
        g = Graph(6, is_directed=True)
        for u, v in [(0, 1), (0, 2), (1, 3), (2, 3), (3, 1), (3, 4)]:
            g.add_edge(Node(u), Node(v))
        self.assertEqual(report_and_run(g), warshall_floyd(g))
        for graph in (g, CSRGraph.from_graph(g)):
            self.assertEqual(bfs(graph, Node(0)), [0, 1, 1, 2, 3, Graph.dst_inf])
            self.assertEqual(shortest_path(graph, Node(0), Node(3)), (2, [0, 1, 3]))
            self.assertEqual(shortest_path(graph, Node(0), Node(0)), (0, [0]))
            with self.assertRaisesRegex(ValueError, 'No path'):
                shortest_path(graph, Node(0), Node(5))
        g.add_edge(Node(0), Node(4), Weight(-5))
        for graph in (g, CSRGraph.from_graph(g)):
            self.assertEqual(bfs(graph, Node(0))[4], 1)

    def test_reachable_and_disconnected_negative_cycles(self) -> None:
        inf = Graph.dst_inf
        g = Graph(9, is_directed=True)
        for u, v, w in [
            (0, 1, 2), (1, 2, -4), (2, 1, 1), (2, 3, 1),
            (0, 4, 1), (4, 4, -1), (4, 3, 2), (0, 5, 4), (5, 6, -2),
            (7, 8, -1), (8, 7, 0),
        ]:
            g.add_edge(Node(u), Node(v), Weight(w))
        expected = [0, -inf, -inf, -inf, -inf, 4, 2, inf, inf]
        self.assertEqual(warshall_floyd(g)[0], expected)
        for graph in (g, CSRGraph.from_graph(g)):
            self.assertEqual(bellman_ford(graph, Node(0)), expected)
            self.assertEqual(shortest_path(graph, Node(0), Node(6)), (2, [0, 5, 6]))
            with self.assertRaisesRegex(ValueError, 'negative cycle'):
                shortest_path(graph, Node(0), Node(3))
        with self.assertRaisesRegex(ValueError, 'negative cycle'):
            report_and_run(g)

        g = Graph(4)
        g.add_edge(Node(0), Node(1), Weight(3))
        g.add_edge(Node(2), Node(3), Weight(-2))
        for graph in (g, CSRGraph.from_graph(g)):
            self.assertEqual(bellman_ford(graph, Node(0)), [0, 3, inf, inf])
            self.assertEqual(bellman_ford(graph, Node(3)), [inf, inf, -inf, -inf])
        with self.assertRaisesRegex(ValueError, 'negative cycle'):
            report_and_run(g)

    def test_report_and_run_dag_and_cyclic_fallback(self) -> None:
        self.assertEqual(report_and_run(Graph(0)), [])
        g = Graph(7, is_directed=True)
        for u, v, w in [(5, 3, -5), (3, 2, 1), (2, 1, 2), (0, 4, 0)]:
            g.add_edge(Node(u), Node(v), Weight(w))
        self.assertEqual(report_and_run(g), warshall_floyd(g))
        g.add_edge(Node(5), Node(2), Weight(8))
        self.assertEqual(report_and_run(g), warshall_floyd(g))
        # A source of indegree zero does not rule out cycles elsewhere.
        g.add_edge(Node(1), Node(5), Weight(2))
        self.assertEqual(report_and_run(g), warshall_floyd(g))
        g.add_edge(Node(1), Node(5), Weight(1))
        with self.assertRaisesRegex(ValueError, 'negative cycle'):
            report_and_run(g)

    def test_radix_decreases_and_predecessors(self) -> None:
        rng = random.Random(514)
        for _ in range(80):
            g = Graph(18, is_directed=True)
            for w in [2**55, 128, 127, 119, 71, 65, 64, 0]:
                g.add_edge(Node(0), Node(1), Weight(w))
            for _ in range(90):
                g.add_edge(Node(rng.randrange(17)), Node(rng.randrange(17)), Weight(rng.randrange(130)))
            expected = dijkstra(g, Node(0))
            dist, prev = radix_dijkstra_with_prev(g, Node(0))
            self.assertEqual(dist, expected)
            self.assertEqual(radix_dijkstra(g, Node(0)), expected)
            self.assertEqual((prev[0], prev[17]), (-1, -1))
            for v, d in enumerate(dist):
                if v and d < Graph.dst_inf:
                    u = prev[v]
                    self.assertGreaterEqual(u, 0)
                    self.assertTrue(any(t == v and dist[u] + g.wt[e] == d for t, e in g.graph[u]))
                    for _ in range(g.n):
                        if u == 0:
                            break
                        u = prev[u]
                    self.assertEqual(u, 0)

    def test_dijkstra_csr_matches_distances_and_predecessors(self) -> None:
        for directed in (False, True):
            graph = Graph(6, is_directed=directed)
            for u, v, w in [(3, 4, 0), (0, 2, 2), (0, 1, 8), (1, 3, 1), (2, 3, 1), (0, 1, 2), (1, 1, 0)]:
                graph.add_edge(Node(u), Node(v), Weight(w))
            csr = CSRGraph.from_graph(graph)
            for s in map(Node, range(graph.n)):
                distances, prev = dijkstra_with_prev(graph, s)
                self.assertEqual(dijkstra_with_prev(csr, s), (distances, prev))
                self.assertEqual(dijkstra(csr, s), distances)

    def test_multi_source_dijkstra(self) -> None:
        rng = random.Random(250)
        for directed in (True, False):
            for n in range(1, 15):
                g = Graph(n, is_directed=directed)
                for _ in range(2 * n):
                    g.add_edge(Node(rng.randrange(n)), Node(rng.randrange(n)), Weight(rng.randrange(4)))
                all_dist = warshall_floyd(g)
                for count in (0, n // 2, n):
                    sources = list(map(Node, rng.sample(range(n), count)))
                    dist, owner, prev = multi_source_dijkstra(g, iter(sources * 2))
                    self.assertEqual(multi_source_dijkstra(CSRGraph.from_graph(g), sources), (dist, owner, prev))
                    for v in map(Node, range(n)):
                        best = min((all_dist[s][v] for s in sources), default=Graph.dst_inf)
                        self.assertEqual(dist[v], best)
                        if best == Graph.dst_inf:
                            self.assertEqual((owner[v], prev[v]), (-1, -1))
                        elif v in sources:
                            self.assertEqual((owner[v], prev[v]), (v, -1))
                        else:
                            self.assertIn(owner[v], sources)
                            self.assertEqual(all_dist[owner[v]][v], best)
                            u = prev[v]
                            self.assertGreaterEqual(u, 0)
                            self.assertEqual(owner[u], owner[v])
                            self.assertTrue(any(w == v and dist[u] + g.wt[e] == best for w, e in g.graph[u]))
                            for _ in range(n):
                                if prev[u] == -1:
                                    break
                                u = prev[u]
                            self.assertEqual(u, owner[v])
        self.assertEqual(multi_source_dijkstra(Graph(0), []), ([], [], []))
        with self.assertRaises(IndexError):
            multi_source_dijkstra(Graph(2), [Node(-1)])
        negative = Graph(2)
        negative.add_edge(Node(0), Node(1), Weight(-1))
        with self.assertRaises(ValueError):
            multi_source_dijkstra(negative, [])

    def test_shortest_path_target_with_both_representations(self) -> None:
        for cost in (1, 1 << 40, -2):
            graph = Graph(4, is_directed=True)
            if cost != 1:
                graph.add_edge(Node(0), Node(2), Weight(abs(cost) + 2))
            graph.add_edge(Node(0), Node(1))
            graph.add_edge(Node(1), Node(2), Weight(cost))
            for g in (graph, CSRGraph.from_graph(graph)):
                self.assertEqual(shortest_path(g, Node(0), Node(2)), (1 + cost, [0, 1, 2]))
                self.assertEqual(shortest_path(g, Node(0), Node(0)), (0, [0]))
                with self.assertRaisesRegex(ValueError, 'No path'):
                    shortest_path(g, Node(0), Node(3))

        graph = Graph(3, is_directed=True)
        graph.add_edge(Node(0), Node(1))
        graph.add_edge(Node(1), Node(0), Weight(-2))
        graph.add_edge(Node(0), Node(2))
        for g in (graph, CSRGraph.from_graph(graph)):
            for target in (Node(0), Node(2)):
                with self.assertRaisesRegex(ValueError, 'negative cycle'):
                    shortest_path(g, Node(0), target)

    def test_simplification_large_weights_and_dijkstra_validation(self) -> None:
        for directed in (False, True):
            graph = Graph(3, is_directed=directed)
            graph.add_edge(Node(0), Node(1), Weight(Graph.dst_inf))
            graph.add_edge(Node(1), Node(2), Weight(10**100))
            graph.add_edge(Node(1), Node(2), Weight(10**101))
            graph.add_edge(Node(1), Node(1), Weight(-1))
            result = simplify_graph(graph)
            self.assertEqual(result.edges, [(0, 1), (1, 2)])
            self.assertEqual(result.wt, [Graph.dst_inf, 10**100])
        graph = Graph(2)
        graph.add_edge(Node(0), Node(1), Weight(-1))
        for solve in (dijkstra, dijkstra_with_prev):
            with self.assertRaisesRegex(ValueError, 'negative'):
                solve(graph, Node(0))
            with self.assertRaisesRegex(ValueError, 'negative'):
                solve(CSRGraph.from_graph(graph), Node(0))
        graph = Graph(3, is_directed=True)
        graph.add_edge(Node(0), Node(1), Weight(Graph.dst_inf - 2))
        graph.add_edge(Node(1), Node(2), Weight(1))
        for solve in (dijkstra, radix_dijkstra, bellman_ford):
            self.assertEqual(solve(graph, Node(0)), [0, Graph.dst_inf - 2, Graph.dst_inf - 1])

    def test_chromatic_polynomial_small_primes_and_invalid_moduli(self) -> None:
        original = FormalPowerSeriesMod.get_mod()
        try:
            rng = random.Random(0)
            for n, mod in [(0, 2), (1, 2), (2, 3), (3, 5), (4, 5), (5, 7)]:
                for _ in range(12):
                    graph = Graph(n)
                    for u in range(n):
                        for v in range(u + 1, n):
                            if rng.randrange(2):
                                graph.add_edge(Node(u), Node(v))
                    coef = chromatic_polynomial(graph, mod).coef
                    self.assertEqual(len(coef), n + 1)
                    for colors in range(n + 1):
                        expected = sum(all(assignment[u] != assignment[v] for u, v in graph.edges) for assignment in itertools.product(range(colors), repeat=n))
                        actual = sum(c * pow(colors, i, mod) for i, c in enumerate(coef)) % mod
                        self.assertEqual(actual, expected % mod)
            for mod in (-1, 0, 1, 2, 4, 9):
                before = FormalPowerSeriesMod.get_mod()
                with self.assertRaisesRegex(ValueError, 'prime'):
                    chromatic_polynomial(Graph(2), mod)
                self.assertEqual(FormalPowerSeriesMod.get_mod(), before)
            graph = Graph(1)
            graph.add_edge(Node(0), Node(0))
            self.assertEqual(chromatic_polynomial(graph, 2).coef, [0, 0])
        finally:
            FormalPowerSeriesMod.set_mod(original)

    def test_convolution_at_small_transform_limits(self) -> None:
        original = ConvolutionMod.get_mod()
        try:
            for mod in (2, 3, 5, 7, 17, 998244353):
                set_convolution_mod(mod)
                limit = min(8, (mod - 1) & -(mod - 1))
                for n in range(1, limit + 1):
                    for m in range(1, limit + 2 - n):
                        left, right = list(range(1, n + 1)), list(range(1, m + 1))
                        expected = [0] * (n + m - 1)
                        for i, a in enumerate(left):
                            for j, b in enumerate(right):
                                expected[i + j] = (expected[i + j] + a * b) % mod
                        self.assertEqual(ConvolutionMod.convolution(left, right), expected)
            ConvolutionMod.set_mod(3, 2)
            with self.assertRaises(ValueError):
                ConvolutionMod.convolution([1, 1], [1, 1])
        finally:
            set_convolution_mod(original)


if __name__ == '__main__':
    unittest.main()
