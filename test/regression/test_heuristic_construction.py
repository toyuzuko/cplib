"""Construction searches, including checks against copy-based and exhaustive search."""

from dataclasses import dataclass
from itertools import product
import math
from random import Random
import unittest

from cplib.heuristic import (
    AdaptiveBeamWidth, BeamSearch, ChokudaiSearch, IncrementalBeamSearch,
    Neighborhood, TimeManager,
)


class BeamPolicyTest(unittest.TestCase):
    def test_width_per_depth(self):
        depths, expanded = [], []

        def width(depth):
            depths.append(depth)
            return [2, 1, 3][depth]

        def children(x):
            expanded.append(x)
            return range(x, x + 4)

        result = BeamSearch(children, float, width).search([2, 1, 3], 2, keep_frontier=True)
        self.assertEqual(depths, [0, 1, 2])
        self.assertEqual(expanded, [3, 2, 6])
        self.assertEqual(result.frontier, ((9, 9), (8, 8), (7, 7)))
        with self.assertRaises(ValueError):
            BeamSearch(children, float, lambda d: 1 - d).search([1], 2)

    def test_measured_width_and_reserve(self):
        policy = AdaptiveBeamWidth(6, reserve=1)
        parents = []

        def expand(path):
            parents.append(len(path))
            return [path + (i,) for i in range(6)]

        solver = BeamSearch(expand, sum, policy)
        for _ in range(2):
            parents.clear()
            timer = TimeManager(9, start_time=0, clock=iter([0., 2., 2.5]).__next__)
            result = solver.search([()], 3, timer=timer)
            self.assertEqual(parents, [0, 1] + [2] * 6)
            self.assertEqual(result.nodes_expanded, 49)
        timer = TimeManager(9, start_time=0, clock=lambda: 8)
        self.assertEqual(solver.search([()], 1, timer=timer).depth_reached, 0)
        self.assertEqual(AdaptiveBeamWidth(6, 2).estimate(1, 10, 1), 2)
        for timer in (None, TimeManager(math.inf)):
            with self.assertRaises(ValueError):
                solver.search([()], 1, timer=timer)
        for args in ((0,), (2, 3), (2, 0), (3, 1, -1), (3, 1, math.nan)):
            with self.assertRaises(ValueError):
                AdaptiveBeamWidth(*args)

    def test_group_cap_matches_stable_sort_after_dedup(self):
        rng = Random(85)
        for maximize, limit in product((True, False), (1, 2, 10)):
            for _ in range(20):
                states = [dict(score=rng.randrange(4), key=rng.randrange(18), group=rng.randrange(5), i=i)
                          for i in range(40)]
                solver = BeamSearch(lambda s: (), lambda s: s['score'], 8, maximize,
                                    lambda s: s['key'], dedup='best',
                                    group_key=lambda s: s['group'], group_limit=limit)
                result = solver.search(states, 0, keep_frontier=True)
                seen, expected = set(), []
                for state in sorted(states, key=lambda s: s['score'], reverse=maximize):
                    if state['key'] in seen:
                        continue
                    seen.add(state['key'])
                    if sum(t['group'] == state['group'] for t in expected) < limit:
                        expected.append(state)
                self.assertEqual([s for _, s in result.frontier], expected[:8])

    def test_goal_before_quota(self):
        solver = BeamSearch(lambda x: [1, 2, 3], float, 3, group_key=lambda x: 0)
        result = solver.search([0], 2, lambda x: x == 1, keep_frontier=True)
        self.assertEqual(result.best_state, 1)
        self.assertEqual(result.frontier, ((3, 3),))
        with self.assertRaises(ValueError):
            BeamSearch(lambda x: (), float, 1, group_limit=0)


@dataclass
class Step:
    value: int
    delta: float = math.nan

    def apply(self, state):
        self.delta = self.value * state[-1]
        state.append(self.value)

    def revert(self, state):
        value = state.pop()
        assert value == self.value

    def score_delta(self):
        return self.delta


