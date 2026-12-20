"""Deterministic checks for time budgets and reversible search."""

from dataclasses import dataclass
import math
from random import Random
import unittest

from cplib.heuristic import (
    Annealer, AnnealingSchedule, BeamSearch, HillClimbing, Neighborhood, SimulatedAnnealing,
    SplitMix64, TimeManager, Trace, XorShift, XorShift32, ZobristHash,
)


@dataclass
class Push:
    value: float

    def apply(self, state: list[float]) -> None:
        state.append(self.value)

    def revert(self, state: list[float]) -> None:
        state.pop()

    def score_delta(self) -> float:
        return self.value


class FixedRandom(Random):
    def random(self) -> float:
        return 0.5


class BudgetTest(unittest.TestCase):
    def test_progress(self) -> None:
        now = [2.0]
        timer = TimeManager(2, start_time=3, clock=lambda: now[0])
        empty = TimeManager(0, start_time=3, clock=timer.clock)
        unlimited = TimeManager(math.inf, start_time=3, clock=timer.clock)
        for t, expected in ((2, 0), (3, 0), (3.5, .25), (5, 1), (8, 1)):
            now[0] = t
            self.assertEqual(timer.progress(), expected)
            self.assertEqual(timer.remaining_ratio(), 1 - expected)
            self.assertEqual(empty.progress(), float(t >= 3))
            self.assertEqual(unlimited.progress(), 0)
        timer.reset()
        self.assertEqual(timer.remaining(), 2)
        now[0] = math.nan
        with self.assertRaises(ValueError):
            timer.reset()
        self.assertEqual(timer.start_time, 8)

    def test_phase_cap_and_clock_reads(self) -> None:
        clock = iter([0., 1., 4., 5., 7.]).__next__
        timer = TimeManager(5, clock=clock)
        first = timer.subtimer(2)
        second = timer.subtimer(3)
        self.assertEqual((first.start_time, first.timeout_seconds), (1, 2))
        self.assertEqual((second.start_time, second.timeout_seconds), (4, 1))
        self.assertTrue(second.is_timeout())
        self.assertEqual(timer.subtimer(math.inf).timeout_seconds, 0)
        timer = TimeManager(math.inf, clock=lambda: 42)
        self.assertEqual(timer.subtimer(3).remaining(), 3)
        for seconds in (-1, math.nan):
            with self.assertRaises(ValueError):
                timer.subtimer(seconds)


