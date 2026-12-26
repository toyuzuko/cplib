"""Check tree decompositions, variable elimination and frontier DP against enumeration."""

from itertools import combinations, product
from math import prod
from operator import add
from random import Random
import unittest

from cplib.graph import (
    FrontierConnectivity, Graph, TreeDecomposition, connected_grid_dp, tree_decomposition,
)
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


class FrontierConnectivityTest(unittest.TestCase):
    def test_partitions_and_slot_reuse(self) -> None:
        f = FrontierConnectivity(5)
        a = f.state([9, 1, 9, 0, 5])
        self.assertEqual(a, f.state([2, 6, 2, 0, 10**50]))
        self.assertEqual(f.labels(a), (1, 2, 1, 0, 3))
        b = f.merge(a, 1, 2)
        self.assertEqual(b, f.merge(a, 0, 1))
        self.assertEqual(b, f.merge(b, 2, 0))
        self.assertEqual(f.labels(b), (1, 1, 1, 0, 2))
        self.assertEqual(f.forget(a, 3), (a, False))
        c, closed = f.forget(a, 0)
        self.assertFalse(closed)
        self.assertEqual(f.labels(c), (0, 1, 2, 0, 3))
        d, closed = f.forget(c, 2)
        self.assertTrue(closed)
        self.assertEqual(f.labels(d), (0, 1, 0, 0, 2))
        self.assertEqual(f.labels(f.introduce(d, 0)), (1, 2, 0, 0, 3))
        self.assertEqual(f.labels(a), (1, 2, 1, 0, 3))

    def test_grid_steps(self) -> None:
        f = FrontierConnectivity(4)
        state = f.state([0, 1, 2, 2])
        # The previous row's rightmost cell is not a left neighbor.
        for _ in range(2):
            first, closed = f.grid_step(state, 0, True)
            self.assertFalse(closed)
            self.assertEqual(f.labels(first), (1, 2, 3, 3))
            joined, closed = f.grid_step(first, 1, True)
            self.assertFalse(closed)
            self.assertEqual(f.labels(joined), (1, 1, 2, 2))
            self.assertEqual(f.grid_step(state, 1, False), (f.state([0, 0, 1, 1]), True))
            self.assertEqual(f.grid_step(state, 2, False), (f.state([0, 1, 0, 2]), False))

    def test_invalid_operations(self) -> None:
        with self.assertRaises(ValueError):
            FrontierConnectivity(-1)
        empty = FrontierConnectivity(0)
        self.assertEqual(empty.state([]), empty.empty)
        with self.assertRaises(IndexError):
            empty.grid_step(empty.empty, 0, True)
        f = FrontierConnectivity(2)
        one = f.introduce(f.empty, 0)
        with self.assertRaises(ValueError):
            f.introduce(one, 0)
        with self.assertRaises(ValueError):
            f.merge(one, 0, 1)
        for labels in ([1], [0, 0, 0], [-1, 0]):
            with self.assertRaises(ValueError):
                f.state(labels)
        for bad in (-1, 2):
            with self.assertRaises(IndexError):
                f.labels(bad)
            with self.assertRaises(IndexError):
                f.forget(one, bad)
            with self.assertRaises(IndexError):
                f.merge(one, bad, 0)
            with self.assertRaises(IndexError):
                f.grid_step(bad, 0, True)

    def test_edge_choices_on_a_cycle(self) -> None:
        # Keep the start vertex while advancing through a cycle, using
        # three live slots. Reject cycles and premature disconnections.
        f = FrontierConnectivity(3)
        start = f.introduce(f.empty, 0)
        dp = {start: 1}
        last = 0
        for i in range(1, 12):
            slot = 1 + i % 2
            nxt: dict[int, int] = {}
            for state, ways in dp.items():
                s = f.introduce(state, slot)
                for candidate in (s, f.merge(s, last, slot)):
                    if last:
                        candidate, closed = f.forget(candidate, last)
                        if closed:
                            continue
                    nxt[candidate] = nxt.get(candidate, 0) + ways
            dp = nxt
            last = slot
        # For a spanning tree the closing edge is forced exactly when
        # the two remaining vertices are disconnected.
        self.assertEqual(sum(dp.values()), 12)


