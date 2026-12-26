import itertools
import math
import random
import unittest
from collections import Counter
from fractions import Fraction

from cplib.mathematics import (
    BinaryQuadraticForm,
    DirichletSeries,
    DivisorLattice,
    EisensteinInteger,
    PellEquation,
    PlaneConic,
    PrimeFactor,
    QuadraticInteger,
    QuadraticSurd,
    Rational,
    Summatory,
    argmin_mod_linear,
    binomial_factorization,
    binomial_valuation,
    continued_fraction_convergents,
    count_coprime_pairs,
    count_k_free,
    count_mod_increases,
    count_mod_less,
    count_perfect_powers,
    factorial_trailing_zeros,
    factorial_valuation,
    farey_rank,
    farey_sequence,
    floor_sum,
    floor_sum_moments,
    integer_nth_root,
    is_perfect_power,
    kth_mod_linear,
    mertens,
    min_factorial_multiple,
    min_mod_linear,
    perfect_power_decomposition,
    power_free_part,
    pythagorean_triples,
    radical,
    sqrt_continued_fraction,
    squarefree_part,
    sum_multiplicative,
    sum_of_divisor_counts,
    sum_of_divisor_sums,
    sum_of_gcd,
    sum_of_lcm,
    sum_of_totients,
    valuation,
)


