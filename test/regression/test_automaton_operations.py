from itertools import product
import unittest

from cplib.mathematics import WeightedAutomaton
from cplib.tools.auto_dp import auto_dp


class AggregationTest(unittest.TestCase):
    def test_contexts(self):
        model = auto_dp(lambda w: sum((i+1)*x for i, x in enumerate(w))+7,
                        [2, 3], kind='word', dimension_bound=3, mod=101)
        for n in range(6):
            for w in product([2, 3], repeat=n):
                f = model.evaluate
                self.assertEqual(model.prefix_values(iter(w)), [f(w[:i]) for i in range(n+1)])
                self.assertEqual(model.suffix_values(iter(w)), [f(w[i:]) for i in range(n+1)])
                self.assertEqual(model.remove_each(iter(w)), [f(w[:i]+w[i+1:]) for i in range(n)])
                self.assertEqual(model.replace_each(iter(w), 3), [f(w[:i]+(3,)+w[i+1:]) for i in range(n)])
                for letters in [(), (3, 2, 3), (2, 3)]:
                    expected = [[f(w[:i]+(c,)+w[i+1:]) for c in letters] for i in range(n)]
                    self.assertEqual(model.evaluate_replacements(iter(w), iter(letters)), expected)
                self.assertEqual(model.evaluate_replacements(w), expected)
                total = sum(f(w[i:j]) for i in range(n) for j in range(i+1, n+1))
                self.assertEqual(model.sum_substrings(iter(w)), total % 101)

    def test_zero(self):
        zero = WeightedAutomaton([], {'a': []}, [])
        self.assertEqual(zero.prefix_values('aa'), [0]*3)
        self.assertEqual(zero.suffix_values('aa'), [0]*3)
        self.assertEqual(zero.remove_each('a'), [0])
        self.assertEqual(zero.evaluate_replacements('aa'), [[0], [0]])
        self.assertEqual(zero.sum_substrings('aa'), 0)


class CompositionTest(unittest.TestCase):
    def test_arithmetic(self):
        a = auto_dp(lambda w: w.count('a'), 'ab', kind='word', dimension_bound=2)
        b = auto_dp(lambda w: w.count('b'), 'ba', kind='word', dimension_bound=2)
        length = auto_dp(len, 'ab', kind='word', dimension_bound=2)
        self.assertTrue((a+b).equivalent(length))
        self.assertTrue((length-b).equivalent(a))
        square = (a+b)**2
        self.assertTrue(square.equivalent(a**2+a*b+b*a+b**2))
        self.assertEqual(square.status, 'PROVEN')
        self.assertEqual(square.minimize().fit.automaton.dimension, 3)
        self.assertEqual((a-a).minimize().fit.automaton.dimension, 0)
        self.assertEqual((a**0).evaluate(''), 1)
        self.assertEqual((a**3).evaluate('aaaba'), 64)
        self.assertEqual(a.counterexample(a**0), ())
        self.assertEqual((a*b).counterexample(a-a), ('a', 'b'))
        self.assertIsNone(square.counterexample(square.minimize()))
        self.assertIn('input()', (a*b).minimize().generate_code())
        empirical = auto_dp(len, 'ab', kind='word', checks=[('a'*100, 100)])
        self.assertEqual(empirical.status, 'VALIDATED')
        self.assertEqual((a+empirical).status, 'CONJECTURED')
        with self.assertRaises(ValueError):
            a**-1

    def test_minimal(self):
        from random import Random
        rng = Random(73)
        for d in range(5):
            def vector():
                return [rng.randrange(3) for _ in range(d)]
            for _ in range(10):
                a = WeightedAutomaton(vector(), {x: [vector() for _ in range(d)] for x in [1, 2]}, vector(), 3)
                b = a.reverse()
                self.assertTrue(a.equivalent(b.reverse()))
                m = (a+a).minimize()
                self.assertTrue(m.equivalent(a+a))
                self.assertLessEqual(m.dimension, d)
                self.assertEqual(m.minimize().dimension, m.dimension)
                witness = a.counterexample(b)
                for n in range(5):
                    for w in product([1, 2], repeat=n):
                        self.assertEqual(b.evaluate(w), a.evaluate(w[::-1]))
                        self.assertEqual(m.evaluate(w), 2*a.evaluate(w) % 3)
                        if a.evaluate(w) != b.evaluate(w):
                            self.assertIsNotNone(witness)
                            self.assertLessEqual(len(witness), n)
                if witness is not None:
                    self.assertNotEqual(a.evaluate(witness), b.evaluate(witness))

    def test_errors(self):
        a = WeightedAutomaton([1], {'a': [[2]]}, [2], 4)
        self.assertEqual((a*a).evaluate('a'), 0)
        with self.assertRaises(ValueError):
            a.minimize()
        with self.assertRaises(ValueError):
            a.equivalent(a)
        with self.assertRaises(ValueError):
            a + WeightedAutomaton([], {'a': []}, [], 3)
        with self.assertRaises(ValueError):
            a * WeightedAutomaton([], {'b': []}, [], 4)
        r = auto_dp(len, 'ab', objective='max')
        with self.assertRaises(ValueError):
            r.sum_substrings('abb')
        with self.assertRaises(ValueError):
            r.reverse()
