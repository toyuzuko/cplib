from itertools import permutations, product
from math import gcd, prod
from random import Random
import unittest
from unittest.mock import patch

from cplib.datastructure import SegmentTree
from cplib.mathematics import (
    BitSet, LinearAlgebraFp, LUFactorization, MatrixBit, MatrixMod, MaxPlusAutomaton,
    SparseMatrixMod, score_power, score_product,
)
from cplib.mathematics.convolution import ConvolutionMod, set_convolution_mod
from cplib.mathematics.polynomial import FormalPowerSeriesMod as FPS
from cplib.string import AutomatonDP, count_avoiding


def entries(a):
    n, m = a.shape
    return [[a[i, j] for j in range(m)] for i in range(n)]


class MatrixExtensionsTest(unittest.TestCase):
    def setUp(self):
        self.settings = [(cls, name, vars(cls).get(name)) for cls in
                         (MatrixMod, LinearAlgebraFp, SparseMatrixMod) for name in ('_mod', '_is_prime')]
        self.fps = FPS.get_mod()
        self.ntt = ConvolutionMod.get_mod()

    def tearDown(self):
        for cls, name, value in self.settings:
            if value is not None:
                setattr(cls, name, value)
            elif name in vars(cls):
                delattr(cls, name)
        if self.fps != FPS.get_mod():
            FPS.set_mod(self.fps)
        if self.ntt != ConvolutionMod.get_mod():
            set_convolution_mod(self.ntt)

    def test_ring_powers_and_permanent(self):
        rng = Random(31)
        for mod in (1, 2, 6, 17, 998244353, 2**31-1):
            MatrixMod.set_mod(mod)
            for n in range(7):
                raw = [[rng.randrange(-mod, 2*mod) for _ in range(n)] for _ in range(n)]
                a = MatrixMod(n, n, raw)
                v = [rng.randrange(-mod, mod) for _ in range(n)]
                self.assertEqual(a.trace(), sum(raw[i][i] for i in range(n)) % mod)
                expected = sum(prod(raw[i][j] for i, j in enumerate(order))
                               for order in permutations(range(n))) % mod
                self.assertEqual(a.permanent(), expected)
                p, s = MatrixMod.identity(n), MatrixMod(n, n)
                for k in range(15):
                    power, total = a.power_sum(k)
                    self.assertEqual(entries(power), entries(p))
                    self.assertEqual(entries(total), entries(s))
                    self.assertEqual(a.pow_vec(k, v), p.matvec(v))
                    p, s = p*a, s+p
                self.assertEqual(entries(a), raw)
        MatrixMod.set_mod(6)
        self.assertEqual(MatrixMod(2, 2, [[2, 3], [3, 2]]).determinant(), 1)
        a = MatrixMod(1, 1, [[-2]])
        x = a**1
        self.assertEqual(x[0, 0], 4)
        x[0, 0] = 9
        self.assertEqual(a[0, 0], -2)

    def test_inverse_over_rings(self):
        rng = Random(38)
        for cls in (MatrixMod, LinearAlgebraFp):
            cls.set_mod(6)
            a = cls(2, 2, [[2, 3], [3, 2]])
            self.assertEqual(entries(~a), entries(a))
            with self.assertRaises(ValueError):
                ~cls(2, 3)
            for mod in (1, 4, 6, 8, 12, 97, 10**9):
                cls.set_mod(mod)
                for n in range(7):
                    unit = entries(cls.identity(n))
                    for _ in range(15):
                        raw = [[rng.randrange(-mod, 2*mod) for _ in range(n)] for _ in range(n)]
                        a = cls(n, n, raw)
                        det = sum((-1)**sum(order[i] > order[j] for i in range(n) for j in range(i+1, n))
                                  * prod(raw[i][j] for i, j in enumerate(order))
                                  for order in permutations(range(n)))
                        self.assertEqual(a.determinant(), det % mod)
                        if gcd(det, mod) == 1:
                            inv = ~a
                            self.assertIsInstance(inv, cls)
                            self.assertEqual(entries(a*inv), unit)
                            self.assertEqual(entries(inv*a), unit)
                        else:
                            with self.assertRaises(ValueError):
                                ~a
                        self.assertEqual(entries(a), raw)

    def test_block_product_and_raw_entries(self):
        rng = Random(32)
        for mod in (998244353, 1 << 30, 2**31-1, 2**31, 2**31+1):
            MatrixMod.set_mod(mod)
            n, p, m = 65, 69, 67
            raw = [[rng.randrange(-mod, 2*mod) for _ in range(p)] for _ in range(n)]
            raw[0] = [0]*(p-1) + [1 << 90]
            a = MatrixMod(n, p, raw)
            b = MatrixMod(p, m, [[rng.randrange(mod) for _ in range(m)] for _ in range(p)])
            c = a*b
            for i, row in enumerate(raw):
                self.assertEqual([c[i, j] for j in range(m)], b.transpose_matvec(row))
            v = list(range(p))
            self.assertEqual(a.matvec(v), [sum(x*y for x, y in zip(row, v)) % mod for row in raw])

    def test_row_spaces_and_solves(self):
        rng = Random(33)
        for mod in (2, 7):
            LinearAlgebraFp.set_mod(mod)
            for _ in range(80):
                n, m = rng.randrange(8), rng.randrange(10)
                raw = [[rng.randrange(-mod, mod) for _ in range(m)] for _ in range(n)]
                x = [rng.randrange(mod) for _ in range(m)]
                for cls in (LinearAlgebraFp, MatrixBit) if mod == 2 else (LinearAlgebraFp,):
                    a = cls(n, m, raw)
                    reduced, pivots = a.rref()
                    self.assertEqual(pivots, sorted(set(pivots)))
                    self.assertEqual(len(pivots), a.rank())
                    for i in range(n):
                        for j, col in enumerate(pivots):
                            self.assertEqual(reduced[i, col], int(i == j))
                        if i < len(pivots):
                            self.assertTrue(all(reduced[i, j] == 0 for j in range(pivots[i])))
                        else:
                            self.assertTrue(all(reduced[i, j] == 0 for j in range(m)))
                    self.assertEqual(entries(reduced.rref()[0]), entries(reduced))
                    b = a.matvec(x)
                    solution = a.solve_one(b)
                    general = a.linear_equations(b)
                    self.assertEqual(solution, general.particular_solution)
                    self.assertEqual(a.matvec(solution), b)
                    self.assertEqual(a.null_space(), general.basis_vectors)
                    self.assertEqual(len(general.basis_vectors), m-len(pivots))
                    for v in general.basis_vectors:
                        self.assertEqual(a.matvec(v), [0]*n)
                        self.assertEqual(reduced.matvec(v), [0]*n)

    def test_lu_multiple_rhs_and_snapshot(self):
        rng = Random(34)
        for mod in (2, 5, 998244353):
            LinearAlgebraFp.set_mod(mod)
            for n in range(9):
                for _ in range(12):
                    a = LinearAlgebraFp(n, n, [[rng.randrange(mod) for _ in range(n)] for _ in range(n)])
                    det = a.determinant()
                    if not det:
                        with self.assertRaises(ValueError):
                            a.factorize()
                        continue
                    lu = a.factorize()
                    self.assertIsInstance(lu, LUFactorization)
                    saved = +a
                    if n:
                        a[0, 0] += 1
                    self.assertEqual(lu.determinant(), det)
                    for t in (0, 1, 4):
                        b = LinearAlgebraFp(n, t, [[rng.randrange(-mod, mod) for _ in range(t)] for _ in range(n)])
                        ans = lu.solve_many(b)
                        self.assertEqual(ans.shape, (n, t))
                        self.assertEqual(entries(saved*ans), entries(b.times(1)))
                        if t:
                            self.assertEqual(lu.solve([b[i, 0] for i in range(n)]), [ans[i, 0] for i in range(n)])
        LinearAlgebraFp.set_mod(5)
        lu = LinearAlgebraFp(2, 2, [[0, 1], [2, 0]]).factorize()
        LinearAlgebraFp.set_mod(7)
        self.assertEqual(lu.solve([2, 1]), [3, 2])
        with self.assertRaises(ValueError):
            lu.solve_many(LinearAlgebraFp.identity(2))
        with self.assertRaises(ValueError):
            lu.solve([1])

    def test_adjugate_column_and_row_swaps(self):
        LinearAlgebraFp.set_mod(2)
        for values in product(range(2), repeat=9):
            a = LinearAlgebraFp(3, 3, [list(values[i:i+3]) for i in range(0, 9, 3)])
            self.assertEqual(entries(a.adjugate()), [[a.cofactor(j, i) for j in range(3)] for i in range(3)])

    def test_minimum_polynomials_and_long_powers(self):
        LinearAlgebraFp.set_mod(5)
        a = LinearAlgebraFp(3, 3, [[2, 1, 0], [0, 2, 0], [0, 0, 2]])
        self.assertEqual(a.minimum_polynomial(), [4, 1, 1])
        self.assertEqual(a.vector_minimum_polynomial([1, 0, 0]), [3, 1])
        self.assertEqual(a.vector_minimum_polynomial([0, 1, 0]), [4, 1, 1])
        self.assertEqual(a.vector_minimum_polynomial([0, 0, 0]), [1])
        self.assertEqual(LinearAlgebraFp(0, 0).minimum_polynomial(), [1])
        for mod in (2, 998244353):
            LinearAlgebraFp.set_mod(mod)
            n = 99
            a = LinearAlgebraFp(n, n)
            for i in range(n):
                a[(i+1) % n, i] = 1
            v = [1] + [0]*(n-1)
            k = 10**30 + 17
            w = [int(i == k % n) for i in range(n)]
            self.assertEqual(a.pow_vec(k, v), w)
            self.assertEqual(a.pow_vec(k, [0]*n), [0]*n)
            self.assertEqual(a.bilinear_power(k, w, v), 1)

    def test_bilinear_and_sparse_shortcuts(self):
        rng = Random(35)
        for mod in (2, 5, 998244353):
            LinearAlgebraFp.set_mod(mod)
            SparseMatrixMod.set_mod(mod)
            for n in range(6):
                raw = [[rng.randrange(mod) for _ in range(n)] for _ in range(n)]
                a = LinearAlgebraFp(n, n, raw)
                b = SparseMatrixMod(n, n, [(i, j, raw[i][j]) for i in range(n) for j in range(n)])
                self.assertEqual(b.shape, a.shape)
                u, v = [[rng.randrange(-mod, mod) for _ in range(n)] for _ in range(2)]
                for k in (0, 2, 11, 10**9):
                    expected = sum(x*y for x, y in zip(u, (a**k).matvec(v))) % mod
                    for matrix in (a, b):
                        FPS.set_mod(7)
                        self.assertEqual(matrix.bilinear_power(k, u, v), expected)
                with patch('cplib.mathematics.matrix.SystemRandom', side_effect=AssertionError):
                    self.assertEqual(b.pow_vec(2*n, v), (a**(2*n)).matvec(v))
                    if n:
                        self.assertEqual(b.apply_polynomial_to_vector([0, 1], v), a.matvec(v))
        b = SparseMatrixMod(2, 2, [(0, 1, 3), (1, 0, 2)])
        with patch('cplib.mathematics.matrix.SystemRandom', return_value=Random(36)):
            self.assertEqual(b.solve([6, 2]), [1, 2])
            self.assertEqual(b.solve([0, 0]), [0, 0])
            with self.assertRaises(ValueError):
                SparseMatrixMod(2, 2).solve([1, 0])
        with self.assertRaises(ValueError):
            b.pow_vec(1, [1, 2], annihilating_polynomial=[1])

    def test_bit_tables_and_boolean_paths(self):
        rng = Random(37)
        bits = BitSet(128, 5)
        for i in range(0, 128, 3):
            bits.add(i)
        copied = bits.repacked(63)
        self.assertEqual(str(bits), str(copied))
        copied.discard(0)
        self.assertIn(0, bits)
        for p in (62, 63, 64, 71):
            a = MatrixBit(256, p, [[rng.randrange(2) for _ in range(p)] for _ in range(256)])
            b = MatrixBit(p, 65, [[rng.randrange(2) for _ in range(65)] for _ in range(p)])
            c = a*b
            for j in range(65):
                self.assertEqual([c[i, j] for i in range(256)], a.matvec([b[i, j] for i in range(p)]))
        g = MatrixBit(4, 4, [[0, 1, 1, 0], [0, 0, 0, 1], [0, 0, 0, 1], [0, 0, 0, 0]])
        self.assertEqual((g**2)[0, 3], 0)
        self.assertEqual(g.boolean_power(2)[0, 3], 1)
        self.assertEqual(g.boolean_power(3)[0, 3], 0)
        self.assertEqual(entries(g.boolean_power(0)), entries(MatrixBit.identity(4)))
        self.assertEqual(entries(g**0), entries(MatrixBit.identity(4)))

    def test_scores_and_ordered_products(self):
        x = [[None, 3, -1, None], [None, None, None, 4], [None, None, None, 2], [None]*4]
        self.assertEqual(score_power(x, 2)[0][3], 1)
        self.assertEqual(score_power(x, 2, maximize=True)[0][3], 7)
        self.assertEqual(score_power(x, 3)[0][3], None)
        self.assertEqual(score_product([[2, 3]], [[None], [-1]]), [[2]])
        self.assertEqual(score_power([[None]], 0), [[0]])
        machine = MaxPlusAutomaton([0, None, None, None], {'x': x}, [None, None, None, 0])
        t = machine.matrices['x']
        self.assertEqual(machine.evaluate_product(machine.compose(t, t)), 7)
        MatrixMod.set_mod(97)
        add = MatrixMod(2, 2, [[1, 3], [0, 1]])
        scale = MatrixMod(2, 2, [[2, 0], [0, 1]])
        tree = SegmentTree(2, MatrixMod.then, MatrixMod.identity(2))
        tree.build([add, scale])
        self.assertEqual(tree.prod(0, 2).matvec([4, 1]), [14, 1])
        tree.set(0, scale)
        self.assertEqual(tree.prod(0, 2).matvec([4, 1]), [16, 1])

    def test_automaton_totals(self):
        dp = AutomatonDP([[0, 1], [0, -1]])
        for mod in (1, 6, 7, 998244353):
            FPS.set_mod(max(2, mod))
            for length in (0, 1, 7, 60):
                self.assertEqual(dp.count_total(length, mod, start=1, power=True),
                                 sum(dp.counts(length, mod, start=1)) % mod)
                self.assertEqual(count_avoiding(length, ['bb'], 'ab', mod, power=True),
                                 sum(dp.counts(length, mod)) % mod)
            self.assertEqual(FPS.get_mod(), max(2, mod))

    def test_errors(self):
        for cls in (LinearAlgebraFp, MatrixBit):
            a = cls(2, 3)
            for op in (lambda: a.solve_one([1, 0]), lambda: a.solve_one([]),
                       lambda: a.matvec([1]), lambda: a**2, lambda: cls(0, 0)**-1):
                with self.assertRaises(ValueError):
                    op()
        a = LinearAlgebraFp(2, 3)
        for op in (a.trace, a.permanent, a.factorize, lambda: a.pow_vec(1, [1]*3),
                   lambda: a.power_sum(1), lambda: a.bilinear_power(2, [], []),
                   lambda: a.vector_minimum_polynomial([]), lambda: a.transpose_matvec([]),
                   lambda: a.identity(2).power_sum(-1), lambda: a.identity(2).pow_vec(-1, [0, 0]),
                   lambda: score_power([], -1), lambda: score_product([[1]], []),
                   lambda: score_power([[1], []], 2), lambda: BitSet(4).repacked(0),
                   lambda: MatrixBit(2, 3).boolean_power(0)):
            with self.assertRaises(ValueError):
                op()
        LinearAlgebraFp.set_mod(6)
        a = LinearAlgebraFp.identity(2)
        for op in (a.factorize, a.rref, a.null_space, a.minimum_polynomial,
                   lambda: a.bilinear_power(0, [1, 2], [1, 2])):
            with self.assertRaises(NotImplementedError):
                op()


if __name__ == '__main__':
    unittest.main()
