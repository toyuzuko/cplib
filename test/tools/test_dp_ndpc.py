"""Check the Next DP Contest examples independently of the fitted models."""

from collections import Counter
from collections.abc import Iterable
from itertools import permutations, product
from math import comb
from random import Random
from string import ascii_lowercase
import unittest

from cplib.mathematics import FPSAutomaton, MaxPlusAutomaton
from test.tools._auto_dp_example import int_answer, run_example

MOD = 998244353


class NextDPTest(unittest.TestCase):
    def test_tilings(self):
        case = run_example('ndpca', 4)
        rule = case.result
        self.assertEqual(rule.status, 'PROVEN', rule.report())
        full, gap = [1, 1], [0, 0]
        for _ in range(2, 41):
            full.append(full[-1] + full[-2] + 2 * gap[-1])
            gap.append(gap[-1] + full[-3])
        self.assertEqual(int(case.stdout), full[4])
        self.assertEqual([rule.evaluate(n) for n in range(41)], full)

    def test_subsequences(self):
        def contains(word: tuple[str, ...], pattern: str) -> bool:
            it = iter(word)
            return all(ch in it for ch in pattern)

        for patterns in [('ab', 'ab', 'ab'), ('aa', 'bb', 'a'), ('ac', 'bc', 'ca')]:
            rule = run_example('ndpcc', 3, patterns).result
            for n in range(4):
                count = sum(
                    not any(contains(w, pattern) for pattern in patterns)
                    for w in product(ascii_lowercase, repeat=n)
                )
                self.assertEqual(rule.evaluate(n), count)
        self.assertEqual(int_answer('ndpcc', 1000, 'a b c'), pow(23, 1000, MOD))

    def test_banknotes(self):
        # BFS over amounts. Both paying and receiving one note cost one step.
        dist = [-1] * 1001
        dist[0] = 0
        queue = [0]
        for x in queue:
            for step in (1, 10, 100, 1000, -1, -10, -100, -1000):
                y = x + step
                if 0 <= y <= 1000 and dist[y] < 0:
                    dist[y] = dist[x] + 1
                    queue.append(y)
        case = run_example('ndpcd', 2, 1, 99)
        self.assertEqual(case.stdout, '1\n2\n')
        rule = case.result
        self.assertEqual(rule.status, 'PROVEN', rule.report())
        self.assertEqual([rule.evaluate(n) for n in range(1001)], dist)
        self.assertEqual(rule.evaluate(str(10**18 - 1)), 2)
        self.assertEqual(rule.evaluate(str(10**18)), 1)

    def test_interval_language(self):
        # Prove closure on all four possible residual languages of 0*1*0*.
        model = run_example('ndpcg', (1, 1), [0], (1, 2)).result.automaton
        assert isinstance(model, MaxPlusAutomaton)
        before = list(model.initial)
        inside = model.step(before, '1')
        after = model.step(inside, '0')
        dead = [None] * model.dimension
        for state, on_zero, on_one in [
            (before, before, inside),
            (inside, after, inside),
            (after, after, dead),
            (dead, dead, dead),
        ]:
            self.assertEqual(model.output(state), None if state is dead else 0)
            self.assertEqual(model.step(state, '0'), on_zero)
            self.assertEqual(model.step(state, '1'), on_one)

    def test_mouth_updates(self):
        rng = Random(7)
        for n in (1, 2, 8):
            a = [0] * n
            queries = [(rng.randrange(n), rng.choice([0, 0, 1, 2, 10**9])) for _ in range(40)]
            case = run_example('ndpcg', (n, len(queries)), a, *((i + 1, v) for i, v in queries))
            actual = list(map(int, case.stdout.splitlines()))
            for (i, v), answer in zip(queries, actual, strict=True):
                a[i] = v
                expected = min(
                    sum(a[:l]) + a[l:r].count(0) + sum(a[r:])
                    for r in range(n + 1)
                    for l in range(r + 1)
                )
                self.assertEqual(answer, expected)

    def test_record_positions(self):
        def count(seq: Iterable[int]) -> int:
            best = total = 0
            for x in seq:
                if x > best:
                    best = x
                    total += 1
            return total

        for a in ([1], [1, 1, 1], [1, 2, 3, 4], [2, 1, 2, 3, 1, 3], [1, 1, 1, 2, 3]):
            expected = Counter((count(p), count(p[::-1])) for p in set(permutations(a)))
            for l in range(1, len(set(a)) + 2):
                for r in range(1, len(set(a)) + 2):
                    self.assertEqual(int_answer('ndpci', (len(a), l, r), a), expected[l, r])

    def test_column_factors(self):
        # D² = (1 + x)D - xI for the dot matrix. A bar returns to
        # state zero with factors 2 and 1 + x after zero and one dot.
        # Hence a run of w dots and a bar multiplies by 1 + x**w.
        model = run_example('ndpcj', (1, 1, 1), [1]).result.automaton
        assert isinstance(model, FPSAutomaton)
        self.assertEqual(model.final, ((1,), (1,)))
        self.assertEqual(model.matrices['.'], (((), (1,)), ((0, MOD - 1), (1, 1))))
        self.assertEqual(model.matrices['|'], (((2,), ()), ((1, 1), ())))

    def test_binary_carries(self):
        for a, s in [([1], 5), ([2, 3, 2], 4), ([1, 2, 5, 7], 6)]:
            counts = Counter(
                sum(x * c for x, c in zip(a, values))
                for values in product(range(s + 1), repeat=len(a))
                if sum(values) == s
            )
            for t in (1, min(a) * s, sum(a), max(a) * s, max(a) * s + 1):
                self.assertEqual(int_answer('ndpcj', (len(a), s, t), a), counts[t])
        s = 10**18
        self.assertEqual(int_answer('ndpcj', (20, s, s), [1] * 20), comb(s + 19, 19) % MOD)

    def test_submask_order(self):
        rng = Random(13)
        for n in (1, 2, 4, 7):
            s = ''.join(rng.choices('123456789', k=1 << n))
            answer = 0
            for mask in range(1 << n):
                text = ''.join(s[i] for i in range(mask + 1) if i & mask == i)
                answer += (int(text) % MOD) ^ mask
            self.assertEqual(int_answer('ndpcm', n, s), answer)
