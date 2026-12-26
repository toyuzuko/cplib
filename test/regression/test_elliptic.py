from fractions import Fraction
from itertools import product
from math import comb, gcd, isqrt
from random import Random
import unittest

from cplib.mathematics import (
    BinaryExtensionField,
    BinaryField8,
    BinaryField16,
    BinaryField64,
    BinaryQuartic,
    EllipticCurve,
    FermatCubic,
    IntegralEllipticCurve,
    PlaneCubic,
    PrimeField,
    RationalEllipticPoint,
    WeierstrassTransform,
    divisor_power_sums,
    eisenstein_series,
    eta_power_series,
    field_minimal_polynomial,
    frobenius_orbit,
    j_invariant_series,
    modular_discriminant_series,
    q_series_power,
    sum_of_squares_series,
    theta_series,
    triangular_sum_series,
)


class FieldMapTest(unittest.TestCase):
    def test_conjugates_and_minimal_polynomials(self):
        f = BinaryExtensionField(3, 11)
        self.assertEqual(frobenius_orbit(10, field=f), [2, 4, 6])
        self.assertEqual(field_minimal_polynomial(2, field=f), [1, 1, 0, 1])
        self.assertEqual(field_minimal_polynomial(-2, field=PrimeField(7)), [2, 1])
        self.assertEqual(field_minimal_polynomial(2), [1, 1, 0, 1, 1] + [0]*59 + [1])
        for field in (PrimeField(7), f, BinaryField8, BinaryField16(), BinaryField64):
            for a in (0, 1, 2, -3, 17, field.order+33):
                orbit = frobenius_orbit(a, field=field)
                poly = field_minimal_polynomial(a, field=field)
                self.assertEqual(len(orbit), len(set(orbit)))
                self.assertEqual(field.degree % len(orbit), 0)
                self.assertEqual(len(poly), len(orbit)+1)
                self.assertEqual(poly[-1], 1)
                self.assertTrue(all(0 <= c < field.characteristic for c in poly))
                for x in orbit:
                    value = 0
                    for c in reversed(poly):
                        value = field.add(field.multiply(value, x), c)
                    self.assertEqual(value, 0)

    def test_prime_fields(self):
        for n in (-3, 0, 1, 4, 91):
            with self.assertRaises(ValueError):
                PrimeField(n)
        for p in (2, 3, 5, 17, 101):
            f = PrimeField(p)
            self.assertEqual((f.characteristic, f.degree, f.order), (p, 1, p))
            for a in range(-p, p):
                self.assertEqual(f.sqrt(a), next((x for x in range(p) if (x*x-a) % p == 0), -1))
                self.assertEqual(f.trace(a), a % p)
                self.assertEqual(f.norm(a), a % p)
                self.assertEqual(f.frobenius(a, -3), a % p)
                if a % p:
                    self.assertEqual(f.divide(f.square(a), a), a % p)
            with self.assertRaises(ZeroDivisionError):
                f.inv(p)
            with self.assertRaises(ValueError):
                f.pow(1, -1)

    def test_binary_fields(self):
        rng = Random(45)
        for f in (BinaryExtensionField(1, 3), BinaryExtensionField(3, 11), BinaryField8,
                  BinaryField16, BinaryField64, BinaryField8()):
            self.assertEqual(f.characteristic, 2)
            self.assertEqual(f.order, 1 << f.degree)
            for _ in range(30):
                a, b = rng.getrandbits(73), -rng.getrandbits(73)
                self.assertEqual(f.subtract(a, b), f.add(a, b))
                self.assertEqual(f.frobenius(a, 5), f.pow(a, 32))
                self.assertEqual(f.square(f.sqrt(a)), a & f.mask)
                self.assertEqual(f.frobenius(f.frobenius(b, -7), 7), b & f.mask)
                self.assertIn(f.trace(a), (0, 1))
                self.assertEqual(f.trace(a ^ b), f.trace(a) ^ f.trace(b))
                self.assertEqual(f.trace(f.square(a)), f.trace(a))
                self.assertEqual(f.norm(a), f.pow(a, f.mask))
            self.assertEqual(f.norm(f.order), 0)
            self.assertEqual(f.trace(1), f.degree % 2)


