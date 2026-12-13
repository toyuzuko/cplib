import random
import unittest

from cplib.sequence import (
    bitonic_length,
    lis_length,
    lis_lengths_ending_at,
    lis_lengths_starting_at,
    lis_membership,
    lis,
    number_of_subsequences,
    offline_prefix_lis,
)


class SequenceSubsequencesTest(unittest.TestCase):
    def test_lis_against_enumeration(self) -> None:
        rng = random.Random(0)
        cases = [[], [10**100], [-(10**100), 0, 10**100], [1 << 30] * 4]
        cases += [[rng.randrange(-4, 5) * 10**20 for _ in range(rng.randrange(10))] for _ in range(180)]
        for arr in cases:
            n = len(arr)
            queries = [(r, x) for r in range(n + 1) for x in (-1, 0, 10**20, 10**100)]
            rng.shuffle(queries)
            for strict in (True, False):
                left, right = [0] * n, [0] * n
                best = 0
                used = 0
                answers = [0] * len(queries)
                for mask in range(1, 1 << n):
                    indices = [i for i in range(n) if mask >> i & 1]
                    values = [arr[i] for i in indices]
                    if not all(a < b if strict else a <= b for a, b in zip(values, values[1:])):
                        continue
                    length = len(indices)
                    first, last = indices[0], indices[-1]
                    left[last] = max(left[last], length)
                    right[first] = max(right[first], length)
                    if length > best:
                        best, used = length, mask
                    elif length == best:
                        used |= mask
                    for i, (r, x) in enumerate(queries):
                        if last < r and values[-1] <= x:
                            answers[i] = max(answers[i], length)
                self.assertEqual(lis_length(arr, strict=strict), best)
                self.assertEqual(lis_lengths_ending_at(arr, strict=strict), left)
                self.assertEqual(lis_lengths_starting_at(arr, strict=strict), right)
                self.assertEqual(lis_membership(arr, strict=strict), [bool(used >> i & 1) for i in range(n)])
                self.assertEqual(offline_prefix_lis(arr, queries, strict=strict), answers)
                indices = lis(arr, return_idx=True, strict=strict)
                values = lis(arr, strict=strict)
                self.assertEqual(len(indices), best)
                self.assertEqual(values, [arr[i] for i in indices])
                self.assertTrue(all(a < b for a, b in zip(indices, indices[1:])))
                self.assertTrue(all(a < b if strict else a <= b for a, b in zip(values, values[1:])))

    def test_bitonic_length(self) -> None:
        rng = random.Random(2)
        for _ in range(80):
            a = [rng.randrange(4) for _ in range(rng.randrange(9))]
            for strict in (True, False):
                best = 0
                for mask in range(1, 1 << len(a)):
                    seq = [x for i, x in enumerate(a) if mask >> i & 1]
                    for peak in range(len(seq)):
                        up, down = seq[:peak + 1], seq[peak:][::-1]
                        if all(x < y if strict else x <= y for side in (up, down) for x, y in zip(side, side[1:])):
                            best = max(best, len(seq))
                self.assertEqual(bitonic_length(a, strict=strict), best)

    def test_lis_boundaries(self) -> None:
        self.assertEqual(lis([1, 1], True), [1])
        self.assertEqual(offline_prefix_lis([], []), [])
        self.assertEqual(offline_prefix_lis([1, 1], [(2, 1)], strict=False), [2])
        for r in (-1, 2):
            with self.assertRaises(ValueError):
                offline_prefix_lis([1], [(r, 1)])

    def test_distinct_subsequences_against_enumeration(self) -> None:
        rng = random.Random(0)
        for _ in range(180):
            arr = [rng.randrange(4) for _ in range(rng.randrange(11))]
            expected = len({tuple(value for i, value in enumerate(arr) if mask >> i & 1) for mask in range(1 << len(arr))})
            for mod in (1, 2, 7, 998244353):
                self.assertEqual(number_of_subsequences(arr, mod), expected % mod)
        self.assertEqual(number_of_subsequences([], 1), 0)
        for arr in ([], [1]):
            for mod in (0, -1):
                with self.assertRaises(ValueError):
                    number_of_subsequences(arr, mod)


if __name__ == '__main__':
    unittest.main()
