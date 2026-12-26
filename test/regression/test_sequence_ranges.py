from collections import Counter
import itertools
import random
import unittest

from cplib.sequence.alignment import bit_lcs_length, edit_distance, lcs, lcs_length
from cplib.sequence.grid import count_rectangles_in_grid, count_squares_in_grid, grid_rectangle_area, grid_square_area
from cplib.sequence import (
    compose_permutations,
    count_inversions,
    inverse_permutation,
    is_permutation,
    next_permutation,
    permutation_cycles,
    permutation_power,
    permutation_rank,
    permutation_unrank,
    prev_permutation,
)
from cplib.sequence.rangelis import StaticRangeLISQuery, range_lis
from cplib.sequence.rangeoffline import (
    OfflineStaticRangeInversionsQuery,
    OfflineStaticRangeMexQuery,
    OfflineStaticRangeXorBasisQuery,
    range_inversions,
    range_mex,
)
from cplib.sequence.rangestat import StaticRangeCountDistinctQuery, StaticRangeMajorityQuery, StaticRangeModeQuery, StaticRangeOrderQuery
from cplib.sequence.stack import cartesian_parents, cartesian_tree, largest_rectangle_area, matched_interval_areas
from cplib.sequence.window import (
    count_at_most_k_distinct,
    count_subarrays_with_sum,
    count_sum_at_most,
    longest_unique_window,
    max_circular_sum,
    max_subarray_sum,
    min_cover_length,
    shortest_sum_at_least,
    sum_distinct_counts,
)


