"""Neighborhood choice, counters and shared restart budgets."""

from dataclasses import dataclass
import math
from random import Random
import unittest

from cplib.heuristic import (
    Annealer, AnnealingResult, AnnealingSchedule, BeamSearch, HillClimbing, MoveStats,
    MultiStart, Neighborhood, NeighborhoodSelector, SearchStats,
    SimulatedAnnealing, SplitMix64, TimeManager, hybrid_search,
)


@dataclass
class Step:
    value: int

    def apply(self, state):
        state[0] += self.value

    def revert(self, state):
        state[0] -= self.value

    def score_delta(self):
        return self.value


class Draws(Random):
    def __init__(self, *values):
        self.values = iter(values)

    def random(self):
        return next(self.values)


def up(state, rng):
    return Step(1)


def down(state, rng):
    return Step(-2)


class SelectorTest(unittest.TestCase):
    def test_boundaries_and_disabled_moves(self):
        choices = NeighborhoodSelector({
            'off': (0, up), 'a': (1e308, up), 'b': (1e308, down), 'off2': (0, down),
        })
        rng = Draws(0, .499, .5, 1 - 2**-53)
        self.assertEqual([choices.propose([0], rng)[0] for _ in range(4)], ['a', 'a', 'b', 'b'])
        for bad in (0, -1, math.inf, math.nan):
            with self.assertRaises(ValueError):
                NeighborhoodSelector({'x': (bad, up)})
        with self.assertRaises(ValueError):
            NeighborhoodSelector({})
        with self.assertRaises(ValueError):
            NeighborhoodSelector({'x': (1, up)}, adapt_interval=-1)

    def test_adaptation_and_named_stats(self):
        choices = NeighborhoodSelector({'a': (1, up), 'b': (1, down)}, adapt_interval=2)
        stats = SearchStats()
        # On minimization only b improves. The third draw switches from a to b.
        solver = HillClimbing(maximize=False, rng=Draws(.1, .8, .4))
        result = solver.run_moves(Neighborhood([0], 0), choices, 3, copy_state=list.copy, stats=stats)
        self.assertEqual(result.best_state, [-4])
        self.assertEqual(stats.by_name['a'], MoveStats(attempts=1, worsening=1))
        self.assertEqual(stats.by_name['b'], MoveStats(2, 2, 2, 4, 0, 0, 2))
        self.assertEqual(stats.total, MoveStats(3, 2, 2, 4, 1, 0, 2))
        self.assertAlmostEqual(choices.probabilities['b'], 2/3)
        choices.observe('a', True)
        self.assertEqual(choices.probabilities, {'a': .5, 'b': .5})

    def test_counters_do_not_change_draws_or_schedule(self):
        for maximize in (False, True):
            stats = SearchStats()
            results = []
            for collect in (None, stats):
                rng = SplitMix64(0)
                selector = NeighborhoodSelector({'a': (3, up), 'b': (1, down)})
                result = Annealer(8, .02, maximize=maximize, rng=rng).run_moves(
                    Neighborhood([0], 0), selector, 100, copy_state=list.copy, stats=collect,
                )
                results.append((result, rng.next_uint64()))
                self.assertEqual(selector.probabilities, {'a': .75, 'b': .25})
            self.assertEqual(*results)
            self.assertEqual(stats.total.attempts, 100)
            self.assertEqual(stats.total.accepted, result.accepted_moves)
            self.assertEqual(sum(x.attempts for x in stats.by_name.values()), 100)

    def test_worse_ties_and_record_updates(self):
        stats = SearchStats()
        self.assertEqual(stats.total.worse_acceptance_rate, 0.)
        self.assertEqual(stats.total.acceptance_rate, 0.)
        # Recovering from -2 to -1 is an improvement but not a new best.
        for full in (True, False):
            proposals = iter([-2, 1, 0, -40, 2])
            rng = Draws(.01, .9)
            if full:
                SimulatedAnnealing(float, lambda s, r: s + next(proposals),
                                   AnnealingSchedule(1, 1), rng=rng).run(0, 5, stats=stats)
            else:
                Annealer(1, 1, rng=rng).run_moves(
                    Neighborhood([0], 0), lambda s, r: Step(next(proposals)),
                    5, copy_state=list.copy, stats=stats,
                )
        self.assertEqual(stats.total, MoveStats(10, 8, 4, 6., 4, 2, 2))
        self.assertEqual(stats.total.acceptance_rate, .8)
        self.assertEqual(stats.total.worse_acceptance_rate, .5)
        self.assertEqual(stats.by_name, {})