class AnnealingTest(unittest.TestCase):
    def test_accept_signed_delta_and_rng(self) -> None:
        for maximize in (True, False):
            rng = SplitMix64(3)
            annealer = Annealer(10, .01, maximize=maximize, rng=rng)
            direction = 1 if maximize else -1
            self.assertTrue(annealer.accept(0, .5))
            self.assertTrue(annealer.accept(direction, 1))
            self.assertEqual(rng.next_uint64(), SplitMix64(3).next_uint64())
            self.assertTrue(annealer.accept(-direction, 0))
            self.assertFalse(annealer.accept(-direction, 1))
            for delta in (math.inf, -math.inf, math.nan):
                with self.assertRaises(ValueError):
                    annealer.accept(delta, .5)
            with self.assertRaises(ValueError):
                annealer.accept(1, math.nan)

    def test_exact_rollback(self) -> None:
        current = Neighborhood([1.0], 1.0)
        for score in (1., 0., -1.):
            current.score = score
            move = Push(1e16)
            self.assertEqual(current.apply_delta(move), 1e16)
            self.assertEqual(current.revert(move, previous_score=score), score)
            self.assertEqual(current.state, [1.])
        current.score = 1.
        annealer = Annealer(1, 1, rng=FixedRandom())
        result = annealer.run_moves(current, lambda s, r: Push(-1e16), 10, copy_state=list.copy)
        self.assertEqual((result.current_score, result.accepted_moves), (1, 0))
        self.assertEqual(current.state, [1.])
        for delta in (math.inf, -math.inf, math.nan, 1e308):
            current.score = 1e308
            with self.assertRaises(ValueError):
                annealer.run_moves(current, lambda s, r: Push(delta), 1, copy_state=list.copy)
            self.assertEqual((current.score, current.state), (1e308, [1.]))

    def test_incremental_matches_full_evaluation(self) -> None:
        for maximize in (False, True):
            for seed in range(10):
                full = SimulatedAnnealing(
                    evaluate=sum,
                    generate_neighbor=lambda s, r: s + [r.randint(-8, 8)],
                    schedule=AnnealingSchedule(10, .1),
                    maximize=maximize, rng=SplitMix64(seed),
                ).run([2], 200)
                current = Neighborhood([2], 2)
                snapshots = []

                def snapshot(state):
                    snapshots.append(state.copy())
                    return snapshots[-1]

                incremental = Annealer(10, .1, maximize=maximize, rng=SplitMix64(seed)).run_moves(
                    current, lambda s, r: Push(r.randint(-8, 8)), 200, copy_state=snapshot,
                )
                self.assertEqual(full, incremental)
                self.assertIs(incremental.current_state, current.state)
                self.assertIsNot(incremental.best_state, current.state)
                self.assertEqual(snapshots[0], [2])
                for a, b in zip(snapshots, snapshots[1:]):
                    self.assertTrue(sum(a) < sum(b) if maximize else sum(a) > sum(b))

    def test_time_and_iteration_limits(self) -> None:
        # Lose one point per proposal. T = 10, 1 and .1 give accept, reject, reject.
        for incremental in (True, False):
            for times, cap, batch, attempts, accepted in (
                ([4], None, 1, 0, 0),
                ([0, 2, 4], None, 3, 6, 3),
                ([0, 2], 5, 3, 5, 3),
                ([2, 4], None, 1, 1, 0),
                ([0], 1, 5, 1, 1),
            ):
                clock = iter(times)
                timer = TimeManager(4, start_time=0, clock=clock.__next__)
                if incremental:
                    result = Annealer(10, .1, rng=FixedRandom()).run_moves(
                        Neighborhood([0.], 0.), lambda s, r: Push(-1.), cap,
                        copy_state=list.copy, timer=timer, check_interval=batch,
                    )
                else:
                    solver = SimulatedAnnealing(
                        sum, lambda s, r: s + [-1.], AnnealingSchedule(10, .1), rng=FixedRandom(),
                    )
                    result = solver.run([0.], cap, timer=timer, check_interval=batch)
                self.assertEqual(list(clock), [])
                self.assertEqual((result.iterations, result.accepted_moves), (attempts, accepted))
                self.assertEqual((result.best_score, result.current_score), (0, -accepted))
                self.assertEqual(result.best_state, [0.])

    def test_invalid_budget(self) -> None:
        solver = SimulatedAnnealing(float, lambda s, r: s + 1, AnnealingSchedule(2, 1))
        unlimited = TimeManager(math.inf)
        for opts in ({}, dict(timer=unlimited), dict(iterations=0), dict(iterations=2, check_interval=0)):
            with self.assertRaises(ValueError):
                solver.run(0, **opts)
            with self.assertRaises(ValueError):
                Annealer(2, 1).run_moves(Neighborhood([], 0), lambda s, r: Push(1), copy_state=list.copy, **opts)
        self.assertEqual(solver.run(0, 5, timer=unlimited).iterations, 5)


    def test_hill_climbing(self) -> None:
        for ties in (True, False):
            for maximize in (True, False):
                solver = HillClimbing(maximize=maximize, accept_equal=ties)
                steps = iter([1, -2, 0, 3, -1])
                result = solver.run_moves(
                    Neighborhood([0], 0), lambda s, r: Push(next(steps)), 5, copy_state=list.copy,
                )
                self.assertEqual(result.best_score, 4 if maximize else -3)
                self.assertEqual(result.accepted_moves, 2 + ties)
                self.assertEqual(result.current_score, sum(result.current_state))
                self.assertEqual(result.current_score, result.best_score)
                with self.assertRaises(ValueError):
                    solver.accept(math.nan)


