import itertools
import operator
import random
import unittest

from cplib.sequence import (
    SuffixMaxSum,
    SuffixMinSum,
    next_greater_indices,
    next_smaller_indices,
    previous_greater_indices,
    previous_smaller_indices,
    sliding_argmax,
    sliding_argmin,
    sliding_maximum,
    sliding_minimum,
    sum_subarray_maximums,
    max_sums_by_length,
    sum_subarray_minimums,
    min_sums_by_length,
)


class SequenceExtremaTest(unittest.TestCase):
    def test_nearest_indices_against_scan(self) -> None:
        for n in range(6):
            for a in itertools.product((-1, 0, 1), repeat=n):
                for previous, following, strict_cmp, weak_cmp in (
                    (previous_smaller_indices, next_smaller_indices, operator.lt, operator.le),
                    (previous_greater_indices, next_greater_indices, operator.gt, operator.ge),
                ):
                    for strict, cmp in ((True, strict_cmp), (False, weak_cmp)):
                        left = [next((j for j in range(i - 1, -1, -1) if cmp(a[j], x)), -1) for i, x in enumerate(a)]
                        right = [next((j for j in range(i + 1, n) if cmp(a[j], x)), n) for i, x in enumerate(a)]
                        self.assertEqual(previous(a, strict=strict), left)
                        self.assertEqual(following(a, strict=strict), right)

    def test_windows_and_sums_against_slices(self) -> None:
        for n in range(7):
            for a in itertools.product((-3, 0, 2), repeat=n):
                minima: list[int] = []
                maxima: list[int] = []
                for k in range(1, n + 1):
                    windows = [a[i:i + k] for i in range(n - k + 1)]
                    low = [min(w) for w in windows]
                    high = [max(w) for w in windows]
                    self.assertEqual(sliding_minimum(a, k), low)
                    self.assertEqual(sliding_maximum(a, k), high)
                    self.assertEqual(sliding_argmin(a, k), [i + w.index(low[i]) for i, w in enumerate(windows)])
                    self.assertEqual(sliding_argmax(a, k), [i + w.index(high[i]) for i, w in enumerate(windows)])
                    minima.append(sum(low))
                    maxima.append(sum(high))
                self.assertEqual(min_sums_by_length(a), minima)
                self.assertEqual(max_sums_by_length(a), maxima)
                self.assertEqual(sum_subarray_minimums(a), sum(minima))
                self.assertEqual(sum_subarray_maximums(a), sum(maxima))

    def test_weighted_suffix_sums(self) -> None:
        rng = random.Random(1)
        for _ in range(100):
            a = [rng.randrange(-3, 4) for _ in range(20)]
            weights = [rng.randrange(-4, 5) for _ in a]
            low, high = SuffixMinSum(), SuffixMaxSum()
            for i, (x, w) in enumerate(zip(a, weights)):
                ends = [a[j:i + 1] for j in range(i + 1)]
                self.assertEqual(low.push(x, w), sum(c * min(s) for c, s in zip(weights, ends)))
                self.assertEqual(high.push(x, w), sum(c * max(s) for c, s in zip(weights, ends)))

    def test_window_contract(self) -> None:
        for func in (sliding_minimum, sliding_maximum, sliding_argmin, sliding_argmax):
            for arr, k in (([], 1), ([1], 0), ([1], -1), ([1], 2)):
                with self.assertRaises(ValueError):
                    func(arr, k)
        self.assertEqual(sliding_minimum('caba', 2), ['a', 'a', 'a'])
        self.assertEqual(next_greater_indices('abac'), [1, 3, 3, 4])
