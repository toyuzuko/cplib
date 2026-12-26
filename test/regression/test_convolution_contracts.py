from math import prod
from random import Random
import unittest
from unittest.mock import patch

from cplib.mathematics import RelaxedConvolutionMod, SemiRelaxedConvolutionMod
from cplib.mathematics.finite_field import BinaryField64
from cplib.mathematics.convolution import AdditiveFFT, Convolution64bit, ConvolutionBinaryField64, ConvolutionMod, set_convolution_mod
from cplib.mathematics.factorization import PrimeFactor
from cplib.mathematics.polynomial import FormalPowerSeriesMod as FPS, polynomial_shift_sampling, sum_of_exponential_times_polynomial
from cplib.mathematics.recurrence import evaluate_linear_recurrence, enumerate_linear_recurrence
from cplib.mathematics.subset import BitwiseXorConvolution


def multiply(a: list[int], b: list[int], mod: int) -> list[int]:
    if not a or not b:
        return []
    result = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            result[i + j] = (result[i + j] + x * y) % mod
    return result


def binary_multiply(a: int, b: int) -> int:
    mask = (1 << 64) - 1
    a &= mask
    b &= mask
    result = 0
    for _ in range(64):
        if b & 1:
            result ^= a
        b >>= 1
        a = ((a << 1) ^ (0b11011 if a >> 63 else 0)) & mask
    return result