class SequenceRangesTest(unittest.TestCase):
    def test_sequence_exports(self) -> None:
        from cplib import algorithm, sequence

        self.assertIs(algorithm.largest_rectangle_area, largest_rectangle_area)
        self.assertIs(sequence.matched_interval_areas, matched_interval_areas)
        for api in (
            cartesian_tree, largest_rectangle_area, StaticRangeLISQuery, range_lis,
            OfflineStaticRangeInversionsQuery, OfflineStaticRangeMexQuery, OfflineStaticRangeXorBasisQuery,
            range_inversions, range_mex,
        ):
            with self.subTest(name=api.__name__):
                self.assertIs(getattr(sequence, api.__name__), api)
                self.assertIn(api.__name__, sequence.__all__)

    def test_range_statistics_against_slices(self) -> None:
        rng = random.Random(0)
        self.assertEqual(StaticRangeModeQuery(1, [-1]).range_mode(0, 1), (-1, 1))
        for _ in range(65):
            n = rng.randrange(35)
            arr = [rng.randrange(-3, 8) for _ in range(n)]
            mode = StaticRangeModeQuery(n, arr)
            majority = StaticRangeMajorityQuery(arr)
            distinct = StaticRangeCountDistinctQuery(arr)
            queries = [(l, r) for l in range(n + 1) for r in range(l, n + 1)]
            rng.shuffle(queries)
            queries = queries[:80]
            inversions: list[int] = []
            mex: list[int] = []
            for l, r in queries:
                values = arr[l:r]
                counts = Counter(values)
                self.assertEqual(distinct.count_distinct(l, r), len(counts))
                inversions.append(sum(a > b for i, a in enumerate(values) for b in values[i + 1:]))
                missing = 0
                while missing in counts:
                    missing += 1
                mex.append(missing)
                if l < r:
                    value, count = mode.range_mode(l, r)
                    self.assertEqual(counts[value], count)
                    self.assertEqual(count, max(counts.values()))
                    expected_majority = next((value for value, count in counts.items() if count * 2 > r - l), None)
                    self.assertEqual(majority.range_majority(l, r), expected_majority)
                else:
                    with self.assertRaises(ValueError):
                        mode.range_mode(l, r)
            inv_solver = OfflineStaticRangeInversionsQuery(arr)
            mex_solver = OfflineStaticRangeMexQuery(n, arr)
            for _ in range(2):
                self.assertEqual(inv_solver.solve(queries), inversions)
                self.assertEqual(mex_solver.solve(queries), mex)

    def test_range_order_and_lis(self) -> None:
        rng = random.Random(0)
        for _ in range(60):
            n = rng.randrange(25)
            arr = [rng.randrange(20) for _ in range(n)]
            order = StaticRangeOrderQuery(arr)
            perm = rng.sample(range(n), n)
            lis = StaticRangeLISQuery(perm)
            for l in range(n + 1):
                for r in range(l, n + 1):
                    values = arr[l:r]
                    self.assertEqual(order.range_sum(l, r), sum(values))
                    x = rng.randrange(-2, 35)
                    self.assertEqual(order.freq(l, r, x), values.count(x))
                    self.assertEqual(order.count_lt(l, r, x), sum(v < x for v in values))
                    self.assertEqual(order.count_le(l, r, x), sum(v <= x for v in values))
                    self.assertEqual(order.sum_lt(l, r, x), sum(v for v in values if v < x))
                    self.assertEqual(order.sum_le(l, r, x), sum(v for v in values if v <= x))
                    y = rng.randrange(-2, 35)
                    self.assertEqual(order.count_between(l, r, x, y), sum(x <= v < y for v in values))
                    self.assertEqual(order.sum_between(l, r, x, y), sum(v for v in values if x <= v < y))
                    ordered = sorted(values)
                    for take in {0, len(values), len(values) // 2}:
                        self.assertEqual(order.sum_k_smallest(l, r, take), sum(ordered[:take]))
                        self.assertEqual(order.sum_k_largest(l, r, take), sum(ordered[len(values) - take:]))
                    if values:
                        k = rng.randrange(len(values))
                        self.assertEqual(order.kth_smallest(l, r, k), sorted(values)[k])
                        self.assertEqual(order.quantile(l, r, k), sorted(values)[k])
                    lengths = [1] * (r - l)
                    for i in range(r - l):
                        for j in range(i):
                            if perm[l + j] < perm[l + i]:
                                lengths[i] = max(lengths[i], lengths[j] + 1)
                    self.assertEqual(lis.range_lis(l, r), max(lengths, default=0))

    def test_k_sum_boundaries(self) -> None:
        order = StaticRangeOrderQuery([0, 8, 8, 8, 12])
        self.assertEqual(order.sum_k_smallest(0, 5, 3), 16)
        self.assertEqual(order.sum_k_largest(0, 5, 3), 28)
        for f in (order.sum_k_smallest, order.sum_k_largest):
            for args in ((0, 5, 6), (2, 4, -1), (-1, 1, 0), (3, 2, 0), (0, 6, 1)):
                with self.assertRaises(ValueError):
                    f(*args)

    def test_permutation_operations(self) -> None:
        for n in range(7):
            identity = list(range(n))
            for rank, p in enumerate(itertools.permutations(identity)):
                self.assertEqual(permutation_rank(p), rank)
                self.assertEqual(permutation_unrank(n, rank), list(p))
                self.assertTrue(is_permutation(p))
                cycles = permutation_cycles(p)
                self.assertEqual([c[0] for c in cycles], sorted(min(c) for c in cycles))
                self.assertEqual(sorted(itertools.chain.from_iterable(cycles)), identity)
                for cycle in cycles:
                    self.assertEqual([p[i] for i in cycle], cycle[1:] + cycle[:1])
                inv = [p.index(i) for i in identity]
                self.assertEqual(inverse_permutation(p), inv)
                self.assertEqual(compose_permutations(p, inv), identity)
                expected = identity
                for k in range(5):
                    self.assertEqual(permutation_power(p, k), expected)
                    expected = [p[i] for i in expected]
                self.assertEqual(permutation_power(p, -2), [inv[i] for i in inv])
        self.assertEqual(compose_permutations([1, 0, 2], [0, 2, 1]), [1, 2, 0])
        self.assertEqual(permutation_power([1, 2, 0], 10**100), [1, 2, 0])
        with self.assertRaises(ValueError):
            compose_permutations([0], [])
        for n, rank in ((-1, 0), (0, 1), (3, 6), (4, -1)):
            with self.assertRaises(ValueError):
                permutation_unrank(n, rank)
        for invalid in ([-1], [0, 0], [1, 2]):
            self.assertFalse(is_permutation(invalid))
            for f in (inverse_permutation, permutation_cycles, permutation_rank, StaticRangeLISQuery):
                with self.assertRaises(ValueError):
                    f(invalid)
            with self.assertRaises(ValueError):
                permutation_power(invalid, 0)
            with self.assertRaises(ValueError):
                compose_permutations(list(range(len(invalid))), invalid)

    def test_window_queries(self) -> None:
        rng = random.Random(0)
        for _ in range(180):
            arr = [rng.randrange(-3, 5) for _ in range(rng.randrange(12))]
            target = rng.randrange(-5, 12)
            ranges = [(l, r) for l in range(len(arr)) for r in range(l + 1, len(arr) + 1)]
            self.assertEqual(count_subarrays_with_sum(arr, target), sum(sum(arr[l:r]) == target for l, r in ranges))
            positive = [abs(v) for v in arr]
            self.assertEqual(count_sum_at_most(positive, target), sum(sum(positive[l:r]) <= target for l, r in ranges))
            for values in (arr, positive):
                expected = min((r - l for l, r in ranges if sum(values[l:r]) >= target), default=0)
                self.assertEqual(shortest_sum_at_least(values, target), expected)
            distinct = [len(set(arr[l:r])) for l, r in ranges]
            self.assertEqual(sum_distinct_counts(arr), sum(distinct))
            self.assertEqual(count_at_most_k_distinct(arr, target), sum(d <= target for d in distinct))
            longest = max((d for (l, r), d in zip(ranges, distinct) if r - l == d), default=0)
            self.assertEqual(longest_unique_window(arr), longest)
            if arr:
                self.assertEqual(max_subarray_sum(arr), max(sum(arr[l:r]) for l, r in ranges))
                doubled = arr + arr
                circular = max(sum(doubled[i:i + k]) for i in range(len(arr)) for k in range(1, len(arr) + 1))
                self.assertEqual(max_circular_sum(arr), circular)
            required = [rng.randrange(-3, 5) for _ in range(rng.randrange(5))]
            need = Counter(required)
            expected = min((r - l for l, r in ranges if Counter(arr[l:r]) >= need), default=0) if required else 0
            self.assertEqual(min_cover_length(arr, iter(required)), expected)
        for bound in (-1, 0, 1):
            with self.assertRaises(ValueError):
                count_sum_at_most([-1], bound)
        for f in (max_subarray_sum, max_circular_sum):
            with self.assertRaises(ValueError):
                f([])

    def test_grid_and_histogram_against_rectangles(self) -> None:
        rng = random.Random(0)
        for _ in range(100):
            h, w = rng.randrange(6), rng.randrange(6)
            grid = [[rng.randrange(2) for _ in range(w)] for _ in range(h)]
            rectangle_areas: list[int] = []
            square_areas: list[int] = []
            for top in range(h):
                for bottom in range(top + 1, h + 1):
                    for left in range(w):
                        for right in range(left + 1, w + 1):
                            if all(grid[i][j] == 0 for i in range(top, bottom) for j in range(left, right)):
                                area = (bottom - top) * (right - left)
                                rectangle_areas.append(area)
                                if bottom - top == right - left:
                                    square_areas.append(area)
            self.assertEqual(count_rectangles_in_grid(grid), len(rectangle_areas))
            self.assertEqual(count_squares_in_grid(grid), len(square_areas))
            self.assertEqual(grid_rectangle_area(grid), max(rectangle_areas, default=0))
            self.assertEqual(grid_square_area(grid), max(square_areas, default=0))
            histogram = [rng.randrange(10) for _ in range(rng.randrange(15))]
            expected = max((min(histogram[l:r]) * (r - l) for l in range(len(histogram)) for r in range(l + 1, len(histogram) + 1)), default=0)
            self.assertEqual(largest_rectangle_area(histogram), expected)

    def test_cartesian_tree_and_permutations(self) -> None:
        rng = random.Random(0)
        with self.assertRaises(ValueError):
            cartesian_tree([])
        self.assertEqual(cartesian_parents([]), [])
        for _ in range(100):
            arr = [rng.randrange(-3, 5) for _ in range(rng.randrange(1, 25))]
            tree = cartesian_tree(arr)
            self.assertEqual(cartesian_parents(arr), tree.par_v)
            pending = [(0, len(arr), -1)]
            while pending:
                l, r, parent = pending.pop()
                if l == r:
                    continue
                root = min(range(l, r), key=lambda i: arr[i])
                self.assertEqual(tree.par_v[root], parent)
                pending.extend(((l, root, root), (root + 1, r, root)))
            self.assertEqual(count_inversions(arr), sum(a > b for i, a in enumerate(arr) for b in arr[i + 1:]))
        for arr in ([], [0], [0, 0, 1, 2], [0, 1, 2, 3]):
            permutations = sorted(set(itertools.permutations(arr)))
            for i, p in enumerate(permutations):
                values = list(p)
                self.assertEqual(next_permutation(values), i + 1 < len(permutations))
                self.assertEqual(values, list(permutations[min(i + 1, len(permutations) - 1)]))
                values = list(p)
                self.assertEqual(prev_permutation(values), i > 0)
                self.assertEqual(values, list(permutations[max(0, i - 1)]))

    def test_alignment_against_full_tables(self) -> None:
        rng = random.Random(0)
        for _ in range(100):
            s = [rng.randrange(3) for _ in range(rng.randrange(9))]
            t = [rng.randrange(3) for _ in range(rng.randrange(9))]
            ins, delete, replace = [rng.randrange(5) for _ in range(3)]
            dp = [[0] * (len(t) + 1) for _ in range(len(s) + 1)]
            for i in range(len(s) + 1):
                dp[i][0] = i * delete
            for j in range(len(t) + 1):
                dp[0][j] = j * ins
            for i in range(1, len(s) + 1):
                for j in range(1, len(t) + 1):
                    dp[i][j] = min(dp[i - 1][j] + delete, dp[i][j - 1] + ins, dp[i - 1][j - 1] + (replace if s[i - 1] != t[j - 1] else 0))
            self.assertEqual(edit_distance(s, t, ins, delete, replace), dp[-1][-1])
            subsequences_s = {tuple(x for i, x in enumerate(s) if mask >> i & 1) for mask in range(1 << len(s))}
            subsequences_t = {tuple(x for i, x in enumerate(t) if mask >> i & 1) for mask in range(1 << len(t))}
            common = subsequences_s & subsequences_t
            expected = max(map(len, common))
            self.assertEqual(lcs_length(s, t), expected)
            self.assertEqual(bit_lcs_length(s, t), expected)
            result = lcs(s, t)
            self.assertEqual(len(result), expected)
            self.assertIn(tuple(result), common)

    def test_lcs_boundaries(self) -> None:
        self.assertEqual(lcs([[2], [3]], [[1], [2], [3]]), [[2], [3]])
        self.assertEqual(lcs_length([[2], [3]], [[1], [2], [3]]), 2)
        self.assertEqual(bit_lcs_length('ab' * 100, 'ba' * 100), 199)
        self.assertEqual(lcs('a' * 150, 'b' * 150), [])


class RangeXorBasisTest(unittest.TestCase):
    def test_all_subsets(self) -> None:
        rng = random.Random(223)
        for n in range(10):
            for _ in range(12):
                arr = [rng.randrange(32) for _ in range(n)]
                solver = OfflineStaticRangeXorBasisQuery(arr)
                ranges = [(l, r) for l in range(n + 1) for r in range(l, n + 1)]
                rng.shuffle(ranges)
                spans: list[set[int]] = []
                for l, r in ranges:
                    span = {0}
                    for x in arr[l:r]:
                        span |= {v ^ x for v in span}
                    spans.append(span)
                queries = [(l, r, x) for l, r in ranges for x in range(33)]
                expected = [x in span for span in spans for x in range(33)]
                self.assertEqual(solver.solve(queries), expected)
                self.assertEqual(solver.max_xor(ranges), [max(span) for span in spans])
                self.assertEqual(solver.rank(ranges), [len(span).bit_length() - 1 for span in spans])

    def test_pivot_replacement_and_input_copy(self) -> None:
        high = 1 << 127
        arr = [high, 1, high ^ 1, high, 0]
        solver = OfflineStaticRangeXorBasisQuery(arr)
        arr.clear()
        self.assertEqual(solver.solve([(2, 4, 1), (3, 4, 1), (0, 0, 0)]), [True, False, True])
        self.assertEqual(solver.max_xor([(1, 4), (4, 5)]), [high ^ 1, 0])
        self.assertEqual(solver.rank([(0, 5), (2, 4), (3, 5)]), [2, 2, 1])
        self.assertEqual(solver.solve([]), [])
        self.assertEqual(OfflineStaticRangeXorBasisQuery([0]).solve([(0, 1, 1)]), [False])

    def test_errors(self) -> None:
        with self.assertRaises(ValueError):
            OfflineStaticRangeXorBasisQuery([-1])
        solver = OfflineStaticRangeXorBasisQuery([1, 2])
        with self.assertRaises(ValueError):
            solver.solve([(0, 2, -1)])
        for l, r in ((-1, 0), (2, 1), (1, 3)):
            with self.assertRaises(ValueError):
                solver.solve([(l, r, 0)])
            with self.assertRaises(ValueError):
                solver.max_xor([(l, r)])
            with self.assertRaises(ValueError):
                solver.rank([(l, r)])


if __name__ == '__main__':
    unittest.main()
