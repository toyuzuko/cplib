from collections import Counter
import random
import unittest

from cplib.algorithm import (
    AlphaBetaSearch, GameSearchResult, ProofNumberSearch, ProofResult,
    grundy_number, minimax, negamax,
)
from cplib.graph import CSRGraph, grundy_numbers


class GameSearchTest(unittest.TestCase):
    def test_takeaway(self):
        def moves(state):
            n, turn = state
            for k in (1, 2):
                if k <= n:
                    yield k, (n - k, not turn)

        def terminal(state):
            n, turn = state
            return (1 if turn else -1) if n == 0 else None

        def prove(state):
            value = terminal(state)
            return value > 0 if value is not None else None

        def maximizing(state):
            return not state[1]

        proof = ProofNumberSearch(moves, prove, maximizing)
        for n in range(10):
            start = n, False
            self.assertEqual(minimax(start, moves, terminal, maximizing).value, 1 if n % 3 else -1)
            self.assertEqual(proof.solve(start), ProofResult(n % 3 != 0, n % 3 or None))
        self.assertEqual(proof.solve((0, True)), (True, None))
        self.assertEqual(proof.solve((1, True)), (False, None))

    def test_rewards_and_tie_order(self):
        values = [10, 80, 90, 30]

        def moves(state):
            l, r = state
            yield 'left', (l + 1, r), values[l]
            yield 'right', (l, r - 1), values[r - 1]

        def terminal(state):
            return 0 if state[0] == state[1] else None

        for enabled in (False, True):
            self.assertEqual(negamax((0, 4), moves, terminal, memoize=enabled), GameSearchResult(10, 'right'))
            self.assertEqual(negamax((1, 2), moves, terminal, memoize=enabled), (80, 'left'))
            self.assertEqual(minimax((0, 1), moves, terminal, lambda s: False, memoize=enabled), (10, 'left'))
        self.assertEqual(negamax((0, 0), moves, terminal), (0, None))

    def test_dags_against_bottom_up(self):
        rng = random.Random(781)
        for _ in range(150):
            n = rng.randrange(2, 17)
            edges = [rng.choices(range(i), k=rng.randrange(4)) if i else [] for i in range(n)]
            terms = [None if row else rng.randrange(-1000, 1001) for row in edges]
            maximizer = [rng.choice((True, False)) for _ in range(n)]

            def moves(i):
                return enumerate(edges[i])

            def truth(i):
                return terms[i] >= 0 if terms[i] is not None else None

            neg = []
            fixed = []
            boolean = []
            for i, row in enumerate(edges):
                if not row:
                    neg.append((terms[i], None))
                    fixed.append((terms[i], None))
                    boolean.append(truth(i))
                    continue
                candidates = [-neg[j][0] for j in row]
                neg.append((max(candidates), candidates.index(max(candidates))))
                candidates = [fixed[j][0] for j in row]
                choice = (max if maximizer[i] else min)(candidates)
                fixed.append((choice, candidates.index(choice)))
                boolean.append((any if maximizer[i] else all)(boolean[j] for j in row))

            solvers = [AlphaBetaSearch(moves, terms.__getitem__, use_transposition_table=enabled)
                       for enabled in (True, False)]
            proof = ProofNumberSearch(moves, truth, maximizer.__getitem__)
            graph = CSRGraph(n, [(i, j) for i, row in enumerate(edges) for j in row], True)
            grundy = grundy_numbers(graph)
            # Searching descendants as roots exercises reuse of one-sided bounds.
            for i in reversed(range(n)):
                for solver in solvers:
                    self.assertEqual(solver.solve(i), neg[i])
                self.assertEqual(negamax(i, moves, terms.__getitem__), neg[i])
                self.assertEqual(minimax(i, moves, terms.__getitem__, maximizer.__getitem__), fixed[i])
                self.assertEqual(grundy_number(i, edges.__getitem__), grundy[i])
                result = proof.solve(i)
                self.assertEqual(result.proven, boolean[i])
                if result.proven and maximizer[i] and edges[i]:
                    self.assertTrue(boolean[edges[i][result.move]])
                else:
                    self.assertIsNone(result.move)

    def test_bounds_and_cache(self):
        huge = 10**450
        edges = [[1, 2], [3], [4, 5], [], [], []]
        terminals = {3: 5, 4: 3, 5: -huge}
        solver = AlphaBetaSearch(lambda v: enumerate(edges[v]), terminals.get)
        self.assertEqual(solver.solve(0), (5, 0))
        self.assertEqual(solver.cutoffs, 1)
        self.assertEqual(solver.solve(2), (huge, 1))
        self.assertEqual(solver.solve(2), (huge, 1))
        self.assertEqual((solver.nodes, solver.cache_hits), (1, 1))
        solver.clear()
        self.assertEqual((solver.nodes, solver.cutoffs, solver.cache_hits), (0, 0, 0))
        terminals[5] = 6
        self.assertEqual(solver.solve(2), (-3, 0))

    def test_diamond_and_deep_chain(self):
        visits = Counter()

        def moves(i):
            visits[i] += 1
            return [(0, i - 1), (1, i - 1)]

        def terminal(i):
            return -1 if i == 0 else None

        self.assertEqual(negamax(5, moves, terminal), (1, 0))
        self.assertEqual(sum(visits.values()), 5)
        visits.clear()
        self.assertEqual(negamax(5, moves, terminal, memoize=False), (1, 0))
        self.assertEqual(sum(visits.values()), 31)

        def chain(i):
            return [(i, i - 1)]

        self.assertEqual(negamax(6000, chain, terminal), (-1, 6000))
        self.assertEqual(AlphaBetaSearch(chain, terminal).solve(6000), (-1, 6000))
        self.assertEqual(grundy_number(6000, lambda i: [i - 1] if i else []), 0)

    def test_invalid_states(self):
        with self.assertRaises(ValueError):
            grundy_number(1, lambda i: [i])
        for moves in (lambda i: [], lambda i: [(i, 1 - i)]):
            with self.assertRaises(ValueError):
                negamax(0, moves, lambda i: None)
            with self.assertRaises(ValueError):
                AlphaBetaSearch(moves, lambda i: None).solve(0)
            with self.assertRaises(ValueError):
                ProofNumberSearch(moves, lambda i: None, lambda i: bool(i)).solve(0)