class ConvolutionContractsTest(unittest.TestCase):
    def setUp(self) -> None:
        self.fps_mod = FPS.get_mod()
        self.mod = ConvolutionMod.get_mod()
        self.threshold = FPS._sparse_threshold

    def tearDown(self) -> None:
        if FPS.get_mod() != self.fps_mod:
            FPS.set_mod(self.fps_mod)
        if ConvolutionMod.get_mod() != self.mod:
            set_convolution_mod(self.mod)
        FPS.set_sparse_threshold(self.threshold)

    def test_add_xor_against_direct_products(self) -> None:
        rng = Random(265)
        self.addCleanup(BitwiseXorConvolution.set_mod, BitwiseXorConvolution.get_mod())
        BitwiseXorConvolution.set_mod(8)
        self.assertEqual(BitwiseXorConvolution.hadamard(1, [1, 2], mod=7), [3, 6])
        with self.assertRaises(ValueError):
            BitwiseXorConvolution.hadamard(1, [1, 2], mod=0)
        for mod in (97, 998244353):
            set_convolution_mod(mod)
            for width in (1, 2, 4, 8):
                for height in (1, 2, 4):
                    a = [[rng.randrange(-5, 6) for _ in range(width)] for _ in range(height)]
                    power = [[1] + [0] * (width - 1)]
                    for e in range(5):
                        for i, row in enumerate(power + [[0] * width]):
                            self.assertEqual(ConvolutionMod.power_add_xor_coefficient(a, e, i), row)
                        expected = [[0] * width for _ in range(height + len(power) - 1)]
                        for i, left in enumerate(a):
                            for j, right in enumerate(power):
                                for x, v in enumerate(left):
                                    for y, w in enumerate(right):
                                        expected[i + j][x ^ y] += v * w
                        expected = [[v % mod for v in row] for row in expected]
                        self.assertEqual(ConvolutionMod.convolution_add_xor(a, power), expected)
                        power = expected
        self.assertEqual(BitwiseXorConvolution.get_mod(), 8)
        self.assertEqual(ConvolutionMod.convolution_add_xor([], [[1]]), [])
        for a in ([[1], [2, 3]], [[1, 2, 3]], [[]], [[1, 2]]):
            with self.assertRaises(ValueError):
                ConvolutionMod.convolution_add_xor(a, [[1]])
        for e, i in ((-1, 0), (2, -1)):
            with self.assertRaises(ValueError):
                ConvolutionMod.power_add_xor_coefficient([[1]], e, i)
        set_convolution_mod(2)
        with self.assertRaises(ValueError):
            ConvolutionMod.power_add_xor_coefficient([[1, 2]], 2, 0)
        with self.assertRaises(ValueError):
            ConvolutionMod.power_add_xor_coefficient([[1], [1]], 2, 1)

    def test_ntt_against_dft(self) -> None:
        rng = Random(0)
        for mod in (2, 3, 17, 97, 257, 998244353, 77309411329):
            set_convolution_mod(mod)
            capacity = (mod - 1) & -(mod - 1)
            for length in (1, 2, 4, 8, 16, 32):
                if length > capacity:
                    continue
                values = [rng.randrange(-2 * mod, 2 * mod) for _ in range(length)]
                transformed = values[:]
                self.assertIsNone(ConvolutionMod.butterfly(transformed))
                root = pow(PrimeFactor.primitive_root(mod), (mod - 1) // length, mod)
                dft = [sum(x * pow(root, i*j, mod) for i, x in enumerate(values)) % mod for j in range(length)]
                bits = length.bit_length() - 1
                expected = [dft[int(f'{i:0{bits}b}'[::-1], 2)] for i in range(length)]
                self.assertEqual(transformed, expected, (mod, length))
                ConvolutionMod.butterfly_inv(transformed)
                self.assertEqual(transformed, [x * length % mod for x in values])
            for fn in (ConvolutionMod.butterfly, ConvolutionMod.butterfly_inv):
                empty: list[int] = []
                self.assertIsNone(fn(empty))
                self.assertEqual(empty, [])
                for length in (3, 5, 6):
                    arr = list(range(length))
                    with self.assertRaises(ValueError): fn(arr)
                    self.assertEqual(arr, list(range(length)))
                if capacity < 100:
                    arr = [1] * (2 * capacity)
                    with self.assertRaises(ValueError): fn(arr)
                    self.assertEqual(arr, [1] * (2 * capacity))
        self.assertEqual(ConvolutionMod._rank2, 33)

    def test_explicit_root_changes_butterfly_order(self) -> None:
        for root in (3, 5):
            ConvolutionMod.set_mod(17, primitive_root=root)
            values = [0, 1, 0, 0]
            ConvolutionMod.butterfly(values)
            w = pow(root, 4, 17)
            self.assertEqual(values, [1, 16, w, 17 - w])
        for mod, root in ((17, 4), (2, 0), (18, 3)):
            with self.assertRaises(ValueError):
                ConvolutionMod.set_mod(mod, root)
            self.assertEqual((ConvolutionMod.get_mod(), ConvolutionMod._root), (17, 5))

    def test_convolution_against_product(self) -> None:
        rng = Random(1)
        for mod in (2, 3, 17, 97, 257, 998244353, 77309411329):
            set_convolution_mod(mod)
            capacity = (mod - 1) & -(mod - 1)
            for _ in range(100):
                n = rng.randrange(min(35, capacity) + 1)
                m = rng.randrange(min(35, capacity) + 1)
                a = [rng.randrange(-mod, 2 * mod) for _ in range(n)]
                b = [rng.randrange(-mod, 2 * mod) for _ in range(m)]
                original = a[:], b[:]
                if n and m and n + m - 1 > capacity:
                    with self.assertRaises(ValueError): ConvolutionMod.convolution(a, b)
                else:
                    self.assertEqual(ConvolutionMod.convolution(a, b), multiply(a, b, mod))
                if 2 * n - 1 > capacity:
                    with self.assertRaises(ValueError): ConvolutionMod.autoconvolution(a)
                else:
                    self.assertEqual(ConvolutionMod.autoconvolution(a), multiply(a, a, mod))
                self.assertEqual((a, b), original)
            self.assertEqual(ConvolutionMod.convolution([], [1] * 100), [])
            self.assertEqual(ConvolutionMod.convolution([1] * 100, []), [])

    def test_convolution_across_wraparound_cutoff(self) -> None:
        mod = 786433
        set_convolution_mod(mod)
        half = 1 << 16
        split = (half + half // 4) // 2
        for n, m in ((half, 2), (half, 257), (split, split + 1), (split + 1, split + 1), (half + 1, 3)):
            a = [i * i - (1 << 80) for i in range(n)]
            b = [0] * m
            b[0], b[-1] = -3, mod + 7
            b[m // 2] += 5
            expected = [0] * (n + m - 1)
            for j, value in enumerate(b):
                if value:
                    for i, x in enumerate(a):
                        expected[i + j] = (expected[i + j] + x * value) % mod
            self.assertEqual(ConvolutionMod.convolution(a, b), expected)
            self.assertEqual(ConvolutionMod.convolution(b, a), expected)

    def test_modulus_changes_are_atomic_and_reused(self) -> None:
        FPS.set_mod(17)
        for mod in (-5, 0, 1, 4, 9, 15, 21):
            with self.assertRaises(ValueError): set_convolution_mod(mod)
            if mod < 2:
                with self.assertRaises(ValueError): FPS.set_mod(mod)
                self.assertEqual(FPS.get_mod(), 17)
            else:
                FPS.set_mod(mod)
                self.assertEqual(FPS.get_mod(), mod)
            self.assertEqual(ConvolutionMod.get_mod(), 17)
            self.assertEqual(ConvolutionMod.convolution([1, 2], [3, 4]), [3, 10, 8])
        with patch.object(PrimeFactor, 'primitive_root', side_effect=AssertionError('unnecessary reinitialization')):
            ConvolutionMod.set_mod(17, 3)
            FPS.set_mod(17)
            self.assertEqual((FPS([1, 2]) * FPS([3, 4])).coef, [3, 10, 8])
        with patch.object(ConvolutionMod, 'set_mod', side_effect=AssertionError('unnecessary setter')):
            self.assertEqual((FPS([1, 2]) * FPS([3, 4])).coef, [3, 10, 8])
            self.assertEqual((~FPS([1, -1, 0, 0])).coef, [1, 1, 1, 1])

    def test_fps_transforms_restore_their_modulus(self) -> None:
        FPS.set_mod(998244353)
        FPS.set_sparse_threshold(None)
        ConvolutionMod.set_mod(17, 3)
        self.assertEqual((FPS([16, 1]) * FPS([2, 1])).coef, [32, 18, 1])
        ConvolutionMod.set_mod(17, 3)
        self.assertEqual((~FPS([1, -2, 0, 0, 0, 0])).coef, [1, 2, 4, 8, 16, 32])
        ConvolutionMod.set_mod(17, 3)
        self.assertEqual(evaluate_linear_recurrence([2], [16], 2), 64)
        ConvolutionMod.set_mod(17, 3)
        self.assertEqual(enumerate_linear_recurrence([2], [16], 2, 5), [64, 128, 256, 512, 1024])
        ConvolutionMod.set_mod(17, 3)
        self.assertEqual(polynomial_shift_sampling(3, 5, [0, 1, 4], 3), [9, 16, 25, 36, 49])
        for threshold in (None, 100):
            FPS.set_sparse_threshold(threshold)
            ConvolutionMod.set_mod(17, 3)
            # Compose (1+2x+3x^2) with (2+x+x^2), truncated modulo x^3.
            self.assertEqual(FPS([1, 2, 3]).compose(FPS([2, 1, 1])).coef, [17, 14, 17])
            ConvolutionMod.set_mod(17, 3)
            self.assertEqual(FPS([0, 1, -1, 0, 0, 0]).compositional_inverse().coef, [0, 1, 1, 2, 5, 14])
            for a, b in (([], [1, 2, 3]), ([1, 2, 3], []), ([], [])):
                self.assertEqual((FPS(a) * FPS(b)).coef, [])

    def test_uint64_crt_capacity(self) -> None:
        length = Convolution64bit._max_length
        transforms = Convolution64bit._convolution_classes
        self.assertEqual(Convolution64bit._mods, tuple(t.get_mod() for t in transforms))
        self.assertLessEqual(length, min(1 << t._rank2 for t in transforms))
        max_coefficient = ((length + 1) // 2) * ((1 << 64) - 1) ** 2
        self.assertLess(max_coefficient, prod(Convolution64bit._mods))

    def test_uint64_convolution(self) -> None:
        rng = Random(2)
        cases = [([-1], [1]), ([1 << 200], [1]), ([], [-1]), ([1], []), ([-1, 2], [1, -3])]
        for _ in range(100):
            cases.append(([rng.randrange(-(1 << 200), 1 << 200) for _ in range(rng.randrange(20))], [rng.randrange(-(1 << 200), 1 << 200) for _ in range(rng.randrange(20))]))
        for a, b in cases:
            original = a[:], b[:]
            self.assertEqual(Convolution64bit.convolution(a, b), multiply(a, b, 1 << 64))
            self.assertEqual(Convolution64bit.autoconvolution(a), multiply(a, a, 1 << 64))
            self.assertEqual((a, b), original)

    def test_inverse_cache_after_modulus_changes(self) -> None:
        for mod in (998244353, 17, 97, 17, 998244353):
            FPS.set_mod(mod)
            for d in range(7):
                for r in (-1, 0, 1, 2, 5):
                    for n in (0, 1, 2, 10, 20, 100):
                        expected = sum(pow(r, i, mod) * pow(i, d, mod) for i in range(n)) % mod
                        self.assertEqual(sum_of_exponential_times_polynomial(r, d, n), expected, (mod, r, d, n))
            for r in (0, 2, 3):
                inverse = pow(1 - r, -1, mod)
                expected = [inverse, r * inverse**2 % mod, r * (1 + r) * inverse**3 % mod]
                for d in range(3):
                    self.assertEqual(sum_of_exponential_times_polynomial(r, d), expected[d])

    def test_binary_field(self) -> None:
        rng = Random(3)
        for _ in range(150):
            a, b = (rng.randrange(-(1 << 100), 1 << 100) for _ in range(2))
            self.assertEqual(BinaryField64.multiply(a, b), binary_multiply(a, b))
            self.assertEqual(BinaryField64.add(a, b), (a ^ b) & ((1 << 64) - 1))
            n = rng.randrange(16)
            expected = 1
            for _ in range(n): expected = binary_multiply(expected, a)
            self.assertEqual(BinaryField64.pow(a, n), expected)
            self.assertEqual(binary_multiply(a, BinaryField64.inv(a)), 1)
        for a in (0, 1 << 64, -(1 << 64)):
            with self.assertRaises(ZeroDivisionError): BinaryField64.inv(a)
        with self.assertRaises(ValueError): BinaryField64.pow(2, -1)
        self.assertEqual(BinaryField64.pow(0, 0), 1)

    def test_binary_field_basis_and_squaring(self) -> None:
        # Every monomial product, including all degrees that need reduction.
        for i in range(64):
            a = 1 << i
            for j in range(64):
                self.assertEqual(BinaryField64.multiply(a, 1 << j), binary_multiply(a, 1 << j))
        for a in (0, 1, -1, 1 << 63, (1 << 121) - 37, -(1 << 98) + 123):
            x = a & ((1 << 64) - 1)
            self.assertEqual(BinaryField64.pow(a, 2), binary_multiply(a, a))
            self.assertEqual(BinaryField64.pow(a, 1 << 64), x)
            if x:
                self.assertEqual(BinaryField64.inv(a), BinaryField64.pow(x, (1 << 64) - 2))

    def test_binary_field_convolution(self) -> None:
        rng = Random(4)
        for n, m in ((0, 3), (3, 0), (1, 1), (10, 7), (32, 32), (32, 33), (33, 33),
                     (8, 333), (333, 8), (9, 248), (249, 9), (140, 140), (141, 143),
                     (280, 75), (81, 249)):
            a = [rng.randrange(-(1 << 70), 1 << 70) for _ in range(n)]
            b = [rng.randrange(-(1 << 70), 1 << 70) for _ in range(m)]
            original = a[:], b[:]
            expected = [0] * (n + m - 1) if n and m else []
            for i, x in enumerate(a):
                for j, y in enumerate(b): expected[i+j] ^= binary_multiply(x, y)
            self.assertEqual(ConvolutionBinaryField64.convolution(a, b), expected, (n, m))
            square = [0] * (2 * n - 1) if n else []
            for i, x in enumerate(a): square[2*i] = binary_multiply(x, x)
            self.assertEqual(ConvolutionBinaryField64.autoconvolution(a), square)
            self.assertEqual((a, b), original)
        with patch.object(ConvolutionBinaryField64, '_max_length', 18):
            with self.assertRaises(ValueError): ConvolutionBinaryField64.convolution([1] * 150, [2] * 150)
        with patch.object(AdditiveFFT, '_transform', side_effect=AssertionError('unnecessary transform for equal operands')):
            a = [rng.getrandbits(64) for _ in range(150)]
            square = [0] * (2 * len(a) - 1)
            for i, x in enumerate(a): square[2*i] = binary_multiply(x, x)
            self.assertEqual(ConvolutionBinaryField64.convolution(a, a), square)
            self.assertEqual(ConvolutionBinaryField64.convolution(a, a[:]), square)

    def test_binary_field_transform_boundaries(self) -> None:
        rng = Random(64)
        # Check the whole result against sparse multiplication, with nonzero
        # leading coefficients to catch wraparound at a padding boundary.
        for size in (511, 512, 513, 1849, 4096, 4097, 65537):
            n = size // 2
            m = size + 1 - n
            a, b = [0] * n, [0] * m
            left = rng.sample(range(n-1), 15) + [n-1]
            right = rng.sample(range(m-1), 15) + [m-1]
            for i in left:
                a[i] = rng.getrandbits(64)
            for j in right:
                b[j] = rng.getrandbits(64)
            expected = [0] * size
            for i in left:
                for j in right:
                    expected[i+j] ^= binary_multiply(a[i], b[j])
            self.assertEqual(ConvolutionBinaryField64.convolution(a, b), expected)


class RelaxedConvolutionTest(unittest.TestCase):
    def setUp(self) -> None:
        self.addCleanup(ConvolutionMod.set_mod, ConvolutionMod.get_mod(), ConvolutionMod.get_primitive_root())
        set_convolution_mod(998244353)

    def test_every_coefficient_against_direct_sum(self) -> None:
        rng = Random(315)
        for mod in (998244353, 12289):
            set_convolution_mod(mod)
            rc = RelaxedConvolutionMod()
            a = [rng.randrange(-2 * mod, 2 * mod) for _ in range(1057)]
            b = [rng.randrange(-2 * mod, 2 * mod) for _ in range(1057)]
            a[64], b[511] = 1 << 100, -(1 << 100)
            for n in range(len(a)):
                expected = sum(a[i] * b[n - i] for i in range(n + 1)) % mod
                self.assertEqual(rc.append(a[n], b[n]), expected, (mod, n))

    def test_feedback_and_independent_streams(self) -> None:
        mod = ConvolutionMod.get_mod()
        catalan = RelaxedConvolutionMod()
        impulse = RelaxedConvolutionMod()
        value = 1
        for n in range(2049):
            expected = value * (4 * n + 2) * pow(n + 2, -1, mod) % mod
            value = catalan.append(value, value)
            self.assertEqual(value, expected, n)
            self.assertEqual(impulse.append(n + 1, int(n == 127)), max(0, n - 126), n)

    def test_transform_settings_and_capacity(self) -> None:
        ConvolutionMod.set_mod(257, 3)
        rc = RelaxedConvolutionMod()
        for i in range(192):
            self.assertEqual(rc.append(1, 1), i + 1)
        for mod, root in ((998244353, 3), (257, 5)):
            ConvolutionMod.set_mod(mod, root)
            self.assertEqual(ConvolutionMod.get_primitive_root(), root)
            with self.assertRaises(ValueError):
                rc.append(2, 3)
        ConvolutionMod.set_mod(257, 3)
        for i in range(192, 256):
            self.assertEqual(rc.append(1, 1), i + 1)
        for _ in range(2):
            with self.assertRaises(ValueError):
                rc.append(1, 1)

    def test_fixed_kernel_across_windows(self) -> None:
        rng = Random(213)
        for mod in (998244353, 12289):
            set_convolution_mod(mod)
            for m in (0, 1, 3, 63, 64, 65, 66, 127, 128, 129, 130, 255, 257, 513):
                kernel = [rng.randrange(-mod, 2 * mod) for _ in range(m)]
                rc = SemiRelaxedConvolutionMod(kernel)
                values = [rng.randrange(-mod, 2 * mod) for _ in range(3 * m + 71)]
                values[0] = -(1 << 100)
                for n, value in enumerate(values):
                    expected = sum(kernel[j] * values[n - j] for j in range(min(m, n + 1)))
                    self.assertEqual(rc.append(value), expected % mod, (mod, m, n))

    def test_new_stream_starts_empty_and_uses_original_kernel(self) -> None:
        kernel = [1] * 170
        forward = SemiRelaxedConvolutionMod(kernel)
        kernel.clear()
        for i in range(150):
            self.assertEqual(forward.append(1), i + 1)
        backward = forward.new_stream()
        for i in range(600):
            self.assertEqual(forward.append(1), min(i + 151, 170))
            self.assertEqual(backward.append(2), 2 * min(i + 1, 170))

    def test_fixed_kernel_settings_and_capacity(self) -> None:
        ConvolutionMod.set_mod(257, 3)
        rc = SemiRelaxedConvolutionMod([1] * 257)
        for i in range(192):
            self.assertEqual(rc.append(1), i + 1)
        for mod, root in ((998244353, 3), (257, 5)):
            ConvolutionMod.set_mod(mod, root)
            with self.assertRaises(ValueError):
                rc.append(9)
        ConvolutionMod.set_mod(257, 3)
        for i in range(192, 256):
            self.assertEqual(rc.append(1), i + 1)
        for _ in range(2):
            with self.assertRaises(ValueError):
                rc.append(1)


if __name__ == '__main__':
    unittest.main()
