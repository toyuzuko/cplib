import itertools
import math
import random
import unittest
from collections import Counter
from fractions import Fraction

import cplib.mathematics as m


class DivisorTest(unittest.TestCase):
    def test_transforms(self):
        rng = random.Random(396)
        for n in range(25):
            arr = [rng.randrange(-15, 10) for _ in range(n + 1)]
            for multiples, summation, maximum in [
                (True, m.multiple_sum, m.multiple_max),
                (False, m.divisor_sum, m.divisor_max),
            ]:
                lists = [[arr[0]]] + [
                    [arr[j] for j in range(1, n + 1) if (j % i if multiples else i % j) == 0]
                    for i in range(1, n + 1)
                ]
                self.assertEqual(summation(arr), list(map(sum, lists)))
                self.assertEqual(maximum(arr), list(map(max, lists)))
                self.assertEqual(m.DivisibilityTable.transform(summation(arr), multiples, inverse=True), arr)
                self.assertEqual(summation(arr, mod=6), [sum(s) % 6 for s in lists])
        with self.assertRaises(ValueError):
            m.DivisibilityTable.transform([0], True, inverse=True, maximum=True)

    def test_subsets(self):
        for a in ([], [3], [1, 2, 3, 4, 6, 12, 12], [1, 1, 1], [2, 4, 6, 8, 10]):
            t = m.DivisibilityTable(a, 24)
            for k in (None, 1, 2, 3, 5):
                subsets = [
                    s
                    for r in range(1, len(a) + 1)
                    if k is None or k == r
                    for s in itertools.combinations(a, r)
                ]
                for fn, op in [(t.gcd_subset_counts, math.gcd), (t.lcm_subset_counts, math.lcm)]:
                    expected = Counter(op(*s) for s in subsets)
                    self.assertEqual(fn(k), [expected[i] for i in range(25)])
                    self.assertEqual(fn(k, mod=6), [expected[i] % 6 for i in range(25)])
            self.assertEqual(t.gcd_pair_counts(), t.gcd_subset_counts(2))
            for k in range(1, len(a) + 1):
                best = t.max_gcd_with(k)
                for x in a:
                    self.assertEqual(
                        best[x], max(math.gcd(*s) for s in itertools.combinations(a, k) if x in s)
                    )
            self.assertEqual(
                m.coprime_candidates(a, 30), [i for i in range(1, 31) if all(math.gcd(x, i) == 1 for x in a)]
            )
        self.assertEqual(m.coprime_candidates([0, 17], 20), [1])
        self.assertEqual(m.DivisibilityTable([4] * 100).gcd_subset_counts()[-1], 2**100 - 1)

    def test_coprime_rectangles(self):
        for a, b, c, d in itertools.product((1, 3, 10), repeat=4):
            self.assertEqual(
                m.count_coprime_pairs(b, d, lo=a, other_lo=c),
                sum(math.gcd(x, y) == 1 for x in range(a, b + 1) for y in range(c, d + 1)),
            )

    def test_sieves(self):
        linear = m.LinearSieve(180)
        self.assertEqual(linear.primes, m.enumerate_primes(180))
        self.assertEqual(m.smallest_prime_factors(0), [0])
        self.assertEqual(m.LinearSieve(0).tau(), [0])
        for lo, hi in ((1, 1), (1, 181), (3, 5), (4, 20), (49, 50), (60, 99), (123, 160)):
            seg = m.SegmentedSieve(lo, hi)
            for fn in ("factorizations", "mobius", "totient", "sigma", "tau", "omega", "liouville"):
                self.assertEqual(getattr(seg, fn)(), getattr(linear, fn)()[lo:hi])
            self.assertEqual(seg.omega(multiplicity=True), linear.omega(multiplicity=True)[lo:hi])
            self.assertEqual(seg.sigma(0), seg.tau())
            self.assertEqual(seg.jordan_totient(2), linear.jordan_totient(2)[lo:hi])
        phi, mu = linear.totient(), linear.mobius()
        factors = linear.factorizations()
        tau, sigma = linear.tau(), linear.sigma(3)
        omega, big = linear.omega(), linear.omega(multiplicity=True)
        liouville, jordan = linear.liouville(), linear.jordan_totient(2)
        for n in range(1, 181):
            ds = m.PrimeFactor.divisors(n)
            primes = m.PrimeFactor.factorize(n)
            self.assertEqual(factors[n], Counter(primes))
            self.assertEqual(linear.spf[n], min(primes, default=1))
            self.assertEqual((phi[n], mu[n]), (m.PrimeFactor.totient(n), m.PrimeFactor.mobius(n)))
            self.assertEqual((tau[n], sigma[n]), (len(ds), sum(x**3 for x in ds)))
            self.assertEqual(
                (omega[n], big[n], liouville[n]), (len(set(primes)), len(primes), (-1) ** len(primes))
            )
            self.assertEqual(sum(jordan[x] for x in ds), n * n)

    def test_prime_intervals(self):
        for lo in range(-3, 80):
            for hi in (lo, lo + 1, lo + 11, lo + 40):
                expected = [x for x in range(max(2, lo), hi) if m.PrimeFactor.is_prime(x)]
                self.assertEqual(m.enumerate_primes_range(lo, hi), expected)
                self.assertEqual(
                    m.enumerate_prime_powers(lo, hi),
                    [x for x in range(max(2, lo), hi) if len(set(m.PrimeFactor.factorize(x))) == 1],
                )
        self.assertEqual(m.enumerate_prime_powers(9), [2, 3, 4, 5, 7, 8, 9])
        with self.assertRaises(ValueError):
            m.SegmentedSieve(0, 10)


