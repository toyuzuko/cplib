# cplib.mathematics

[日本語](README.ja.md)

`cplib.mathematics` contains number-theoretic and algebraic algorithms.

See the [API reference](#api-reference) for signatures, examples and operation costs.

## Choosing a module

| Task | Start with |
| --- | --- |
| Factor individual integers or process a range | [Prime factors](docs/factorization.md) or [sieves](docs/sieve.md) |
| Solve quadratic equations in integers or parametrize a conic | [PellEquation](docs/arithmetic.md#pellequation) and [PlaneConic](docs/arithmetic.md#planeconic) |
| Approximate a real quadratic number by a fraction | [QuadraticSurd](docs/rational.md#quadraticsurd) |
| Convolve arithmetic functions or sum over large ranges | [DirichletSeries](docs/summatory.md#dirichletseries) and [Summatory](docs/summatory.md#summatory) |
| Solve congruences or find roots modulo an integer | [Modular arithmetic](docs/modular.md) |
| Compute in GF(2ᵐ) or repair missing and erroneous symbols | [Binary fields](docs/finite_field.md) and [error correction](docs/coding.md) |
| Count points and compute integer series | [Finite fields](docs/finite_field.md) and [elliptic curves](docs/elliptic.md) |
| Find integer points, add rational points or compute L-series coefficients | [IntegralEllipticCurve](docs/elliptic.md#integralellipticcurve) |
| Solve sums or differences of two cubes | [FermatCubic](docs/elliptic.md#fermatcubic) |
| Search for rational points or rule them out by congruences | [PlaneCubic](docs/elliptic.md#planecubic) and [BinaryQuartic](docs/elliptic.md#binaryquartic) |
| Transform a plane cubic or a quartic double cover | [WeierstrassTransform](docs/elliptic.md#weierstrasstransform) |
| Evaluate real elliptic integrals | [JacobiElliptic](docs/floating.md#jacobielliptic) |
| Count arrangements or evaluate factorials | [Combinatorics](docs/combinatorics.md) and [factorials](docs/factorial.md) |
| Multiply coefficient arrays or manipulate formal series | [Convolutions](docs/convolution.md) and [polynomials](docs/polynomial.md) |
| Work with linear transitions | [Matrices](docs/matrix.md) and [recurrences](docs/recurrence.md) |
| Repeat polynomial updates of the state | [Polynomial maps](docs/polynomial_map.md) |
| Infer patterns from small cases | [Guessing](docs/guessing.md) and [holonomic sequences](docs/holonomic.md) |
| Infer transitions from short words or digits | [Weighted automata](docs/weighted_automaton.md) |
| Infer tree folds, optimal scores or coefficient lists | [Structured automata](docs/structured_automaton.md) |
| Derive and verify recurrences | [Algebraic series](docs/algebraic.md) and [known sequences](docs/known_sequences.md) |

## Powers, divisibility and modular sequences

`integer_nth_root(n, k)` rounds down, including negative inputs for odd k.
`count_perfect_powers` counts each value once, so 64 counts once even
though it is a square, a cube and a sixth power. [ABC193 C](../../test/atcoder/abc193c/perfect_powers.py)
excludes one from that count. [ABC361 F](../../test/atcoder/abc361f/perfect_powers.py)
sets `include_one=True`.

For positive integers a and b, their product is a square exactly when
their square-free parts agree. [ABC254 D](../../test/atcoder/abc254d/squarefree_part.py)
counts ordered pairs. [ABC342 D](../../test/atcoder/abc342d/squarefree_part.py)
counts pairs of distinct indices and handles zero separately.

[ABC280 D](../../test/atcoder/abc280d/factorial_multiple.py) uses
`min_factorial_multiple` to invert divisibility of a factorial.
[ABC227 G](../../test/atcoder/abc227g/binomial_factorization.py) sieves a short
numerator interval and subtracts the prime exponents in the denominator.

`floor_sum_moments(n, m, a, b, degree)` returns a triangular table.
Entry [p][q] sums iᵖ times floor((ai+b)/m)ᑫ over 0 ≤ i < n. For residues
of the same progression, use `min_mod_linear`, `argmin_mod_linear`,
`count_mod_less` or the zero-based `kth_mod_linear`. For periodic increments,
[ABC156 F](../../test/atcoder/abc156f/modular_increases.py) counts rises in one pass over a period.

## Continued fractions and quadratic equations

`Rational.limit_denominator` and `QuadraticSurd.limit_denominator` choose
the smaller value on a tie. Only the denominator is bounded.
[ABC333 G](../../test/atcoder/abc333g/nearest_fraction.py) parses a decimal
exactly. Use `farey_sequence` to enumerate reduced fractions in [0, 1]
and `farey_rank` to locate a value without enumerating the sequence.

```python
from cplib.mathematics import PellEquation, QuadraticSurd, sqrt_continued_fraction

assert sqrt_continued_fraction(2) == (1, [2])
x = QuadraticSurd(0, 1, 2)
assert x.limit_denominator(10).as_integer_ratio() == (7, 5)
pell = PellEquation(2)
assert pell.nth_solution(3) == (99, 70)
assert list(pell.solutions_below(100)) == [(3, 2), (17, 12), (99, 70)]
```

`PellEquation(D)` requires a positive nonsquare D. It generates positive
solutions for norms ±1 from the fundamental unit. Other norms require
an explicit upper bound on x. For exact ring arithmetic, `QuadraticInteger`
stores a + b√D with integral coefficients. `EisensteinInteger` uses
ω² + ω + 1 = 0 and supports Euclidean division.

`BinaryQuadraticForm` enumerates signed ordered representations.
Definite forms allow complete enumeration. For an infinite family,
pass `bound` to limit both coordinates. `PlaneConic` accepts linear and
constant terms and can parametrize the rational points through a known
point. `pythagorean_triples` enumerates primitive triples by default.

```python
from cplib.mathematics import BinaryQuadraticForm, PlaneConic

assert BinaryQuadraticForm(1, 1, 1).representation_count(19) == 12
circle = PlaneConic(1, 0, 1, f=-1)
assert circle.parametrize((-1, 0), 2, 1) == (3, 4, 5)
```

## Divisor transforms and summatory functions

`DivisorLattice(m)` indexes only the divisors of m in ascending order.
[ABC349 F](../../test/atcoder/abc349f/divisor_lattice.py) groups subsequences
by their exact LCM. [ABC304 F](../../test/atcoder/abc304f/divisor_lattice.py)
uses the same inversion to recover the least period.

For a full coefficient table, `DirichletSeries` supports convolution,
inversion and signed powers. For repeated prefix queries, `Summatory`
caches quotient values. [ABC162 E](../../test/atcoder/abc162e/totient_sum.py)
groups equal quotients before summing totients. For a multiplicative
function whose values at primes are polynomial in p, `sum_multiplicative`
also accepts a rule for higher prime powers.

```python
from cplib.mathematics import DirichletSeries, Summatory, sum_multiplicative

phi = DirichletSeries.identity(100) * DirichletSeries.mobius(100)
assert phi.prefix_sums()[100] == Summatory(100).totient(100) == 3044
assert sum_multiplicative(100, [-1, 1], lambda p, e: (p-1)*p**(e-1)) == 3044
```

## Divisibility and interval sieves

`DivisibilityTable(a)` stores frequencies through the largest input. Set a
larger limit to retain larger LCMs. Subset counts distinguish equal entries
by index. [ABC170 D](../../test/atcoder/abc170d/divisor_sum.py) sums frequencies
over divisors. [ABC393 E](../../test/atcoder/abc393e/divisibility_table.py)
combines multiple counts with maxima over divisors.

[ABC215 D](../../test/atcoder/abc215d/coprime_candidates.py) filters candidates
coprime to all inputs. [ABC206 E](../../test/atcoder/abc206e/coprime_interval.py)
uses inclusive lower bounds on both axes of `count_coprime_pairs`.

`LinearSieve(n)` indexes tables by integer through n. `SegmentedSieve(L, R)`
covers [L, R) and uses index x - L. Both build individual tables on demand.
[ABC412 E](../../test/atcoder/abc412e/prime_powers.py) counts changes in a
running LCM by enumerating prime powers in a short interval.

```python
from cplib.mathematics import DivisibilityTable, LinearSieve, SegmentedSieve

table = DivisibilityTable([6, 10, 12, 15, 30], limit=60)
assert table.gcd_pair_counts()[6] == 3
assert table.lcm_subset_counts(2)[60] == 3
assert LinearSieve(20).sigma()[10:15] == SegmentedSieve(10, 15).sigma()
```

## Fractions, sums and lattice points

[ABC408 G](../../test/atcoder/abc408g/simplest_fraction.py) minimizes the
denominator in an open interval. `simplest_fraction` and `count_fractions`
accept rational and quadratic endpoints. Use `include_left` and `include_right`
to include endpoints. `beatty_sum` sums floors from index 1 through n.

`NumericalSemigroup` answers repeated queries using minimum sums per residue.
The table size is the least generator divided by the common gcd. For large
generators and a small rank, `kth` merges sorted streams without that table,
as in [ABC297 E](../../test/atcoder/abc297e/numerical_semigroup.py).

```python
from cplib.mathematics import NumericalSemigroup, QuadraticSurd, beatty_sum, simplest_fraction

x, y = QuadraticSurd(0, 1, 2), QuadraticSurd(0, 1, 3)
assert simplest_fraction(x, y).as_integer_ratio() == (3, 2)
assert beatty_sum(3, x) == 7
s = NumericalSemigroup([6, 9, 20])
assert (s.frobenius_number(), s.conductor()) == (43, 44)
```

For a positive definite quadratic part, `PlaneConic.integer_slices` gives
inclusive vertical intervals. [ABC191 D](../../test/atcoder/abc191d/lattice_points.py)
scales decimal inputs to integers. [ABC389 D](../../test/atcoder/abc389d/lattice_squares.py)
counts a quadrant using the farthest corner of each square.

## Coefficients and symmetry

[ARC117 C](../../test/atcoder/arc117c/binomial_row.py) uses one binomial row
modulo three. `binomial_valuation_counts` groups a row by the number of
base-p borrows. Its p argument must be prime. `binomial_row_mod` and
`multinomial_mod` also support composite moduli.

Use `necklace_count` for rotations and `bracelet_count` to include reflections.
`cycle_index` takes an explicitly enumerated group and returns rational
weights by cycle type. `sum_of_squares_count` evaluates a single coefficient
for 2, 3, 4 or 8 squares. `sum_of_squares_series` computes an entire prefix.

[enumerate_cycle_types](docs/combinatorics.md#enumerate_cycle_types) groups
permutations by the lengths of their cycles. Of the six permutations on three
elements, one fixes all three, three swap a pair and two rotate all three.
See [ABC284 Ex](../../test/atcoder/abc284ex/cycle_types.py).

[QFactorialMod](docs/factorial.md#qfactorialmod) replaces each factor i in a
factorial by the sum of the first i powers of q, starting at 1. For q = 2
the first three factors are 1, 3 and 7. The table requires every factor to
be invertible modulo the chosen modulus.
[ABC278 Ex](../../test/atcoder/abc278ex/q_factorial.py) uses the inverse table.

```python
from cplib.mathematics import QFactorialMod, enumerate_cycle_types

assert list(enumerate_cycle_types(3)) == [((1, 1, 1), 1), ((1, 2), 3), ((3,), 2)]
table = QFactorialMod(3, 2)
assert table.factorial(3) == 21 and table.comb(3, 1) == 7
```

## Set power series

Use [SubsetConvolution](docs/subset.md#subsetconvolution) with arrays of
length `2**n` indexed by masks. For each mask, `exp` adds the products of
block weights over all its set partitions. The inverse `log` recovers those
weights. The empty coefficient must be zero for `exp` and one for `log`
modulo `SubsetConvolution.get_mod()`. Composite moduli work too.

```python
from cplib.mathematics import SubsetConvolution

weights = [0, 2, 3, 5]
sums = SubsetConvolution.exp(2, weights)
assert sums == [1, 2, 3, 5 + 2 * 3]
assert SubsetConvolution.log(2, sums) == weights
```

[ABC236 Ex](../../test/atcoder/abc236ex/set_power_series.py) uses
`exp` to combine inclusion-exclusion weights for blocks of equal entries.

## Online convolution

Use [RelaxedConvolutionMod](docs/convolution.md#relaxedconvolutionmod)
when the next inputs depend on earlier product coefficients. At index n,
`append(a, b)` returns the sum of `a[i] * b[n-i]` modulo the current
`ConvolutionMod` prime. Keep the modulus and primitive root fixed throughout
the stream. The first n pairs take O(n log²(n + 1)) total time and O(n) space.

The Catalan recurrence feeds each result back into both inputs.

```python
from cplib.mathematics import RelaxedConvolutionMod

rc = RelaxedConvolutionMod()
catalan = [1]
for _ in range(5):
    catalan.append(rc.append(catalan[-1], catalan[-1]))
assert catalan == [1, 1, 2, 5, 14, 42]
```

[ABC315 Ex](../../test/atcoder/abc315ex/relaxed_convolution.py) keeps a
running sum of the outputs. For a finite product, append zeros after each
input ends until you have all the coefficients, as in the
[Library Checker solution](../../test/library_checker/convolution_mod.relaxed.test.py).

When one sequence is known, pass it to
[SemiRelaxedConvolutionMod](docs/convolution.md#semirelaxedconvolutionmod).
Each `append(value)` supplies one coefficient of the other sequence.
`new_stream()` shares the fixed sequence and its cached transforms, with
an independent input history starting at index zero.

```python
from cplib.mathematics import SemiRelaxedConvolutionMod

forward = SemiRelaxedConvolutionMod([2, 3])
backward = forward.new_stream()
assert [forward.append(x) for x in (1, 4, 5)] == [2, 11, 22]
assert [backward.append(x) for x in (0, 1, 0)] == [0, 2, 3]
```

[ABC213 H](../../test/atcoder/abc213h/semi_relaxed_convolution.py) uses two
streams for the two directions of each edge. The first kernel entry counts
roads of length one, so the input at distance t contributes to the result
at distance t + 1.

## Addition and XOR convolution

[convolution_add_xor](docs/convolution.md#convolutionmodconvolution_add_xor)
adds row indices and XORs column indices. For example, entries at (1, 3)
and (2, 1) contribute to (3, 2). For one row of a repeated product, use
[power_add_xor_coefficient](docs/convolution.md#convolutionmodpower_add_xor_coefficient)
as in [ABC265 Ex](../../test/atcoder/abc265ex/convolution_add_xor.py).

## Cross-correlation and pair sums

[cross_correlation](docs/convolution.md#cross_correlation) returns one sum
per full alignment. Omit the score for integer sliding dot products.
With a custom integer score, it chooses between direct evaluation, sliding
sums and a decomposition of the finite score table into integer products.

[pair_sum](docs/pair_sums.md#pair_sum) sums over positions i < j in input
order. Use integer addition, subtraction, multiplication, nonnegative powers
and comparisons of affine differences, including `abs` and `max` on those
differences. Use `compile_pair_sum` to reuse the expression on multiple
inputs. For bitwise XOR, use [sum_of_all_pairs_of_xor](docs/bit.md#sum_of_all_pairs_of_xor).

```python
from cplib.mathematics import cross_correlation, pair_sum, sum_of_all_pairs_of_xor

assert cross_correlation([1, 2, 3], [2, 1]) == [4, 7]
assert cross_correlation("abc", "a?", lambda x, y: y != "?" and x != y) == [0, 1]
assert pair_sum([4, 1, 3], lambda x, y: max(0, y-x)**2) == 4
assert sum_of_all_pairs_of_xor([1, 2, 3]) == 6
```

## Binary field arithmetic and convolution

A finite field is a finite set of numbers in which you can add, subtract,
multiply and divide by any nonzero number. The smallest field, GF(2),
has just 0 and 1, with 1 + 1 = 0. In a binary extension field we use these
two numbers as polynomial coefficients. For example, the bits of 3
represent x + 1. Its square is x² + 1 because the two x terms cancel,
so the result is encoded by 5.

[BinaryField64](docs/finite_field.md#binaryfield64) treats bit i as the
coefficient of xⁱ. Addition and subtraction are XOR. Multiplication is
carryless, with x⁶⁴ reduced to x⁴ + x³ + x + 1. Every nonzero value
has an inverse. For ordinary integer arithmetic with 64-bit wraparound,
use [Convolution64bit](docs/convolution.md#convolution64bit).

For example, two check words can recover two missing words a and b after
the known contributions have been removed. Let α be the field element
encoded by 2, the polynomial x. For s = a + b and t = a + αb, we have
s + t = (1 + α)b. The element 1 + α is encoded by 3.

```python
from cplib.mathematics import BinaryField64 as F

assert F.multiply(3, 3) == 5
assert F.multiply(1 << 63, 2) == 27
s, t = 7 ^ 11, 7 ^ F.multiply(2, 11)
b = F.multiply(s ^ t, F.inv(3))
assert (s ^ b, b) == (7, 11)
```

[ConvolutionBinaryField64](docs/convolution.md#convolutionbinaryfield64)
multiplies polynomials whose coefficients belong to this field. Index pairs
contribute to position i + j. At each position their field products are
combined by XOR. With a mask of zeros and ones, a single convolution
computes the parity of the selected positions for 64 bit streams at once.

```python
from cplib.mathematics import ConvolutionBinaryField64 as C

values = [3, 5, 7, 8, 6]
mask = [1, 0, 1, 1]
product = C.convolution(values, mask[::-1])
assert product[len(mask)-1:len(values)] == [3 ^ 7 ^ 8, 5 ^ 8 ^ 6]
assert C.autoconvolution([3, 2]) == [5, 0, 4]
```

The [Library Checker example](../../test/library_checker/convolution_F_2_64.test.py)
uses the same field representation. For self-convolution, each pair of
distinct indices occurs twice and cancels. Only the squares remain.

## Choosing a binary field

Use [BinaryField8](docs/finite_field.md#binaryfield8) for byte symbols
(modulus `0x11D`), [BinaryField16](docs/finite_field.md#binaryfield16) for
16-bit symbols (`0x1100B`) and `BinaryField64` for words (`(1 << 64) | 0x1B`).
The arithmetic methods keep the low bits of each operand. To select a
different representation, pass the degree and all bits of an irreducible
polynomial to `BinaryExtensionField`. Use the same modulus throughout a
calculation. The `BinaryField` type alias covers these choices.

`MatrixBinaryField` and `FormalPowerSeriesBinaryField` default to
`BinaryField64`. The names `MatrixBinaryField64` and
`FormalPowerSeriesBinaryField64` are aliases. Supply `field=` to choose
the field independently for each computation.

```python
from cplib.mathematics import (
    BinaryExtensionField, BinaryField8, FormalPowerSeriesBinaryField,
    MatrixBinaryField, berlekamp_massey_binary, evaluate_linear_recurrence_binary,
)

small = BinaryExtensionField(3, 0b1011)
assert small.multiply(4, 2) == 3
f = FormalPowerSeriesBinaryField([1, 2], field=BinaryField8)
assert (f * f.inv(4)).coef[:4] == [1, 0, 0, 0]
a = MatrixBinaryField(2, 2, [[0, 1], [1, 2]], field=BinaryField8)
terms = [1, 2, 5, 8, 21, 34]
bm = berlekamp_massey_binary(terms, field=BinaryField8)
assert bm == [1, 2, 1]
k = 10**18
term = evaluate_linear_recurrence_binary(bm[1:], terms[:2], k, field=BinaryField8)
assert term == a.bilinear_power([1, 0], [1, 2], k)
```

The leading one in the Berlekamp–Massey result is the coefficient of
the current term. The remaining entries multiply earlier terms, starting
with the most recent one. For a known order bound D, provide 2D terms to
`extrapolate_linear_recurrence_binary` for guaranteed prediction.

## Additive FFT and Reed–Solomon codes

[AdditiveFFT](docs/convolution.md#additivefft) evaluates a polynomial at a
power of two distinct points in the field. Reuse the plan for multiple
transforms. Read `plan.points` for their order, especially for the Cantor
basis of `BinaryField64`. For arbitrary points use `multipoint_evaluation`
and `interpolate` on `FormalPowerSeriesBinaryField`.

```python
from cplib.mathematics import AdditiveFFT, BinaryField8, ReedSolomon

plan = AdditiveFFT(4, field=BinaryField8)
code = ReedSolomon(4, 2)
word = code.encode([7, 11])
assert word == plan.forward([7, 11]) == [7, 12, 17, 26]
assert plan.inverse(word) == [7, 11, 0, 0]
assert code.decode([None, 12, None, 26]) == [7, 11]
assert code.repair([99, 12, 17, 26]) == word
assert ReedSolomon(4, 2, systematic=True).encode([7, 12]) == word
```

[ReedSolomon](docs/coding.md#reedsolomon) evaluates k coefficients in
ascending order at points 0 through n-1 over `BinaryField8` by default.
Use `points=` to supply n distinct points and `systematic=True` to place
the message in the first k positions. Keep the same field, points and
encoding mode on both ends. Symbols outside the field are rejected.
Decoding corrects E errors and S erasures (`None`) when 2E + S <= n - k.
Beyond this bound it may raise `ValueError` or return a different message.

### AtCoder examples over binary fields

- [Typical 90 057](../../test/atcoder/typical90_057/switch_matrix.py) counts
  switch settings from the dimension of a solution space over GF(2).
  [ABC091 C](../../test/atcoder/abc091c/edmonds_matrix.py) estimates the
  maximum matching size by taking the rank of a random matrix over GF(2⁶⁴).
- ABC009 D solves 32 independent recurrences over GF(2). Compare the
  [given coefficients](../../test/atcoder/abc009d/bitwise_recurrence.py)
  with [reconstruction from 2K terms](../../test/atcoder/abc009d/berlekamp_massey.py).
- [ARC084 F](../../test/atcoder/arc084f/polynomial_gcd.py) uses a polynomial
  gcd to characterize all results of left shifts and XORs.
  [ARC156 D](../../test/atcoder/arc156d/additive_fft.py) uses an additive
  FFT over GF(2¹⁶) to track the parity of the number of ways to form each sum.

## Finite fields and elliptic curves

[PrimeField](docs/finite_field.md#primefield) represents residues modulo a
prime. Binary extension fields represent polynomials by their bits. Both use
Python integers for field elements. `trace` and `norm` map to the prime
field. `frobenius(x, k)` applies the characteristic-power map k times,
with negative k for its inverse. In a binary field `sqrt(x)` is inverse
Frobenius. In a prime field it returns the smaller root or -1.

`frobenius_orbit` lists the distinct conjugates of an element.
`field_minimal_polynomial` returns the coefficients of its minimal
polynomial over the prime field in ascending order.

```python
from cplib.mathematics import BinaryExtensionField, field_minimal_polynomial, frobenius_orbit

field = BinaryExtensionField(3, 0b1011)
assert frobenius_orbit(2, field=field) == [2, 4, 6]
assert field_minimal_polynomial(2, field=field) == [1, 1, 0, 1]
```

An `EllipticPoint` is an integer pair or `None` for infinity. Over GF(q),
`count_points(n)` counts all points over GF(qⁿ). For consecutive degrees
from 1 through n, `point_counts(n)` enumerates the base field only once.
`closed_point_counts(n)` counts Frobenius orbits by their exact length.
Enumeration defaults to fields of at most 65536 elements. When all binary
coefficients are 0 or 1 the count starts from GF(2).

```python
from cplib.mathematics import EllipticCurve, PrimeField

e = EllipticCurve(PrimeField(5), 1, 1)  # y² = x³ + x + 1
p = e.point(0, 1)
assert e.multiply(p, 2) == (4, 2)
assert e.add(p, e.negate(p)) is None

curve = EllipticCurve(PrimeField(2), 1, 1, a3=1)  # y² + y = x³ + x + 1
assert curve.point_counts(4) == [1, 5, 13, 25]
assert curve.closed_point_counts(4) == [1, 2, 4, 5]
assert curve.zeta_function() == ([1, -2, 2], [1, -3, 2])
assert curve.zeta_series(5) == [1, 1, 3, 7, 15]
assert curve.zeta_coefficient(10**18, mod=1000) == (pow(2, 10**18, 1000)-1) % 1000
```

## Integral equations and rational points

[IntegralEllipticCurve](docs/elliptic.md#integralellipticcurve) takes the
same five coefficients as `EllipticCurve` over the integers. The positional
arguments are a4 and a6. Use `integer_points(lo, hi)` for integer pairs in
the inclusive x interval. The search uses one integer square root at most
per x and requires no bound on y.

For group operations a `RationalEllipticPoint` is an integer triple
`(X, Y, Z)` with x = X/Z² and y = Y/Z³, or `None` at infinity. Call
`point(x, y)` on integer pairs to get triples. Normalization makes Z
positive and coprime to X. Large multiples can have very large coordinates.

```python
from cplib.mathematics import IntegralEllipticCurve, RationalEllipticPoint

curve = IntegralEllipticCurve(1, 1)  # y² = x³ + x + 1
assert curve.discriminant == -496
assert curve.j_invariant == (6912, 31)
assert list(curve.integer_points(0, 3)) == [(0, -1), (0, 1)]
p: RationalEllipticPoint = curve.point(0, 1)
q = curve.multiply(p, 2)
assert q == (1, -9, 2)  # (1/4, -9/8)
assert curve.add(p, q) == (72, 611, 1)
assert curve.add(q, curve.negate(q)) is None
assert curve.reduce_point(q, 5) == curve.reduction(5).multiply((0, 1), 2)
```

`reduction(p)` and `reduce_point(point, p)` use the same locally minimal
equation and raise `ValueError` at primes of bad reduction. The Euler
factors and L-series also account for bad primes. `l_series(size)` returns
the Dirichlet coefficients indexed by n with a zero at index 0.
`l_coefficient(n)` only counts points for primes dividing n. Point counting
costs O(p) operations per prime after minimization, with a default upper
bound of 65536 for the prime or the largest requested series index.

For [curve 11.a3](https://www.lmfdb.org/EllipticCurve/Q/11/a/3) the
[associated modular form](https://www.math.columbia.edu/~chaoli/docs/BeilinsonBloch.html)
is η(τ)²η(11τ)². Its coefficients can be checked using `eta_power_series`.

```python
from cplib.mathematics import IntegralEllipticCurve, eta_power_series

e = IntegralEllipticCurve(a2=-1, a3=1)  # y² + y = x³ - x²
assert e.frobenius_traces(11) == {2: -2, 3: -1, 5: 1, 7: -2, 11: 1}
assert e.euler_factor(11) == [1, -1]
assert e.l_coefficient(12) == -2
assert e.l_series(9) == [0, 1, -2, -1, 2, 1, 2, -2, 0]
a = eta_power_series(2, 24)
assert e.l_series(25)[1:] == [
    sum(a[i]*a[n-11*i] for i in range(n//11+1)) for n in range(24)
]
```

### Sums and differences of two cubes

[FermatCubic](docs/elliptic.md#fermatcubic) represents x³ + y³ = n or,
with `difference=True`, x³ − y³ = n for a nonzero integer n. Its
`curve` is the integral model Y² = X³ − 432n². Cubic triples use a
common denominator (x/z, y/z). Elliptic triples use (X/Z², Y/Z³).
For example, doubling the point from 1³ + 2³ = 9 gives the rational
solution (20/7, −17/7).

```python
from cplib.mathematics import FermatCubic

cubic = FermatCubic(9)
p = cubic.to_elliptic(1, 2)
q = cubic.curve.multiply(p, 2)
assert cubic.from_elliptic(q) == (20, -17, 7)
assert cubic.to_elliptic(20, -17, 7) == q

diff = FermatCubic(397, difference=True)
assert (12, 11) in diff.integer_solutions()
assert diff.from_elliptic(diff.to_elliptic(12, 11)) == (12, 11, 1)
```

[ABC397 D](../../test/atcoder/abc397d/fermat_cubic.py) filters the ordered
integer solutions for positive coordinates. The iterator checks divisors
d = |x − y| with d³ ≤ 4|n| and tests a single elliptic x-coordinate per divisor.

### Plane cubics and binary quartics

Use [PlaneCubic](docs/elliptic.md#planecubic) for a general cubic equation.
Its ten integer coefficients multiply x³, x²y, xy², y³, x², xy, y², x, y, 1
in that order. [BinaryQuartic](docs/elliptic.md#binaryquartic) takes the
five coefficients of y² = ax⁴ + bx³ + cx² + dx + e in descending order.
Pass a known rational point to `to_weierstrass`. The transform checks
smoothness and sends this point to the identity of `transform.curve`.
It raises `ValueError` for a singular curve or an invalid base point.

| Model | Affine coordinates of (X, Y, Z) | Points at infinity |
| --- | --- | --- |
| `PlaneCubic` | (X/Z, Y/Z) | (X, Y, 0) on the cubic |
| `BinaryQuartic` | (X/Z, Y/Z²) | (1, Y, 0) with Y² = a |
| `IntegralEllipticCurve` | (X/Z², Y/Z³) | `None` |

On either source model, an integer pair stands for the triple with Z = 1.
`forward` and `inverse` return normalized points. Only the chosen base point
maps to `None`, even when other source points have Z = 0.

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(b=1, c=1, j=-6)  # xy(x+y) = 6
t = cubic.to_weierstrass((1, 2))
assert t.forward((1, 2)) is None
assert t.inverse(None) == (1, 2, 1)
p = t.forward((1, -1, 0))
assert t.inverse(t.curve.multiply(p, 2)) == (2, 1, 1)
```

For the quartic below, doubling a point gives the rational solution
x = −8/11, y = 101/121. The returned triple stores 11 as the common scale.

```python
from cplib.mathematics import BinaryQuartic

quartic = BinaryQuartic(1, 1, 1, 1, 1)
t = quartic.to_weierstrass((0, 1))
p = t.forward((0, -1))
q = t.curve.multiply(p, 2)
assert t.inverse(q) == (-8, 101, 11)
assert t.forward((-8, 101, 11)) == q
```

### Searching for a rational base point

Both models support `integer_points(lo, hi)` for an inclusive interval of x
with no bound on y. For rational points, `rational_points(bound)` limits
max(|X|, |Y|, Z) on a cubic and max(|X|, Z) on a quartic. A quartic can
therefore return |Y| larger than the bound. The search uses small moduli
to filter candidates and checks the survivors with exact integer arithmetic.

`points_at_infinity()` enumerates all rational points at infinity.
By default, bounded searches include those within the height bound.
Pass `include_infinity=False` for affine points only. A result of `None`
from `find_rational_point` leaves larger heights undecided.

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(a=1, d=1, j=-9)  # x³ + y³ = 9
assert list(cubic.points_at_infinity()) == [(1, -1, 0)]
assert list(cubic.integer_points(-2, 2)) == [(1, 2), (2, 1)]
assert cubic.find_rational_point(1, include_infinity=False) is None
base = cubic.find_rational_point(2, include_infinity=False)
assert base == (1, 2, 1)
assert cubic.to_weierstrass(base).inverse(None) == base
```

`points_mod(m)` yields one representative of each primitive projective
solution up to scaling by a unit. Primitivity means gcd(X, Y, Z, m) = 1
on a cubic or gcd(X, Z, m) = 1 on a quartic. On a quartic, scaling X and Z
by u scales Y by u². Use `has_point_mod(m)` to stop after finding a solution
for every prime power factor. Full enumeration is intended for small moduli.

A single modulus with no primitive solution rules out rational points.
`local_obstructions(limit)` returns the smallest such power of each prime
within the limit. An empty list leaves the question open.

```python
from cplib.mathematics import BinaryQuartic

quartic = BinaryQuartic(-1, e=-1)  # y² = −x⁴ − 1
assert quartic.has_point_mod(998244353)
assert list(quartic.points_mod(4)) == []
assert quartic.local_obstructions(16) == [4]
```

The two ABC397 D examples search over d = x − y using `integer_points`.
The [plane cubic](../../test/atcoder/abc397d/plane_cubic.py) keeps y as
the second coordinate. The [quartic](../../test/atcoder/abc397d/binary_quartic.py)
uses 3d(x + y) and checks that y is an integer when converting back.

[ABC166 D](../../test/atcoder/abc166d/binary_quartic.py) factors a difference
of fifth powers and uses `rational_points` to search for the reduced ratio
A/B. The point at infinity handles B = 0. In
[High Rate 2025 B](../../test/atcoder/highrate2025_b/plane_cubic.py),
`points_mod(m, affine_only=True)` enumerates the graph of the cube map
modulo m using only triples with Z = 1.

## Integer series and counting

The [series functions](docs/elliptic.md#q_series_power) return the first
`size` coefficients, starting at degree zero. They use exact integers by
default. Pass `mod` to reduce coefficients modulo any positive integer.
For negative powers, the constant term must be invertible.

`divisor_power_sums(0, size)` counts positive divisors.
[ABC172 D](../../test/atcoder/abc172d/divisor_power_sums.py) weights these
counts by their indices. [ABC292 C](../../test/atcoder/abc292c/divisor_power_sums.py)
uses them to count ordered factorizations of two products with a given sum.

`sum_of_squares_series` counts ordered tuples of signed integers, including
zero. For 25 the absolute values are (0, 5) or (3, 4), giving 4 + 8 ways.
`triangular_sum_series` uses nonnegative indices of triangular numbers.
`eta_power_series(-1, size)` counts unrestricted integer partitions.

```python
from cplib.mathematics import (
    divisor_power_sums, eta_power_series, q_series_power,
    sum_of_squares_series, triangular_sum_series,
)

assert sum_of_squares_series(2, 26)[25] == 12
assert triangular_sum_series(2, 6) == [1, 2, 1, 2, 2, 0]
assert eta_power_series(-1, 11)[10] == 42
assert divisor_power_sums(1, 13)[12] == 28
assert q_series_power([1, -1], -2, 5, mod=4) == [1, 2, 3, 0, 1]
```

For the Eisenstein series, modular discriminant and j-invariant, q = exp(2πiτ).
`j_invariant_series` returns q·j(q) so index zero holds the coefficient
of q⁻¹ in j. The theta series uses q = exp(πiτ).

```python
from cplib.mathematics import (
    eisenstein_series, j_invariant_series, modular_discriminant_series, theta_series,
)

assert eisenstein_series(4, 4) == [1, 240, 2160, 6720]
assert modular_discriminant_series(4) == [0, 1, -24, 252]
assert j_invariant_series(4) == [1, 744, 196884, 21493760]
assert theta_series(5) == [1, 2, 0, 0, 2]
```

## Real elliptic integrals and Jacobi functions

[JacobiElliptic](docs/floating.md#jacobielliptic) uses the parameter m = k²
and angles in radians. Omitting the amplitude gives a complete integral.
For an ellipse with semiaxes a ≥ b > 0, the complete second integral gives
the perimeter in double precision.

```python
from cplib.mathematics.floating import JacobiElliptic

a, b = 5, 3
perimeter = 4*a*JacobiElliptic(1-(b/a)**2).second()
assert abs(perimeter-25.526998863398) < 1e-12
```

## Matrix operations and transitions

Use [MatrixMod](docs/matrix.md#matrixmod) for any positive modulus. For
prime fields, [LinearAlgebraFp](docs/matrix.md#linearalgebrafp) also supports
row reduction and solving equations. Set the modulus on the class you use.
It is shared by that class. Keep it fixed while using a segment tree.

For [lgv](docs/matrix.md#linearalgebrafplgv), put the number of paths
from source i to sink j in entry (i, j). A square matrix uses all sinks.
With extra columns the method sums over ways to choose the sinks in order.
To count disjoint paths without signs, check that paths matching the
endpoints out of order must meet. In [ABC216 H](../../test/atcoder/abc216h/lgv.py),
two robots can only swap order by meeting first.

```python
from cplib.mathematics import LinearAlgebraFp, MatrixMod
from cplib.datastructure import SegmentTree

LinearAlgebraFp.set_mod(998244353)
a = LinearAlgebraFp(2, 2, [[0, 1], [1, 2]])
lu = a.factorize()
assert lu.solve([3, 7]) == [1, 3]
assert lu.solve_many(LinearAlgebraFp.identity(2))[0, 1] == 1
assert a.null_space() == []
assert a.rref()[1] == [0, 1]

MatrixMod.set_mod(6)
a6 = MatrixMod(2, 2, [[2, 3], [3, 2]])
assert (~a6).matvec([2, 3]) == [1, 0]

MatrixMod.set_mod(1000)
add = MatrixMod(2, 2, [[1, 3], [0, 1]])
double = MatrixMod(2, 2, [[2, 0], [0, 1]])
tree = SegmentTree(2, MatrixMod.then, MatrixMod.identity(2))
tree.build([add, double])
assert tree.prod(0, 2).matvec([4, 1]) == [14, 1]
tree.set(0, double)
assert tree.all_prod().matvec([4, 1]) == [16, 1]
assert double.pow_vec(5, [1, 1]) == [32, 1]
p, s = double.power_sum(5)
assert (p[0, 0], s[0, 0]) == (32, 31)
```

For a column vector, applying L then R gives R * L. Use `pow_vec(k, v)`
for Aᵏv or `bilinear_power(k, u, v)` over a prime field for a single
scalar uᵀAᵏv. The second result of `power_sum(k)` adds powers from
0 through k−1. This works even if I−A is singular.

For a graph with rows as sources, [MatrixBit](docs/matrix.md#matrixbit)
distinguishes parity from reachability. [score_power](docs/matrix.md#score_power)
uses integer edge weights and `None` for missing edges. All three powers
below use exactly two edges. Combine parallel edges by min or max for
scores and by addition for counts.

```python
from cplib.mathematics import MatrixBit, score_power

g = MatrixBit(4, 4, [[0, 1, 1, 0], [0, 0, 0, 1], [0, 0, 0, 1], [0]*4])
assert (g**2)[0, 3] == 0
assert g.boolean_power(2)[0, 3] == 1
cost = [[None, 3, -1, None], [None, None, None, 4], [None, None, None, 2], [None]*4]
assert score_power(cost, 2)[0][3] == 1
assert score_power(cost, 2, maximize=True)[0][3] == 7
```

## Polynomial state updates

[PolynomialMap](docs/polynomial_map.md#polynomialmap) takes a simultaneous
update of the state. All coordinates on the right use the old values.
For example, the following update adds the square of x before incrementing x.
Keeping x, s, 1 and x² is enough because (x+1)² = x² + 2x + 1.

```python
from cplib.mathematics import PolynomialMap

f = PolynomialMap(2, lambda x, s: (x+1, s+x**2))
assert f([3, 5]) == [4, 14]
plan = f.linearize()
assert plan.matrix.shape == (4, 4)
assert plan.pow_vec(10, [1, 0]) == [11, 385]
assert plan.sum_vec(10, [1, 0])[0] == 55

fib = PolynomialMap(3, lambda a, b, s: (b, a+b, s+a**3))
assert fib.linearize().pow_vec(10, [0, 1, 0]) == [55, 89, 51436]
```

`linearize()` adds monomials until applying the update to every basis
element gives a linear combination of the basis. The matrix then works
for every initial state. `pow_vec(k, v)` gives the state at time k and
`sum_vec(k, v)` adds states at times 0 through k−1. The default method
works for composite moduli too.

Over a prime field, `span=True` can keep a whole polynomial as a single
coordinate. In the next example the difference x−y stays constant, so
one extra coordinate (x−y)² suffices.

```python
f = PolynomialMap(2, lambda x, y: (x+(x-y)**2, y+(x-y)**2))
plan = f.linearize(span=True)
assert len(plan.basis) == 3
assert plan.pow_vec(10, [5, 2]) == [95, 92]
```

For x → x² + 1 the formal degree doubles at each step. Over a small
prime field, `reduce_powers=True` uses xᵖ = x on field elements. Even
then, n variables can require up to pⁿ monomials. Exceeding a search
limit raises `ExpansionLimit` without truncating the result.

To combine different updates, use `linearize_many` so that all matrices
act on the same basis. Compose them in chronological order with `then`.
For a segment tree, `type(a.matrix).identity(len(a.basis))` gives an
identity with the correct modulus.

```python
inc = PolynomialMap(2, lambda x, s: (x+1, s), mod=100)
add = PolynomialMap(2, lambda x, s: (x, s+x**2), mod=100)
a, b = PolynomialMap.linearize_many([inc, add])
assert a.matrix.then(b.matrix).matvec(a.lift([2, 0]))[:2] == [3, 9]
```

### Selecting and summing outputs

Use `outputs` for polynomials of the current state. `pow_outputs(k, v)`
evaluates them at time k. `sum_outputs(k, v)` sums them at times 0 through
k−1. Both batch methods reuse matrix squares for the same initial state.
The corresponding matrix methods are `pow_vec_many` and `sum_vec_many`.

`outputs_only=True` starts the basis with just the requested polynomials
and disables `pow_vec` and `sum_vec`. Here the growing degree of y has
no effect on the sums of powers of x.

```python
from cplib.mathematics import LiftedMap, PolynomialMap

f = PolynomialMap(2, lambda x, y: (x+1, y*y+1), mod=2**32)
plan = f.linearize(outputs=lambda x, y: (x**2, x**3), outputs_only=True)
assert plan.pow_outputs(2, [1, 7]) == [9, 27]
assert plan.sum_outputs_many([3, 0, 2], [1, 7]) == [[14, 36], [0, 0], [5, 9]]
```

For independent branches, `LiftedMap.weighted_sum` combines plans from
one `linearize_many` call or bindings of one action. Each path contributes
the product of its branch weights. Lift alternative initial states separately
before adding their vectors.

```python
stay, inc = PolynomialMap.linearize_many(
    [PolynomialMap(1, lambda x: x), PolynomialMap(1, lambda x: x+1)],
    outputs=lambda x: x*x,
)
walk = LiftedMap.weighted_sum([stay, inc], [2, 1])
assert walk.pow_outputs(2, [0]) == [8]
```

### Parameterized updates and range sums

Pass the parameters after the state variables. `compile_action` builds a
single basis for all parameter values. Use `bind` for repeated updates
with fixed parameters, or `segment_tree` to update a half-open interval.
The tree sums the outputs of its individual elements. A constant 1 in
the basis tracks the interval length modulo the chosen modulus.

```python
from cplib.mathematics import PolynomialMap

f = PolynomialMap(2, lambda a, b, u, v: (a+u, b+v), parameters=2)
action = f.compile_action(outputs=lambda a, b: a*b, outputs_only=True)
assert action.bind([1, 2]).pow_outputs(3, [2, 4]) == [50]

tree = action.segment_tree([(1, 3), (2, 4)], composition=lambda f, g: (f[0]+g[0], f[1]+g[1]))
tree.range_apply(0, 2, (1, 0))
tree.range_apply(1, 2, (0, 2))
assert tree.prod(0, 2) == [24]
```

By default the tree composes update matrices. When the family is closed
under composition, supply `composition(new, old)` to store just the
parameters. The result must apply old first, then new.

### Following one orbit

For a short cycle, `orbit` records the states visited from one initial
vector. `StateOrbit` also accepts a deterministic vector update directly.
Its prefix sums are exact integers unless a positive modulus is supplied.
The default limit is 100000 distinct states.

```python
from cplib.mathematics import PolynomialMap

orbit = PolynomialMap(1, lambda x: x*x, 1001).orbit([2])
assert orbit.sum_vec(6) == [1369]
assert orbit.sum_vec(6, mod=1001) == [368]
```

### AtCoder examples

| Example | Main operation |
| --- | --- |
| [ABC293 E](../../test/atcoder/abc293e/polynomial_map.py) | Sum a geometric progression with a composite modulus |
| [ABC357 D](../../test/atcoder/abc357d/polynomial_map.py) | Repeat an affine update |
| [ABC129 F](../../test/atcoder/abc129f/polynomial_map.py) | Bind a multiplier for each digit count |
| [ABC200 F](../../test/atcoder/abc200f/polynomial_map.py) | Sum branches of a quadratic update |
| [ABC357 F](../../test/atcoder/abc357f/polynomial_map.py) | Sum products after range additions |
| [ABC179 E](../../test/atcoder/abc179e/polynomial_map.py) | Sum integer residues along an orbit |

## From a small DP to a distant term

Import from `cplib.mathematics`. Indices start at zero. The fitting routines
use the prime modulus configured by `FormalPowerSeriesMod` (default 998244353).
`find_affine_cycle` uses ordinary integer vectors.

In [coefficient_of_rational_polynomial](docs/polynomial.md#coefficient_of_rational_polynomial),
`free_bits` marks the bits of the requested index that may be cleared.
For example, `k=5, free_bits=5` sums coefficients 0, 1, 4 and 5 because
5 is binary 101. See [ABC300 Ex](../../test/atcoder/abc300ex/bostan_mori.py).

```python
from cplib.mathematics import extrapolate_linear_recurrence

def counts():
    # Binary strings without adjacent ones, grouped by the final bit.
    zero, one = 1, 0
    while True:
        yield zero + one
        zero, one = (zero + one) % 998244353, zero

assert extrapolate_linear_recurrence(counts(), 20, order_bound=2) == 17711
```

A fixed linear transition on D states and a fixed linear output give a
recurrence of order at most D by Cayley–Hamilton. With a generator and
this bound, at most D+d terms are consumed for a degree-d fit. The residuals
obey the same order-D recurrence, so D zero residuals suffice. The generator
can also stop earlier at the target. Its remaining terms are never checked.

For a list or another `Sequence`, a known term is returned directly.
When extrapolating, all supplied terms are checked against the order bound.
Without a proven bound a finite prefix only gives a prediction.

- [ABC204 F](../../test/atcoder/abc204f/recurrence.py) scans a column at a
  time with a boundary mask. [ABC305 G](../../test/atcoder/abc305g/recurrence.py)
  stores short suffixes, including the initially empty string.
- [ABC198 F](../../test/atcoder/abc198f/quasipolynomial.py) fits one polynomial
  per residue from small coin DPs. Use `find_quasipolynomial` with period
  bound 1 for ordinary polynomial fitting.

## Learning a linear DP on words and digits

`find_weighted_automaton` queries every word through the given length,
including the empty string. The number of calls grows exponentially for
two or more letters. For prefixes p and suffixes q it selects an invertible
block H of values f(pq). In the prefix basis, letter c acts by the matrix
of f(pcq) times the inverse of H. Every observation is replayed.

```python
from cplib.mathematics import find_regular_sequence, find_weighted_automaton

machine = find_weighted_automaton(lambda s: s.count('a'), 'ab', 3)
assert machine is not None and machine.dimension == 2
assert machine.evaluate_repeated('aba', 100) == 200
digits = find_regular_sequence([n.bit_count() for n in range(64)])
assert digits is not None and digits.evaluate_index(2**100 - 1) == 100
```

The rank of H lower-bounds the true dimension. A matching upper bound
certifies the result. [ABC138 F](../../test/atcoder/abc138f/weighted_automaton.py)
reads two bounds as paired bits. [ABC200 F](../../test/atcoder/abc200f/weighted_automaton.py)
powers a word product. [ABC246 Ex](../../test/atcoder/abc246h/weighted_automaton.py)
combines products with a segment tree. [AGC027 E](../../test/atcoder/agc027e/weighted_automaton.py)
illustrates a heuristic fit from exhaustive search.

### Finite alphabets

Pass a string such as `"ab"` to give the oracle strings. With any other
finite iterable of hashable symbols, including a list, set or generator,
the oracle receives tuples starting with `()`. Repeated symbols are
removed in first-seen order. Use an ordered alphabet when digit order
matters for `evaluate_index`. Evaluation accepts any iterable of symbols.

```python
from itertools import product
from cplib.mathematics import find_weighted_automaton

sums = find_weighted_automaton(sum, [1, 3, 5, 7], 3)
assert sums is not None and sums.evaluate([7, 1, 3]) == 11

def differences(pairs):
    return sum(x != y for x, y in pairs)

bits = find_weighted_automaton(differences, product(range(2), range(2)), 3)
assert bits is not None and bits.evaluate(zip([0, 1], [1, 1])) == 1
```

The same convention applies to max-plus and polynomial states. Postfix
trees use strings when both `leaves` and `operations` are strings and
tuples otherwise. Leaf and operation labels must be disjoint.

## Tree folds, optimal scores and polynomial states

These extensions of [automatic DP](https://scrapbox.io/ecotteaCP/自動_DP) use
different assumptions about the output of the small solver.

| Small solver | Method | Example |
| --- | --- | --- |
| Scalar on a rooted tree | [Bilinear tensors](docs/structured_automaton.md#find_tree_automaton) | [ABC149 F](../../test/atcoder/abc149f/tree_automaton.py) |
| Best integer score or `None` | [Max-plus transitions](docs/structured_automaton.md#find_max_plus_automaton) | [ABC155 E](../../test/atcoder/abc155e/max_plus.py) |
| Counts by size, in ascending order | [Polynomial matrices](docs/structured_automaton.md#find_fps_automaton) | [ABC248 F](../../test/atcoder/abc248f/fps_automaton.py) |

```python
from cplib.mathematics import find_tree_automaton, find_fps_automaton

tree = find_tree_automaton(lambda t: t.count("x"))
leaf = tree.leaves["x"]
assert tree.output(tree.combine(leaf, leaf)) == tree.evaluate("xx*") == 2

# Each letter multiplies the current monomial by x.
series = find_fps_automaton(lambda w: [0]*len(w) + [1], "a")
assert series.evaluate_repeated("a", 3) == [0, 0, 0, 1]
```

For rooted trees, `tree_format` accepts `"adjacency"`, `"edges"` or
`"parent"`. Each leaf starts a vertex and each join attaches the right
root as the next child of the left root. Use `leaves` for possible vertex
labels and `operations` for possible edge labels. For multiple vertex
types use `naive(tree, labels)`. Multiple edge types add a label to each
edge. See the [tree input examples](../tools/README.md) for all three
formats, child order, numbering and root selection.

For trees, a row records answers after plugging the subtree into each
one-hole context. A basis of d rows gives d coordinates for every pair of
basis subtrees joined by an operation. These coordinates form the tensor.
If the true DP has at most d states over the field, the probes distinguish
all these states and bilinearity determines every join. Enumeration grows
as the Catalan numbers even for a single leaf type and a single operation.

For max-plus, shift each prefix row as high as possible without exceeding
the target at any suffix. Keep a transition only when the resulting maximum
matches the target. The fit then removes redundant edges on the training
set. Use `None` for unreachable paths and negate finite costs for minimization.

For polynomial states, a row includes all coefficients for every suffix.
Shifts by powers of x turn the search for polynomial entries into scalar
linear systems. Supply complete polynomials during training. Evaluation
can truncate modulo x**precision. Both this search and max-plus can miss a
representation or overfit. Test on longer inputs with [auto_dp](../tools/docs/auto_dp.md).

## Numeric weights

[`find_polynomial_transition`](docs/weighted_automaton.md#find_polynomial_transition)
uses h+1 distinct weights in a shared state basis, then interpolates each
matrix entry. Each input position must have degree at most h with the
other weights fixed. Test weights outside the grid as well.
[ABC224 F](../../test/atcoder/abc224f/polynomial_transition.py) learns all
digit transitions from two digits. For consecutive weights, use
`evaluate_progression` with the same FPS modulus.

### Weighted polynomial states and sums of powers

[find_weighted_fps_automaton](docs/structured_automaton.md#find_weighted_fps_automaton)
learns transitions for (symbol, weight) pairs. The weight and the variable
that marks the output index have independent degree bounds. Fit on a
common grid and test the interpolation at fresh weights.

[ABC481 G](../../test/atcoder/abc481g/weighted_fps.py) fixes a candidate
and learns the distribution of its rank. A weight counts how many of
another pancake's two choices precede the candidate. The three resulting
factors are 2, 1+x and 2x. Sorting all endpoints keeps changes in their
exponents small, so [sum_polynomial_powers](docs/power_sum.md#sum_polynomial_powers)
can aggregate all candidate contributions in O(N log² N) with NTT.
Use [sum_shifted_binomials](docs/power_sum.md#sum_shifted_binomials)
for sums of c x^p (1+x)^q. Both functions use the current FPS modulus.

For a one-state FPS model, `factors(symbols)` returns the transition
polynomials. Use `sum_products(symbols, terms)` to add scaled outputs
given by symbol counts. It includes the final polynomial once per word.
[order_statistic_terms](docs/power_sum.md#order_statistic_terms) supplies
these counts while sweeping equal-width rows of choices.
[sum_order_statistics](docs/power_sum.md#sum_order_statistics) computes
all sorted rank sums directly for independent choices and any score function.

## Skipping repeated states with an additive shift

Use `find_affine_cycle` when the complete state has a fixed deterministic
transition satisfying `T(v + c) = T(v) + c`, with c added to every coordinate.
The first repeated vector of differences from coordinate zero determines
the period and the common gain. A repeated score alone is insufficient.

- [AGC036 B](../../test/atcoder/agc036b/affine_cycle.py) jumps between empty
  stacks. The cursor and the start of its current block advance together
  over a cycle. Their difference follows a permutation of N indices, so
  the search takes at most N+1 states. The gain counts consumed elements
  and lets us skip whole cycles in O(N) total time and space.
- [ABC358 G](../../test/atcoder/abc358g/affine_cycle.py) tracks the best
  score at every cell. A uniform increase between two consecutive turns
  persists forever. Use `cycle.reduce` on the remaining turn count to skip
  ahead. Even without that shortcut, an optimal walk can stay in place
  after V-1 moves for V cells. Checking only adjacent vectors takes O(V)
  space and O(V L) time for L visited vectors.

## Guessing polynomial relations

```python
from cplib.mathematics import (
    evaluate_polynomial_recurrence, find_polynomial_recurrence,
    find_algebraic_generating_function,
)

# Catalan numbers from a quadratic DP.
a = [1]
for n in range(12):
    a.append(sum(a[i] * a[n-i] for i in range(n+1)))
coef = find_polynomial_recurrence(a, max_order=2, max_degree=1)
assert coef == [[998244351, 998244349], [2, 1]]
assert evaluate_polynomial_recurrence(coef, [1], 15) == 9694845
assert find_algebraic_generating_function(a, 2, 1) == [[1], [998244352], [0, 1]]
```

Polynomials use ascending degrees. The first fit means
`(n+2) a[n+1] = (4n+2) a[n]`. The second means
`1 - F(x) + x F(x)^2 = 0` through the supplied precision.
`find_sequence_relation` searches for polynomial dependencies between
arbitrary equal-length columns. These routines solve homogeneous systems
with at least as many rows as unknowns and return `None` on failure.
For an algebraic fit P(x,y), factors x and (for nonconstant F) y-F(0)
can hide errors by shifting them past the end of the samples. Such fits
are skipped. Prove a candidate separately before relying on extrapolation.

Two AtCoder examples infer the recurrence directly from a short DP prefix
and justify the fit before evaluating the requested term.

- [ARC145 C](../../test/atcoder/arc145c/holonomic.py) counts open and closed
  pairs for sizes 0 through 6. The ratio of consecutive counts certifies
  a first-order recurrence with quadratic coefficients.
- [ABC222 H](../../test/atcoder/abc222h/holonomic.py) counts binary trees
  through size 23. Substituting the generating function into the residual
  gives a polynomial of degree at most 23 after clearing denominators.
  The 24 samples certify an order-three recurrence with cubic coefficients.

Two other examples use the fitted polynomials directly.

- [ABC222 H, algebraic solution](../../test/atcoder/abc222h/algebraic.py)
  uses `find_algebraic_generating_function` on ten tree counts. It reads
  the polynomial H from the equation T = x H(T), then uses Lagrange
  inversion to compute the coefficient of degree N-1 in H raised to N,
  divided by N. Differentiating the power gives a recurrence with linear
  coefficients, evaluated in O(sqrt(N) log(N+1)) time.
- [ABC290 F](../../test/atcoder/abc290f/sequence_relation.py) enumerates
  degree sequences for N = 2 through 7. With m = N-2, `find_sequence_relation`
  fits P(m) C(m) + Q(m) D(m) = 0 between their count C and the sum D of
  their maximum diameters. Stars and bars supplies C at larger indices.
  Batch inversion of Q gives O(max(N) + T) total time for T queries.

## Certifying a recurrence from an equation

[`algebraic_to_recurrence`](docs/algebraic.md#algebraic_to_recurrence) needs
a simple branch of P(x,F)=0. Supply F(0) with P(0,F(0))=0 and a nonzero
partial derivative in F there. Newton iteration generates enough terms
to certify a recurrence within the search bounds.

```python
from cplib.mathematics import algebraic_to_recurrence, evaluate_polynomial_recurrence

equation = [[1], [-1], [0, 1]]  # 1 - F + x F² = 0
coef = algebraic_to_recurrence(equation, 1)
assert coef is not None
assert evaluate_polynomial_recurrence(coef, [1], 10) == 16796
```

For P of bidegree (h,m), order d and coefficient degree r, put
e = max(0,2r-1). After clearing derivatives the residual has bidegree
at most (d+eh, 1+e(m-1)). Its resultant with the branch factor has
x-degree at most m(d+eh)+h(1+e(m-1)). Vanishing beyond this bound
certifies the identity. [ABC222 H](../../test/atcoder/abc222h/certified.py)
uses the equation directly. A guessed equation still needs justification.

[`find_hypergeometric_ratio`](docs/known_sequences.md#find_hypergeometric_ratio)
fits a rational forward ratio. [ARC145 C](../../test/atcoder/arc145c/holonomic.py)
verifies the recurrence against a known ratio by clearing denominators.
[ABC290 F](../../test/atcoder/abc290f/known_sequence.py) instead fits a
rational multiple of Catalan numbers. Reference formulas use the active
FPS field and stop at singular denominators, even when another formula
could define the sequence there.

## Direct products of polynomial matrices

[ABC266 G](../../test/atcoder/abc266g/matrix_product.py) uses
`polynomial_matrix_product` to sum inclusion-exclusion terms. When
`T[i+1] / T[i] = p(i) / q(i)`, keep the column of the partial sum and
the current term. Multiply by `[[q(i), p(i)], [0, p(i)]]` at each step.
The product's top-left entry is the accumulated denominator, so one
division at the end suffices. Each q(i) must be invertible.
The same function computes each factorial as a 1 by 1 matrix product.
For L = R + G + B the example takes O(sqrt(L) log(L+1)) time and
O(sqrt(L)) space under modulus 998244353.

`evaluate_polynomial_recurrence` multiplies polynomial companion matrices
in blocks using `polynomial_matrix_product`. For fixed order and degree
the cost is quasi-linear in the square root of the index with sufficient
NTT capacity. Large dense interpolation steps can use CRT convolution
when the current prime has insufficient NTT capacity. Quadratic fallback
can bring the cost back to linear time. A zero of the leading polynomial
at n prevents division. For an order-d relation, supply terms through
index n+d to restart after that step.

## Modulus requirements for formal power series

`FormalPowerSeriesMod.set_mod(m)` accepts any integer `m >= 2`. Addition,
subtraction, multiplication, differentiation and nonnegative integer powers work
for composite moduli. Series division (`/`) and inversion (`~f`) require the
divisor's constant coefficient to be coprime to `m`. Polynomial quotient and
remainder (`//`, `%`, `divmod_poly`) require its leading coefficient to be
coprime to `m`. A zero divisor polynomial or a zero coefficient used as a
series denominator raises `ZeroDivisionError`. A nonzero coefficient without
an inverse raises `ValueError`. Composition also works for composite moduli.
For a nonempty series, compositional inversion requires a zero constant term
and a linear coefficient coprime to `m`. For odd composite `m`, `sqrt`
accepts a constant coefficient congruent to 1 and returns the root with
constant coefficient 1. Integral, `log`, `exp` and polynomial GCD currently
require a prime modulus.

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package mathematics
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`algebraic.py`](docs/algebraic.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`algebraic_series_prefix`](docs/algebraic.md#algebraic_series_prefix) | function | Lift a simple root of P(0,y) to count coefficients of P(x,F)=0. |
| [`verify_algebraic_recurrence`](docs/algebraic.md#verify_algebraic_recurrence) | function | Prove or refute a polynomial recurrence for a specified simple branch. |
| [`algebraic_to_recurrence`](docs/algebraic.md#algebraic_to_recurrence) | function | Derive a certified polynomial recurrence for a simple branch, or None within the bounds. |

### [`arithmetic.py`](docs/arithmetic.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`GaussianInteger`](docs/arithmetic.md#gaussianinteger) | class | Gaussian integer ``real + imag * i``. |
| [`NimProduct64`](docs/arithmetic.md#nimproduct64) | class | Nim product for unsigned 64-bit integers. |
| [`two_square_sum`](docs/arithmetic.md#two_square_sum) | function | Enumerate representations of ``n`` as a sum of two squares. |
| [`linear_indeterminate_equation`](docs/arithmetic.md#linear_indeterminate_equation) | function | Solve the linear Diophantine equation ax + by = c. |
| [`linear_indeterminate_equation_min_abs_sum`](docs/arithmetic.md#linear_indeterminate_equation_min_abs_sum) | function | Solve ``a * x + b * y = c`` while minimizing ``abs(x) + abs(y)``. |
| [`linear_indeterminate_equation_with_limits`](docs/arithmetic.md#linear_indeterminate_equation_with_limits) | function | Solve the linear Diophantine equation ax + by = c with constraints on the solution. |
| [`linear_congruence`](docs/arithmetic.md#linear_congruence) | function | Solve the linear congruence equation a * x ≡ b (mod m). |
| [`DivisibilityTable`](docs/arithmetic.md#divisibilitytable) | class | Frequencies of positive integers through limit, defaulting to the maximum. |
| [`divisor_sum`](docs/arithmetic.md#divisor_sum) | function | Sum the entries at divisors of each positive index, preserving slot zero. |
| [`multiple_sum`](docs/arithmetic.md#multiple_sum) | function | Sum the entries at multiples of each positive index, preserving slot zero. |
| [`divisor_max`](docs/arithmetic.md#divisor_max) | function | Maximize over divisors of each positive index, preserving slot zero. |
| [`multiple_max`](docs/arithmetic.md#multiple_max) | function | Maximize over multiples of each positive index, preserving slot zero. |
| [`coprime_candidates`](docs/arithmetic.md#coprime_candidates) | function | List positive integers through limit coprime to every input. |
| [`GcdConvolution`](docs/arithmetic.md#gcdconvolution) | class | A class for computing convolutions based on Greatest Common Divisor (GCD). |
| [`LcmConvolution`](docs/arithmetic.md#lcmconvolution) | class | A class for computing convolutions based on Least Common Multiple (LCM). |
| [`QuadraticInteger`](docs/arithmetic.md#quadraticinteger) | class | An element a + b sqrt(D) of the order Z[sqrt(D)], also for negative D. |
| [`PellEquation`](docs/arithmetic.md#pellequation) | class | Positive solutions of x² - D y² = ±1 for positive nonsquare D. |
| [`PlaneConic`](docs/arithmetic.md#planeconic) | class | The conic ax² + bxy + cy² + dx + ey + f = 0 with integral coefficients. |
| [`BinaryQuadraticForm`](docs/arithmetic.md#binaryquadraticform) | class | The integral form ax² + bxy + cy² with discriminant b² - 4ac. |
| [`pythagorean_triples`](docs/arithmetic.md#pythagorean_triples) | function | Yield positive Pythagorean triples a < b < c <= limit, optionally including multiples. |
| [`DivisorLattice`](docs/arithmetic.md#divisorlattice) | class | Zeta and Möbius transforms on the positive divisors of a fixed integer. |
| [`EisensteinInteger`](docs/arithmetic.md#eisensteininteger) | class | An integer a + bω with ω² + ω + 1 = 0. |
| [`NumericalSemigroup`](docs/arithmetic.md#numericalsemigroup) | class | Nonnegative sums of positive generators, including zero. |
| [`reduced_forms`](docs/arithmetic.md#reduced_forms) | function | Yield reduced positive definite forms of the given negative discriminant. |
| [`linear_lattice_sums`](docs/arithmetic.md#linear_lattice_sums) | function | Return count, sum of x and sum of y for x,y >= 0 and ax+by <= c with a,b positive. |
| [`ramanujan_sum`](docs/arithmetic.md#ramanujan_sum) | function | Evaluate the integer Ramanujan sum c_q(n) over reduced residues modulo q. |
| [`DirichletCharacter`](docs/arithmetic.md#dirichletcharacter) | class | An exact periodic multiplicative character given by a complete residue table. |

### [`bigint.py`](docs/bigint.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`BigInt`](docs/bigint.md#bigint) | class | Arbitrary precision integer implementation. |
| [`BigIntHex`](docs/bigint.md#biginthex) | class | Arbitrary precision integer implementation with hexadecimal representation. |

### [`bit.py`](docs/bit.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`sum_of_all_pairs_of_xor`](docs/bit.md#sum_of_all_pairs_of_xor) | function | Sum XOR over all unordered pairs of distinct positions. |
| [`popcount`](docs/bit.md#popcount) | function | Count set bits in the low 32 bits. |
| [`bit_reverse`](docs/bit.md#bit_reverse) | function | Reverse the low 32 bits. |
| [`tzcount`](docs/bit.md#tzcount) | function | Count trailing zeros in the low 32 bits. |
| [`lzcount`](docs/bit.md#lzcount) | function | Count leading zeros in the low 32 bits. |
| [`rmbit`](docs/bit.md#rmbit) | function | Extract the rightmost set bit using Python's integer bit operations. |
| [`lmbit`](docs/bit.md#lmbit) | function | Extract the leftmost set bit in the low 32 bits. |
| [`filllower`](docs/bit.md#filllower) | function | Set all low-32-bit positions at or below the leftmost set bit. |
| [`fillupper`](docs/bit.md#fillupper) | function | Set all low-32-bit positions at or above the rightmost set bit. |
| [`XorBasis`](docs/bit.md#xorbasis) | class | Maintain the span of nonnegative integers under XOR. |

### [`coding.py`](docs/coding.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ReedSolomon`](docs/coding.md#reedsolomon) | class | Evaluation-form Reed–Solomon code over a binary field. |

### [`combinatorics.py`](docs/combinatorics.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`enumerate_partition_number`](docs/combinatorics.md#enumerate_partition_number) | function | Calculate partition numbers from 0 to n using pentagonal number theorem. |
| [`enumerate_stirling_number_first`](docs/combinatorics.md#enumerate_stirling_number_first) | function | Enumerate Stirling numbers of the first kind. |
| [`enumerate_stirling_number_second`](docs/combinatorics.md#enumerate_stirling_number_second) | function | Enumerate Stirling numbers of the second kind. |
| [`enumerate_bell_number`](docs/combinatorics.md#enumerate_bell_number) | function | Enumerate Bell numbers from B(0) to B(n). |
| [`enumerate_bernoulli_number`](docs/combinatorics.md#enumerate_bernoulli_number) | function | Enumerate Bernoulli numbers from B₀ to Bₙ. |
| [`count_four_sum`](docs/combinatorics.md#count_four_sum) | function | Count quadruples with one element from each list whose sum is ``target``. |
| [`count_subset_sums_with_size_in_range`](docs/combinatorics.md#count_subset_sums_with_size_in_range) | function | Count subsets of fixed size whose sum lies in a closed interval. |
| [`TwelvefoldWay`](docs/combinatorics.md#twelvefoldway) | class | Count distributions of balls into boxes under one twelvefold-way case. |
| [`enumerate_montmort_number`](docs/combinatorics.md#enumerate_montmort_number) | function | Enumerate Montmort numbers modulo ``mod``. |
| [`count_all_subset_sums`](docs/combinatorics.md#count_all_subset_sums) | function | Count the number of subsets with each possible sum from 0 to target. |
| [`necklace_count`](docs/combinatorics.md#necklace_count) | function | Count length n colorings up to rotation, allowing any positive modulus. |
| [`bracelet_count`](docs/combinatorics.md#bracelet_count) | function | Count length n colorings up to rotation and reflection. |
| [`enumerate_cycle_types`](docs/combinatorics.md#enumerate_cycle_types) | function | Yield each sorted cycle type of permutations of n elements and its exact count. |
| [`cycle_index`](docs/combinatorics.md#cycle_index) | function | Average cycle types over a supplied permutation group, without checking closure. |
| [`restricted_partition`](docs/combinatorics.md#restricted_partition) | function | Count unordered partitions of n using a set of positive parts with unlimited repetitions. |

### [`convolution.py`](docs/convolution.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ConvolutionMod`](docs/convolution.md#convolutionmod) | class | Convolution over a prime modulus using an NTT-style FFT. |
| [`RelaxedConvolutionMod`](docs/convolution.md#relaxedconvolutionmod) | class | Compute a modular convolution online, one coefficient pair at a time. |
| [`SemiRelaxedConvolutionMod`](docs/convolution.md#semirelaxedconvolutionmod) | class | Convolve a stream of coefficients with a fixed sequence modulo a prime. |
| [`set_convolution_mod`](docs/convolution.md#set_convolution_mod) | function | Configure ConvolutionMod from a prime modulus, finding its primitive root. |
| [`ConvolutionLargeIntegers`](docs/convolution.md#convolutionlargeintegers) | class | Convolution for large integers via multi-modulus CRT reconstruction. |
| [`Convolution64bit`](docs/convolution.md#convolution64bit) | class | Convolution modulo ``2**64`` using Garner-style reconstruction. |
| [`AdditiveFFT`](docs/convolution.md#additivefft) | class | Reusable additive FFT for a power-of-two number of evaluation points. |
| [`ConvolutionBinaryField64`](docs/convolution.md#convolutionbinaryfield64) | class | Convolution over ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)``. |
| [`CorrelationScores`](docs/convolution.md#correlationscores) | class | Exact scores in alignment order, with the chosen method and product count. |
| [`cross_correlation`](docs/convolution.md#cross_correlation) | function | Sum score(text[i+j], pattern[j]) at each full alignment of hashable symbols. |

### [`elliptic.py`](docs/elliptic.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`EllipticCurve`](docs/elliptic.md#ellipticcurve) | class | A nonsingular Weierstrass curve over a prime or binary extension field. |
| [`IntegralEllipticCurve`](docs/elliptic.md#integralellipticcurve) | class | An elliptic curve over the rationals given by integral Weierstrass coefficients. |
| [`FermatCubic`](docs/elliptic.md#fermatcubic) | class | Convert sums or differences of two cubes to an integral elliptic curve. |
| [`PlaneCubic`](docs/elliptic.md#planecubic) | class | A plane cubic with integer coefficients in descending total degree. |
| [`BinaryQuartic`](docs/elliptic.md#binaryquartic) | class | The double cover y² = a*x⁴ + b*x³*z + c*x²*z² + d*x*z³ + e*z⁴. |
| [`WeierstrassTransform`](docs/elliptic.md#weierstrasstransform) | class | An exact map between a pointed cubic or quartic and an IntegralEllipticCurve. |
| [`q_series_power`](docs/elliptic.md#q_series_power) | function | Raise an integer series to a signed power and keep degrees below size. |
| [`divisor_power_sums`](docs/elliptic.md#divisor_power_sums) | function | Return the sums of d**power over positive divisors d of each index. |
| [`eisenstein_series`](docs/elliptic.md#eisenstein_series) | function | Return normalized Eisenstein coefficients for weights 2, 4, 6, 8, 10 and 14. |
| [`theta_series`](docs/elliptic.md#theta_series) | function | Return theta3 at zero, or theta4 with alternating signs, through degree size-1. |
| [`sum_of_squares_series`](docs/elliptic.md#sum_of_squares_series) | function | Count ordered integer k-tuples whose squares sum to each index below size. |
| [`triangular_sum_series`](docs/elliptic.md#triangular_sum_series) | function | Count ordered nonnegative k-tuples with sum of x*(x+1)//2 equal to each index. |
| [`eta_power_series`](docs/elliptic.md#eta_power_series) | function | Return coefficients of the product of (1-q^n)^exponent over positive n. |
| [`modular_discriminant_series`](docs/elliptic.md#modular_discriminant_series) | function | Return integer coefficients of the modular discriminant Delta, starting at degree zero. |
| [`j_invariant_series`](docs/elliptic.md#j_invariant_series) | function | Return coefficients of q*j(q), so index i gives the term of degree i-1 in j. |
| [`sum_of_squares_count`](docs/elliptic.md#sum_of_squares_count) | function | Count ordered signed representations of n by k squares for k in {2,3,4,8}. |

### [`factorial.py`](docs/factorial.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`FactorialMod`](docs/factorial.md#factorialmod) | class | A class for computing factorials, permutations and combinations with modulo. |
| [`QFactorialMod`](docs/factorial.md#qfactorialmod) | class | Tabulate q-factorials and Gaussian binomial coefficients modulo mod. |
| [`LargeFactorialMod`](docs/factorial.md#largefactorialmod) | class | Compute large factorials modulo a prime without a full factorial table. |
| [`PowMod`](docs/factorial.md#powmod) | class | A class for computing powers of a fixed base with modulo efficiently. |
| [`BinomialCoefficient`](docs/factorial.md#binomialcoefficient) | class | Compute binomial coefficients modulo a positive integer using prime powers. |
| [`factorial_valuation`](docs/factorial.md#factorial_valuation) | function | Return the exponent of the prime p in n! for n >= 0. |
| [`binomial_valuation`](docs/factorial.md#binomial_valuation) | function | Return the exponent of a given prime p in C(n,k) for 0 <= k <= n. |
| [`min_factorial_multiple`](docs/factorial.md#min_factorial_multiple) | function | Return the smallest positive n for which k divides n!, for positive k. |
| [`factorial_trailing_zeros`](docs/factorial.md#factorial_trailing_zeros) | function | Count trailing zero digits of n! in any integer base >= 2. |
| [`binomial_factorization`](docs/factorial.md#binomial_factorization) | function | Return prime exponents of C(n,k) by sieving the numerator interval. |
| [`binomial_row_mod`](docs/factorial.md#binomial_row_mod) | function | Return C(n,k) mod mod for all k from 0 to n, including composite moduli. |
| [`binomial_nonzero_count`](docs/factorial.md#binomial_nonzero_count) | function | Count nonzero coefficients of row n modulo a supplied prime p. |
| [`binomial_valuation_counts`](docs/factorial.md#binomial_valuation_counts) | function | Count row n entries by exact valuation at the supplied prime p, starting at zero. |
| [`factorial_unit_part`](docs/factorial.md#factorial_unit_part) | function | Return n! with all factors of the supplied prime p removed, optionally modulo mod. |
| [`multinomial_valuation`](docs/factorial.md#multinomial_valuation) | function | Return the valuation of the multinomial coefficient at a supplied prime p. |
| [`multinomial_mod`](docs/factorial.md#multinomial_mod) | function | Compute the multinomial coefficient modulo any positive integer. |

### [`factorization.py`](docs/factorization.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`PrimeFactor`](docs/factorization.md#primefactor) | class | Provides utility functions related to prime factorization, primality testing, and other number theoretic properties. |
| [`perfect_power_decomposition`](docs/factorization.md#perfect_power_decomposition) | function | Return (a, k) with n = a**k and maximal k, using k = 1 for 0 and ±1. |
| [`is_perfect_power`](docs/factorization.md#is_perfect_power) | function | Test whether n is a power of an integer of absolute value at least two with exponent >= 2. |
| [`count_perfect_powers`](docs/factorization.md#count_perfect_powers) | function | Count distinct positive perfect powers through n, optionally including one. |
| [`power_free_part`](docs/factorization.md#power_free_part) | function | Remove all possible factors that are k-th powers from nonnegative n, returning zero for zero. |
| [`squarefree_part`](docs/factorization.md#squarefree_part) | function | Return the square-free part of nonnegative n, with zero mapped to zero. |
| [`radical`](docs/factorization.md#radical) | function | Return the product of the distinct prime divisors of positive n. |
| [`valuation`](docs/factorization.md#valuation) | function | Return the largest e with p**e dividing nonzero n, for any base p >= 2. |

### [`finite_field.py`](docs/finite_field.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`PrimeField`](docs/finite_field.md#primefield) | class | Arithmetic in the prime field GF(p) using integer residues. |
| [`BinaryExtensionField`](docs/finite_field.md#binaryextensionfield) | class | Arithmetic in GF(2^degree) with an explicit irreducible binary polynomial. |
| [`BinaryField8`](docs/finite_field.md#binaryfield8) | class | GF(2^8) with modulus 0x11D and a byte-product table. |
| [`BinaryField16`](docs/finite_field.md#binaryfield16) | class | GF(2^16) with modulus 0x1100B and logarithm tables. |
| [`BinaryField64`](docs/finite_field.md#binaryfield64) | class | Arithmetic in ``F_2[x] / (x^64 + x^4 + x^3 + x + 1)``. |
| [`frobenius_orbit`](docs/finite_field.md#frobenius_orbit) | function | Return the distinct conjugates of a, starting at its canonical representative. |
| [`field_minimal_polynomial`](docs/finite_field.md#field_minimal_polynomial) | function | Return the monic minimal polynomial of a over the prime field, low degree first. |

### [`floating.py`](docs/floating.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`FloatDouble`](docs/floating.md#floatdouble) | class | Double-double floating-point number. |
| [`JacobiElliptic`](docs/floating.md#jacobielliptic) | class | Real Legendre integrals and Jacobi functions with parameter m = k². |

### [`guessing.py`](docs/guessing.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`find_sequence_relation`](docs/guessing.md#find_sequence_relation) | function | Find polynomials P_i such that sum(P_i(n) sequences[i][n]) vanishes. |
| [`find_polynomial_recurrence`](docs/guessing.md#find_polynomial_recurrence) | function | Guess a P-recursive relation sum(P_i(n) a[n+i]) = 0. |
| [`find_algebraic_generating_function`](docs/guessing.md#find_algebraic_generating_function) | function | Guess a polynomial equation sum(P_i(x) F(x)**i) = 0 for an ordinary series. |
| [`forward_differences`](docs/guessing.md#forward_differences) | function | Return the first entry of each difference row, dropping trailing zeros. |
| [`evaluate_newton`](docs/guessing.md#evaluate_newton) | function | Evaluate the integer Newton series sum(c[k]*comb(n,k)) at n >= 0. |
| [`Quasipolynomial`](docs/guessing.md#quasipolynomial) | class | Newton coefficients of a polynomial in the quotient for each residue. |
| [`find_quasipolynomial`](docs/guessing.md#find_quasipolynomial) | function | Fit the shortest tested period using forward differences in each residue. |
| [`AffineCycle`](docs/guessing.md#affinecycle) | class | A repeated state up to a uniform additive shift. |
| [`find_affine_cycle`](docs/guessing.md#find_affine_cycle) | function | Find the first repeated integer state up to a common additive shift. |

### [`holonomic.py`](docs/holonomic.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`polynomial_matrix_product`](docs/holonomic.md#polynomial_matrix_product) | function | Return A(start+n-1) ... |
| [`evaluate_polynomial_recurrence`](docs/holonomic.md#evaluate_polynomial_recurrence) | function | Evaluate sum(P_i(n) a[n+i]) = 0 at target index k. |

### [`interval.py`](docs/interval.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`range_mod`](docs/interval.md#range_mod) | function | Generate normalized modulo subranges for the integer range ``[l, r)``. |
| [`interval_union`](docs/interval.md#interval_union) | function | Compute the union of a list of half-open intervals. |
| [`interval_intersection`](docs/interval.md#interval_intersection) | function | Compute the common intersection of sorted disjoint interval lists. |

### [`known_sequences.py`](docs/known_sequences.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`find_hypergeometric_ratio`](docs/known_sequences.md#find_hypergeometric_ratio) | function | Fit a[n+1] = P(n) a[n] / Q(n) and return (P,Q) in ascending coefficient order. |
| [`verify_hypergeometric_recurrence`](docs/known_sequences.md#verify_hypergeometric_recurrence) | function | Check a recurrence symbolically given the forward ratio P(n)/Q(n). |
| [`KnownSequenceRelation`](docs/known_sequences.md#knownsequencerelation) | class | A rational multiplier P(n)/Q(n) applied to a named reference sequence in the active FPS field. |
| [`find_known_sequence_relation`](docs/known_sequences.md#find_known_sequence_relation) | function | Fit a rational multiple of a known sequence or return None. |

### [`matrix.py`](docs/matrix.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`LinearEquationResult`](docs/matrix.md#linearequationresult) | class | Solution description for a linear system. |
| [`DiagonalizationResult`](docs/matrix.md#diagonalizationresult) | class | Diagonalization over the current modular field. |
| [`FrobeniusCyclicForm`](docs/matrix.md#frobeniuscyclicform) | class | One-block Frobenius normal form of a cyclic matrix. |
| [`FrobeniusForm`](docs/matrix.md#frobeniusform) | class | Frobenius form represented by companion blocks. |
| [`KrylovBlockForm`](docs/matrix.md#krylovblockform) | class | Krylov block decomposition of a matrix. |
| [`MatrixMod`](docs/matrix.md#matrixmod) | class | Matrix class with modular arithmetic. |
| [`LinearAlgebraFp`](docs/matrix.md#linearalgebrafp) | class | Dense matrix over a prime finite field. |
| [`LUFactorization`](docs/matrix.md#lufactorization) | class | Row-pivoted LU decomposition of a nonsingular prime-field matrix. |
| [`SparseMatrixMod`](docs/matrix.md#sparsematrixmod) | class | Sparse matrix with modular arithmetic. |
| [`BitSet`](docs/matrix.md#bitset) | class | Bitset backed by packed machine words. |
| [`MatrixBinaryField`](docs/matrix.md#matrixbinaryfield) | class | Dense matrix over a binary extension field, defaulting to BinaryField64. |
| [`MatrixBit`](docs/matrix.md#matrixbit) | class | Matrix class for Mod 2 operations using bit manipulation. |
| [`score_product`](docs/matrix.md#score_product) | function | Compose integer min-plus or max-plus transitions. |
| [`score_power`](docs/matrix.md#score_power) | function | Find minimum or maximum costs of walks of exactly k steps. |
| [`integer_outer_products`](docs/matrix.md#integer_outer_products) | function | Decompose an integer matrix into at most min(n,m) integer outer products. |

### [`modular.py`](docs/modular.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`batch_inverse_mod`](docs/modular.md#batch_inverse_mod) | function | Compute modular inverses using one inverse of a product. |
| [`discrete_logarithm`](docs/modular.md#discrete_logarithm) | function | Find the smallest nonnegative exponent with base**exponent == value modulo mod. |
| [`tonelli_shanks`](docs/modular.md#tonelli_shanks) | function | Compute the square root modulo a prime using the Tonelli-Shanks algorithm. |
| [`extended_gcd`](docs/modular.md#extended_gcd) | function | Return the gcd and a normalized coefficient from extended Euclid. |
| [`chinese_remainder_theorem`](docs/modular.md#chinese_remainder_theorem) | function | Chinese Remainder Theorem (CRT) solver. |
| [`sqrt_mod`](docs/modular.md#sqrt_mod) | function | Compute a square root modulo any positive integer. |
| [`kth_root_mod`](docs/modular.md#kth_root_mod) | function | Compute a kth root modulo a prime. |
| [`min_mod_linear`](docs/modular.md#min_mod_linear) | function | Return the minimum of (a*i+b) mod m over 0 <= i < n. |
| [`argmin_mod_linear`](docs/modular.md#argmin_mod_linear) | function | Return the first index attaining min_mod_linear. |
| [`count_mod_less`](docs/modular.md#count_mod_less) | function | Count indices 0 <= i < n with (a*i+b) mod m strictly below c. |
| [`kth_mod_linear`](docs/modular.md#kth_mod_linear) | function | Return the zero-based k-th smallest residue with multiplicities. |
| [`count_mod_increases`](docs/modular.md#count_mod_increases) | function | Count strict rises among n residues starting at start with cyclic increments. |

### [`pair_sums.py`](docs/pair_sums.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`PairSumPlan`](docs/pair_sums.md#pairsumplan) | class | An exact case split and the powers of earlier values required by the score. |
| [`compile_pair_sum`](docs/pair_sums.md#compile_pair_sum) | function | Expand integer arithmetic, nonnegative powers, affine comparisons, abs and max. |
| [`pair_sum`](docs/pair_sums.md#pair_sum) | function | Sum score(values[i], values[j]) for i < j using compile_pair_sum. |

### [`polynomial.py`](docs/polynomial.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`polynomial_trim`](docs/polynomial.md#polynomial_trim) | function | Normalize a low-to-high polynomial coefficient list by reducing modulo ``mod`` and removing trailing zeros. |
| [`polynomial_normalize_monic`](docs/polynomial.md#polynomial_normalize_monic) | function | Normalize a non-zero polynomial to monic form. |
| [`polynomial_add`](docs/polynomial.md#polynomial_add) | function | Add two low-to-high polynomials. |
| [`polynomial_sub`](docs/polynomial.md#polynomial_sub) | function | Subtract two low-to-high polynomials. |
| [`polynomial_mul_naive`](docs/polynomial.md#polynomial_mul_naive) | function | Multiply two low-to-high polynomials by the quadratic algorithm. |
| [`polynomial_divmod_naive`](docs/polynomial.md#polynomial_divmod_naive) | function | Divide low-to-high polynomials by the quadratic algorithm. |
| [`polynomial_is_zero`](docs/polynomial.md#polynomial_is_zero) | function | Return whether all coefficients are zero modulo ``mod``. |
| [`FormalPowerSeriesBinaryField`](docs/polynomial.md#formalpowerseriesbinaryfield) | class | Polynomials and truncated series over a binary field, low coefficient first. |
| [`FormalPowerSeriesMod`](docs/polynomial.md#formalpowerseriesmod) | class | Formal power series with modular arithmetic. |
| [`polynomial_product`](docs/polynomial.md#polynomial_product) | function | Compute product of multiple polynomials efficiently. |
| [`coefficient_of_rational_polynomial`](docs/polynomial.md#coefficient_of_rational_polynomial) | function | Find a coefficient of P(x)/Q(x) or sum coefficients over optional bits. |
| [`multipoint_evaluation`](docs/polynomial.md#multipoint_evaluation) | function | Evaluate polynomial at multiple points. |
| [`polynomial_interpolation`](docs/polynomial.md#polynomial_interpolation) | function | Find polynomial through given points. |
| [`polynomial_shift_sampling`](docs/polynomial.md#polynomial_shift_sampling) | function | Evaluate polynomial at shifted consecutive points using sampling. |
| [`sum_of_exponential_times_polynomial`](docs/polynomial.md#sum_of_exponential_times_polynomial) | function | Compute a finite exponential-polynomial sum or its generating function. |
| [`polynomial_shift`](docs/polynomial.md#polynomial_shift) | function | Compute Taylor shift P(x+c). |
| [`polynomial_roots`](docs/polynomial.md#polynomial_roots) | function | Find all roots of a polynomial over F_p. |

### [`polynomial_map.py`](docs/polynomial_map.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ExpansionLimit`](docs/polynomial_map.md#expansionlimit) | class | An expansion exceeded a term, degree or dimension limit. |
| [`PolynomialMap`](docs/polynomial_map.md#polynomialmap) | class | A simultaneous polynomial update of n coordinates modulo mod. |
| [`LiftedMap`](docs/polynomial_map.md#liftedmap) | class | Exact matrix representation returned by PolynomialMap.linearize. |
| [`PolynomialAction`](docs/polynomial_map.md#polynomialaction) | class | Parameterized matrix family returned by PolynomialMap.compile_action. |
| [`PolynomialRange`](docs/polynomial_map.md#polynomialrange) | class | Lazy segment tree storing the sum of lifted states on each interval. |
| [`StateOrbit`](docs/polynomial_map.md#stateorbit) | class | Record a deterministic integer vector trajectory through its first repeat. |

### [`power_sum.py`](docs/power_sum.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`sum_polynomial_powers`](docs/power_sum.md#sum_polynomial_powers) | function | Sum c times the product of bases[j] ** e[j] over pairs (c, e). |
| [`sum_shifted_binomials`](docs/power_sum.md#sum_shifted_binomials) | function | Return the trimmed sum of c x**p (1+x)**q over triples (c, p, q). |
| [`order_statistic_terms`](docs/power_sum.md#order_statistic_terms) | function | Sweep candidate values to obtain scales and rank-factor multiplicities. |
| [`sum_order_statistics`](docs/power_sum.md#sum_order_statistics) | function | Sum scores by sorted rank over all independent choices of one entry per row. |

### [`rational.py`](docs/rational.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Rational`](docs/rational.md#rational) | class | Exact rational number with lazy normalization. |
| [`SternBrocotTree`](docs/rational.md#sternbrocottree) | class | Node on the Stern-Brocot tree of positive rational numbers. |
| [`continued_fraction_convergents`](docs/rational.md#continued_fraction_convergents) | function | Yield successive convergents of a simple continued fraction. |
| [`sqrt_continued_fraction`](docs/rational.md#sqrt_continued_fraction) | function | Return (integer part, repeating block) of sqrt(n), with an empty block for squares. |
| [`QuadraticSurd`](docs/rational.md#quadraticsurd) | class | Exact real (a + b sqrt(D)) / c with nonnegative integer D and nonzero c. |
| [`farey_sequence`](docs/rational.md#farey_sequence) | function | Yield the reduced fractions in [0, 1] with denominator at most order, in order. |
| [`farey_rank`](docs/rational.md#farey_rank) | function | Return the zero-based index of the largest Farey fraction at most value in [0,1]. |
| [`best_lower_approximation`](docs/rational.md#best_lower_approximation) | function | Return the largest fraction at most value with denominator through bound. |
| [`best_upper_approximation`](docs/rational.md#best_upper_approximation) | function | Return the smallest fraction at least value with denominator through bound. |
| [`simplest_fraction`](docs/rational.md#simplest_fraction) | function | Minimize denominator then numerator in a finite interval, open by default. |
| [`farey_predecessor`](docs/rational.md#farey_predecessor) | function | Return the strict predecessor in the Farey sequence, or None at zero. |
| [`farey_successor`](docs/rational.md#farey_successor) | function | Return the strict successor in the Farey sequence, or None at one. |
| [`farey_select`](docs/rational.md#farey_select) | function | Return the zero-based k-th Farey fraction, without enumerating the sequence. |
| [`count_fractions`](docs/rational.md#count_fractions) | function | Count reduced fractions of denominator through order between finite bounds. |
| [`egyptian_fraction`](docs/rational.md#egyptian_fraction) | function | Return distinct increasing unit denominators for a rational in [0,1]. |

### [`recurrence.py`](docs/recurrence.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`evaluate_linear_recurrence`](docs/recurrence.md#evaluate_linear_recurrence) | function | Compute the k-th term of a linear recurrence using formal power series (Bostan–Mori). |
| [`enumerate_linear_recurrence`](docs/recurrence.md#enumerate_linear_recurrence) | function | Enumerate consecutive terms of a linear recurrence. |
| [`berlekamp_massey`](docs/recurrence.md#berlekamp_massey) | function | Compute minimal linear recurrence coefficients for a given integer sequence using the Berlekamp–Massey algorithm over the finite field defined by FormalPowerSeriesMod._mod (default = 998244353). |
| [`extrapolate_linear_recurrence`](docs/recurrence.md#extrapolate_linear_recurrence) | function | Compute term k directly from a prefix or a lazy DP generator. |
| [`find_linear_recurrence`](docs/recurrence.md#find_linear_recurrence) | function | Derive coefficients for direct evaluation of a linear recurrence from a given sequence. |
| [`berlekamp_massey_binary`](docs/recurrence.md#berlekamp_massey_binary) | function | Find a shortest binary-field recurrence, returning [1, c1, ..., cd]. |
| [`evaluate_linear_recurrence_binary`](docs/recurrence.md#evaluate_linear_recurrence_binary) | function | Return term k given coefficients in increasing lag order and initial terms. |
| [`extrapolate_linear_recurrence_binary`](docs/recurrence.md#extrapolate_linear_recurrence_binary) | function | Predict term k from a prefix over a binary field. |

### [`sieve.py`](docs/sieve.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`enumerate_primes`](docs/sieve.md#enumerate_primes) | function | Enumerate primes up to ``n`` using a segmented sieve. |
| [`enumerate_primes_by_index`](docs/sieve.md#enumerate_primes_by_index) | function | Count primes up to ``n`` and enumerate primes at selected indices. |
| [`enumerate_primes_range`](docs/sieve.md#enumerate_primes_range) | function | List primes in the half-open interval [start, stop). |
| [`enumerate_prime_powers`](docs/sieve.md#enumerate_prime_powers) | function | List prime powers including primes in [start, stop), or through a single bound. |
| [`smallest_prime_factors`](docs/sieve.md#smallest_prime_factors) | function | Return smallest prime factors through n with entries 0 and 1 unchanged. |
| [`SegmentedSieve`](docs/sieve.md#segmentedsieve) | class | Compute tables on demand over positive integers in [start, stop). |
| [`LinearSieve`](docs/sieve.md#linearsieve) | class | Linear sieve through n with primes and smallest prime factors spf. |

### [`structured_automaton.py`](docs/structured_automaton.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`TreeAutomaton`](docs/structured_automaton.md#treeautomaton) | class | Fold ordered binary trees with a bilinear tensor for each operation. |
| [`postfix_tree_layers`](docs/structured_automaton.md#postfix_tree_layers) | function | Group all labelled postfix trees by number of binary operations, starting with leaves. |
| [`find_tree_automaton`](docs/structured_automaton.md#find_tree_automaton) | function | Recover a bilinear fold from all postfix trees with at most max_nodes binary operations. |
| [`MaxPlusAutomaton`](docs/structured_automaton.md#maxplusautomaton) | class | Maximize the sum of integer path weights, with None for unreachable states. |
| [`find_max_plus_automaton`](docs/structured_automaton.md#find_max_plus_automaton) | function | Fit a max-plus automaton to short words, using None for minus infinity. |
| [`FPSAutomaton`](docs/structured_automaton.md#fpsautomaton) | class | Multiply polynomial letter matrices in order, starting from the first unit vector. |
| [`find_fps_automaton`](docs/structured_automaton.md#find_fps_automaton) | function | Fit polynomial transitions from complete coefficient lists for short words. |
| [`WeightedFPSAutomaton`](docs/structured_automaton.md#weightedfpsautomaton) | class | Evaluate polynomial matrices whose entries also depend on an integer weight. |
| [`find_weighted_fps_automaton`](docs/structured_automaton.md#find_weighted_fps_automaton) | function | Fit FPS transitions polynomial in the weight attached to each symbol. |

### [`subset.py`](docs/subset.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`bitmask_from_indices`](docs/subset.md#bitmask_from_indices) | function | Build a bit mask whose listed bit positions are set. |
| [`bitmask_indices`](docs/subset.md#bitmask_indices) | function | Enumerate set bit positions in ascending order. |
| [`format_bitmask`](docs/subset.md#format_bitmask) | function | Format the low ``width`` bits of ``value`` as a fixed-width binary string. |
| [`enumerate_bitmasks`](docs/subset.md#enumerate_bitmasks) | function | Enumerate all masks on ``width`` bits in ascending integer order. |
| [`enumerate_subsets_ascending`](docs/subset.md#enumerate_subsets_ascending) | function | Enumerate all subsets of a bit mask in ascending integer order. |
| [`enumerate_supersets`](docs/subset.md#enumerate_supersets) | function | Enumerate all supersets of ``mask`` within ``width`` bits in ascending order. |
| [`enumerate_combinations`](docs/subset.md#enumerate_combinations) | function | Enumerate ``size``-element combinations as masks in ascending integer order. |
| [`BitFlagSet`](docs/subset.md#bitflagset) | class | Mutable fixed-width bit flag set backed by one Python integer. |
| [`BitwiseAndConvolution`](docs/subset.md#bitwiseandconvolution) | class | Bitwise AND convolution using zeta/mobius transforms. |
| [`BitwiseOrConvolution`](docs/subset.md#bitwiseorconvolution) | class | Bitwise OR convolution using zeta/mobius transforms. |
| [`BitwiseXorConvolution`](docs/subset.md#bitwisexorconvolution) | class | Bitwise XOR convolution using Walsh-Hadamard transform. |
| [`enumerate_subsets_descending`](docs/subset.md#enumerate_subsets_descending) | function | Enumerate all subsets of a bit mask in descending integer order. |
| [`SubsetConvolution`](docs/subset.md#subsetconvolution) | class | Subset convolution and set power series exponential and logarithm. |

### [`summatory.py`](docs/summatory.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`count_primes`](docs/summatory.md#count_primes) | function | Count the number of primes up to n using Lucy DP algorithm. |
| [`count_squarefrees`](docs/summatory.md#count_squarefrees) | function | Count square-free integers up to n. |
| [`sum_of_primes`](docs/summatory.md#sum_of_primes) | function | Calculate the sum of all primes up to n using Lucy DP algorithm. |
| [`sum_over_quotients`](docs/summatory.md#sum_over_quotients) | function | Sum weight(n // i) for 1 <= i <= n, calling weight once per quotient. |
| [`sum_over_divisors`](docs/summatory.md#sum_over_divisors) | function | Sum weight(d) over positive divisors d of n, defining the empty sum at zero. |
| [`DirichletSeries`](docs/summatory.md#dirichletseries) | class | Truncated arithmetic functions with multiplication by Dirichlet convolution. |
| [`Summatory`](docs/summatory.md#summatory) | class | Reusable summatory functions by quotient grouping and the Du Jiao sieve. |
| [`sum_of_totients`](docs/summatory.md#sum_of_totients) | function | Return the sum of Euler's totient through n. |
| [`mertens`](docs/summatory.md#mertens) | function | Return the sum of the Möbius function through n. |
| [`sum_of_divisor_counts`](docs/summatory.md#sum_of_divisor_counts) | function | Return the total number of positive divisors for integers from 1 to n. |
| [`sum_of_divisor_sums`](docs/summatory.md#sum_of_divisor_sums) | function | Sum all positive divisors of all integers from 1 to n. |
| [`count_coprime_pairs`](docs/summatory.md#count_coprime_pairs) | function | Count ordered coprime pairs in [lo,n] times [other_lo,m] with positive lower bounds. |
| [`sum_of_gcd`](docs/summatory.md#sum_of_gcd) | function | Sum gcd over ordered pairs in [1,n] times [1,m]. |
| [`sum_of_lcm`](docs/summatory.md#sum_of_lcm) | function | Sum lcm over ordered pairs in [1,n] times [1,m]. |
| [`count_k_free`](docs/summatory.md#count_k_free) | function | Count positive integers through n divisible by no prime k-th power, for k >= 2. |
| [`sum_multiplicative`](docs/summatory.md#sum_multiplicative) | function | Sum a multiplicative function through n by a Min_25 sieve. |
| [`beatty_sum`](docs/summatory.md#beatty_sum) | function | Sum floor(i*alpha) for i from 1 through n by swapping lattice axes. |

### [`utility.py`](docs/utility.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`integer_nth_root`](docs/utility.md#integer_nth_root) | function | Return the floor of the real k-th root, allowing negative n for odd k. |
| [`absolute`](docs/utility.md#absolute) | function | Return the absolute value of an arbitrary integer. |
| [`sign`](docs/utility.md#sign) | function | Return -1, 0, or 1 according to the sign of an arbitrary integer. |
| [`clamp`](docs/utility.md#clamp) | function | Clamp an arbitrary integer to the inclusive interval [a, b]. |
| [`xorshift64`](docs/utility.md#xorshift64) | function | Advance a 64-bit xorshift generator by one step. |
| [`generate_quotient`](docs/utility.md#generate_quotient) | function | Generates all distinct quotients of floor(n/i) for i in range [1, n]. |
| [`floor_sum`](docs/utility.md#floor_sum) | function | Return sum((a * i + b) // m for i in range(n)). |
| [`floor_sum_moments`](docs/utility.md#floor_sum_moments) | function | Return sums of i**p times floor((a*i+b)/m)**q for 0 <= i < n. |

### [`weighted_automaton.py`](docs/weighted_automaton.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`WeightedAutomaton`](docs/weighted_automaton.md#weightedautomaton) | class | Evaluate a row vector times a product of letter matrices times a column. |
| [`find_weighted_automaton`](docs/weighted_automaton.md#find_weighted_automaton) | function | Fit a linear representation from all words up to a length limit, including the empty word. |
| [`find_regular_sequence`](docs/weighted_automaton.md#find_regular_sequence) | function | Fit a base-k linear representation of a zero-based prefix, or return None. |
| [`PolynomialTransition`](docs/weighted_automaton.md#polynomialtransition) | class | A linear DP whose row transition matrix is polynomial in each input weight. |
| [`find_polynomial_transition`](docs/weighted_automaton.md#find_polynomial_transition) | function | Interpolate weight-dependent transitions in one common Hankel basis. |

<!-- END GENERATED API -->