class EllipticCurveTest(unittest.TestCase):
    def test_general_equations(self):
        for f, coefs in [
            (PrimeField(3), (1, 2, 1, 0, 1)), (PrimeField(5), (0, 0, 0, 1, 1)),
            (PrimeField(7), (1, 1, 1, 1, 1)), (BinaryExtensionField(3, 11), (1, 2, 0, 0, 5)),
            (BinaryExtensionField(3, 11), (0, 0, 1, 1, 1)),
        ]:
            a1, a2, a3, a4, a6 = coefs
            curve = EllipticCurve(f, a4, a6, a1=a1, a2=a2, a3=a3)
            points = list(curve.points())
            brute = {None}
            add, mul = f.add, f.multiply
            for x in range(f.order):
                for y in range(f.order):
                    lhs = add(add(f.square(y), mul(a1, mul(x, y))), mul(a3, y))
                    rhs = add(add(f.pow(x, 3), mul(a2, f.square(x))), add(mul(a4, x), a6))
                    if lhs == rhs:
                        brute.add((x, y))
            self.assertEqual(set(points), brute)
            self.assertEqual(len(points), len(brute))
            self.assertEqual(len(points), curve.count_points())
            for p in points:
                self.assertEqual(curve.add(p, None), p)
                self.assertIsNone(curve.multiply(p, len(points)))
                self.assertEqual(curve.multiply(p, -1), curve.negate(p))
                for q in points:
                    r = curve.add(p, q)
                    self.assertIn(r, brute)
                    self.assertEqual(curve.add(r, curve.negate(q)), p)
                    self.assertEqual(r, curve.add(q, p))
                    for s in points:
                        self.assertEqual(curve.add(r, s), curve.add(p, curve.add(q, s)))

    def test_counts_and_zeta(self):
        base = EllipticCurve(PrimeField(2), 1, 1, a3=1)
        self.assertEqual([base.count_points(n) for n in range(1, 5)], [1, 5, 13, 25])
        for f in (BinaryExtensionField(2, 7), BinaryExtensionField(3, 11), BinaryField8):
            curve = EllipticCurve(f, 1, 1, a3=1)
            self.assertEqual(len(list(curve.points())), base.count_points(f.degree))
        large = EllipticCurve(BinaryField64, 1, 1, a3=1)
        self.assertEqual(large.count_points(), (1 << 32)**2 - (1 << 33) + 1)
        self.assertEqual(large.count_points(3), base.count_points(192))
        for curve in (base, EllipticCurve(PrimeField(5), 1, 1)):
            num, den = curve.zeta_function()
            self.assertEqual(curve.zeta_series(0), [])
            z = curve.zeta_series(17)
            for n, value in enumerate(z):
                self.assertEqual(sum(z[n-i]*den[i] for i in range(min(n+1, 3))), num[n] if n < 3 else 0)
                # Logarithmic derivative: T Z'(T) = Z(T) sum N_m T^m.
                self.assertEqual(n*value, sum(z[n-m]*curve.count_points(m) for m in range(1, n+1)))

    def test_extension_and_closed_point_counts(self):
        for e in (EllipticCurve(PrimeField(2), 1, 1, a3=1),
                  EllipticCurve(PrimeField(5), 1, 1),
                  EllipticCurve(BinaryField64, 1, 1, a3=1)):
            counts = e.point_counts(20)
            closed = e.closed_point_counts(20)
            z = e.zeta_series(21)
            self.assertEqual(e.closed_point_counts(0), [])
            self.assertEqual(counts, [e.count_points(d) for d in range(1, 21)])
            self.assertTrue(all(x >= 0 for x in closed))
            for n in range(1, 21):
                self.assertEqual(sum(d*closed[d-1] for d in range(1, n+1) if n % d == 0), counts[n-1])
                self.assertEqual(e.zeta_coefficient(n), z[n])
            for mod in (1, 4, 9, 15, 998244353):
                self.assertEqual(e.point_counts(20, mod=mod), [c % mod for c in counts])
                self.assertEqual(e.zeta_series(21, mod=mod), [x % mod for x in z])
                for d in range(21):
                    self.assertEqual(e.zeta_coefficient(d, mod=mod), z[d] % mod)
                    if d:
                        self.assertEqual(e.count_points(d, mod=mod), counts[d-1] % mod)

    def test_huge_extensions(self):
        e = EllipticCurve(PrimeField(2), 1, 1, a3=1)
        n, mod = 10**18, 10**9
        # Both roots 1 +/- i raised to a multiple of eight give 2^(n/2).
        self.assertEqual(e.count_points(n, mod=mod), (pow(2, n//2, mod)-1)**2 % mod)
        self.assertEqual(e.zeta_coefficient(n, mod=mod), (pow(2, n, mod)-1) % mod)
        f = EllipticCurve(PrimeField(5), 1, 1)
        self.assertEqual(f.zeta_coefficient(n+1, mod=16), (5*f.zeta_coefficient(n, mod=16)+9) % 16)

    def test_invalid_points_and_singular_curves(self):
        f = PrimeField(5)
        e = EllipticCurve(f, 1, 1)
        self.assertEqual(e.point(5, -4), (0, 1))
        self.assertFalse(e.contains((5, 1)))
        self.assertFalse(e.contains((0.0, 1)))
        with self.assertRaises(ValueError):
            e.add((0.0, 1), None)
        with self.assertRaises(ValueError):
            e.point(1, 0)
        with self.assertRaises(ValueError):
            e.add(None, (1, 0))
        with self.assertRaises(ValueError):
            e.count_points(0)
        with self.assertRaises(ValueError):
            e.count_points(max_field_size=4)
        for func in (e.count_points, e.point_counts, e.zeta_series, e.zeta_coefficient):
            with self.assertRaises(ValueError):
                func(-1)
            with self.assertRaises(ValueError):
                func(1, mod=0)
        with self.assertRaises(ValueError):
            e.closed_point_counts(-1)
        with self.assertRaises(TypeError):
            e.point(0.0, 1)
        with self.assertRaises(ValueError):
            EllipticCurve(f)
        with self.assertRaises(ValueError):
            EllipticCurve(BinaryField8, 1, 1)


class IntegralEllipticCurveTest(unittest.TestCase):
    def test_sieved_interval_matches_short_intervals(self):
        for curve in (IntegralEllipticCurve(1, 1), IntegralEllipticCurve(2, -2, a1=1, a2=-1, a3=3)):
            expected = [point for lo in range(-10000, 10000, 1000)
                        for point in curve.integer_points(lo, lo+999)]
            self.assertEqual(list(curve.integer_points(-10000, 9999)), expected)

    def test_integral_points_and_invariants(self):
        e = IntegralEllipticCurve(1, 1)
        self.assertEqual((e.discriminant, e.j_invariant), (-496, (6912, 31)))
        self.assertEqual(list(e.integer_points(72, 72)), [(72, -611), (72, 611)])
        self.assertEqual(list(e.integer_points(2, -2)), [])
        self.assertEqual(list(IntegralEllipticCurve(-1).integer_points(-1, 1)), [(-1, 0), (0, 0), (1, 0)])
        rng = Random(31)
        for _ in range(30):
            a1, a2, a3, a4, a6 = (rng.randint(-3, 3) for _ in range(5))
            try:
                e = IntegralEllipticCurve(a4, a6, a1=a1, a2=a2, a3=a3)
            except ValueError:
                continue
            self.assertEqual(e.c4**3-e.c6**2, 1728*e.discriminant)
            num, den = e.j_invariant
            self.assertEqual(num*e.discriminant, den*e.c4**3)
            self.assertGreater(den, 0)
            self.assertEqual(gcd(num, den), 1)
            expected = [(x, y) for x in range(-10, 11) for y in range(-80, 81)
                        if y*y+a1*x*y+a3*y == x**3+a2*x*x+a4*x+a6]
            self.assertEqual(list(e.integer_points(-10, 10)), expected)
            for x, y in expected:
                self.assertTrue(e.contains_integer(x, y))
                self.assertEqual(e.point(x, y), (x, y, 1))

    def test_normalization_and_identity(self):
        e = IntegralEllipticCurve(1, 1)
        p: RationalEllipticPoint = e.point(0, 1)
        self.assertEqual(e.multiply(p, 2), (1, -9, 2))
        self.assertEqual(e.multiply(p, 3), (72, 611, 1))
        for d in (1, -1, 2, -6, 10**80):
            scaled = (d*d, -9*d**3, 2*d)
            self.assertTrue(e.contains(scaled))
            self.assertEqual(e.point(*scaled), (1, -9, 2))
            self.assertEqual(e.negate(scaled), (1, 9, 2))
            self.assertEqual(e.add(None, scaled), (1, -9, 2))
            self.assertEqual(e.multiply(scaled, -1), (1, 9, 2))
            self.assertIsNone(e.add(scaled, (1, 9, 2)))
            self.assertEqual(e.point(0, d**3, d), p)
        self.assertIsNone(e.multiply(None, -11))
        self.assertIsNone(e.negate(None))
        self.assertIsNone(e.multiply(p, 0))
        self.assertIsNone(IntegralEllipticCurve(-1).multiply((1, 0, 1), 2))
        self.assertIsNone(IntegralEllipticCurve(a2=-1, a3=1).multiply((0, 0, 1), 5))

    def test_rational_group_against_fractions(self):
        def affine(point):
            if point is None:
                return None
            x, y, z = point
            self.assertTrue(all(type(a) is int for a in point))
            self.assertGreater(z, 0)
            self.assertEqual(gcd(x, z), 1)
            self.assertEqual(gcd(y, z), 1)
            return Fraction(x, z*z), Fraction(y, z**3)

        def add(e, p, q):
            if p is None or q is None:
                return q if p is None else p
            x, y = p
            u, v = q
            if x != u:
                slope = (v-y)/(u-x)
            elif y != v or not (den := 2*y+e.a1*x+e.a3):
                return None
            else:
                slope = (3*x*x+2*e.a2*x+e.a4-e.a1*y)/den
            nx = slope**2 + e.a1*slope-e.a2-x-u
            return nx, slope*(x-nx)-y-e.a1*nx-e.a3

        rng = Random(42)
        for _ in range(20):
            x, y, a1, a2, a3, a4 = (rng.randint(-3, 3) for _ in range(6))
            a6 = y*y+a1*x*y+a3*y-x**3-a2*x*x-a4*x
            try:
                e = IntegralEllipticCurve(a4, a6, a1=a1, a2=a2, a3=a3)
            except ValueError:
                continue
            p = e.point(x, y)
            ref = None
            for n in range(1, 10):
                ref = add(e, ref, affine(p))
                q = e.multiply(p, n)
                self.assertTrue(e.contains(q))
                self.assertEqual(affine(q), ref)
                self.assertIsNone(e.add(q, e.multiply(p, -n)))
                self.assertEqual(e.add(q, e.multiply(p, -3)), e.multiply(p, n-3))

    def test_reduction_compatibility(self):
        e = IntegralEllipticCurve(-1, a3=1)
        self.assertEqual(e.multiply((0, 0, 1), 5), (1, -5, 2))
        self.assertIsNone(e.reduce_point((1, -5, 2), 2))
        for e, point in ((e, (0, 0, 1)), (IntegralEllipticCurve(1, 1), (0, 1, 1)),
                         (IntegralEllipticCurve(a1=1, a2=2, a3=1), (1, 1, 1))):
            for p in (2, 3, 5, 7, 11, 13, 17, 19, 23):
                if e.discriminant % p == 0:
                    continue
                reduced = e.reduction(p)
                self.assertEqual(reduced.discriminant, e.discriminant % p)
                num, den = e.j_invariant
                self.assertEqual(reduced.j_invariant, num*pow(den, -1, p) % p)
                self.assertEqual(e.frobenius_trace(p), p+1-reduced.count_points())
                self.assertEqual(e.euler_factor(p), reduced.zeta_function()[0])
                image = e.reduce_point(point, p)
                for n in range(-6, 8):
                    self.assertEqual(e.reduce_point(e.multiply(point, n), p), reduced.multiply(image, n))

    def test_local_minimization(self):
        # x = u²*x' + r, y = u³*y' + s*u²*x' + t on y'²+y' = x'³-x'².
        for p in (2, 3, 5, 11):
            for u in (p, p*p):
                r, s, t = u*u-1, u-1, u**3-1
                b = s*r-t
                e = IntegralEllipticCurve(
                    3*r*r+2*u*u*r+2*s*b+s*u**3, -r**3-u*u*r*r-b*b-u**3*b,
                    a1=-2*s, a2=-3*r-u*u-s*s, a3=2*b+u**3,
                )
                self.assertEqual(e.discriminant, -11*u**12)
                model = e.minimal_model(p)
                self.assertEqual(model.discriminant, -11)
                self.assertEqual(model.j_invariant, (-4096, 11))
                self.assertEqual(e.l_series(28), IntegralEllipticCurve(a2=-1, a3=1).l_series(28))
                if p == 11:
                    with self.assertRaises(ValueError):
                        e.reduction(p)
                    continue
                reduced = e.reduction(p)
                point = e.point(r, t)
                image = e.reduce_point(point, p)
                self.assertTrue(reduced.contains(image))
                self.assertIsNotNone(image)
                for n in range(1, 6):
                    self.assertEqual(e.reduce_point(e.multiply(point, n), p), reduced.multiply(image, n))
        self.assertEqual(IntegralEllipticCurve(0, 16).minimal_model(2).discriminant, -27)
        # A large discriminant valuation alone does not imply non-minimality.
        minimal = IntegralEllipticCurve(a2=1, a6=5**12)
        self.assertEqual(minimal.minimal_model(5).discriminant, minimal.discriminant)
        self.assertEqual(minimal.euler_factor(5), [1, -1])

    def test_l_function(self):
        e = IntegralEllipticCurve(a2=-1, a3=1)
        self.assertEqual(e.frobenius_traces(11), {2: -2, 3: -1, 5: 1, 7: -2, 11: 1})
        self.assertEqual(e.euler_factor(11), [1, -1])
        self.assertEqual(IntegralEllipticCurve(1, 1).euler_factor(31), [1, 1])
        self.assertEqual(IntegralEllipticCurve(1, 1).euler_factor(2), [1])
        self.assertEqual(IntegralEllipticCurve(0, 1).euler_factor(3), [1])
        # Curve 11.a3 corresponds to eta(z)^2 * eta(11z)^2.
        size = 160
        a = eta_power_series(2, size)
        expected = [0] + [sum(a[i]*a[n-11*i] for i in range(n//11+1)) for n in range(size-1)]
        self.assertEqual(e.l_series(size), expected)
        self.assertEqual(e.l_series(0), [])
        self.assertEqual(e.l_series(1), [0])
        self.assertEqual(e.l_series(2), [0, 1])
        self.assertEqual(e.frobenius_traces(1), {})
        for n in range(1, size):
            self.assertEqual(e.l_coefficient(n), expected[n])
        for mod in (1, 8, 15, 998244353):
            self.assertEqual(e.l_series(size, mod=mod), [c % mod for c in expected])
            self.assertEqual(e.l_coefficient(72, mod=mod), expected[72] % mod)

    def test_invalid_arguments(self):
        with self.assertRaises(ValueError):
            IntegralEllipticCurve()
        with self.assertRaises(TypeError):
            IntegralEllipticCurve(1, 1.0)
        e = IntegralEllipticCurve(1, 1)
        self.assertFalse(e.contains_integer(0.0, 1))
        self.assertFalse(e.contains((0, 1, 1.0)))
        for bad in ((1, 1, 1), (1, 1, 0), (0, 0, 0)):
            self.assertFalse(e.contains(bad))
            with self.assertRaises(ValueError):
                e.point(*bad)
            with self.assertRaises(ValueError):
                e.multiply(bad, 0)
            with self.assertRaises(ValueError):
                e.add(bad, None)
        for p in (2, 31, 4):
            with self.assertRaises(ValueError):
                e.reduction(p)
            with self.assertRaises(ValueError):
                e.reduce_point((0, 1, 1), p)
        for func in (e.frobenius_trace, e.euler_factor, e.minimal_model):
            with self.assertRaises(ValueError):
                func(9)
        for func in (e.frobenius_trace, e.euler_factor, e.l_series, e.l_coefficient, e.frobenius_traces):
            with self.assertRaises(ValueError):
                func(7, max_field_size=4)
        for func in (e.l_series, e.l_coefficient):
            with self.assertRaises(ValueError):
                func(1, mod=0)
        with self.assertRaises(ValueError):
            e.l_coefficient(0)
        with self.assertRaises(ValueError):
            e.l_series(-1)


class FermatCubicTest(unittest.TestCase):
    def test_examples_and_rational_solutions(self):
        cubic = FermatCubic(397, difference=True)
        self.assertEqual(cubic.to_elliptic(12, 11), (4764, 328716, 1))
        self.assertEqual(cubic.from_elliptic((4764, 328716, 1)), (12, 11, 1))
        self.assertIn((12, 11), cubic.integer_solutions())
        self.assertEqual(sorted(FermatCubic(1729).integer_solutions()),
                         [(1, 12), (9, 10), (10, 9), (12, 1)])
        for sign in (1, -1):
            cubic = FermatCubic(9, difference=sign < 0)
            p = cubic.to_elliptic(1, 2*sign)
            self.assertEqual(p, (36, -108, 1))
            q = cubic.curve.multiply(p, 2)
            self.assertEqual(cubic.from_elliptic(q), (20, -17*sign, 7))
            for scale in (1, -1, 7, -21, 10**40):
                self.assertEqual(cubic.to_elliptic(20*scale, -17*sign*scale, 7*scale), q)

    def test_round_trip(self):
        for sign in (1, -1):
            for x, y in ((1, 2), (2, 1), (1, -3), (-4, 2), (0, 1), (1, 1)):
                n = x**3+sign*y**3
                if not n:
                    continue
                cubic = FermatCubic(n, difference=sign < 0)
                p = cubic.to_elliptic(x, y)
                self.assertEqual(cubic.from_elliptic(p), (x, y, 1))
                for k in range(-5, 6):
                    q = cubic.curve.multiply(p, k)
                    a, b, c = cubic.from_elliptic(q)
                    self.assertEqual(gcd(a, b, c), 1)
                    self.assertEqual(a**3+sign*b**3, n*c**3)
                    self.assertEqual(cubic.to_elliptic(a, b, c), q)
                    if q is None:
                        self.assertEqual((a, b, c), (1, -sign, 0))
                        self.assertIsNone(cubic.to_elliptic(-7, 7*sign, 0))
                    else:
                        self.assertGreater(c, 0)
                        u, v, w = q
                        self.assertEqual(cubic.from_elliptic((4*u, -8*v, -2*w)), (a, b, c))

    def test_integer_solutions(self):
        for sign in (1, -1):
            expected = {}
            # Outside this box even consecutive distinct absolute cubes differ by > 200.
            for x, y in product(range(-20, 21), repeat=2):
                expected.setdefault(x**3+sign*y**3, []).append((x, y))
            for n in range(-200, 201):
                if n:
                    cubic = FermatCubic(n, difference=sign < 0)
                    self.assertEqual(sorted(cubic.integer_solutions()), expected.get(n, []))

    def test_invalid_points(self):
        with self.assertRaises(ValueError):
            FermatCubic(0)
        with self.assertRaises(TypeError):
            FermatCubic(9.0)
        cubic = FermatCubic(9)
        for point in ((0, 0, 0), (1, 2, 0), (2, 2, 1)):
            with self.assertRaises(ValueError):
                cubic.to_elliptic(*point)
        for point in ((0, 0, 1), (1, 1, 0)):
            with self.assertRaises(ValueError):
                cubic.from_elliptic(point)
        with self.assertRaises(TypeError):
            cubic.to_elliptic(1, 2.0)


class CurvePointSearchTest(unittest.TestCase):
    def test_large_prime_cubic_fibers(self):
        # Read just the points at infinity, where X is normalized to one.
        # Include a repeated root and three roots of the same quadratic character.
        p = 998244353
        for r, s, t in ((0, 0, 0), (1, 4, 9), (1, 1, -2), (-4, 0, 6)):
            cubic = PlaneCubic(-r*s*t, r*s+s*t+t*r, -r-s-t, 1, j=1)
            roots = []
            for x, y, z in cubic.points_mod(p):
                if z:
                    break
                self.assertEqual(x, 1)
                roots.append(y)
            self.assertCountEqual(roots, {r % p, s % p, t % p})
        cubic = PlaneCubic(7, -3, 2, 5, -2, 4, 1, -2, 8, 1)
        p = 1031
        points = list(cubic.points_mod(p))
        self.assertEqual(len(set(points)), len(points))
        self.assertTrue(all(cubic.evaluate(*pt) % p == 0 for pt in points))
        for x in range(0, p, 37):
            self.assertCountEqual((y for u, y, z in points if z == 1 and x == u),
                                  (y for y in range(p) if cubic.evaluate(x, y) % p == 0))

    def test_projective_residues_against_all_triples(self):
        # Expand every representative by all units. This checks completeness
        # and uniqueness even when no individual coordinate is a unit mod m.
        models = (PlaneCubic(1, -2, 1, 3, 2, 4, -1, 2, -3, 6),
                  PlaneCubic(a=6), PlaneCubic(a=1, g=-1),
                  BinaryQuartic(-1, e=-1), BinaryQuartic(6),
                  BinaryQuartic(1, -2, 3, -4, 5), BinaryQuartic(0, 1, d=-1))
        for m in (*range(2, 13), 16, 18):
            units = [u for u in range(m) if gcd(u, m) == 1]
            for model in models:
                weighted = isinstance(model, BinaryQuartic)
                expected = set()
                for x, y, z in product(range(m), repeat=3):
                    if weighted:
                        valid = gcd(x, z, m) == 1 and (y*y-model.evaluate(x, z)) % m == 0
                    else:
                        valid = gcd(x, y, z, m) == 1 and model.evaluate(x, y, z) % m == 0
                    if valid:
                        expected.add((x, y, z))
                points = list(model.points_mod(m))
                self.assertCountEqual(model.points_mod(m, affine_only=True),
                                      [pt for pt in expected if pt[2] == 1])
                self.assertEqual(model.has_point_mod(m), bool(expected))
                self.assertEqual(len(points)*len(units), len(expected))
                self.assertTrue(set(points) <= expected)
                self.assertEqual({(x*u % m, y*u**(2 if weighted else 1) % m, z*u % m)
                                  for x, y, z in points for u in units}, expected)
        self.assertIn((3, 0, 4), list(BinaryQuartic(6).points_mod(6)))

    def test_obstructions_and_inconclusive_search(self):
        quartic = BinaryQuartic(-1, e=-1)
        self.assertTrue(quartic.has_point_mod(998244353))
        self.assertTrue(quartic.has_point_mod(2))
        self.assertFalse(quartic.has_point_mod(4))
        self.assertFalse(quartic.has_point_mod(12))
        self.assertEqual(quartic.local_obstructions(16), [4])
        self.assertIsNone(quartic.find_rational_point(25))
        cubic = PlaneCubic(a=1, d=2, j=4)
        self.assertEqual(cubic.local_obstructions(7), [])
        self.assertEqual(cubic.local_obstructions(8), [8])
        selmer = PlaneCubic(a=3, d=4, j=5)
        self.assertEqual(selmer.local_obstructions(100), [])
        self.assertIsNone(selmer.find_rational_point(50))

    def test_cubic_integer_roots(self):
        large = 10**80
        for r, s, t in ((-1, 0, 1), (1, 1, 1), (-5, -5, 9), (-9, 2, 2),
                        (large, large+1, large+2), (-large, 1, large)):
            for scale in (-3, 1):
                cubic = PlaneCubic(d=scale, g=-scale*(r+s+t),
                                   i=scale*(r*s+s*t+t*r), j=-scale*r*s*t)
                self.assertEqual(list(cubic.integer_points(0, 0)),
                                 [(0, y) for y in sorted({r, s, t})])
        self.assertEqual(list(PlaneCubic(a=1, g=-1).integer_points(-1, 4)),
                         [(0, 0), (1, -1), (1, 1), (4, -8), (4, 8)])
        self.assertEqual(list(PlaneCubic(a=1, i=2).integer_points(-2, 2)),
                         [(-2, 4), (0, 0), (2, -4)])
        with self.assertRaises(ValueError):
            list(PlaneCubic(a=1).integer_points(-10, 10))

    def test_integer_sieve_across_blocks(self):
        lo, hi = -5237, 5011
        cubic = PlaneCubic(a=1, b=1, c=-1, d=-1)  # (x-y)(x+y)²
        self.assertEqual(list(cubic.integer_points(lo, hi)),
                         [(x, y) for x in range(lo, hi+1) for y in sorted({x, -x})])
        quartic = BinaryQuartic(1, 2, -1, -2, 1)  # (x²+x-1)²
        self.assertEqual(list(quartic.integer_points(lo, hi)),
                         [(x, y) for x in range(lo, hi+1)
                          for y in (-abs(x*x+x-1), abs(x*x+x-1))])
        self.assertEqual(list(BinaryQuartic(1, e=1).integer_points(lo, hi)), [(0, -1), (0, 1)])

    def test_points_at_infinity(self):
        self.assertEqual(set(PlaneCubic(b=-2, c=3).points_at_infinity()),
                         {(0, 1, 0), (1, 0, 0), (3, 2, 0)})
        self.assertEqual(list(PlaneCubic(a=1, b=-2).points_at_infinity()),
                         [(0, 1, 0), (2, 1, 0)])
        cubic = PlaneCubic(a=-8, d=-27)
        self.assertEqual(list(cubic.points_at_infinity()), [(3, -2, 0)])
        self.assertNotIn((3, -2, 0), cubic.rational_points(2))
        self.assertIn((3, -2, 0), cubic.rational_points(3))
        self.assertEqual(list(BinaryQuartic(0, 1).points_at_infinity()), [(1, 0, 0)])
        self.assertEqual(list(BinaryQuartic(2).points_at_infinity()), [])
        self.assertEqual(list(BinaryQuartic(100, e=-1).points_at_infinity()),
                         [(1, -10, 0), (1, 10, 0)])

    def test_bounded_cubics_against_all_triples(self):
        rng = Random(47)
        bound = 10
        models = [PlaneCubic(a=1), PlaneCubic(b=1, c=1), PlaneCubic(a=1, d=1, j=-9),
                  PlaneCubic(a=1, g=-4, j=1), PlaneCubic(a=1, i=2)]
        for _ in range(10):
            models.append(PlaneCubic(*(rng.randint(-2, 2) for _ in range(10))))
        for cubic in models:
            expected = {(x, y, z) for x, y, z in product(range(-bound, bound+1), repeat=3)
                        if (z or x or y) > 0 and gcd(x, y, z) == 1
                        and cubic.evaluate(x, y, z) == 0}
            points = list(cubic.rational_points(bound))
            self.assertCountEqual(points, expected)
            self.assertCountEqual(cubic.rational_points(bound, include_infinity=False),
                                  [pt for pt in expected if pt[2]])
        # X and Z need not be coprime on a plane cubic.
        self.assertIn((0, 1, 2), models[3].rational_points(bound))

    def test_bounded_quartics_against_squares(self):
        bound = 65
        for quartic in (BinaryQuartic(1, 1, 1, 1, 1), BinaryQuartic(0, 3, 2, 1, 1),
                        BinaryQuartic(4, 0, -4, 0, 1), BinaryQuartic(-2, e=9)):
            expected = set()
            for x in range(-bound, bound+1):
                for z in range(bound+1):
                    if gcd(x, z) != 1 or (not z and x < 0):
                        continue
                    square = quartic.evaluate(x, z)
                    if square >= 0 and isqrt(square)**2 == square:
                        for y in (isqrt(square), -isqrt(square)):
                            expected.add((x, y, z))
            self.assertCountEqual(quartic.rational_points(bound), expected)
        self.assertIn((-8, 101, 11), BinaryQuartic(1, 1, 1, 1, 1).rational_points(11))

    def test_find_and_transform(self):
        cubic = PlaneCubic(a=1, d=1, j=-9)
        self.assertIsNone(cubic.find_rational_point(1, include_infinity=False))
        self.assertEqual(cubic.find_rational_point(10**6, include_infinity=False), (1, 2, 1))
        for model in (cubic, BinaryQuartic(1, e=1)):
            for include in (False, True):
                point = model.find_rational_point(bound=8, include_infinity=include)
                self.assertIsNotNone(point)
                self.assertEqual(model.to_weierstrass(point).inverse(None), point)
                self.assertEqual(point[2] == 0, include)
            self.assertEqual(list(model.integer_points(2, -2)), [])
            self.assertEqual(list(model.rational_points(0)), [])
            self.assertIsNone(model.find_rational_point(0))
            self.assertEqual(model.local_obstructions(1), [])
            with self.assertRaises(ValueError):
                model.find_rational_point(-1)
            with self.assertRaises(ValueError):
                model.local_obstructions(-1)
            with self.assertRaises(ValueError):
                list(model.points_mod(1))
            with self.assertRaises(ValueError):
                model.has_point_mod(0)
            with self.assertRaises(TypeError):
                list(model.rational_points(1.5))


class WeierstrassTransformTest(unittest.TestCase):
    def check_maps(self, source, base, points):
        t = source.to_weierstrass(base)
        self.assertIsInstance(t, WeierstrassTransform)
        self.assertIs(t.source, source)
        self.assertEqual(t.base_point, source.point(*base))
        self.assertIsNone(t.forward(base))
        self.assertEqual(t.inverse(None), t.base_point)
        for point in points:
            p = t.forward(point)
            self.assertEqual(t.inverse(p), source.point(*point))
            for n in (-3, -1, 0, 2, 5):
                q = t.curve.multiply(p, n)
                result = t.inverse(q)
                self.assertTrue(all(type(x) is int for x in result))
                self.assertTrue(source.contains(result))
                self.assertEqual(t.forward(result), q)
                if q is not None:
                    x, y, z = q
                    self.assertEqual(t.inverse((4*x, -8*y, -2*z)), result)

    def test_cubic_flex_and_tangent(self):
        cubic = PlaneCubic(a=1, d=1, j=-9)
        self.assertEqual(cubic.point(-3, 3, 0), (1, -1, 0))
        self.assertEqual(cubic.point(-4, -8, -4), (1, 2, 1))
        points = [(1, -1, 0), (1, 2), (2, 1), (20, -17, 7), (-17, 20, 7)]
        # The tangent at (1,2) meets the cubic again at (-17/7,20/7).
        for base in points:
            self.check_maps(cubic, base, points)

        # With the flex as origin the group law agrees with the specialized model.
        t = cubic.to_weierstrass(points[0])
        fermat = FermatCubic(9)
        for n in range(-6, 7):
            q = t.curve.multiply(t.forward((1, 2)), n)
            p = fermat.curve.multiply(fermat.to_elliptic(1, 2), n)
            self.assertEqual(t.inverse(q), fermat.from_elliptic(p))

    def test_all_cubic_coefficients(self):
        # X³ + XZ² + Z³ - Y²Z under (X,Y,Z) = (x+2y+3z, 3x-y+z, x+y+2z).
        cubic = PlaneCubic(-6, 10, 25, 10, -2, 74, 53, 42, 89, 45)
        e = IntegralEllipticCurve(1, 1)

        def multiple(n):
            q = e.multiply((0, 1, 1), n)
            x, y, z = (0, 1, 0) if q is None else (q[0]*q[2], q[1], q[2]**3)
            return cubic.point(-3*x-y+5*z, -5*x-y+8*z, 4*x+y-7*z)

        for k in (0, 1, -2, 3):
            t = WeierstrassTransform(cubic, multiple(k))
            self.assertEqual(t.curve.j_invariant, e.j_invariant)
            for i, j in product(range(-3, 4), repeat=2):
                # Changing the origin from O to kP translates addition by -kP.
                result = t.curve.add(t.forward(multiple(i)), t.forward(multiple(j)))
                self.assertEqual(t.inverse(result), multiple(i+j-k))

    def test_three_points_at_infinity(self):
        cubic = PlaneCubic(b=1, c=1, j=-6)  # xy(x+y) = 6
        self.check_maps(cubic, (1, 2), [(1, 0, 0), (0, 1, 0), (1, -1, 0), (2, 1)])
        self.assertEqual(cubic.evaluate(1, 2), 0)
        self.assertTrue(cubic.contains((1, 2)))

    def test_quartic_exceptional_points(self):
        quartic = BinaryQuartic(1, 1, 1, 1, 1)
        t = quartic.to_weierstrass((0, 1))
        # These points have the same elliptic x. The usual inverse denominator vanishes.
        self.assertEqual(t.forward((0, -1)), (-3, -5, 2))
        self.assertEqual(t.forward((-8, -101, 11)), (-3, 5, 2))
        self.assertEqual(t.inverse((-3, -5, 2)), (0, -1, 1))
        self.assertEqual(t.inverse((-3, 5, 2)), (-8, -101, 11))
        points = [(0, 1), (0, -1), (1, 1, 0), (1, -1, 0), (-8, -101, 11)]
        for base in points:
            self.check_maps(quartic, base, points)
        self.assertEqual(quartic.point(16, -404, -22), (-8, -101, 11))
        self.assertEqual(quartic.point(-5, 25, 0), (1, 1, 0))

    def test_branch_points_and_cubic_right_hand_side(self):
        quartic = BinaryQuartic(1, 0, 0, -2, 0)
        self.check_maps(quartic, (0, 0), [(1, 1, 0), (1, -1, 0), (0, 0)])
        self.assertTrue(quartic.contains((0, 0)))
        # The two sheets coincide above infinity when the right side has degree three.
        cubic = BinaryQuartic(0, 3, 2, 1, 1)
        t = cubic.to_weierstrass((1, 0, 0))
        self.assertEqual(t.curve.j_invariant, IntegralEllipticCurve(3, 9, a2=2).j_invariant)
        self.check_maps(cubic, (1, 0, 0), [(0, 1), (0, -1)])
        self.check_maps(BinaryQuartic(1, 0, 0, 0, 1), (0, 1), [(0, -1), (1, 1, 0), (1, -1, 0)])

    def test_quartic_rational_base(self):
        quartic = BinaryQuartic(1, -3, 0, 0, 1)
        self.assertEqual(quartic.evaluate(2, 3), 25)
        self.check_maps(quartic, (2, 5, 3), [(2, -5, 3), (0, 1), (0, -1), (1, 1, 0)])
        scale = -(10**50+7)
        self.assertEqual(quartic.point(2*scale, 5*scale**2, 3*scale), (2, 5, 3))

    def test_invalid_models_and_points(self):
        with self.assertRaises(ValueError):
            PlaneCubic(j=1)
        with self.assertRaises(ValueError):
            BinaryQuartic(c=1)
        with self.assertRaises(TypeError):
            PlaneCubic(a=1.0)
        with self.assertRaises(TypeError):
            BinaryQuartic(a=1.0)
        for source, base in (
            (PlaneCubic(a=1, g=-1), (0, 0)),  # singular base
            (PlaneCubic(a=1, g=-1), (1, 1)),  # singular elsewhere
            (PlaneCubic(b=1, c=1), (0, 1, 0)),  # reducible
            (BinaryQuartic(1, 0, -2, 0, 1), (0, 1)),
            (BinaryQuartic(1, 0, 0, 0, 0), (0, 0)),
        ):
            with self.assertRaises(ValueError):
                source.to_weierstrass(base)
        for source, base in ((PlaneCubic(a=1, d=1, j=-9), (1, 2)),
                             (BinaryQuartic(1, 0, 0, 0, 1), (0, 1))):
            t = source.to_weierstrass(base)
            for point in ((0, 0, 0), (0, 0), (0, 1, 0)):
                self.assertFalse(source.contains(point))
                with self.assertRaises(ValueError):
                    t.forward(point)
                with self.assertRaises(ValueError):
                    source.to_weierstrass(point)
            with self.assertRaises(ValueError):
                t.inverse((1, 1, 0))
            with self.assertRaises(ValueError):
                t.inverse((1, 1, 1))
            self.assertFalse(source.contains((0.0, 1)))
            with self.assertRaises(TypeError):
                t.forward((0.0, 1))


class ModularSeriesTest(unittest.TestCase):
    def test_signed_series_powers(self):
        self.assertEqual(q_series_power([], 2, 4), [0]*4)
        self.assertEqual(q_series_power([], 0, 4), [1, 0, 0, 0])
        self.assertEqual(q_series_power([-1], -3, 6), [-1] + [0]*5)
        self.assertEqual(q_series_power((0, 1, 2), 2, 6), [0, 0, 1, 4, 4, 0])
        self.assertEqual(q_series_power([1, 10**60], 2, 3), [1, 2*10**60, 10**120])
        self.assertEqual(q_series_power([1, 1], 10**18, 9, mod=24),
                         [comb(10**18, k) % 24 for k in range(9)])
        for mod, first in ((None, -1), (8, 3), (35, 9), (1, 0)):
            a = [first, -1, 2, 0, 3]
            inv = q_series_power(a, -1, 43, mod=mod)
            for i in range(43):
                term = sum(x*inv[i-j] for j, x in enumerate(a) if j <= i)
                self.assertEqual(term if mod is None else term % mod, int(i == 0 and mod != 1))
        for series, mod in (([], None), ([0, 1], None), ([2], None), ([2], 4)):
            with self.assertRaises(ValueError):
                q_series_power(series, -1, 5, mod=mod)

    def test_tuple_counts(self):
        size = 26
        for k in range(5):
            squares = [0]*size
            triangles = [0]*size
            for xs in product(range(-isqrt(size), isqrt(size)+1), repeat=k):
                total = sum(x*x for x in xs)
                if total < size:
                    squares[total] += 1
            for xs in product(range(isqrt(2*size)+1), repeat=k):
                total = sum(x*(x+1)//2 for x in xs)
                if total < size:
                    triangles[total] += 1
            self.assertEqual(sum_of_squares_series(k, size), squares)
            self.assertEqual(triangular_sum_series(k, size), triangles)
        self.assertEqual(sum_of_squares_series(2, 26)[25], 12)

    def test_divisors_and_partition_numbers(self):
        size = 121
        partitions = [1] + [0]*(size-1)
        for d in range(1, size):
            for i in range(d, size):
                partitions[i] += partitions[i-d]
        self.assertEqual(eta_power_series(-1, size), partitions)
        for power in (0, 1, 2, 9):
            self.assertEqual(divisor_power_sums(power, size),
                             [sum(d**power for d in range(1, n+1) if n % d == 0) for n in range(size)])

    def test_moduli_and_bounds(self):
        for func, args in ((theta_series, ()), (modular_discriminant_series, ()), (j_invariant_series, ()),
                           (sum_of_squares_series, (4,)), (triangular_sum_series, (3,)), (divisor_power_sums, (2,)),
                           (eisenstein_series, (14,)), (eta_power_series, (-3,)), (q_series_power, ([1, -2], -5))):
            self.assertEqual(func(*args, 0), [])
            with self.assertRaises(ValueError):
                func(*args, -1)
            with self.assertRaises(ValueError):
                func(*args, 0, mod=0)
            exact = func(*args, 57)
            for mod in (1, 2, 12, 998244353):
                self.assertEqual(func(*args, 57, mod=mod), [x % mod for x in exact])
        for func in (sum_of_squares_series, triangular_sum_series, divisor_power_sums):
            with self.assertRaises(ValueError):
                func(-1, 10)
        self.assertEqual(theta_series(10, alternating=True, mod=5), [1, 3, 0, 0, 2, 0, 0, 0, 0, 3])

    def test_exact_coefficients(self):
        size = 96

        def mul(a, b):
            return [sum(a[i]*b[j-i] for i in range(j+1)) for j in range(size)]

        delta = modular_discriminant_series(size)
        e4, e6 = eisenstein_series(4, size), eisenstein_series(6, size)
        e8 = eisenstein_series(8, size)
        self.assertEqual(mul(e4, e4), e8)
        self.assertEqual(mul(e4, e6), eisenstein_series(10, size))
        self.assertEqual(mul(e8, e6), eisenstein_series(14, size))
        j = j_invariant_series(size)
        self.assertEqual(j[:5], [1, 744, 196884, 21493760, 864299970])
        self.assertEqual(mul(j, modular_discriminant_series(size+1)[1:]), mul(e4, e8))
        for a, b, d in zip(mul(mul(e4, e4), e4), mul(e6, e6), delta):
            self.assertEqual(a-b, 1728*d)
        self.assertEqual(eisenstein_series(2, 5), [1, -24, -72, -96, -168])
        self.assertEqual(theta_series(10, alternating=True), [1, -2, 0, 0, 2, 0, 0, 0, 0, -2])
        for func in (theta_series, modular_discriminant_series, lambda n: eisenstein_series(6, n)):
            self.assertEqual(func(0), [])
            with self.assertRaises(ValueError):
                func(-1)
        with self.assertRaises(ValueError):
            eisenstein_series(3, 16)
