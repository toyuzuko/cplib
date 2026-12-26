# cplib.mathematics

[日本語](README.ja.md)

`cplib.mathematics` contains number-theoretic and algebraic algorithms.

See the [API reference](#api-reference) for signatures, examples and operation costs.

## Choosing a module

| Task | Start with |
| --- | --- |
| Factor individual integers or process a range | [Prime factors](docs/factorization.md) or [sieves](docs/sieve.md) |
| Solve congruences or find roots modulo an integer | [Modular arithmetic](docs/modular.md) |
| Count arrangements or evaluate factorials | [Combinatorics](docs/combinatorics.md) and [factorials](docs/factorial.md) |
| Multiply coefficient arrays or manipulate formal series | [Convolutions](docs/convolution.md) and [polynomials](docs/polynomial.md) |
| Work with linear transitions | [Matrices](docs/matrix.md) and [recurrences](docs/recurrence.md) |
| Infer patterns from small cases | [Guessing](docs/guessing.md) and [holonomic sequences](docs/holonomic.md) |
| Infer transitions from short words or digits | [Weighted automata](docs/weighted_automaton.md) |
| Infer tree folds, optimal scores or coefficient lists | [Structured automata](docs/structured_automaton.md) |
| Derive and verify recurrences | [Algebraic series](docs/algebraic.md) and [known sequences](docs/known_sequences.md) |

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

## From a small DP to a distant term

Import from `cplib.mathematics`. Indices start at zero. The fitting routines
use the prime modulus configured by `FormalPowerSeriesMod` (default 998244353).
`find_affine_cycle` uses ordinary integer vectors.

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