class PowerTest(unittest.TestCase):
    def test_integer_roots_and_perfect_powers(self):
        powers = {}
        for a in range(2, 40):
            for k in range(2, 11):
                powers[a**k] = max(k, powers.get(a**k, 0))
                if k % 2:
                    powers[-(a**k)] = max(k, powers.get(-(a**k), 0))
        for n in range(-1000, 1001):
            a, exponent = perfect_power_decomposition(n)
            self.assertEqual(a**exponent, n)
            self.assertEqual(exponent, powers.get(n, 1))
            self.assertEqual(is_perfect_power(n), n in powers)
            self.assertEqual(count_perfect_powers(n), sum(0 < v <= n for v in powers))
            for k in range(1, 10, 2 if n < 0 else 1):
                r = integer_nth_root(n, k)
                self.assertLessEqual(r**k, n)
                self.assertGreater((r + 1) ** k, n)
        self.assertEqual(integer_nth_root(2, 10**30), 1)
        self.assertEqual(integer_nth_root(10**360 - 1, 12), 10**30 - 1)
        self.assertEqual(count_perfect_powers(10**18, include_one=True), 1001003332)
        with self.assertRaises(ValueError):
            integer_nth_root(-2, 2)
        with self.assertRaises(ValueError):
            integer_nth_root(5, 0)

    def test_squarefree_and_valuations(self):
        self.assertEqual(squarefree_part(0), 0)
        for n in range(1, 301):
            powers = Counter(PrimeFactor.factorize(n))
            self.assertEqual(radical(n), math.prod(powers))
            self.assertEqual(squarefree_part(n), math.prod(p for p, e in powers.items() if e % 2))
            for k in range(2, 6):
                d = max(i for i in range(1, math.isqrt(n) + 1) if n % (i**k) == 0)
                self.assertEqual(power_free_part(n, k), n // d**k)
            for p, e in powers.items():
                self.assertEqual(valuation(-n, p), e)
        with self.assertRaises(ValueError):
            valuation(0, 2)
        with self.assertRaises(ValueError):
            power_free_part(8, 1)

    def test_factorials(self):
        for n in range(36):
            f = math.factorial(n)
            for base in range(2, 18):
                self.assertEqual(factorial_trailing_zeros(n, base), valuation(f, base))
            for k in range(n + 1):
                c = math.comb(n, k)
                self.assertEqual(binomial_factorization(n, k), Counter(PrimeFactor.factorize(c)))
                for p in (2, 3, 5, 13):
                    self.assertEqual(binomial_valuation(n, k, p), valuation(c, p))
                    self.assertEqual(factorial_valuation(n, p), valuation(f, p))
        for k in range(1, 100):
            self.assertEqual(
                min_factorial_multiple(k), next(n for n in range(1, k + 1) if math.factorial(n) % k == 0)
            )
        with self.assertRaises(ValueError):
            binomial_factorization(3, 4)


class QuadraticTest(unittest.TestCase):
    def test_fractions_and_farey(self):
        for order in range(1, 15):
            expected = sorted({Fraction(i, j) for j in range(1, order + 1) for i in range(j + 1)})
            seq = list(farey_sequence(order))
            self.assertEqual([Fraction(*r.as_integer_ratio()) for r in seq], expected)
            for i, r in enumerate(seq):
                self.assertEqual(farey_rank(order, r), i)
            for i in range(-32, 33):
                r = Rational(i, 17)
                self.assertEqual(list(continued_fraction_convergents(r.continued_fraction()))[-1], r)
                f = Fraction(i, 17)
                nearest = min((v + math.floor(f) for v in expected), key=lambda v: (abs(f - v), v))
                self.assertEqual(r.limit_denominator(order).as_integer_ratio(), nearest.as_integer_ratio())
                if 0 <= f <= 1:
                    self.assertEqual(farey_rank(order, r), sum(v <= f for v in expected) - 1)
        with self.assertRaises(ValueError):
            list(continued_fraction_convergents([1, 0]))
        with self.assertRaises(ValueError):
            farey_rank(0, Rational(0))

    def test_nearest_fraction_ties(self):
        # 1/3 and 1/2 are adjacent for a denominator bound of 3.
        for whole in (-(10**100), -1, 0, 10**100):
            n = 12 * whole + 5
            expected = Rational(3 * whole + 1, 3)
            for value in (Rational(n, 12), QuadraticSurd(n, 0, 2, 12)):
                self.assertEqual(value.limit_denominator(3), expected)
                self.assertEqual(value.limit_denominator(12), Rational(n, 12))
                with self.assertRaises(ValueError):
                    value.limit_denominator(0)

    def test_surd_arithmetic(self):
        r = QuadraticSurd(0, 1, 2)
        self.assertEqual(2 * r, QuadraticSurd(0, 1, 8))
        self.assertLess(QuadraticSurd(1, -1, 3), 1 - r)
        self.assertEqual((1 + r) ** -1, r - 1)
        self.assertEqual((r - 1) * (r + 1), 1)
        self.assertEqual(r.conjugate(), -r)
        self.assertEqual((r + 1).norm(), -1)
        self.assertEqual((2 / r), r)
        self.assertEqual(QuadraticSurd(1, -2, 9, -3).continued_fraction(), ([1, 1, 2], []))
        for n in range(-100, 101):
            x = (n * r + 3) / 7
            candidates = [Fraction(a, b) for b in range(1, 13) for a in (math.floor(b * x), math.ceil(b * x))]
            self.assertEqual(
                x.limit_denominator(12).as_integer_ratio(),
                min(
                    candidates, key=lambda f: (abs(float(f) - (n * math.sqrt(2) + 3) / 7), f)
                ).as_integer_ratio(),
            )
            self.assertEqual(x.sign(), (n * math.sqrt(2) + 3 > 0) - (n * math.sqrt(2) + 3 < 0))
            self.assertEqual(math.floor(x), math.floor((n * math.sqrt(2) + 3) / 7))
            self.assertEqual(math.ceil(x), math.ceil((n * math.sqrt(2) + 3) / 7))
        a, b = PellEquation(2).nth_solution(180)
        self.assertEqual((a - b * r).floor(), 0)
        self.assertEqual((b * r - a).floor(), -1)
        with self.assertRaises(ZeroDivisionError):
            (r - r).reciprocal()
        with self.assertRaises(ValueError):
            r + QuadraticSurd(0, 1, 3)

    def test_pell(self):
        self.assertEqual(PellEquation(61).fundamental_solution(), (1766319049, 226153980))
        for d in range(1, 65):
            a, period = sqrt_continued_fraction(d)
            if a * a == d:
                self.assertEqual(period, [])
                with self.assertRaises(ValueError):
                    PellEquation(d)
                continue
            pell = PellEquation(d)
            self.assertEqual(QuadraticSurd(0, 1, d).continued_fraction(), ([a], period))
            self.assertEqual(pell.continued_fraction(), (a, period))
            self.assertEqual(pell.nth_solution(0), (1, 0))
            for i, (x, y) in enumerate(itertools.islice(pell.solutions(), 5), 1):
                self.assertEqual(x * x - d * y * y, 1)
                self.assertEqual(pell.nth_solution(i), (x, y))
                self.assertEqual(pell.nth_solution(i, mod=21), (x % 21, y % 21))
            self.assertEqual(pell.negative_solution(), next(pell.solutions(negative=True), None))
            for norm in (-13, -1, 0, 1, 2, 12):
                expected = [(x, y) for x in range(1, 50) for y in range(1, 51) if x * x - d * y * y == norm]
                self.assertEqual(list(pell.solutions_below(50, norm=norm)), expected)

    def test_quadratic_integers(self):
        for d in (-5, -1, 2, 3):
            x, y = QuadraticInteger(3, 2, d), QuadraticInteger(2, -3, d)
            self.assertEqual(x + y - y, x)
            self.assertEqual((x * x.conjugate()).to_tuple(), (x.norm(), 0))
            self.assertEqual((x * y).norm(), x.norm() * y.norm())
            self.assertEqual(pow(x, 8, 27).to_tuple(), tuple(a % 27 for a in (x**8).to_tuple()))
        rng = random.Random(479)
        for _ in range(300):
            x, y = [EisensteinInteger(rng.randint(-60, 60), rng.randint(-60, 60)) for _ in range(2)]
            self.assertEqual(x * x.conjugate(), EisensteinInteger(x.norm(), 0))
            if not y.norm():
                continue
            q, r = divmod(x, y)
            self.assertEqual(q * y + r, x)
            self.assertLess(r.norm(), y.norm())
            g = x.gcd(y)
            self.assertEqual(g, y.gcd(x))
            self.assertEqual(divmod(x, g)[1].norm() + divmod(y, g)[1].norm(), 0)
            self.assertTrue(g.a > g.b >= 0)

    def test_forms_and_conics(self):
        for a, b, c in (
            (1, 0, 1),
            (1, 1, 1),
            (-2, 1, -1),
            (1, 1, -2),
            (0, 1, 0),
            (0, 2, -1),
            (1, 2, 1),
            (1, 0, -2),
        ):
            form = BinaryQuadraticForm(a, b, c)
            for n in range(-8, 9):
                expected = [
                    (x, y)
                    for x in range(-10, 11)
                    for y in range(-10, 11)
                    if a * x * x + b * x * y + c * y * y == n
                ]
                self.assertEqual(list(form.representations(n, bound=10)), expected)
                delta = b * b - 4 * a * c
                if delta < 0 or (delta > 0 and (math.isqrt(delta) ** 2 == delta) == bool(n)):
                    self.assertCountEqual(form.representations(n), expected)
                    self.assertEqual(form.representation_count(n), len(expected))
                    self.assertEqual(form.is_representable(n), bool(expected))
                else:
                    with self.assertRaises(ValueError):
                        list(form.representations(n))
        for conic in (PlaneConic(1, 1, 0, 1, -1, -2), PlaneConic(1, 0, 1, f=-1), PlaneConic(1, 0, 0)):
            expected = [
                (x, y, z)
                for x, y, z in itertools.product(range(-5, 6), repeat=3)
                if (z or x or y) > 0 and math.gcd(x, y, z) == 1 and conic.evaluate(x, y, z) == 0
            ]
            self.assertCountEqual(conic.rational_points(5), expected)
        c = PlaneConic(1, 0, 1, f=-1)
        self.assertEqual(c.parametrize((-1, 0), 0, 1), (-1, 0, 1))
        self.assertEqual(PlaneConic(1, 0, 0, e=-1).parametrize((0, 1, 0), 2, 1), (2, 4, 1))
        with self.assertRaises(ValueError):
            list(PlaneConic(1, 0, 0).integer_points(0, 0))
        triples = [
            (a, b, c)
            for a in range(1, 100)
            for b in range(a + 1, 100)
            if (c := math.isqrt(a * a + b * b)) <= 100 and c * c == a * a + b * b
        ]
        self.assertCountEqual(pythagorean_triples(100, primitive=False), triples)
        self.assertCountEqual(pythagorean_triples(100), [t for t in triples if math.gcd(*t) == 1])


class FloorSumTest(unittest.TestCase):
    def test_moments_and_residue_order(self):
        rng = random.Random(321)
        for _ in range(500):
            m, n = rng.randrange(1, 100), rng.randrange(1, 60)
            a, b, c = [rng.randint(-300, 300) for _ in range(3)]
            seq = [a * i + b for i in range(n)]
            mod = [x % m for x in seq]
            self.assertEqual(min_mod_linear(n, m, a, b), min(mod))
            self.assertEqual(argmin_mod_linear(n, m, a, b), mod.index(min(mod)))
            self.assertEqual(count_mod_less(n, m, a, b, c), sum(x < c for x in mod))
            for k in (0, n // 2, n - 1):
                self.assertEqual(kth_mod_linear(n, m, a, b, k), sorted(mod)[k])
            for p, row in enumerate(floor_sum_moments(n, m, a, b, degree=5)):
                self.assertEqual(len(row), 6 - p)
                for q, v in enumerate(row):
                    self.assertEqual(v, sum(i**p * (x // m) ** q for i, x in enumerate(seq)))
            steps = [rng.randint(-40, 40) for _ in range(rng.randint(1, 6))]
            path = [b % m]
            for i in range(n - 1):
                path.append((path[-1] + steps[i % len(steps)]) % m)
            self.assertEqual(count_mod_increases(n, m, b, steps), sum(x < y for x, y in zip(path, path[1:])))
        args = 10**40, 999983, 999931, -(10**30)
        self.assertEqual(floor_sum_moments(*args)[0][1], floor_sum(*args))
        self.assertEqual(floor_sum_moments(0, 3, -1, -4), [[0, 0, 0], [0, 0], [0]])
        self.assertEqual(argmin_mod_linear(10, 1, 0, 1), 0)
        with self.assertRaises(ValueError):
            min_mod_linear(0, 4, 1, 0)
        with self.assertRaises(ValueError):
            kth_mod_linear(4, 4, 1, 0, 4)


class ArithmeticFunctionTest(unittest.TestCase):
    def test_lattice(self):
        for n in (1, 2, 12, 64, 360, 2**18 * 3**5):
            lattice = DivisorLattice(n)
            ds = lattice.divisors()
            self.assertEqual(ds, sorted(ds))
            self.assertEqual([lattice.index(d) for d in ds], list(range(len(ds))))
            a, b = [2 * d - 1 for d in ds], [1 - d for d in ds]
            for multiples in (True, False):
                z = lattice.zeta(a, multiples=multiples)
                self.assertEqual(
                    z, [sum(v for v, e in zip(a, ds) if (e % d if multiples else d % e) == 0) for d in ds]
                )
                self.assertEqual(lattice.mobius(z, multiples=multiples), a)
            for fn, combine in ((lattice.gcd_convolution, math.gcd), (lattice.lcm_convolution, math.lcm)):
                expected = dict.fromkeys(ds, 0)
                for x, u in zip(ds, a):
                    for y, v in zip(ds, b):
                        expected[combine(x, y)] += u * v
                self.assertEqual(fn(a, b), list(expected.values()))
                self.assertEqual(fn(a, b, mod=12), [v % 12 for v in expected.values()])
        with self.assertRaises(ValueError):
            DivisorLattice(10).zeta([0])
        with self.assertRaises(KeyError):
            DivisorLattice(10).index(3)

    def test_dirichlet_series(self):
        for n in (0, 1, 15, 100):
            for mod in (None, 1, 8, 37):
                one = DirichletSeries.ones(n, mod=mod)
                unit = DirichletSeries.unit(n, mod=mod)
                mu = DirichletSeries.mobius(n, mod=mod)
                identity = DirichletSeries.identity(n, mod=mod)
                phi = identity * mu
                self.assertEqual((one**-1).coefficients, mu.coefficients)
                self.assertEqual((one * mu).coefficients, unit.coefficients)
                self.assertEqual((identity**0).coefficients, unit.coefficients)
                tau = one**2
                for i in range(1, n + 1):
                    count = len(PrimeFactor.divisors(i))
                    val = PrimeFactor.totient(i)
                    self.assertEqual(tau[i], count % mod if mod else count)
                    self.assertEqual(phi[i], val % mod if mod else val)
                series = DirichletSeries([0] + [3 * i - 4 for i in range(1, n + 1)], mod=mod)
                self.assertEqual((series * series.inverse()).coefficients, unit.coefficients)
        with self.assertRaises(ValueError):
            DirichletSeries([0, 2]).inverse()
        with self.assertRaises(ValueError):
            DirichletSeries.ones(2) * DirichletSeries.ones(3)

    def test_summatory(self):
        sums = Summatory(500, cutoff=5)
        phi = mu = tau = sigma = 0
        for n in range(1, 301):
            ds = [d for d in range(1, n + 1) if n % d == 0]
            phi += sum(math.gcd(i, n) == 1 for i in range(1, n + 1))
            mu += PrimeFactor.mobius(n)
            tau += len(ds)
            sigma += sum(ds)
            self.assertEqual(sums.totient(n), phi)
            self.assertEqual(sums.mertens(n), mu)
            self.assertEqual(sum_of_divisor_counts(n), tau)
            self.assertEqual(sum_of_divisor_sums(n), sigma)
        self.assertEqual(sum_of_totients(300), phi)
        self.assertEqual(mertens(300), mu)
        for n, m in itertools.product((0, 1, 7, 54, 123), (0, 1, 2, 35, 83)):
            pairs = [(i, j) for i in range(1, n + 1) for j in range(1, m + 1)]
            for fn, method, op in (
                (sum_of_gcd, sums.gcd_sum, math.gcd),
                (sum_of_lcm, sums.lcm_sum, math.lcm),
                (count_coprime_pairs, sums.coprime_pairs, lambda a, b: math.gcd(a, b) == 1),
            ):
                expected = sum(op(i, j) for i, j in pairs)
                self.assertEqual(method(n, m), expected)
                self.assertEqual(fn(n, m), expected)
        for k in (2, 3, 4, 8):
            for n in (0, 1, 5, 10, 110, 1000):
                self.assertEqual(
                    count_k_free(n, k),
                    sum(all(i % (b**k) for b in range(2, math.isqrt(i) + 1)) for i in range(1, n + 1)),
                )

    def test_min25(self):
        for coefficients, prime_power in (
            ([-1, 1], lambda p, e: (p - 1) * p ** (e - 1)),
            ([2], lambda p, e: e + 1),
            ([-1], lambda p, e: -int(e == 1)),
            ([1, 0, 1], lambda p, e: 1 + p ** (2 * e)),
            ([0], lambda p, e: int(e % 2 == 0)),
        ):
            sums = DirichletSeries.multiplicative(10000, prime_power).prefix_sums()
            for n in (*range(100), 127, 256, 257, 323, 1000, 9999, 10000):
                self.assertEqual(sum_multiplicative(n, coefficients, prime_power), sums[n])
                self.assertEqual(sum_multiplicative(n, coefficients, prime_power, mod=8), sums[n] % 8)
