from itertools import combinations, repeat
from random import Random
import unittest

from cplib.mathematics import (
    AdditiveFFT,
    BinaryExtensionField,
    BinaryField8,
    BinaryField16,
    BinaryField64,
    FormalPowerSeriesBinaryField as FPS,
    FormalPowerSeriesBinaryField64,
    MatrixBinaryField as Matrix,
    MatrixBinaryField64,
    ReedSolomon,
    berlekamp_massey_binary,
    evaluate_linear_recurrence_binary,
    extrapolate_linear_recurrence_binary,
)
from cplib.mathematics.convolution import BinaryField64 as OriginalField
from cplib.mathematics.finite_field import BinaryField64 as MovedField
from cplib.string import DynamicRollingHashBinaryField64 as DynamicHash
from cplib.string import RollingHashBinaryField64 as Hash, RollingHashMersenneMod


class BinaryFieldTest(unittest.TestCase):
    def test_irreducibility_and_inverses(self):
        for m, count in enumerate((2, 1, 2, 3, 6, 9, 18, 30), 1):
            found = 0
            for p in range(1 << m, 2 << m):
                try:
                    f = BinaryExtensionField(m, p)
                except ValueError:
                    continue
                found += 1
                for x in range(1, 1 << m):
                    self.assertEqual(f.multiply(x, f.inv(x)), 1)
            self.assertEqual(found, count)
        for degree, modulus in [(0, 1), (3, 6), (3, -11), (4, 0b10101), (5, 0b100000)]:
            with self.assertRaises(ValueError):
                BinaryExtensionField(degree, modulus)

    def test_specializations(self):
        self.assertIs(OriginalField, MovedField)
        self.assertIs(BinaryField64, MovedField)
        rng = Random(1234)
        for f in (BinaryField8, BinaryField16, BinaryField64):
            generic = BinaryExtensionField(f.degree, f.modulus)
            for _ in range(300):
                x, y = (rng.randint(-2**80, 2**80) for _ in range(2))
                self.assertEqual(f.multiply(x, y), generic.multiply(x, y))
                self.assertEqual(f.square(x), generic.multiply(x, x))
                self.assertEqual(f.add(x, y), (x ^ y) & f.mask)
                self.assertEqual(f.pow(x, 37), generic.pow(x, 37))
                if y & f.mask:
                    self.assertEqual(f.divide(x, y), generic.divide(x, y))
            for g in (f, generic):
                self.assertEqual(g.pow(0, 0), 1)
                with self.assertRaises(ZeroDivisionError):
                    g.divide(1, g.mask+1)
                with self.assertRaises(ValueError):
                    g.pow(1, -1)

    def test_additive_fft(self):
        rng = Random(33)
        for f in (BinaryExtensionField(1, 3), BinaryExtensionField(5, 37),
                  BinaryField8, BinaryField16, BinaryField64):
            for lg in range(min(f.degree, 6)+1):
                n = 1 << lg
                fft = AdditiveFFT(n, field=f)
                xs = fft.points
                self.assertEqual(len(set(xs)), n)
                a = [rng.getrandbits(f.degree) for _ in range(n//2+1)]
                expected = []
                for x in xs:
                    v = 0
                    for y in reversed(a):
                        v = f.multiply(v, x) ^ y
                    expected.append(v)
                self.assertEqual(fft.forward(a), expected)
                self.assertEqual(fft.inverse(expected), a+[0]*(n-len(a)))
                self.assertEqual(fft.forward([]), [0]*n)
                b = [rng.getrandbits(f.degree) for _ in range(n+1-len(a))]
                product = [0]*n
                for i, x in enumerate(a):
                    for j, y in enumerate(b):
                        product[i+j] ^= f.multiply(x, y)
                self.assertEqual(fft.convolution(a, b), product)
                self.assertEqual(fft.convolution([], b), [])
        for n in (0, 3, 512):
            with self.assertRaises(ValueError):
                AdditiveFFT(n, field=BinaryField8)
        fft = AdditiveFFT(2)
        with self.assertRaises(ValueError):
            fft.inverse([1])
        with self.assertRaises(ValueError):
            fft.forward([1, 2, 3])
        with self.assertRaises(ValueError):
            fft.convolution([1, 2], [2, 3])


class BinaryAlgebraTest(unittest.TestCase):
    def test_matrix_equations(self):
        self.assertIs(MatrixBinaryField64, Matrix)
        for f in (BinaryExtensionField(3, 11), BinaryField8, BinaryField16, BinaryField64):
            a = Matrix(2, 3, [[0, 1, 3], [2, 7, 4]], field=f)
            reduced, pivots = a.rref()
            self.assertEqual(pivots, [0, 1])
            self.assertEqual(reduced.matvec([2, 4, 0]), [2, 4])
            solution = a.linear_equations([4, 5])
            self.assertEqual(solution.dimension, 1)
            self.assertEqual(a.matvec(solution.particular_solution), [4, 5])
            self.assertEqual(solution.particular_solution, a.solve_one([4, 5]))
            self.assertEqual(a.null_space(), solution.basis_vectors)
            self.assertEqual(a.matvec(solution.basis_vectors[0]), [0, 0])
            b = Matrix(2, 2, [[0, 3], [2, 1]], field=f)
            self.assertEqual(b.determinant(), f.multiply(3, 2))
            self.assertEqual((b * ~b).matvec([4, 3]), [4, 3])
            self.assertEqual((b-b).rank(), 0)
            b[0, 1] = f.mask+1
            self.assertEqual(b.determinant(), 0)
            with self.assertRaises(ValueError):
                ~b
            with self.assertRaises(ValueError):
                b.solve_one([1, 0])
            with self.assertRaises(ValueError):
                a.determinant()
        self.assertEqual(Matrix(0, 0).determinant(), 1)
        self.assertEqual(Matrix(0, 2).null_space(), [[1, 0], [0, 1]])
        with self.assertRaises(ValueError):
            Matrix(1, 1, field=BinaryField8) * Matrix(1, 1)

    def test_distant_terms(self):
        rng = Random(42)
        for f in (BinaryExtensionField(1, 3), BinaryField8, BinaryField16, BinaryField64):
            n = 4
            def vector():
                return [rng.getrandbits(f.degree) for _ in range(n)]
            a = Matrix(n, n, [vector() for _ in range(n)], field=f)
            u, v = vector(), vector()
            for k in [0, 1, 8, 100, 10**18]:
                direct = (a**k).matvec(v)
                self.assertEqual(a.pow_vec(k, v), direct)
                total = 0
                for x, y in zip(u, direct):
                    total ^= f.multiply(x, y)
                self.assertEqual(a.bilinear_power(u, v, k), total)
        self.assertEqual(berlekamp_massey_binary([1, 0, 0, 0]), [1, 0])
        self.assertEqual(berlekamp_massey_binary([0]*12), [1])
        self.assertEqual(extrapolate_linear_recurrence_binary(repeat(7), 10**9, order_bound=2), 7)
        self.assertEqual(evaluate_linear_recurrence_binary([], [], 17), 0)
        with self.assertRaises(ValueError):
            extrapolate_linear_recurrence_binary([1, 2], 12, order_bound=3)
        with self.assertRaises(ValueError):
            extrapolate_linear_recurrence_binary([1, 2, 4, 9], 12, order_bound=1)

    def test_polynomials_and_series(self):
        self.assertIs(FormalPowerSeriesBinaryField64, FPS)
        rng = Random(59)
        for f in (BinaryExtensionField(5, 37), BinaryField8, BinaryField16, BinaryField64):
            a = FPS([1]+[rng.getrandbits(f.degree) for _ in range(70)]+[1], field=f)
            b = FPS([3]+[rng.getrandbits(f.degree) for _ in range(67)]+[2], field=f)
            c = FPS([5, 1], field=f)
            self.assertEqual((a*a.inv(77)).coef[:77], [1]+[0]*76)
            self.assertEqual((a**2).coef[::2], [f.square(x) for x in a.coef])
            self.assertEqual((a**2).coef[1::2], [0]*(len(a)-1))
            q, r = divmod(a*b + c, b)
            self.assertEqual((q.coef, r.coef), (a.coef, c.coef))
            self.assertEqual((a*c).gcd((a+FPS([1], field=f))*c).coef, c.coef)
            xs = rng.sample(range(min(f.mask+1, 256)), min(80, f.mask+1))
            ys = a.multipoint_evaluation(xs)
            self.assertEqual(ys, [a.evaluate(x) for x in xs])
            if len(xs) >= len(a):
                self.assertEqual(FPS.interpolate(xs, ys, field=f).coef, a.coef)
        self.assertEqual(FPS.interpolate([], []).coef, [])
        self.assertEqual(FPS([1, 0]).gcd(FPS([])).coef, [1])
        with self.assertRaises(ValueError):
            FPS.interpolate([0, 256], [1, 2], field=BinaryField8)
        with self.assertRaises(ValueError):
            FPS([1], field=BinaryField8) + FPS([1])
        with self.assertRaises(ZeroDivisionError):
            FPS([1]) % FPS([0])
        with self.assertRaises(ZeroDivisionError):
            FPS([0]).inv()


class ReedSolomonTest(unittest.TestCase):
    def test_errors_and_erasures(self):
        code = ReedSolomon(4, 2)
        self.assertEqual(code.encode([7, 11]), [7, 12, 17, 26])
        self.assertEqual(code.decode([None, 12, None, 26]), [7, 11])
        self.assertEqual(code.repair([0, 12, 17, 26]), [7, 12, 17, 26])
        for f in (BinaryExtensionField(3, 11), BinaryField8, BinaryField16, BinaryField64):
            for systematic in (False, True):
                code = ReedSolomon(7, 3, field=f, points=[0, 4, 1, 7, 6, 2, 3], systematic=systematic)
                message = [f.mask, 3, 0]
                word = code.encode(message)
                if systematic:
                    self.assertEqual(word[:3], message)
                for errors in range(3):
                    for damaged in combinations(range(7), 4-errors):
                        symbols = word.copy()
                        for i in damaged[:errors]:
                            symbols[i] ^= 5
                        for i in damaged[errors:]:
                            symbols[i] = None
                        self.assertEqual(code.decode(symbols), message)
                        self.assertEqual(code.repair(symbols), word)

    def test_limits(self):
        code = ReedSolomon(256, 223)
        message = list(range(223))
        word = code.encode(message)
        word[:16] = [x ^ 37 for x in word[:16]]
        word[30] = None
        self.assertEqual(code.decode(word), message)
        code = ReedSolomon(2, 2)
        self.assertEqual(code.decode(code.encode([0, 0])), [0, 0])
        with self.assertRaises(ValueError):
            ReedSolomon(257, 223)
        with self.assertRaises(ValueError):
            ReedSolomon(2, 1, points=[2, 2])
        with self.assertRaises(ValueError):
            ReedSolomon(3, 2).decode([0, 0, 1])
        with self.assertRaises(ValueError):
            code.decode([0, None])
        with self.assertRaises(ValueError):
            code.encode([256, 1])
        with self.assertRaises(ValueError):
            code.decode([-1, 0])


class BinaryHashTest(unittest.TestCase):
    def test_linearity_and_comparisons(self):
        a, b = Hash([1, 5, 11]), Hash([3, 9, 7])
        self.assertEqual(a.get_hash(0, 3) ^ b.get_hash(0, 3), Hash([2, 12, 12]).get_hash(0, 3))
        text = DynamicHash('ab🚀ab')
        self.assertEqual(text.lcp(0, 3), 2)
        self.assertEqual(text.lcs(5, 2, Hash('ab')), 2)
        text.set(1, 'a')
        self.assertTrue(text.is_palindrome(0, 2))
        self.assertEqual(text.get_hash(2, 3), ord('🚀'))
        self.assertEqual(DynamicHash([]).get_hash(0, 0), 0)
        with self.assertRaises(ValueError):
            Hash('a', 3).lcp(0, 0, Hash('a', 2))
        with self.assertRaises(ValueError):
            Hash('a', 3).lcp(0, 0, RollingHashMersenneMod('a', 3))
        with self.assertRaises(ValueError):
            Hash([], 1)
        with self.assertRaises(IndexError):
            text.range_xor(0, 6, 1)

    def test_lazy_xor(self):
        rng = Random(14)
        values = [rng.getrandbits(70) for _ in range(21)]
        base = rng.getrandbits(64)
        h = DynamicHash(values, base)

        def direct(xs):
            total = 0
            for value in reversed(xs):
                total = BinaryField64.multiply(total, base) ^ (value & BinaryField64.mask)
            return total

        for step in range(80):
            l, r = sorted(rng.sample(range(22), 2))
            mask = rng.randint(-2**70, 2**70)
            if step % 4:
                h.range_xor(l, r, mask)
                for i in range(l, r):
                    values[i] ^= mask
            else:
                h.set(l, mask)
                values[l] = mask
            l, m, r = sorted(rng.sample(range(22), 3))
            static = Hash(values, base)
            expected = direct(values[l:r])
            self.assertEqual(h.get_hash(l, r), expected)
            self.assertEqual(static.get_hash(l, r), expected)
            self.assertEqual(h.get_reverse_hash(l, r), direct(values[l:r][::-1]))
            self.assertEqual(static.get_reverse_hash(l, r), h.get_reverse_hash(l, r))
            self.assertEqual(h.concat(h.get_hash(l, m), h.get_hash(m, r), m-l), expected)
