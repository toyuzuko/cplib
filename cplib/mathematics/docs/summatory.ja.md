<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.summatory

[English](summatory.md)

[パッケージガイド](../README.ja.md) · [ソース](../summatory.py)

[`count_primes`](#count_primes) · [`count_squarefrees`](#count_squarefrees) · [`sum_of_primes`](#sum_of_primes) · [`sum_over_quotients`](#sum_over_quotients) · [`sum_over_divisors`](#sum_over_divisors)

## `count_primes`

[ソース](../summatory.py#L9) · [Library Checker · counting_primes](../../../test/library_checker/counting_primes.test.py)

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

[ソース](../summatory.py#L62) · [Library Checker · counting_squarefrees](../../../test/library_checker/counting_squarefrees.test.py)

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

[ソース](../summatory.py#L161)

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

[ソース](../summatory.py#L212)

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

[ソース](../summatory.py#L228)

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