class ConnectedGridDPTest(unittest.TestCase):
    @staticmethod
    def connected_masks(h: int, w: int) -> list[int]:
        # Independent oracle using a flood fill on every nonempty mask.
        connected: list[int] = []
        for mask in range(1, 1 << (h * w)):
            queue = [(mask & -mask).bit_length() - 1]
            seen = 1 << queue[0]
            for v in queue:
                y, x = divmod(v, w)
                for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                    if 0 <= ny < h and 0 <= nx < w:
                        bit = 1 << (ny * w + nx)
                        if mask & bit and not seen & bit:
                            seen |= bit
                            queue.append(ny * w + nx)
            if seen == mask:
                connected.append(mask)
        return connected

    def test_every_abc296_board_up_to_three_by_three(self) -> None:
        def paint(cost: int, black: bool, take: bool) -> int | None:
            if black:
                return cost if take else None
            return cost + int(take)

        for h in range(1, 4):
            for w in range(1, 4):
                masks = self.connected_masks(h, w)
                for required in range(1, 1 << (h * w)):
                    grid = [[bool(required & (1 << (i * w + j))) for j in range(w)] for i in range(h)]
                    expected = min((s ^ required).bit_count() for s in masks if s & required == required)
                    self.assertEqual(connected_grid_dp(grid, 0, paint, min), expected, (h, w, required))

    def test_count_weighted_and_forbidden(self) -> None:
        rng = Random(296)

        def count(ways: int, cell: int | None, take: bool) -> int | None:
            return None if take and cell is None else ways

        def score(value: int, cell: int | None, take: bool) -> int | None:
            if take:
                return None if cell is None else value + cell
            return value - 2

        for h, w in ((1, 6), (2, 3), (3, 2), (3, 3), (3, 4), (4, 3)):
            masks = self.connected_masks(h, w)
            for _ in range(20):
                cells = [rng.choice([None, -10, -1, 0, 1, 7]) for _ in range(h * w)]
                grid = [cells[i:i + w] for i in range(0, len(cells), w)]
                blocked = sum(1 << i for i, v in enumerate(cells) if v is None)
                scores = [sum((v or 0) if s >> i & 1 else -2 for i, v in enumerate(cells))
                          for s in masks if not blocked & s]
                self.assertEqual(connected_grid_dp(grid, 1, count, add), len(scores) or None)
                self.assertEqual(connected_grid_dp(grid, 0, score, min), min(scores, default=None))
                self.assertEqual(connected_grid_dp(grid, 0, score, max), max(scores, default=None))

    def test_closed_vs_unused_and_empty(self) -> None:
        def fixed(ways: int, cell: str, take: bool) -> int | None:
            return ways if (cell == '#') == take else None

        self.assertIsNone(connected_grid_dp(['#.#'], 1, fixed, add))
        self.assertIsNone(connected_grid_dp(['#.#', '...', '...'], 1, fixed, add))
        self.assertIsNone(connected_grid_dp(['...', '...', '#.#'], 1, fixed, add))
        self.assertIsNone(connected_grid_dp(['..'], 1, fixed, add))
        self.assertEqual(connected_grid_dp(['#..'], 1, fixed, add), 1)
        self.assertEqual(connected_grid_dp(['..#'], 1, fixed, add), 1)
        self.assertEqual(connected_grid_dp(['#'], 0, fixed, add), 0)
        self.assertIsNone(connected_grid_dp([], 1, fixed, add))
        self.assertIsNone(connected_grid_dp(['', ''], 1, fixed, add))
        with self.assertRaises(ValueError):
            connected_grid_dp(['', 'x'], 1, fixed, add)
        with self.assertRaises(ValueError):
            connected_grid_dp(['#'], None, lambda x, c, take: x, lambda a, b: a)

    def test_long_row_uses_short_dimension(self) -> None:
        self.assertEqual(connected_grid_dp(['.' * 500], 1, lambda ways, c, take: ways, add), 500 * 501 // 2)

    def test_minimum_and_number_of_optima(self) -> None:
        def step(dp: tuple[int, int], cell: str, take: bool) -> tuple[int, int] | None:
            cost, ways = dp
            if cell == '#':
                return dp if take else None
            return cost + int(take), ways

        def best(a: tuple[int, int], b: tuple[int, int]) -> tuple[int, int]:
            if a[0] == b[0]:
                return a[0], a[1] + b[1]
            return min(a, b)

        # Each shortest path between opposite corners gives one optimal set.
        self.assertEqual(connected_grid_dp(['#..', '...', '..#'], (0, 1), step, best), (3, 6))
