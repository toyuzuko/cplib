"""Independent checks for the auto_dp contest examples."""

from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, prod
from random import Random
import unittest

from test.tools._auto_dp_example import int_answer, run_example

MOD = 998244353


class AutoDPExamplesTest(unittest.TestCase):
    def test_binary_trees(self):
        self.assertEqual(int_answer('abc222h', 222), 987355927)

    def test_sum_equals_xor(self):
        case = run_example('abc129e', '10')
        self.assertEqual(int(case.stdout), 5)
        r = case.result
        self.assertEqual((r.method, r.status), ('digits', 'PROVEN'), r.report())
        for n in range(32):
            expected = sum(a + b <= n and a & b == 0 for a, b in product(range(n + 1), repeat=2))
            self.assertEqual(r.sum_ranges((0, f'{n:b}'), inclusive=True), expected)
        # With an all-ones bound each bit permits 00, 01 or 10.
        bits = 100_001
        self.assertEqual(r.sum_ranges((0, '1' * bits), inclusive=True), pow(3, bits, 10**9 + 7))

    def test_nim_triples(self):
        for n in (1, 7, 8, 13, 50, 100):
            for a, b, c in ((1, 1, 1), (2, 3, 5), (3, 8, 4), (10, 10, 9)):
                expected = sum(
                    1 <= x ^ y <= n and (x ^ y) % c == 0
                    for x in range(a, n + 1, a)
                    for y in range(b, n + 1, b)
                )
                self.assertEqual(int_answer('abc317f', (n, a, b, c)), expected, (n, a, b, c))
        self.assertEqual(int_answer('abc317f', (10**18, 1, 1, 1)), 426724011)
        self.assertEqual(int_answer('abc317f', (31415926535897932, 3, 8, 4)), 759934997)
        # Independently checked from low bits to high bits, excluding zero by inclusion-exclusion.
        self.assertEqual(int_answer('abc317f', (10**18, 10, 10, 9)), 830489998)

    def test_popcount_sums(self):
        case = run_example('abc406e', 2, (7, 1), (1234567890, 17))
        self.assertEqual(case.stdout, '7\n382730918\n')
        r = case.result
        self.assertEqual((r.method, r.status), ('digits', 'PROVEN'), r.report())
        for n in (1, 20, 255, 1000):
            sums = [0] * 61
            for x in range(1, n + 1):
                sums[x.bit_count()] += x
            self.assertEqual(r.sum_ranges((1, n), inclusive=True), sums)
        sample = r.sum_ranges((1, 1234567890), inclusive=True)
        assert isinstance(sample, list)
        self.assertEqual(sample[17], 382730918)
        n = (1 << 60) - 1
        # Each bit occurs in C(59, k - 1) numbers with k set bits.
        expected = [0] + [n * comb(59, k - 1) % 998244353 for k in range(1, 61)]
        self.assertEqual(r.sum_ranges((1, n), inclusive=True), expected)

    def test_independent_nim(self):
        case = run_example('arc225b', 2, 2, [1, 1], 2, [1, 0])
        self.assertEqual(case.stdout, 'Bob\nAlice\n')
        r = case.result
        self.assertEqual((r.method, r.status), ('word', 'PROVEN'))
        for n in range(12):
            for bits in product('01', repeat=n):
                word = ''.join(bits)
                self.assertEqual(r.evaluate(word), all(len(run) == 2 for run in word.split('0') if run))

    def test_meetings(self):
        case = run_example('arc226a', 1, (1, 2))
        self.assertEqual(int(case.stdout), 2)
        r = case.result
        self.assertEqual((r.method, r.status), ('word', 'PROVEN'))

        def pairings(points):
            if not points:
                yield []
                return
            for j in range(1, len(points)):
                for rest in pairings(points[1:j]+points[j+1:]):
                    yield [(points[0], points[j])]+rest

        # Include nested intervals where the earliest start ends last.
        for n in range(1, 6):
            for pairs in pairings(list(range(2*n))):
                events = [')']*(2*n)
                for start, _ in pairs:
                    events[start] = '('
                expected = sum(all(u != v or b < c or d < a
                                   for ((a, b), u), ((c, d), v) in combinations(zip(pairs, colors), 2))
                               for colors in product(range(2), repeat=n))
                self.assertEqual(r.evaluate(events), expected)

    def test_squared_sums(self):
        values = [998244353, 1, 10**9, 1, 10, 20, 30, 40, 50, 60]
        for n in (1, 5, 6, 10):
            for k in range(1, n+1):
                expected = sum(sum(t)**2 for t in combinations(values[:n], k))
                case = run_example('abc471e', (n, k), values[:n])
                self.assertEqual(case.result.status, 'PROVEN')
                self.assertEqual(int(case.stdout), expected % MOD)

    def test_wipeout(self):
        r = run_example('abc473g', (2, 2)).result
        self.assertEqual((r.method, r.status), ('weighted_fps', 'VALIDATED'))
        for n in range(1, 8):
            counts = [0]*(2*n+1)
            for cards in permutations(range(1, n+1)):
                # Reveal cards left to right, eating known targets first.
                seen = set()
                target, flips = 1, 0
                for card in cards:
                    flips += 1
                    if card != target:
                        seen.add(card)
                        continue
                    target += 1
                    while target in seen:
                        flips += 1
                        target += 1
                counts[flips] += 1
            inv = pow(sum(counts), -1, MOD)
            for k in range(n, 2*n+1):
                self.assertEqual(int_answer('abc473g', (n, k)), counts[k] * inv % MOD)
        # Missing at every possible stage has probability (n - 1)! / n!.
        self.assertEqual(int_answer('abc473g', (50, 99)), pow(50, -1, MOD))

    def test_odd_inversion(self):
        lines = []
        answers = []
        for n in range(1, 8):
            for bounds in combinations_with_replacement(range(1, 5), n):
                expected = sum(sum(x > y for x, y in combinations(word, 2)) % 2
                               for word in product(*(range(a) for a in bounds)))
                lines.extend((n, bounds))
                answers.append(expected)
        case = run_example('arc231e', len(answers), *lines)
        self.assertEqual((case.result.method, case.result.status), ('weights', 'PROVEN'))
        self.assertEqual(list(map(int, case.stdout.splitlines())), answers)

    def test_max_prod_plus(self):
        self.assertEqual(run_example('agc075d', (5, 3, 7)).result.method, 'linear')
        for n in range(3, 7):
            for m in range(1, 5):
                scores = [max(x*y+z for x, y, z in combinations(word, 3))
                          for word in product(range(1, m+1), repeat=n)]
                for k in range(1, m*m+m+1):
                    self.assertEqual(int_answer('agc075d', (n, m, k)), sum(s <= k for s in scores))
        self.assertEqual(int_answer('agc075d', (10**9, 10000, 10000)), 855626126)

    def test_boxes(self):
        result = run_example('abc231g', (2, 1), [2, 7]).result
        self.assertEqual((result.method, result.status), ('weighted_fps', 'VALIDATED'))
        self.assertEqual(result.evaluate([0, 2, 7]), [1, 9, 14, 0])
        # Check the actual expectation, including more throws than boxes.
        for a in ([0], [0, 1], [3, 5, 8], [998244354, 2, 0, 4]):
            n = len(a)
            for k in range(6):
                total = 0
                for throws in product(range(n), repeat=k):
                    b = list(a)
                    for i in throws:
                        b[i] += 1
                    total += prod(b)
                expected = total * pow(n, -k, MOD) % MOD
                self.assertEqual(int_answer('abc231g', (n, k), a), expected)
        self.assertEqual(int_answer('abc231g', (1000, 999), [0] * 1000), 0)

    def test_cards(self):
        rng = Random(247)
        self.assertEqual(run_example('abc247f', 1, [1], [1]).result.method, 'linear')
        for n in range(1, 9):
            p = list(range(1, n+1))
            for _ in range(5):
                q = rng.sample(p, n)
                expected = 0
                for mask in range(1 << n):
                    seen = set()
                    for i in range(n):
                        if mask >> i & 1:
                            seen.update((p[i], q[i]))
                    expected += len(seen) == n
                self.assertEqual(int_answer('abc247f', n, p, q), expected)

    def test_weight_sequences(self):
        rng = Random(288)
        division = run_example('abc288f', 9, '998244353')
        self.assertEqual(int(division.stdout), 258280134)
        digits = division.result
        case = run_example('arc116b', 3, [3, 1, 2])
        self.assertEqual(int(case.stdout), 28)
        ends = case.result
        for r in (digits, ends):
            self.assertEqual((r.method, r.status), ('weights', 'PROVEN'), r.report())
        self.assertEqual(digits.evaluate(map(int, '998244353')), 258280134)
        self.assertEqual(ends.evaluate([2, 2, 2]), 28)
        for n in range(1, 11):
            word = tuple(rng.randrange(1, 10) for _ in range(n))
            self.assertEqual(digits.evaluate(word), division.naive(word) % 998244353)
            a = [rng.randrange(10**9) % 998244353 for _ in range(n)]
            subsets = ([x for i, x in enumerate(a) if mask >> i & 1] for mask in range(1, 1 << n))
            expected = sum(min(s)*max(s) for s in subsets)
            self.assertEqual(ends.evaluate(sorted(a)), expected % 998244353)

    def test_nand(self):
        nand = run_example('abc310e', 3, '010')
        substrings = run_example('abc310e', 3, '010', script='substrings')
        self.assertEqual(nand.stdout, '4\n')
        self.assertEqual(substrings.stdout, nand.stdout)
        r, single = nand.result, substrings.result
        self.assertEqual(single.status, 'PROVEN')
        self.assertEqual(r.status, 'PROVEN')
        for w in product('01', repeat=9):
            self.assertEqual(single.sum_substrings(w), nand.naive(''.join(w)))
            self.assertEqual(r.evaluate(w), nand.naive(''.join(w)))
        n = 100000
        self.assertEqual(single.sum_substrings('0'*n), n*(n-1)//2)
        self.assertEqual(r.evaluate('0'*n), n*(n-1)//2)

    def test_xor_sum(self):
        case = run_example('arc066b', 1)
        self.assertEqual(int(case.stdout), 2)
        r = case.result
        self.assertEqual((r.method, r.status), ('digits', 'PROVEN'), r.report())
        # In a+b = (a XOR b) + 2*(a AND b), the two bit sets are
        # disjoint. The low bit contributes 0, 1 or 2 to the sum.
        mod = 10**9+7
        f = [1]
        for n in range(1, 1001):
            f.append(sum(f[(n-i)//2] for i in range(min(n, 2)+1)) % mod)
            self.assertEqual(r.evaluate(n), (f[-1] - f[-2]) % mod)
            self.assertEqual(r.sum_ranges((0, n), inclusive=True), f[-1])
        self.assertEqual(r.sum_ranges((0, 1422), inclusive=True), 52277)
        self.assertEqual(r.sum_ranges((0, 10**18), inclusive=True), 787014179)

    def test_flips(self):
        flips = run_example('arc156a', 2, 3, '011', 4, '0110')
        self.assertEqual(flips.stdout, '-1\n3\n')
        r = flips.result
        self.assertEqual(r.method, 'min_plus')
        for n in range(3, 11):
            for mask, expected in enumerate(flips.distances(n)):
                self.assertEqual(r.evaluate(bin(mask)[2:].zfill(n)), expected)

        # Explore all longer words modulo the unavoidable floor(ones/2)
        # cost. Once n >= 5 two adjacent ones can use a common helper.
        # With 2k >= 4 ones pair the first k with the last k in order.
        machine = r.fit.automaton
        start = (machine.initial, 0, 0, False, False)
        queue, seen = [start], {start}
        for state, length, ones, last, adjacent in queue:
            if length == 5:
                expected = None if ones % 2 else -int(ones == 2 and adjacent)
                self.assertEqual(machine.output(state), expected)
            for bit in (0, 1):
                shift = bit*(ones % 2)
                vector = tuple(None if x is None else x+shift for x in machine.step(state, str(bit)))
                # Keep parity and distinguish a pair from larger even counts.
                count = ones+bit
                if count == 5:
                    count = 3
                pair = last if bit and ones == 1 else adjacent
                key = (vector, min(5, length+1), count, bool(bit), pair)
                if key not in seen:
                    self.assertLess(len(seen), 1000)
                    queue.append(key)
                    seen.add(key)

    def test_independent_set(self):
        independent = run_example('dpp', 3, (1, 2), (1, 3))
        self.assertEqual(int(independent.stdout), 5)
        r = independent.result
        self.assertEqual(r.status, 'PROVEN')
        rng = Random(23)
        for n in range(1, 12):
            edges = [(rng.randrange(i), i) for i in range(1, n)]
            self.assertEqual(r.evaluate(edges), independent.naive(edges))
        star = [(i, 0) for i in range(1, 10000)]
        self.assertEqual(r.evaluate(star), (1+2**9999) % (10**9+7))