class IncrementalTest(unittest.TestCase):
    def test_matches_copy_and_replay(self):
        rng = Random(239)
        for maximize, last, keyed, grouped, goal in product((True, False), repeat=5):
            values = [rng.sample(range(-3, 4), 4) for _ in range(6)]
            options = dict(beam_width=lambda d: 1 + d % 4, maximize=maximize,
                           state_key=(lambda s: s[-1]) if keyed else None, dedup='best',
                           group_key=(lambda s: s[-1] % 2) if grouped else None, group_limit=2)
            search = dict(max_depth=6, return_last=last,
                          is_goal=(lambda s: len(s) >= 4 and s[-1] < 0) if goal else None)
            copy = BeamSearch(lambda s: (s + (v,) for v in values[len(s) - 1]),
                              lambda s: 7 + sum(a * b for a, b in zip(s, s[1:])), **options)
            expected = copy.search([(2,)], **search)
            solver = IncrementalBeamSearch(lambda s: (Step(v) for v in values[len(s) - 1]), **options)
            current = Neighborhood([2], 7)
            actual = solver.search(current, **search)
            self.assertEqual(current, Neighborhood([2], 7))
            for field in ('best_score', 'best_depth', 'depth_reached', 'nodes_expanded', 'goal_found'):
                self.assertEqual(getattr(actual, field), getattr(expected, field))
            for move in actual.moves:
                current.apply(move)
            self.assertEqual(tuple(current.state), expected.best_state)
            self.assertEqual(current.score, expected.best_score)

    def test_deep_preview_and_common_prefix(self):
        calls = []

        class Counted(Step):
            def apply(self, state):
                calls.append(len(state))
                super().apply(state)

        solver = IncrementalBeamSearch(lambda s: (Counted(1, 1), Counted(0, 0)), 1, precomputed_delta=True)
        current = Neighborhood([1], 0)
        result = solver.search(current, 2000)
        self.assertEqual(calls, list(range(1, 2000)))
        self.assertEqual((result.best_score, result.best_depth, result.nodes_expanded), (2000, 2000, 4001))
        self.assertEqual(current, Neighborhood([1], 0))

        calls.clear()
        solver = IncrementalBeamSearch(
            lambda s: [Counted(v, v * s[-1]) for v in ((2,) if len(s) == 1 else (3, 4))],
            2, precomputed_delta=True,
        )
        result = solver.search(current, 3)
        # The siblings [1, 2, 4] and [1, 2, 3] share the first move.
        self.assertEqual(calls, [1, 2, 2])
        self.assertEqual(result.best_score, 26)
        self.assertEqual(current, Neighborhood([1], 0))

    def test_preview_with_goal_or_key_uses_child_board(self):
        current = Neighborhood([1], 0)
        for key in (None, tuple):
            solver = IncrementalBeamSearch(lambda s: [Step(2), Step(3)], 1, state_key=key,
                                           precomputed_delta=True)
            result = solver.search(current, 4, lambda s: s[-1] == 2)
            self.assertTrue(result.goal_found)
            self.assertEqual((result.best_depth, result.best_score), (1, 2))
            if key:
                self.assertEqual(solver.search(current, 2).best_score, 12)
            self.assertEqual(current, Neighborhood([1], 0))

    def test_restore_on_failure(self):
        class BadDelta(Step):
            def score_delta(self):
                return math.nan

        def fail(s):
            if len(s) == 4:
                raise RuntimeError
            return tuple(s)

        def expand(s):
            if where == 'expand':
                fail(s)
            if where == 'delta' and len(s) == 3:
                return [BadDelta(2)]
            return [Step(2)]

        current = Neighborhood([1], 1)
        for where in ('expand', 'key', 'goal', 'delta'):
            solver = IncrementalBeamSearch(expand, 1, state_key=fail if where == 'key' else None)
            with self.assertRaises(ValueError if where == 'delta' else RuntimeError):
                solver.search(current, 5, (lambda s: not fail(s)) if where == 'goal' else None)
            self.assertEqual(current, Neighborhood([1], 1))

    def test_empty_path_dead_end_and_deadline(self):
        current = Neighborhood([1], 7)
        solver = IncrementalBeamSearch(lambda s: [Step(1)] if len(s) < 5 else [], 1)
        self.assertEqual(solver.search(current, 0).moves, ())
        self.assertTrue(solver.search(current, 8, lambda s: True).goal_found)
        self.assertEqual(solver.search(current, 8).best_depth, 4)
        timer = TimeManager(1, start_time=0, clock=iter([0., .5, 1.]).__next__)
        self.assertEqual(solver.search(current, 8, timer=timer).best_depth, 2)
        self.assertEqual(current, Neighborhood([1], 7))


class ChokudaiTest(unittest.TestCase):
    def test_revisit_and_queue_limit(self):
        children = {0: [4, 3, 2, 1], 4: [5], 3: [9], 2: [10], 1: [11]}
        for limit, passes, expected in ((None, 1, 5), (None, 2, 9), (2, 10, 9), (1, 4, 5)):
            search = ChokudaiSearch(children.get, float, queue_limit=limit)
            self.assertEqual(search.search([0], 2, passes=passes).best_state, expected)

    def test_terminal_goals_and_first_seen_per_depth(self):
        children = {0: [2, 1], 2: [5, 2], 1: [5, 3], 3: [6]}
        solver = ChokudaiSearch(children.get, float, state_key=int)
        result = solver.search([0, 0], 3, lambda x: x >= 5, passes=10)
        self.assertTrue(result.goal_found)
        self.assertEqual((result.best_state, result.best_depth, result.nodes_expanded), (6, 3, 9))

    def test_exhaustive_and_minimize(self):
        rng = Random(900)
        for maximize, last in product((True, False), repeat=2):
            scores = {path: rng.randrange(-1000, 1000) for d in range(5) for path in product(range(3), repeat=d)}
            solver = ChokudaiSearch(lambda s: (s + (i,) for i in range(3)), scores.get, 2, maximize)
            timer = TimeManager(1, clock=lambda: 0)
            result = solver.search([()], 4, return_last=last, timer=timer)
            self.assertEqual(result.nodes_expanded, len(scores))
            self.assertEqual(result.best_score, (max if maximize else min)(
                v for s, v in scores.items() if not last or len(s) == 4))

    def test_ties_and_deadline_per_parent(self):
        solver = ChokudaiSearch(lambda s: [s + [1], s + [2]], lambda s: 0, 2)
        timer = TimeManager(1, start_time=0, clock=iter([0., 0., 1.]).__next__)
        result = solver.search([[]], 4, timer=timer)
        self.assertEqual((result.nodes_expanded, result.best_state, result.depth_reached), (5, [1, 1], 2))
        self.assertEqual(solver.search([[0], [1]], 0, passes=1).best_state, [0])

    def test_invalid(self):
        solver = ChokudaiSearch(lambda x: (), float)
        for options in ({}, dict(passes=0), dict(timer=TimeManager(math.inf))):
            with self.assertRaises(ValueError):
                solver.search([0], 2, **options)
        for states, depth in (([], 1), ([math.nan], 1), ([0], -1)):
            with self.assertRaises(ValueError):
                solver.search(states, depth, passes=1)
        for options in (dict(beam_width=0), dict(queue_limit=0)):
            with self.assertRaises(ValueError):
                ChokudaiSearch(lambda x: (), float, **options)


if __name__ == '__main__':
    unittest.main()
