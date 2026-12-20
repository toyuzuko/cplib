"""Small hand-checkable cases for the AHC answer files and their scorers."""

import unittest

from cplib.heuristic import Annealer, TimeManager, XorShift
from test.local.heuristic.ahc001 import main as ads, score as ad_score
from test.local.heuristic.ahc002 import main as tiles, score as tile_score
from test.local.heuristic.ahc006 import main as delivery, score as delivery_score


class AdTest(unittest.TestCase):
    case = "2\n0 0 2\n1 0 1\n"

    def test_touching_edges_and_missing_point(self):
        self.assertEqual(ad_score.validate_and_score(self.case, '0 0 1 2\n1 0 2 1\n'), 1_000_000_000)
        self.assertEqual(ad_score.validate_and_score(self.case, '0 0 1 1\n2 0 3 1\n'), 375_000_000)

    def test_reject_invalid_output(self):
        for answer in ('', '0 0 1 1\n', '0 0 2 1\n1 0 2 1', '0 0 1 1\n1 0 2 10001',
                       '0 0 0 1\n1 0 2 1', '0.1 0 1 1\n1 0 2 1'):
            with self.assertRaises(ValueError):
                ad_score.validate_and_score(self.case, answer)

    def test_local_delta_and_undo(self):
        requests = ads.parse(self.case)
        rects = ads.initial(requests)
        rng = XorShift(31)
        changes = 0
        for _ in range(80):
            before = rects.copy()
            move = ads.propose(requests, rects, rng, 3)
            score = ad_score.validate_and_score(self.case, ads.output(rects))
            move.apply(rects)
            actual = ad_score.validate_and_score(self.case, ads.output(rects))
            self.assertAlmostEqual(actual, score + move.score_delta() * 500_000_000, delta=1)
            changes += rects != before
            move.revert(rects)
            self.assertEqual(before, rects)
        self.assertGreater(changes, 0)

    def test_timeout_keeps_initial_placement(self):
        requests = ads.parse('2\n0 0 1\n9999 9999 99999999\n')
        result = ads.optimize(requests, Annealer(.1, .01), timer=TimeManager(0))
        self.assertEqual(result, [(0, 0, 1, 1), (9999, 9999, 10000, 10000)])


def tile_case():
    # From (0, 0), the right cell belongs to the start tile.
    ids = [0] + list(range(2499))
    points = [0] * 2500
    points[0], points[1], points[50], points[51] = 7, 99, 4, 6
    rows = ['0 0']
    for values in (ids, points):
        rows.extend(' '.join(map(str, values[i:i + 50])) for i in range(0, 2500, 50))
    return '\n'.join(rows) + '\n'


class TileTest(unittest.TestCase):
    def test_start_and_path_score(self):
        text = tile_case()
        board = tiles.parse(text)
        self.assertEqual(tile_score.validate_and_score(text, '\n'), 7)
        self.assertEqual(tiles.output(tiles.search(board, timer=TimeManager(0)).best_state), '\n')
        result = tiles.search(board, max_depth=2, width=2)
        self.assertEqual(tiles.output(result.best_state), 'DR\n')
        self.assertEqual(result.best_score, 17)
        self.assertEqual(tile_score.validate_and_score(text, 'DR\n'), 17)

    def test_forbid_same_tile_even_at_other_coordinates(self):
        for route in ('R', 'DRU', 'DU', 'L', 'U', 'Dx'):
            with self.assertRaises(ValueError):
                tile_score.validate_and_score(tile_case(), route)


class DeliveryTest(unittest.TestCase):
    # Several orders share their endpoints.
    case = ''.join(f'{i % 400} 0 800 {i % 400}\n' for i in range(1000))

    def test_replacement_at_boundary_and_undo(self):
        points = delivery.parse(self.case)
        state = delivery.initial()
        state[51], state[100] = state[100], state[51]
        original = state.copy()
        move = delivery.Replace(50, 51, 50, 99, points)
        before = delivery.length(points, state)
        move.apply(state)
        self.assertEqual(before + move.score_delta(), delivery.length(points, state))
        move.revert(state)
        self.assertEqual(state, original)

    def test_reordering_and_delta(self):
        points = delivery.parse(self.case)
        initial = delivery.initial()
        self.assertEqual(delivery.construct(points, 4, TimeManager(0)).state, initial)
        for width in (0, 2):
            route = delivery.optimize(points, 500, width=width)
            self.assertEqual(set(route[1:51]), {x - 1000 for x in route[51:-1]})
            expected = int(1e8 / (1000 + delivery.length(points, route)) + .5)
            self.assertEqual(delivery_score.validate_and_score(self.case, delivery.output(points, route)), expected)
            self.assertLessEqual(delivery.length(points, route), delivery.construct(points, width, None).score)

    def test_shared_locations_and_output_validation(self):
        case = '0 0 800 800\n' * 1000
        orders = '50 ' + ' '.join(str(i) for i in range(1, 51)) + '\n'
        path = '4 400 400 0 0 800 800 400 400'
        self.assertEqual(delivery_score.validate_and_score(case, '0 0\n' + orders + path), 23810)
        for text in ('', orders, orders + '1 400 400', orders + path[:-4],
                     orders + '4 400 400 800 800 0 0 400 400', orders.replace('50\n', '1\n') + path,
                     orders + '5 400 400 0 0 800 800 801 0 400 400'):
            with self.assertRaises(ValueError):
                delivery_score.validate_and_score(case, text)


if __name__ == '__main__':
    unittest.main()
