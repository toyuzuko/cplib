<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.summatory

[English](summatory.md)

[パッケージガイド](../README.ja.md) · [ソース](../summatory.py)

[`count_primes`](#count_primes) · [`count_squarefrees`](#count_squarefrees) · [`sum_of_primes`](#sum_of_primes) · [`sum_over_quotients`](#sum_over_quotients) · [`sum_over_divisors`](#sum_over_divisors) · [`DirichletSeries`](#dirichletseries) · [`Summatory`](#summatory) · [`sum_of_totients`](#sum_of_totients) · [`mertens`](#mertens) · [`sum_of_divisor_counts`](#sum_of_divisor_counts) · [`sum_of_divisor_sums`](#sum_of_divisor_sums) · [`count_coprime_pairs`](#count_coprime_pairs) · [`sum_of_gcd`](#sum_of_gcd) · [`sum_of_lcm`](#sum_of_lcm) · [`count_k_free`](#count_k_free) · [`sum_multiplicative`](#sum_multiplicative) · [`beatty_sum`](#beatty_sum)

## `count_primes`

[ソース](../summatory.py#L17) · [Library Checker · counting_primes](../../../test/library_checker/counting_primes.test.py)

Lucy DP アルゴリズムを使って n 以下の素数の個数を数えます。

Lucy DP（Lucy_Hedgehog とも呼ばれます）は、[2, v] に含まれる p 以下の素数と、p より大きく p 以下の素因数を持たない整数の個数 S(v, p) を計算します。素数の倍数をふるい落とすとき、その素数自体は残します。S を計算する v は {n/1, n/2, ..., n/sqrt(n)} と {1, 2, ..., sqrt(n)-1} の O(sqrt(n)) 個です。

アルゴリズムは次の 2 段階で動作します：
1. 必要な各値について S(v) = v - 1（2 以上の整数の個数）で初期化します。
2. sqrt(n) 以下の各素数 p について、S(v) -= S(v/p) - S(p-1) により p で割り切れる合成数の個数を引きます。

```python
count_primes(n: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 素数を数える範囲の上限（含む）。 |

**戻り値** — n 以下の素数の個数。n < 2 なら 0。

**使用例**

```python
from cplib.mathematics import count_primes

count_primes(10)  # => 4
```

**時間計算量** — ``O(n^(3/4) / log n)``

**空間計算量** — ``O(sqrt(n))``

**計算量の記号** — ``n`` はカウント対象範囲の上限値です。

## `count_squarefrees`

[ソース](../summatory.py#L70) · [Library Checker · counting_squarefrees](../../../test/library_checker/counting_squarefrees.test.py)

n 以下の平方因子を持たない整数の個数を数えます。

``1 <= x <= n`` を満たす整数 ``x`` のうち、``1`` より大きい平方数で割り切れないものの個数を数えます。

```python
count_squarefrees(n: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 上限（含む）。 |

**戻り値** — 範囲 ``[1, n]`` 内の平方因子を持たない整数の個数。n が 0 以下の場合は 0 を返します。

**使用例**

```python
from cplib.mathematics import count_squarefrees

count_squarefrees(10)  # => 7
```

**時間計算量**

約 ``O(n^(2/5))`` の計算量で、``sqrt(n / n^(1/5))`` までのメビウス関数を事前に計算します。

**注意点**

恒等式 ``Q(n) = sum_{i>=1} mu(i) * floor(n / i^2)`` を使い、範囲を分けて大きな引数に対するメルテンス関数 ``M(x) = sum_{i<=x} mu(i)`` の値をまとめて求めます。

**空間計算量** — ``O(n^(2/5))``

**計算量の記号** — ``n`` はカウント対象範囲の上限値です。

## `sum_of_primes`

[ソース](../summatory.py#L169)

Lucy DP アルゴリズムで n 以下の素数の和を計算します。

count_primes と同様の手順で素数の和を求めます。S(v, p) は [2, v] に含まれる p 以下の素数と、p より大きく p 以下の素因数を持たない整数の和です。素数の倍数を除くとき、その素数自体は和に残します。

アルゴリズムは次の 2 段階で動作します：
1. 必要なすべての値について、S(v) = v*(v+1)//2 - 1（2 から v までの整数の和）で初期化します。
2. sqrt(n) 以下の各素数 p について、S(v) -= p * (S(v/p) - S(p-1)) により p で割り切れる合成数の総和を引きます。

```python
sum_of_primes(n: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 素数の和を求める範囲の上限（含む）。 |

**戻り値** — n 以下の素数の和。n < 2 なら 0。

**使用例**

```python
from cplib.mathematics import sum_of_primes

sum_of_primes(10)  # => 17
```

**時間計算量** — ``O(n^(3/4) / log n)``

**空間計算量** — ``O(sqrt(n))``

**計算量の記号** — ``n`` は合計範囲の上限値です。

## `sum_over_quotients`

[ソース](../summatory.py#L220)

1 <= i <= n で weight(n // i) の総和を求めます。weight は商ごとに 1 回呼び出します。

```python
sum_over_quotients(n: int, weight: Callable[[int], int]) -> int
```

**時間計算量** — O(sqrt(n)) 回の呼び出しと算術演算。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import sum_over_quotients

sum_over_quotients(5, lambda q: q * q)  # => 32
```

## `sum_over_divisors`

[ソース](../summatory.py#L236)

n の正の約数 d にわたる weight(d) の総和を求めます。n が 0 の場合は空和とします。

```python
sum_over_divisors(n: int, weight: Callable[[int], int]) -> int
```

**時間計算量** — 重みを定数時間で求められる場合、O(sqrt(n)) 回の算術演算。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import sum_over_divisors

sum_over_divisors(12, lambda d: d)  # => 28
```

## `DirichletSeries`

[メソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L258)

ディリクレ畳み込みを積とする数論的関数を、指定した項まで扱います。

[0, f(1), ..., f(n)] を指定します。添字 0 は未使用です。演算では打ち切り位置と指定した法を維持します。identity は i を i に写す関数で、unit は 1 でのみ値 1 をとる畳み込みの単位元です。

```python
DirichletSeries(coefficients: Sequence[int], *, mod: int | None = None)
```

**空間計算量** — 整数 O(n) 個。

**使用例**

```python
from cplib.mathematics import DirichletSeries

one = DirichletSeries.ones(6)
(one**2).coefficients  # => (0, 1, 2, 2, 3, 2, 4)
phi = DirichletSeries.identity(6) * one.inverse()
phi[6], phi.prefix_sums()[-1]  # => (2, 12)
```

### `DirichletSeries` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`ones`](#dirichletseriesones) | 添字 n までの定数関数 1 を返します。 | O(n). |
| [`identity`](#dirichletseriesidentity) | 添字 n までの数論的関数 f(i) = i を返します。 | O(n). |
| [`unit`](#dirichletseriesunit) | 添字 n までの畳み込みの単位元を返します。 | O(n). |
| [`multiplicative`](#dirichletseriesmultiplicative) | f(p**e) = prime_power(p, e) となる乗法的関数を構築します。 | O(n log log(n + 3)) に加え、各素数冪で 1 回ずつコールバックを呼び出します。 |
| [`mobius`](#dirichletseriesmobius) | 添字 n までのメビウス関数を返します。 | O(n log log(n + 3)). |
| [`prefix_sums`](#dirichletseriesprefix_sums) | 先頭を 0 とし、各添字の項までを含む累積和を返します。 | O(n). |
| [`inverse`](#dirichletseriesinverse) | f(1) が可逆な場合にディリクレ畳み込みの逆元を求めます。 | O(n log(n + 1)). |
| [`__getitem__`](#dirichletseries__getitem__) | 指定した係数を 1 つ読み出します。 | O(1) 回の整数演算。 |
| [`__mul__`](#dirichletseries__mul__) | 打ち切り位置と法が同じ 2 つの級数を畳み込みます。 | O(n log(n + 1)). |
| [`__pow__`](#dirichletseries__pow__) | 畳み込みの整数乗を求めます。負の指数では逆元を使います。 | O(n log(n + 1) log(abs(exponent) + 2))。 |

### `DirichletSeries.ones`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L301)

```python
DirichletSeries.ones(n: int, *, mod: int | None = None) -> DirichletSeries
```

添字 n までの定数関数 1 を返します。

**時間計算量** — O(n).

### `DirichletSeries.identity`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L310)

```python
DirichletSeries.identity(n: int, *, mod: int | None = None) -> DirichletSeries
```

添字 n までの数論的関数 f(i) = i を返します。

**時間計算量** — O(n).

### `DirichletSeries.unit`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L319)

```python
DirichletSeries.unit(n: int, *, mod: int | None = None) -> DirichletSeries
```

添字 n までの畳み込みの単位元を返します。

**時間計算量** — O(n).

### `DirichletSeries.multiplicative`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L329)

```python
DirichletSeries.multiplicative(
    n: int,
    prime_power: Callable[[int, int], int],
    *,
    mod: int | None = None,
) -> DirichletSeries
```

f(p**e) = prime_power(p, e) となる乗法的関数を構築します。

**時間計算量** — O(n log log(n + 3)) に加え、各素数冪で 1 回ずつコールバックを呼び出します。

### `DirichletSeries.mobius`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L353)

```python
DirichletSeries.mobius(n: int, *, mod: int | None = None) -> DirichletSeries
```

添字 n までのメビウス関数を返します。

**時間計算量** — O(n log log(n + 3)).

### `DirichletSeries.prefix_sums`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L361)

```python
prefix_sums() -> list[int]
```

先頭を 0 とし、各添字の項までを含む累積和を返します。

**時間計算量** — O(n).

### `DirichletSeries.inverse`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L388)

```python
inverse() -> DirichletSeries
```

f(1) が可逆な場合にディリクレ畳み込みの逆元を求めます。

**時間計算量** — O(n log(n + 1)).

### `DirichletSeries.__getitem__`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L286)

```python
__getitem__(i: int) -> int
```

指定した係数を 1 つ読み出します。

**時間計算量** — O(1) 回の整数演算。

### `DirichletSeries.__mul__`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L373)

```python
__mul__(other: DirichletSeries) -> DirichletSeries
```

打ち切り位置と法が同じ 2 つの級数を畳み込みます。

**時間計算量** — O(n log(n + 1)).

### `DirichletSeries.__pow__`

[DirichletSeries のメソッド](#dirichletseries-メソッド) · [ソース](../summatory.py#L413)

```python
__pow__(exponent: int) -> DirichletSeries
```

畳み込みの整数乗を求めます。負の指数では逆元を使います。

**時間計算量** — O(n log(n + 1) log(abs(exponent) + 2))。

## `Summatory`

[メソッド](#summatory-メソッド) · [ソース](../summatory.py#L432)

商ごとの区間分割と杜教篩を用いて数論的関数の累積和を繰り返し求めます。

limit によりふるいの既定の上限 B = min(limit^(2/3), 2000000) を決めます。limit を超える問い合わせも可能です。関数ごとに初回使用時に小さい値の表を構築し、より大きな商での計算結果をキャッシュします。

```python
Summatory(limit: int, *, cutoff: int | None = None)
```

**空間計算量** — n に対する 1 回の問い合わせで関数ごとに整数 O(B + n/B) 個。

**使用例**

```python
from cplib.mathematics import Summatory

sums = Summatory(100)
sums.totient(10), sums.mertens(10)  # => (32, -1)
sums.gcd_sum(3, 3), sums.lcm_sum(3, 3)  # => (12, 28)
```

### `Summatory` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`totient`](#summatorytotient) | n 以下の正整数に対するオイラーの φ 関数の総和を求めます。 | 初回の問い合わせは O(B log log(B + 3) + n/sqrt(B))。 |
| [`mertens`](#summatorymertens) | n 以下の正整数に対するメビウス関数の総和を求めます。 | totient と同じです。 |
| [`coprime_pairs`](#summatorycoprime_pairs) | [1,n] × [1,m] に含まれる互いに素な順序対の個数を返します。 | キャッシュを使う累積和の問い合わせ O(sqrt(n) + sqrt(m)) 回。 |
| [`gcd_sum`](#summatorygcd_sum) | [1,n] × [1,m] の順序対について最大公約数の総和を求めます。 | キャッシュを使う累積和の問い合わせ O(sqrt(n) + sqrt(m)) 回。 |
| [`lcm_sum`](#summatorylcm_sum) | [1,n] × [1,m] の順序対について最小公倍数の総和を求めます。 | キャッシュを使う累積和の問い合わせ O(sqrt(n) + sqrt(m)) 回。 |

### `Summatory.totient`

[Summatory のメソッド](#summatory-メソッド) · [ソース](../summatory.py#L507)

```python
totient(n: int) -> int
```

n 以下の正整数に対するオイラーの φ 関数の総和を求めます。

**時間計算量** — 初回の問い合わせは O(B log log(B + 3) + n/sqrt(B))。

### `Summatory.mertens`

[Summatory のメソッド](#summatory-メソッド) · [ソース](../summatory.py#L515)

```python
mertens(n: int) -> int
```

n 以下の正整数に対するメビウス関数の総和を求めます。

**時間計算量** — totient と同じです。

### `Summatory.coprime_pairs`

[Summatory のメソッド](#summatory-メソッド) · [ソース](../summatory.py#L538)

```python
coprime_pairs(n: int, m: int) -> int
```

[1,n] × [1,m] に含まれる互いに素な順序対の個数を返します。

**時間計算量** — キャッシュを使う累積和の問い合わせ O(sqrt(n) + sqrt(m)) 回。

### `Summatory.gcd_sum`

[Summatory のメソッド](#summatory-メソッド) · [ソース](../summatory.py#L546)

```python
gcd_sum(n: int, m: int) -> int
```

[1,n] × [1,m] の順序対について最大公約数の総和を求めます。

**時間計算量** — キャッシュを使う累積和の問い合わせ O(sqrt(n) + sqrt(m)) 回。

### `Summatory.lcm_sum`

[Summatory のメソッド](#summatory-メソッド) · [ソース](../summatory.py#L554)

```python
lcm_sum(n: int, m: int) -> int
```

[1,n] × [1,m] の順序対について最小公倍数の総和を求めます。

**時間計算量** — キャッシュを使う累積和の問い合わせ O(sqrt(n) + sqrt(m)) 回。

## `sum_of_totients`

[ソース](../summatory.py#L563)

n 以下の正整数に対するオイラーの φ 関数の総和を返します。

```python
sum_of_totients(n: int) -> int
```

**時間計算量** — 初期化を含む Summatory.totient の問い合わせ 1 回分です。

## `mertens`

[ソース](../summatory.py#L572)

n 以下の正整数に対するメビウス関数の総和を返します。

```python
mertens(n: int) -> int
```

**時間計算量** — 初期化を含む Summatory.mertens の問い合わせ 1 回分です。

## `sum_of_divisor_counts`

[ソース](../summatory.py#L581)

1 から n の各整数の正の約数の個数を合計して返します。

```python
sum_of_divisor_counts(n: int) -> int
```

**時間計算量** — O(sqrt(n)).

## `sum_of_divisor_sums`

[ソース](../summatory.py#L590)

1 から n の各整数の正の約数の和を合計して返します。

```python
sum_of_divisor_sums(n: int) -> int
```

**時間計算量** — O(sqrt(n)).

## `count_coprime_pairs`

[ソース](../summatory.py#L599)

正の下限を持つ [lo,n] × [other_lo,m] 内で互いに素な順序対を数えます。

```python
count_coprime_pairs(n: int, m: int, *, lo: int = 1, other_lo: int = 1) -> int
```

**時間計算量** — 表を共有した Summatory.coprime_pairs の問い合わせ最大 4 回分です。

## `sum_of_gcd`

[ソース](../summatory.py#L614)

[1,n] × [1,m] の順序対について最大公約数の総和を求めます。

```python
sum_of_gcd(n: int, m: int) -> int
```

**時間計算量** — 初期化を含む Summatory.gcd_sum の問い合わせ 1 回分です。

## `sum_of_lcm`

[ソース](../summatory.py#L623)

[1,n] × [1,m] の順序対について最小公倍数の総和を求めます。

```python
sum_of_lcm(n: int, m: int) -> int
```

**時間計算量** — 初期化を含む Summatory.lcm_sum の問い合わせ 1 回分です。

## `count_k_free`

[ソース](../summatory.py#L632)

k >= 2 に対して、どの素数の k 乗でも割り切れない n 以下の正整数を数えます。

```python
count_k_free(n: int, k: int) -> int
```

**時間計算量**

k = 2 では count_squarefrees を使います。それ以外では r = floor(n^(1/k)) として O(r log log(r + 3)) です。

## `sum_multiplicative`

[ソース](../summatory.py#L651)

Min_25 篩で乗法的関数の n までの総和を求めます。

素数 p での f(p) は多項式の係数を低次から並べた prime_coefficients で指定します。e >= 2 での f(p**e) は prime_power(p, e) で指定します。f(1) = 1 を仮定します。

```python
sum_multiplicative(
    n: int,
    prime_coefficients: Sequence[int],
    prime_power: Callable[[int, int], int],
    *,
    mod: int | None = None,
) -> int
```

**時間計算量**

次数が固定なら、ふるいの演算 O(n^(3/4)) 回に加え、総和計算で素数を昇順に選んで作る素数冪の積をたどる時間がかかります。

**空間計算量** — 整数 O((degree + 1) sqrt(n)) 個。

**使用例**

```python
from cplib.mathematics import sum_multiplicative

sum_multiplicative(10, [-1, 1], lambda p, e: (p-1)*p**(e-1))  # => 32
sum_multiplicative(10, [2], lambda p, e: e+1)  # => 27
```

## `beatty_sum`

[ソース](../summatory.py#L721)

格子の軸を入れ替えながら i が 1 から n までの floor(i*alpha) の和を求めます。

```python
beatty_sum(n: int, alpha: QuadraticSurd) -> int
```

**時間計算量** — 連分数の計算 O(log(n + 1)) ステップ。
