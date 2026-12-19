from itertools import product
from random import Random
import unittest

from cplib.datastructure import SegmentTree
from cplib.mathematics import (
    FormalPowerSeriesMod,
    LinearAlgebraFp,
    WeightedAutomaton,
    find_regular_sequence,
    find_weighted_automaton,
)


class WeightedAutomatonTest(unittest.TestCase):
    def test_random_recovery(self):
        rng = Random(31)
        for p in (2, 17, 998244353):
            for d in (1, 2, 3):
                for _ in range(8):
                    start = [rng.randrange(p) for _ in range(d)]
                    end = [rng.randrange(p) for _ in range(d)]
                    matrices = {c: [[rng.randrange(p) for _ in range(d)] for _ in range(d)]
                                for c in 'ab'}

                    def oracle(word):
                        v = start
                        for c in word:
                            v = [sum(x*y for x,y in zip(v, col)) % p for col in zip(*matrices[c])]
                        return sum(x*y for x, y in zip(v, end)) % p

                    # For a d-dimensional realization, words of length < d
                    # span both reachable states and observable functionals.
                    m = find_weighted_automaton(oracle, 'ab', 2*d-1, mod=p)
                    self.assertIsNotNone(m)
                    self.assertLessEqual(m.dimension, d)
                    for _ in range(6):
                        s = ''.join(rng.choices('ab', k=13))
                        self.assertEqual(m.evaluate(s), oracle(s))
                        self.assertEqual(m.evaluate_repeated(s, 5), oracle(s * 5))
                        self.assertEqual(m.evaluate_product(m.product(s)), oracle(s))

    def test_order_and_segment_tree(self):
        # Count 'ab' subsequences with noncommuting letter transitions.
        def oracle(s):
            return sum(s[:i].count('a') for i,c in enumerate(s) if c == 'b')

        m = find_weighted_automaton(oracle, 'ab', 5)
        self.assertEqual(m.dimension, 3)
        self.assertEqual(m.product(''), m.identity)
        self.assertEqual(m.evaluate_repeated('ba', 0), 0)
        n = 10**18
        self.assertEqual(m.evaluate_repeated('ab', n), n*(n+1)//2 % m.mod)
        tree = SegmentTree(5, m.compose, m.identity)
        tree.build([m.matrices[c] for c in 'ababa'])
        tree.set(2, m.matrices['b'])
        for i in range(6):
            for j in range(i, 6):
                self.assertEqual(m.evaluate_product(tree.prod(i, j)), oracle('abbba'[i:j]))

    def test_rank_zero_and_delayed_output(self):
        zero = find_weighted_automaton(lambda s: 0, 'ab', 3, max_dimension=0)
        self.assertEqual(zero.dimension, 0)
        self.assertEqual(zero.evaluate_repeated('aba', 10**20), 0)
        self.assertIsNone(find_weighted_automaton(lambda s: int(len(s) == 6), 'ab', 6))
        self.assertIsNone(find_weighted_automaton(len, 'a', 5, max_dimension=1))
        unary = find_weighted_automaton(len, 'a', 3)
        self.assertEqual(unary.evaluate('a'*100), 100)

    def test_regular_digits(self):
        for base in (2, 3, 10):
            # Noncommuting transitions, with padding on the left.
            def value(n):
                result = 0
                while n:
                    n, r = divmod(n, base)
                    result = 3*result + r
                return result
            seq = [value(i) for i in range(4*base**3 + 1)]
            m = find_regular_sequence(seq, base, mod=101)
            self.assertIsNotNone(m)
            self.assertEqual(m.evaluate('00012' if base > 2 else '00011'),
                             m.evaluate_index(base + (2 if base > 2 else 1)))
            for k in (0, 1, 2, base**10, 10**50+1234):
                self.assertEqual(m.evaluate_index(k), value(k) % 101)
            self.assertIsNone(find_regular_sequence(seq[:-1] + [seq[-1]+1], base, mod=101))

    def test_modulus_isolation(self):
        before = (FormalPowerSeriesMod.get_mod(), LinearAlgebraFp(0, 0).get_mod())
        m = find_weighted_automaton(lambda s: -s.count('a'), 'ab', mod=7)
        find_weighted_automaton(len, 'xy', mod=17)
        for w in product('ab', repeat=6):
            self.assertEqual(m.evaluate(''.join(w)), -w.count('a') % 7)
        self.assertEqual(before, (FormalPowerSeriesMod.get_mod(), LinearAlgebraFp(0, 0).get_mod()))

    def test_invalid_and_short_inputs(self):
        self.assertIsNone(find_regular_sequence([0]))
        for alphabet in ('', 'aa'):
            with self.assertRaises(ValueError):
                find_weighted_automaton(len, alphabet)
        for args in (dict(base=1), dict(max_dimension=-1), dict(mod=8)):
            with self.assertRaises(ValueError):
                find_regular_sequence([0, 1], **args)
        for matrix in ({}, {'xx': [[]]}, {'a': [[1, 0]]}):
            with self.assertRaises(ValueError):
                WeightedAutomaton([1], matrix, [1])
        m = WeightedAutomaton([1], {'a': [[2]], 'b': [[3]]}, [1])
        with self.assertRaises(ValueError):
            m.evaluate_index(-1)
        with self.assertRaises(ValueError):
            m.evaluate_repeated('a', -1)
        with self.assertRaises(KeyError):
            m.evaluate('c')

    def test_finite_alphabet(self):
        calls = []

        def oracle(xs):
            self.assertIsInstance(xs, tuple)
            calls.append(xs)
            return sum(xs)

        m = find_weighted_automaton(oracle, iter([3, 1, 3, 1]), 3)
        self.assertEqual(calls, [w for i in range(4) for w in product((3, 1), repeat=i)])
        self.assertEqual(m.alphabet, (3, 1))
        self.assertEqual(m.evaluate(iter([])), 0)
        self.assertEqual(m.evaluate_index(5), 5)  # 101 in base two selects 1, 3, 1.
        self.assertEqual(m.evaluate_repeated(iter([1, 3]), 100), 400)
        self.assertEqual(m.evaluate_product(m.product(iter([3, 3, 1]))), 7)
        self.assertEqual(m.output(m.step(m.initial, 3)), 3)
        self.assertEqual(find_weighted_automaton(sum, {5, 7}, 3).evaluate([7, 5]), 12)
        with self.assertRaises(KeyError):
            m.evaluate([2])
        with self.assertRaises(ValueError):
            find_weighted_automaton(len, iter([]))
        with self.assertRaises(TypeError):
            find_weighted_automaton(len, [[0], [1]])

    def test_paired_symbols_and_tokens(self):
        m = find_weighted_automaton(lambda w: sum(x ^ y for x, y in w),
                                    product(range(2), range(2)), 3)
        self.assertEqual(m.evaluate(zip([0, 1, 0], [0, 0, 1])), 2)
        self.assertIn((1, 0), m.matrices)
        machine = WeightedAutomaton([1], {'red': [[2]], 'blue': [[3]]}, [1])
        self.assertEqual(machine.evaluate(['blue', 'red']), 6)
        for alphabet, expected in [('ab', str), (['a', 'b'], tuple), (['abc', 'def'], tuple)]:
            def oracle(w):
                self.assertIs(type(w), expected)
                return len(w)
            self.assertEqual(find_weighted_automaton(oracle, alphabet, 3).evaluate(alphabet), 2)