class IntervalTest(unittest.TestCase):
    def test_farey(self):
        for n in range(1, 17):
            fs = list(m.farey_sequence(n))
            for i, x in enumerate(fs):
                self.assertEqual(m.farey_select(n, i), x)
                self.assertEqual(m.farey_predecessor(n, x), fs[i - 1] if i else None)
                self.assertEqual(m.farey_successor(n, x), fs[i + 1] if i + 1 < len(fs) else None)
            for left, right in zip(fs, fs[1:]):
                mid = (left + right) / 2
                self.assertEqual(m.farey_predecessor(n, mid), left)
                self.assertEqual(m.farey_successor(n, mid), right)
        with self.assertRaises(IndexError):
            m.farey_select(3, 5)

    def test_simplest(self):
        rng = random.Random(171)
        for _ in range(300):
            a, b = sorted(Fraction(rng.randint(-20, 20), rng.randint(1, 10)) for _ in range(2))
            left, right = m.Rational(*a.as_integer_ratio()), m.Rational(*b.as_integer_ratio())
            for il, ir in itertools.product([True, False], repeat=2):
                kw = dict(include_left=il, include_right=ir)
                if a == b and not (il and ir):
                    with self.assertRaises(ValueError):
                        m.simplest_fraction(left, right, **kw)
                    self.assertEqual(m.count_fractions(8, left, right, **kw), 0)
                    continue

                def grid(q):
                    p = math.ceil(q * a) if il else math.floor(q * a) + 1
                    r = math.floor(q * b) if ir else math.ceil(q * b) - 1
                    return range(p, r + 1)

                q, p = next((q, p) for q in range(1, 22) for p in grid(q))
                self.assertEqual(m.simplest_fraction(left, right, **kw), m.Rational(p, q))
                self.assertEqual(
                    m.count_fractions(8, left, right, **kw),
                    sum(math.gcd(p, q) == 1 for q in range(1, 9) for p in grid(q)),
                )
        self.assertEqual(
            m.simplest_fraction(m.Rational(0), m.Rational(1, 10**100)), m.Rational(1, 10**100 + 1)
        )

    def test_irrational_and_beatty(self):
        for x in [m.QuadraticSurd(1, b, d, 5) for b in (-5, -2, 0, 3) for d in (2, 4, 5, 17)]:
            for n in (1, 3, 10, 33, 200):
                self.assertEqual(m.beatty_sum(n, x), sum((x * j).floor() for j in range(1, n + 1)))
                a = max(Fraction(math.floor(x * j), j) for j in range(1, n + 1))
                b = min(Fraction(math.ceil(x * j), j) for j in range(1, n + 1))
                self.assertEqual(m.best_lower_approximation(x, n).as_integer_ratio(), a.as_integer_ratio())
                self.assertEqual(m.best_upper_approximation(x, n).as_integer_ratio(), b.as_integer_ratio())
        x, y = m.QuadraticSurd(0, 1, 2), m.QuadraticSurd(0, 1, 3)
        self.assertEqual(m.simplest_fraction(x, y), m.Rational(3, 2))
        self.assertTrue(m.Rational(7, 5) < x < m.Rational(3, 2))
        self.assertEqual(m.Rational(1, 2), m.QuadraticSurd(0, 1, 4, 4))
        self.assertEqual(m.count_fractions(4, x, y), 2)
        self.assertEqual(m.count_fractions(4, -x, m.Rational(0), include_right=True), 9)
        self.assertEqual(m.simplest_fraction(m.Rational(7, 5), x), m.Rational(24, 17))
        self.assertEqual(m.simplest_fraction(-y, -x), m.Rational(-3, 2))
        n = 10**50
        self.assertEqual(m.beatty_sum(n, x) - m.beatty_sum(n - 1, x), (n * x).floor())
        for p in range(10):
            ds = m.egyptian_fraction(m.Rational(p, 9))
            self.assertEqual(ds, sorted(set(ds)))
            self.assertEqual(sum(Fraction(1, d) for d in ds), Fraction(p, 9))


