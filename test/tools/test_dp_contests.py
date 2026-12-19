"""Cross-check auto_dp examples against small independent enumerations."""

from itertools import combinations, permutations, product
from math import prod
from random import Random
import unittest

from test.tools._auto_dp_example import int_answer, run_example

MOD = 10**9+7


class ContestExamplesTest(unittest.TestCase):
    def test_scored_words(self):
        rng = Random(104)
        for n in range(2, 9):
            h = [rng.randrange(1, 10001) for _ in range(n)]
            for k in range(1, min(4, n)+1):
                costs = []
                for mask in range(1 << (n-2)):
                    route = [0]+[i+1 for i in range(n-2) if mask >> i & 1]+[n-1]
                    if max(b-a for a, b in zip(route, route[1:])) <= k:
                        costs.append(sum(abs(h[b]-h[a]) for a, b in zip(route, route[1:])))
                self.assertEqual(int_answer('dpb', (n, k), h), min(costs))
                if k == 2:
                    self.assertEqual(int_answer('dpa', n, h), min(costs))
        days = [[rng.randrange(1, 100) for _ in range(3)] for _ in range(6)]
        expected = max(sum(row[j] for row, j in zip(days, seq))
                       for seq in product(range(3), repeat=6)
                       if all(a != b for a, b in zip(seq, seq[1:])))
        self.assertEqual(int_answer('dpc', len(days), *days), expected)

    def test_skip_transitions(self):
        rule = run_example('dpa', 3, [1, 5, 3]).result
        machine = rule.fit.automaton
        landed = list(machine.initial)
        skipped = machine.step(landed, '1')
        for state in (landed, skipped):
            self.assertEqual(machine.output(state), 0)
            self.assertEqual(machine.step(state, '0'), landed)
        self.assertEqual(machine.step(skipped, '1'), [None]*machine.dimension)

    def test_vacation_transitions(self):
        # Every prefix is empty, ends with one of the three actions, or
        # contains an illegal repetition. Verify closure on all five cases.
        rule = run_example('dpc', 1, (1, 2, 3)).result
        self.assertEqual(rule.method, 'max_plus')
        m = rule.fit.automaton
        states = {c: m.step(m.initial, c) for c in 'ABC'}
        dead = [None]*m.dimension
        for last, state in [('', m.initial), *states.items()]:
            self.assertEqual(m.output(state), 0)
            for c in 'ABC':
                self.assertEqual(m.step(state, c), dead if last == c else states[c])
        self.assertIsNone(m.output(dead))
        for c in 'ABC':
            self.assertEqual(m.step(dead, c), dead)

    def test_grid(self):
        grid = ['....', '..#.', '#...', '....']
        count = 0
        for down in combinations(range(6), 3):
            y = x = 0
            for i in range(6):
                y += i in down
                x += i not in down
                if grid[y][x] == '#':
                    break
            else:
                count += 1
        self.assertEqual(int_answer('dph', (4, 4), *grid), count)

    def test_probabilities(self):
        points = [1, 15, 90, 2, 78, 55, 99, 39, 61]
        hits = sum(prod(p if b else 100-p for p, b in zip(points, bits))
                   for bits in product(range(2), repeat=9) if sum(bits) >= 5)
        case = run_example('dpi', len(points), [f'0.{p:02d}' for p in points])
        self.assertAlmostEqual(float(case.stdout), hits / 100**9)
        for d in (1, 7, 18, 100):
            expected = sum(prod(a) % d == 0 for a in product(range(1, 7), repeat=4)) / 6**4
            self.assertAlmostEqual(float(run_example('tdpcd', (4, d)).stdout), expected)

    def test_walks(self):
        self.assertEqual(int_answer('dpr', (2, 10**18), [0, 0], [0, 0]), 0)
        self.assertEqual(int_answer('dpr', (2, 10**18), [0, 1], [1, 0]), 2)
        self.assertEqual(int_answer('tdpcm', (10**9, 1), [0]), 1)
        # A triangle has two simple routes between distinct rooms.
        self.assertEqual(int_answer('tdpcm', (3, 3), [0, 1, 1], [1, 0, 1], [1, 1, 0]), 41)

    def test_subtrees(self):
        edges = [(0, 3), (3, 1), (1, 2), (3, 4), (2, 6), (5, 2), (7, 3)]
        n = len(edges)+1
        counts = [0]*n
        for mask in range(1, 1 << n):
            nodes = {i for i in range(n) if mask >> i & 1}
            seen = {min(nodes)}
            for _ in range(n):
                for a, b in edges:
                    if a in nodes and b in nodes and (a in seen or b in seen):
                        seen.update((a, b))
            if seen == nodes:
                for i in nodes:
                    counts[i] += 1
        case = run_example('dpv', (n, 12), *((u + 1, v + 1) for u, v in edges))
        self.assertEqual(list(map(int, case.stdout.splitlines())), [x % 12 for x in counts])
        self.assertEqual(int_answer('tdpcp', (3, 2), (1, 2), (2, 3)), 0)
        # Two paths correspond to any four endpoints on a line.
        self.assertEqual(int_answer('tdpcp', (8, 2), *((i, i + 1) for i in range(1, 8))), 70)
        self.assertEqual(int_answer('tdpcp', (8, 2), *((1, i) for i in range(2, 9))), 0)

    def test_stationary(self):
        for k in (2, 3, 5, 9):
            expected = sum('1'*k not in '1'+''.join(s)+'1' for s in product('01', repeat=7))
            self.assertEqual(int_answer('tdpcf', (9, k)), expected)
        self.assertEqual(int_answer('tdpcf', (513, 513)), (pow(2, 511, MOD)-1) % MOD)
        self.assertEqual(int_answer('tdpct', (1000, 1)), 1)
        self.assertEqual(int_answer('tdpct', (4, 7)), 13)
        self.assertEqual(int_answer('tdpce', 7, '1200'), sum(sum(map(int, str(x))) % 7 == 0
                                               for x in range(1, 1201)))

    def test_products(self):
        self.assertEqual(int_answer('tdpca', 100, [100] * 100), 101)
        self.assertEqual(int_answer('tdpca', 3, [2, 2, 7]), 6)
        for s in ('aaaa', 'abca', 'aabbcc', 'aaabbbc'):
            expected = sum(all(a != b for a, b in zip(p, p[1:])) for p in set(permutations(s)))
            self.assertEqual(int_answer('tdpco', [s.count(c) for c in 'abc'] + [0] * 23), expected)

    def test_concatenation(self):
        for words in (['0'], ['0', '1', '01', '00'], ['000', '001', '10', '101']):
            generated = {''}
            for _ in range(8):
                generated |= {s+t for s in generated for t in words if len(s+t) <= 8}
            self.assertEqual(int_answer('tdpcq', (len(words), 8), *words), sum(len(s) == 8 for s in generated))

    def test_connectivity(self):
        h, w = 3, 4
        total = 0
        for mask in range(1 << (h*w-2)):
            black = {(0, 0), (h-1, w-1)}
            black.update(divmod(i+1, w) for i in range(h*w-2) if mask >> i & 1)
            todo = [(0, 0)]
            seen = set(todo)
            for y, x in todo:
                for p in ((y-1, x), (y+1, x), (y, x-1), (y, x+1)):
                    if p in black and p not in seen:
                        seen.add(p)
                        todo.append(p)
            total += (h-1, w-1) in seen
        self.assertEqual(int_answer('tdpcs', (h, w)), total)