class HybridTest(unittest.TestCase):
    def test_beam_to_local(self):
        def build(timer):
            self.assertIsNone(timer)
            beam = BeamSearch(lambda x: (x - 1, x - 2), float, 2, maximize=False)
            result = beam.search([0], 3, return_last=True, timer=timer)
            return Neighborhood([result.best_state], result.best_score)

        stats = SearchStats()
        result = hybrid_search(build, HillClimbing(maximize=False),
                               NeighborhoodSelector({'down': (1, down)}), 3,
                               copy_state=list.copy, stats=stats)
        self.assertEqual((result.best_state, result.best_score), ([-12], -12))
        self.assertEqual(stats.by_name['down'].attempts, 3)
        self.assertIsNot(result.best_state, result.current_state)

    def test_early_finish_resets_progress_and_reserves_output(self):
        now = [2.]
        timer = TimeManager(12, start_time=0, clock=lambda: now[0])
        progress = []

        class Recorder(Annealer):
            def accept(self, delta, fraction):
                progress.append(fraction)
                now[0] += 3
                return True

        def construct(phase):
            self.assertEqual((phase.start_time, phase.timeout_seconds), (2, 4))
            now[0] += 2
            return Neighborhood([1], 1)

        result = hybrid_search(construct, Recorder(1, .1), up, timer=timer,
                               construction_ratio=.5, reserve=2, copy_state=list.copy)
        self.assertEqual(progress, [0, .5])
        self.assertEqual((result.best_score, timer.remaining()), (3, 2))

    def test_timeout_preserves_valid_initial_solution(self):
        for seconds, reserve in ((0, 0), (3, 3), (3, 0)):
            now = [0.]
            timer = TimeManager(seconds, clock=lambda: now[0])
            def construct(phase):
                now[0] = 4
                self.assertTrue(phase.is_timeout())
                return Neighborhood([2], 2)
            result = hybrid_search(construct, HillClimbing(), up, timer=timer, reserve=reserve,
                                   copy_state=list.copy)
            self.assertEqual((result.iterations, result.best_state), (0, [2]))
            self.assertIsNot(result.best_state, result.current_state)

    def test_worse_final_state_and_restarts(self):
        def run(seed, limit, phase):
            return hybrid_search(lambda t: Neighborhood([seed], seed),
                                 Annealer(1, 1, rng=Draws(0, 0)), down, limit,
                                 timer=phase, copy_state=list.copy)
        result = MultiStart(2).run(run, 4)
        self.assertEqual((result.best_state, result.scores, result.accepted_moves), ([1], (0, 1), 4))

    def test_bad_limits_fail_before_construction(self):
        for options in ({}, dict(timer=TimeManager(math.inf)), dict(iterations=0),
                        dict(iterations=1, check_interval=0), dict(iterations=1, reserve=-1),
                        dict(iterations=1, reserve=math.nan), dict(iterations=1, construction_ratio=1.01),
                        dict(iterations=1, construction_ratio=math.nan)):
            with self.assertRaises(ValueError):
                hybrid_search(lambda t: self.fail(), HillClimbing(), up, copy_state=list.copy, **options)


class RestartTest(unittest.TestCase):
    def test_iterations_and_seed_ties(self):
        for maximize in (True, False):
            runs = []
            shared = [0]
            def solve(seed, iterations, timer):
                runs.append((seed, iterations, timer))
                shared[0] = {40: 1, 41: 3, 42: 3, 43: 2}[seed]
                return AnnealingResult(shared, shared[0], shared, shared[0], 1, iterations)
            result = MultiStart(4, seed=40, maximize=maximize).run(solve, 10, copy_state=list.copy)
            self.assertEqual(runs, [(40, 3, None), (41, 3, None), (42, 2, None), (43, 2, None)])
            self.assertEqual(result.scores, (1, 3, 3, 2))
            self.assertEqual(result.best_seed, 41 if maximize else 40)
            self.assertEqual(result.best_state, [3] if maximize else [1])
            self.assertEqual((result.iterations, result.accepted_moves), (10, 4))
            runs.clear()
            MultiStart(4, seed=40).run(solve, 2)
            self.assertEqual(runs, [(40, 1, None), (41, 1, None)])

    def test_reuse_remaining_time(self):
        now = [0.]
        timer = TimeManager(12, clock=lambda: now[0])
        phases = []
        def solve(seed, limit, phase):
            phases.append((seed, limit, phase.start_time, phase.timeout_seconds))
            now[0] += [2., 10.][seed]
            return AnnealingResult(seed, seed, seed, seed, 0, 0)
        search = MultiStart(3)
        result = search.run(solve, timer=timer)
        self.assertEqual(phases, [(0, None, 0., 4.), (1, None, 2., 5.)])
        self.assertEqual(result.scores, (0, 1))
        self.assertIsNone(search.run(solve, timer=timer))
        self.assertEqual(len(phases), 2)

    def test_invalid_limits_and_score(self):
        with self.assertRaises(ValueError):
            MultiStart(0)
        search = MultiStart(1)
        for opts in ({}, dict(iterations=0), dict(timer=TimeManager(math.inf))):
            with self.assertRaises(ValueError):
                search.run(lambda *args: self.fail(), **opts)
        with self.assertRaises(ValueError):
            search.run(lambda *args: AnnealingResult(0, math.nan, 0, 0, 0, 0), 1)


if __name__ == '__main__':
    unittest.main()
