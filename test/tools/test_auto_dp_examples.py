"""Independent checks for the auto_dp contest examples."""

from itertools import combinations, combinations_with_replacement, permutations, product
from math import prod
from random import Random
import unittest

from test.atcoder.abc231g import auto as boxes
from test.atcoder.abc247f import auto as cards
from test.atcoder.abc288f import auto as division
from test.atcoder.abc310e import substrings
from test.atcoder.abc310e import auto as nand
from test.atcoder.abc471e import auto as squares
from test.atcoder.abc473g import auto as wipeout
from test.atcoder.agc075d import auto as max_prod
from test.atcoder.arc066b import auto as xor_sum
from test.atcoder.arc116b import auto as min_max
from test.atcoder.arc156a import auto as flips
from test.atcoder.arc225b import auto as nim
from test.atcoder.arc226a import auto as meetings
from test.atcoder.arc231e import auto as inversions
from test.atcoder.dpp import auto as independent


class AutoDPExamplesTest(unittest.TestCase):
    def test_independent_nim(self):
        r = nim.fit()
        self.assertEqual((r.method, r.status), ('word', 'PROVEN'))
        for n in range(12):
            for bits in product('01', repeat=n):
                word = ''.join(bits)
                self.assertEqual(r.evaluate(word), all(len(run) == 2 for run in word.split('0') if run))

    def test_meetings(self):
        r = meetings.fit()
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
        self.assertEqual(squares.fit(10, 3).status, 'PROVEN')
        values = [998244353, 1, 10**9, 1, 10, 20, 30, 40, 50, 60]
        for n in (1, 5, 6, 10):
            for k in range(1, n+1):
                expected = sum(sum(t)**2 for t in combinations(values[:n], k))
                self.assertEqual(squares.solve(values[:n], k), expected % squares.MOD)

    def test_wipeout(self):
        r = wipeout.fit()
        self.assertEqual(r.method, 'weighted_fps')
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
            inv = pow(sum(counts), -1, wipeout.MOD)
            for k in range(n, 2*n+1):
                self.assertEqual(wipeout.solve(r, n, k), counts[k]*inv % wipeout.MOD)

    def test_odd_inversion(self):
        r = inversions.fit()
        self.assertEqual((r.method, r.status), ('weights', 'PROVEN'))
        for n in range(1, 8):
            for bounds in combinations_with_replacement(range(1, 5), n):
                expected = sum(sum(x > y for x, y in combinations(word, 2)) % 2
                               for word in product(*(range(a) for a in bounds)))
                self.assertEqual(inversions.solve(r, list(bounds)), expected)

    def test_max_prod_plus(self):
        self.assertEqual(max_prod.fit(1, 2, 3).method, 'linear')
        for n in range(3, 7):
            for m in range(1, 5):
                scores = [max(x*y+z for x, y, z in combinations(word, 3))
                          for word in product(range(1, m+1), repeat=n)]
                for k in range(1, m*m+m+1):
                    self.assertEqual(max_prod.solve(n, m, k), sum(s <= k for s in scores))
        self.assertEqual(max_prod.solve(10**9, 10000, 10000), 855626126)

    def test_boxes(self):
        result = boxes.fit()
        self.assertEqual(result.method, 'weighted_fps')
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
                expected = total * pow(n, -k, boxes.MOD) % boxes.MOD
                self.assertEqual(boxes.solve(result, a, k), expected)
        self.assertEqual(boxes.solve(result, [0]*1000, 999), 0)

    def test_cards(self):
        rng = Random(247)
        self.assertEqual(cards.fit().method, 'linear')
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
                self.assertEqual(cards.solve(p, q), expected)

    def test_weight_sequences(self):
        rng = Random(288)
        digits, ends = division.fit(), min_max.fit()
        self.assertEqual((digits.method, ends.status), ('weights', 'PROVEN'))
        for n in range(1, 11):
            word = tuple(rng.randrange(1, 10) for _ in range(n))
            self.assertEqual(digits.evaluate(word), division.naive(word) % 998244353)
            a = [rng.randrange(10**9) % 998244353 for _ in range(n)]
            subsets = ([x for i, x in enumerate(a) if mask >> i & 1] for mask in range(1, 1 << n))
            expected = sum(min(s)*max(s) for s in subsets)
            self.assertEqual(ends.evaluate(sorted(a)), expected % 998244353)

    def test_nand(self):
        r = nand.fit()
        single = substrings.fit()
        self.assertEqual(single.status, 'PROVEN')
        self.assertEqual(r.status, 'PROVEN')
        for w in product('01', repeat=9):
            self.assertEqual(single.sum_substrings(w), nand.naive(''.join(w)))
            self.assertEqual(r.evaluate(w), nand.naive(''.join(w)))
        n = 100000
        self.assertEqual(single.sum_substrings('0'*n), n*(n-1)//2)
        self.assertEqual(r.evaluate('0'*n), n*(n-1)//2)

    def test_xor_sum(self):
        r = xor_sum.fit()
        self.assertEqual(r.method, 'regular')
        # In a+b = (a XOR b) + 2*(a AND b), the two bit sets are
        # disjoint. The low bit contributes 0, 1 or 2 to the sum.
        mod = 10**9+7
        f = [1]
        for n in range(1, 1001):
            f.append(sum(f[(n-i)//2] for i in range(min(n, 2)+1)) % mod)
            self.assertEqual(r.evaluate(n), f[-1])
        self.assertEqual(r.evaluate(10**18), 787014179)

    def test_flips(self):
        r = flips.fit()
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
        r = independent.fit()
        self.assertEqual(r.status, 'PROVEN')
        rng = Random(23)
        for n in range(1, 12):
            edges = [(rng.randrange(i), i) for i in range(1, n)]
            self.assertEqual(r.evaluate(edges), independent.naive(edges))
        star = [(i, 0) for i in range(1, 10000)]
        self.assertEqual(r.evaluate(star), (1+2**9999) % (10**9+7))