class BeamTest(unittest.TestCase):
    def test_trace_and_result_selection(self) -> None:
        root = Trace(1)
        sibling = Trace(9, root)
        tail = root
        for i in range(2, 3001):
            tail = Trace(i, tail)
        self.assertEqual(tail.depth, 3000)
        self.assertEqual(tail.to_list(), list(range(1, 3001)))
        self.assertEqual(sibling.to_list(), [1, 9])

        solver = BeamSearch(lambda s: (s + 'A', s + 'B') if len(s) < 2 else (), len, 2, maximize=False)
        default = solver.search([''], 4)
        self.assertEqual((default.best_state, default.best_depth, default.depth_reached), ('', 0, 2))
        self.assertFalse(default.goal_found)
        self.assertEqual(default.frontier, ())
        last = solver.search([''], 4, return_last=True, keep_frontier=True)
        self.assertEqual((last.best_state, last.best_depth, last.depth_reached), ('AA', 2, 2))
        self.assertEqual(last.frontier, ((2, 'AA'), (2, 'AB')))
        goal = solver.search([''], 4, lambda s: s == 'BB', keep_frontier=True)
        self.assertTrue(goal.goal_found)
        self.assertEqual((goal.best_state, goal.best_depth), ('BB', 2))
        self.assertEqual(goal.frontier, last.frontier)

    def test_dedup_winning_order(self) -> None:
        for maximize in (True, False):
            sign = 1 if maximize else -1
            states = [(k, v) for k, v in zip('abaac', (1, 2, 2, 2, 3))]
            for initial in (True, False):
                solver = BeamSearch(
                    lambda x: iter(states), lambda x: sign*x[1], 3, maximize,
                    state_key=lambda x: x[0], dedup='best',
                )
                result = solver.search(
                    states if initial else [('root', 0)], 2,
                    is_goal=lambda x: x[0] in 'ab', keep_frontier=True,
                )
                self.assertEqual(result.nodes_expanded, len(states) + int(not initial))
                self.assertTrue(result.goal_found)
                self.assertEqual(result.best_depth, int(not initial))
                self.assertEqual(result.best_state, ('b', 2))
                self.assertEqual([s for _, s in result.frontier], [('c', 3), ('b', 2), ('a', 2)])
                self.assertIs(result.frontier[-1][1], states[2])
        with self.assertRaises(ValueError):
            BeamSearch(lambda s: (), float, 1, dedup='other')

    def test_layer_deadlines(self) -> None:
        timer = TimeManager(2, start_time=0, clock=iter([1., 2.]).__next__)
        solver = BeamSearch(lambda x: (x+1, x+2), float, 2)
        result = solver.search([0], 4, timer=timer)
        self.assertEqual((result.best_state, result.depth_reached, result.nodes_expanded), (2, 1, 3))
        result = solver.search([5, 2, 3], 4, timer=TimeManager(0), keep_frontier=True)
        self.assertEqual(result.depth_reached, 0)
        self.assertEqual(result.frontier, ((5, 5), (3, 3)))


class SamplingTest(unittest.TestCase):
    def test_pairs_and_probabilities(self) -> None:
        for cls in (SplitMix64, XorShift, XorShift32):
            rng = cls(42)
            for n in range(2, 50):
                for _ in range(30):
                    i, j = rng.sample_pair(n)
                    self.assertTrue(0 <= i < n and 0 <= j < n and i != j)
            self.assertEqual({rng.sample_pair(2) for _ in range(50)}, {(0, 1), (1, 0)})
            self.assertTrue(rng.bernoulli(1))
            self.assertFalse(rng.bernoulli(0))
            for p in (-1, 1.5, math.nan):
                with self.assertRaises(ValueError):
                    rng.bernoulli(p)
            with self.assertRaises(ValueError):
                rng.sample_pair(1)

    def test_zobrist_updates(self) -> None:
        rng = Random(2026)
        table = ZobristHash(20, 5, seed=7)
        board = [rng.randrange(5) for _ in range(20)]
        h = table.hash(board)
        self.assertEqual(h, ZobristHash(20, 5, seed=7).hash(board))
        for _ in range(500):
            i = rng.randrange(20)
            old, new = board[i], rng.randrange(5)
            board[i] = new
            updated = table.update(h, i, old, new)
            self.assertEqual(updated, table.hash(board))
            self.assertEqual(h, table.update(updated, i, new, old))
            h = updated
        self.assertEqual(ZobristHash(0, 1).hash([]), 0)
        for i in (-1, 20):
            with self.assertRaises(IndexError):
                table.update(h, i, 0, 1)
        for values in ([], [-1]*20, [5]*20):
            with self.assertRaises(ValueError):
                table.hash(values)
        for old, new in ((0, -1), (5, 1)):
            with self.assertRaises(ValueError):
                table.update(h, 0, old, new)
        for n, v in ((-1, 3), (1, 0)):
            with self.assertRaises(ValueError):
                ZobristHash(n, v)


if __name__ == '__main__':
    unittest.main()