class RepresentationTest(unittest.TestCase):
    def test_semigroups(self):
        for coins in ([1], [2, 2], [7, 9, 4], [6, 9, 20], [10, 6, 12], [28, 11, 29, 20]):
            s = m.NumericalSemigroup(coins)
            valid = {0}
            for i in range(1, 500):
                if any(i - x in valid for x in coins):
                    valid.add(i)
                self.assertEqual(s.count(i, include_zero=True), len(valid))
                self.assertEqual(s.contains(i), i in valid)
                v = s.representation(i)
                if i in valid:
                    self.assertEqual(sum(a * b for a, b in zip(coins, v)), i)
                else:
                    self.assertIsNone(v)
            first = sorted(valid)[1:60]
            self.assertEqual(list(itertools.islice(s.positive_sums(), len(first))), first)
            self.assertEqual([s.kth(k) for k in range(1, 1 + len(first))], first)
            if math.gcd(*coins) == 1:
                gaps = sorted(set(range(500)) - valid)
                self.assertEqual(list(s.gaps()), gaps)
                self.assertEqual(s.genus(), len(gaps))
                self.assertEqual(s.frobenius_number(), max(gaps, default=-1))
                self.assertEqual(s.conductor(), s.frobenius_number() + 1)
            else:
                self.assertIsNone(s.frobenius_number())
                self.assertIsNone(s.genus())
                self.assertIsNone(s.conductor())
                with self.assertRaises(ValueError):
                    list(s.gaps())
        self.assertEqual(m.NumericalSemigroup([10**9, 10**9 + 1]).kth(4), 2 * 10**9 + 1)

    def test_quadratic_regions(self):
        rng = random.Random(45)
        for _ in range(160):
            a, c = rng.randint(1, 8), rng.randint(1, 8)
            lim = math.isqrt(4 * a * c - 1)
            b = rng.randint(-lim, lim)
            d, e, f = (rng.randint(-15, 15) for _ in range(3))
            conic = m.PlaneConic(a, b, c, d, e, f)
            for strict in (False, True):
                kw = dict(strict=strict, x_min=-8, x_max=9, y_min=-9, y_max=10)
                pts = [
                    (x, y)
                    for x in range(-8, 10)
                    for y in range(-9, 11)
                    if conic.evaluate(x, y) <= -int(strict)
                ]
                self.assertEqual(conic.count_integer_points_inside(**kw), len(pts))
                self.assertEqual(
                    [(x, y) for x, lo, hi in conic.integer_slices(**kw) for y in range(lo, hi + 1)], pts
                )
            q = m.BinaryQuadraticForm(a, b, c)
            self.assertEqual(q.count_below(15) - q.count_below(15, strict=True), q.representation_count(15))
        with self.assertRaises(ValueError):
            m.PlaneConic(1, 0, -2).count_integer_points_inside()

    def test_linear_regions(self):
        for a, b, c in itertools.product(range(1, 6), range(1, 7), range(-1, 25)):
            pts = [(x, y) for x in range(c + 1) for y in range(c + 1) if a * x + b * y <= c]
            self.assertEqual(
                m.linear_lattice_sums(a, b, c), (len(pts), sum(x for x, y in pts), sum(y for x, y in pts))
            )

    def test_reduction(self):
        for D in range(-120, 0):
            if D % 4 not in (0, 1):
                continue
            forms = list(m.reduced_forms(D, primitive=False))
            primitive = list(m.reduced_forms(D))
            self.assertEqual(len(primitive), sum(math.gcd(q.a, q.b, q.c) == 1 for q in forms))
            self.assertTrue(primitive)
            for q in forms:
                a, b, c = q.a, q.b, q.c
                self.assertEqual(q.discriminant, D)
                self.assertLessEqual(abs(b), a)
                self.assertLessEqual(a, c)
                for t in (-40, 0, 5):
                    other = m.BinaryQuadraticForm(c, -b + 2 * c * t, a - b * t + c * t * t).reduced()
                    self.assertEqual((other.a, other.b, other.c), (a, b, c))

    def test_squares(self):
        for k in (2, 3, 4, 8):
            self.assertEqual(
                [m.sum_of_squares_count(k, n) for n in range(90)], m.sum_of_squares_series(k, 90)
            )

    def test_characters(self):
        chi = m.DirichletCharacter.from_exponents([None, 0, 1, 3, 2], 4)
        self.assertEqual(chi.conjugate()(-3), (3, 4))
        self.assertEqual(chi(4), -1)
        for q in range(1, 18):
            principal = m.DirichletCharacter.principal(q)
            for n in range(-12, 13):
                self.assertEqual(principal(n), int(math.gcd(q, n) == 1))
                self.assertEqual(
                    m.ramanujan_sum(q, n),
                    sum(d * m.PrimeFactor.mobius(q // d) for d in m.PrimeFactor.divisors(math.gcd(q, n))),
                )
        for invalid in ([0, 1, 1, -1], [0, -1], [0, 1, -1, 1, 1]):
            with self.assertRaises(ValueError):
                m.DirichletCharacter(invalid)


class CountingTest(unittest.TestCase):
    def test_binomial_rows(self):
        for n in range(45):
            row = [math.comb(n, i) for i in range(n + 1)]
            for mod in (1, 2, 3, 4, 7, 8, 9, 12, 25, 70, 101):
                self.assertEqual(m.binomial_row_mod(n, mod), [x % mod for x in row])
            for p in (2, 3, 5, 13):
                counts = Counter(m.valuation(x, p) for x in row)
                self.assertEqual(m.binomial_nonzero_count(n, p), counts[0])
                self.assertEqual(
                    m.binomial_valuation_counts(n, p), [counts[i] for i in range(max(counts) + 1)]
                )
                unit = math.factorial(n)
                while unit % p == 0:
                    unit //= p
                self.assertEqual(m.factorial_unit_part(n, p), unit)
                for mod in (1, p, p * p, 6, 15):
                    self.assertEqual(m.factorial_unit_part(n, p, mod), unit % mod)
        self.assertEqual(sum(m.binomial_valuation_counts(10**60, 3)), 10**60 + 1)

    def test_multinomial(self):
        for values in ([], [0], [1, 2, 3], [9, 7, 1, 0], [10, 10, 10]):
            expected = math.factorial(sum(values)) // math.prod(math.factorial(x) for x in values)
            for mod in range(1, 70):
                self.assertEqual(m.multinomial_mod(values, mod), expected % mod)
            for p in (2, 3, 5, 11):
                self.assertEqual(m.multinomial_valuation(values, p), m.valuation(expected, p))
        self.assertEqual(m.multinomial_mod([10**20, 1], 100), 1)

    def test_orbits(self):
        for n in range(1, 8):
            rot = [tuple((i + k) % n for i in range(n)) for k in range(n)]
            index = m.cycle_index(rot)
            for c in range(1, 4):
                words = list(itertools.product(range(c), repeat=n))
                necklaces = {min(w[i:] + w[:i] for i in range(n)) for w in words}
                bracelets = {min(v[i:] + v[:i] for i in range(n) for v in (w, w[::-1])) for w in words}
                self.assertEqual(sum(c ** len(s) * r for s, r in index.items()), len(necklaces))
                self.assertEqual(m.necklace_count(n, c), len(necklaces))
                self.assertEqual(m.bracelet_count(n, c), len(bracelets))
                for mod in (1, 2, 6, 8, 13):
                    self.assertEqual(m.necklace_count(n, c, mod=mod), len(necklaces) % mod)
                    self.assertEqual(m.bracelet_count(n, c, mod=mod), len(bracelets) % mod)
        with self.assertRaises(ValueError):
            m.cycle_index([[1, 1]])

    def test_partitions(self):
        for n in range(50):
            expected = sum(
                2 * i + 3 * j + 5 * k == n
                for i in range(n // 2 + 1)
                for j in range(n // 3 + 1)
                for k in range(n // 5 + 1)
            )
            self.assertEqual(m.restricted_partition(n, [2, 3, 2, 5]), expected)
            self.assertEqual(m.restricted_partition(n, [2, 3, 5], mod=4), expected % 4)
