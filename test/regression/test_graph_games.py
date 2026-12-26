import itertools
from pathlib import Path
import random
import tempfile
import unittest

from cplib.graph import (
    CSRGraph, Evaluation, Graph, Node, RetrogradeSolver, Tablebase, Weight,
    grundy_numbers, retrograde_analysis, weighted_retrograde_analysis, winning_move,
)


class GraphGamesTest(unittest.TestCase):
    def test_weighted_game_against_bounded_minimax(self) -> None:
        rng = random.Random(261)
        inf = float('inf')
        for n in range(1, 8):
            for _ in range(80):
                graph = Graph(n, is_directed=True)
                for _ in range(rng.randrange(3 * n)):
                    graph.add_edge(Node(rng.randrange(n)), Node(rng.randrange(n)), Weight(rng.randrange(5)))
                # A winning strategy can finish without repeating (turn, vertex).
                costs = [[inf if adj else 0 for adj in graph.graph]] * 2
                for _ in range(2 * n):
                    costs = [[op((graph.wt[e] + costs[1 - turn][v] for v, e in adj), default=0)
                              for adj in graph.graph] for turn, op in enumerate((min, max))]
                result = weighted_retrograde_analysis(graph)
                self.assertEqual(result, weighted_retrograde_analysis(CSRGraph.from_graph(graph)))
                moves = (result.min_edge, result.max_edge)
                for turn in (0, 1):
                    for u in range(n):
                        expected = costs[turn][u]
                        self.assertEqual(result[turn][u], None if expected == inf else expected)
                        v, t, total = u, turn, 0
                        for _ in range(2 * n + 1):
                            e = moves[t][v]
                            if not graph.graph[v]:
                                self.assertEqual(e, -1)
                                self.assertEqual(total, expected)
                                break
                            self.assertGreaterEqual(e, 0)
                            self.assertEqual(graph.edges[e][0], v)
                            total += graph.wt[e]
                            v, t = graph.edges[e][1], 1 - t
                        else:
                            self.assertEqual(expected, inf)
        with self.assertRaises(ValueError):
            weighted_retrograde_analysis(Graph(1))
        with self.assertRaises(ValueError):
            weighted_retrograde_analysis(CSRGraph(2, [(Node(0), Node(1), Weight(-1))], is_directed=True))

    def test_exhaustive_three_vertex_games(self):
        # Fixed-horizon minimax is an independent oracle. The first decisive
        # horizon gives the distance, and at most n states can become decisive.
        n = 3
        for mask in range(1 << (n * n)):
            edges = [(i // n, i % n) for i in range(n * n) if mask >> i & 1]
            graph = Graph(n, is_directed=True)
            children = [[] for _ in range(n)]
            parents = [[] for _ in range(n)]
            for u, v in edges:
                graph.add_edge(u, v)
                children[u].append(v)
                parents[v].append(u)
            for terminal in ({}, {0: 1}, {1: 0}, {0: -1, 2: 1}):
                values = [terminal.get(v, 0 if children[v] else -1) for v in range(n)]
                distances = [0 if x else -1 for x in values]
                for t in range(1, n + 1):
                    old = values[:]
                    for v in range(n):
                        if v not in terminal and not values[v]:
                            values[v] = max(-old[w] for w in children[v])
                            if values[v]:
                                distances[v] = t
                expected = [
                    next((w for w in children[v] if v not in terminal and values[v] == -values[w]
                          and (not values[v] or distances[w] + 1 == distances[v])), -1)
                    for v in range(n)
                ]
                result = retrograde_analysis(graph, terminal=terminal)
                self.assertEqual(result, (values, distances, expected))
                self.assertEqual(result, retrograde_analysis(CSRGraph.from_graph(graph), terminal=terminal))
                solver = RetrogradeSolver(n, children.__getitem__, parents.__getitem__, terminal.get)
                table = solver.solve()
                table.validate(terminal.get)
                for v in range(n):
                    self.assertEqual(table.probe(v), (values[v], distances[v]))
                    self.assertEqual(table.best_move(v), None if expected[v] < 0 else expected[v])

    def test_reachable_duplicates_and_terminals(self):
        children = [[1, 1, 2], [3], [2], [4], [0], [1]]
        parents = [[4], [0, 5], [2, 0], [1, 1], [3], []]
        terminal = {3: -1}
        solver = RetrogradeSolver(6, children.__getitem__, parents.__getitem__, terminal.get)
        self.assertEqual(solver.enumerate(0), 4)
        table = solver.solve()
        self.assertIsNone(table.probe(4))
        self.assertIsNone(table.probe(5))
        self.assertEqual(table.best_moves(3), [])
        self.assertEqual(table.evaluate_moves(0), [(1, (-1, 2)), (1, (-1, 2)), (2, (0, -1))])
        self.assertEqual(table.principal_variation(0), [0, 2, 2])
        table.validate(terminal.get)
        self.assertEqual(solver.enumerate(2), 1)
        with self.assertRaises(RuntimeError):
            solver.save('unused')
        self.assertIsNone(solver.solve().probe(0))
        self.assertEqual(table.probe(0), (0, -1))
        with self.assertRaises(KeyError):
            table.best_move(4)

    def test_wide_entries_and_files(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / 'game.tb'
            for n, terminal in [(0, {}), (1, {0: 0}), (4, {}), (5, {0: 1}), (400, {}), (400, {0: 1})]:
                def children(i):
                    return (i - 1,) if i else ()

                solver = RetrogradeSolver(n, children, lambda i: (i + 1,) if i + 1 < n else (), terminal.get)
                if n:
                    self.assertEqual(solver.enumerate(n - 1), n)
                table = solver.solve()
                solver.save(file)
                with Tablebase.load(file, children) as loaded:
                    self.assertEqual(len(loaded), n)
                    loaded.validate(terminal.get)
                    for v in range(n):
                        self.assertEqual(table.probe(v), loaded.probe(v))
                    if n > 1:
                        self.assertEqual(loaded.principal_variation(n - 1), list(reversed(range(n))))
                        self.assertEqual(loaded.probe(n - 1).distance, n - 1)
                    loaded.save(file)
                with Tablebase.load(file) as loaded:
                    if n > 1:
                        with self.assertRaises(ValueError):
                            loaded.best_move(1)
                raw = file.read_bytes()
                for damaged in (b'', raw[:-1], b'!' + raw[1:], raw + b'!'):
                    file.write_bytes(damaged)
                    with self.assertRaises(ValueError):
                        Tablebase.load(file)

    def test_high_degree_and_terminal_wins(self):
        solver = RetrogradeSolver(301, lambda i: range(1, 301) if i == 0 else (),
                                  lambda i: (0,) if i else (), lambda i: 1 if i else None)
        self.assertEqual(solver.enumerate(0), 301)
        table = solver.solve()
        self.assertEqual(table.probe(0), Evaluation(-1, 1))
        self.assertEqual(len(table.best_moves(0)), 300)
        self.assertEqual(table.best_move(1), None)

    def test_errors_and_inconsistent_generators(self):
        with self.assertRaises(ValueError):
            retrograde_analysis(Graph(1))
        with self.assertRaises(IndexError):
            retrograde_analysis(Graph(1, True), terminal={-1: 0})
        with self.assertRaises(ValueError):
            retrograde_analysis(Graph(1, True), terminal={0: 2})
        with self.assertRaises(ValueError):
            RetrogradeSolver(-1, range, range)
        with self.assertRaises(ValueError):
            RetrogradeSolver(1, range, range, lambda _: 5).solve()
        with self.assertRaises(IndexError):
            RetrogradeSolver(1, lambda i: [-1], range).solve()
        with self.assertRaises(IndexError):
            RetrogradeSolver(1, range, lambda i: [1]).solve()
        wrong = RetrogradeSolver(2, range, lambda i: ()).solve()
        with self.assertRaises(ValueError):
            wrong.validate()
        with self.assertRaises(IndexError):
            wrong.probe(-1)

    def test_grundy_and_winning_moves(self):
        rng = random.Random(31)
        for n in range(1, 9):
            g = Graph(n, is_directed=True)
            for u in range(n):
                for v in range(u):
                    for _ in range(rng.randrange(3)):
                        g.add_edge(u, v)
            values = grundy_numbers(g)
            for i in range(n):
                targets = {values[v] for v, _ in g.graph[i]}
                self.assertEqual(values[i], min(set(range(n)) - targets))
            for graph in (g, CSRGraph.from_graph(g)):
                self.assertEqual(grundy_numbers(graph), values)
                for piles in itertools.product(range(n), repeat=3):
                    xor = values[piles[0]] ^ values[piles[1]] ^ values[piles[2]]
                    move = winning_move(graph, values, piles)
                    if not xor:
                        self.assertIsNone(move)
                    else:
                        i, w = move
                        self.assertIn((piles[i], w), graph.edges)
                        self.assertEqual(xor ^ values[piles[i]] ^ values[w], 0)
        self.assertEqual(grundy_numbers(Graph(0, True)), [])
        for bad in (Graph(0), CSRGraph(1, [(0, 0)], True)):
            with self.assertRaises(ValueError):
                grundy_numbers(bad)
        with self.assertRaises(IndexError):
            winning_move(g, values, [-1])
        with self.assertRaises(ValueError):
            winning_move(g, [], [])
        with self.assertRaises(ValueError):
            winning_move(Graph(1, True), [1], [0])
