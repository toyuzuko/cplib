<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.sieve

[English](sieve.md)

[パッケージガイド](../README.ja.md) · [ソース](../sieve.py)

[`enumerate_primes`](#enumerate_primes) · [`enumerate_primes_by_index`](#enumerate_primes_by_index) · [`enumerate_primes_range`](#enumerate_primes_range) · [`enumerate_prime_powers`](#enumerate_prime_powers) · [`smallest_prime_factors`](#smallest_prime_factors) · [`SegmentedSieve`](#segmentedsieve) · [`LinearSieve`](#linearsieve)

## `enumerate_primes`

[ソース](../sieve.py#L8)

分割篩を使って ``n`` 以下の素数を列挙します。

```python
enumerate_primes(n: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 上限（含む）。2 未満の値では素数を返しません。 |

**戻り値** — ``p <= n`` を満たす素数 ``p``。

**時間計算量** — ``O(n log log n)``

**空間計算量** — ``O(sqrt(n) + S + pi(n))``。``S`` はセグメントサイズです。

**計算量の記号** — ``n`` は列挙範囲の上限で、範囲には上限も含みます。

**使用例**

```python
from cplib.mathematics import enumerate_primes

enumerate_primes(10)  # => [2, 3, 5, 7]
```

## `enumerate_primes_by_index`

[ソース](../sieve.py#L35) · [Library Checker · enumerate_primes](../../../test/library_checker/enumerate_primes.test.py)

``n`` 以下の素数をカウントし、指定された添字位置にある素数を列挙します。

昇順の素数列で 0 始まりの添字 ``i`` が ``i % a == b`` を満たす素数 ``p_i`` のリストを返します。``n`` 以下の素数をすべて保持せずに、Library Checker の ``enumerate_primes`` と同じ出力形式に対応します。

```python
enumerate_primes_by_index(n: int, a: int, b: int) -> tuple[int, list[int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 上限（含む）。2 未満の値では素数を返しません。 |
| `a` | `int` | 選択する素数の添字を間引くための正の法。 |
| `b` | `int` | 0 <= b < a を満たす剰余。 |

**戻り値**

``(count, primes)`` の形式。``count`` は ``n`` 以下の素数の個数、``primes`` は選択された部分列です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | a <= 0 または b が [0, a) の範囲外の場合。n < 2 の場合も例外ではありません。 |

**時間計算量** — ``O(n log log n)``

**空間計算量**

``O(sqrt(n) + S + M)``。``S`` はセグメントサイズ、``M`` は選択された素数の個数です。

**計算量の記号** — ``n`` は列挙範囲の上限で、範囲には上限も含みます。

**使用例**

```python
from cplib.mathematics import enumerate_primes_by_index

enumerate_primes_by_index(10, 2, 0)  # => (4, [2, 5])
```

## `enumerate_primes_range`

[ソース](../sieve.py#L125)

半開区間 [start, stop) の素数を列挙します。

```python
enumerate_primes_range(start: int, stop: int) -> list[int]
```

**時間計算量** — 上限を R、区間の幅を W として O((sqrt(R) + W) log log(R + 3))。

**使用例**

```python
from cplib.mathematics import enumerate_primes_range

enumerate_primes_range(100, 111)  # => [101, 103, 107, 109]
```

## `enumerate_prime_powers`

[ソース](../sieve.py#L158)

[start, stop) 内の素数冪を素数自身も含めて列挙します。引数が 1 個の場合はその値以下を対象にします。

```python
enumerate_prime_powers(start: int, stop: int | None = None) -> list[int]
```

**時間計算量** — 区間篩に加え、出力数を K として O(sqrt(R) + K log(K + 1))。

**使用例**

```python
from cplib.mathematics import enumerate_prime_powers

enumerate_prime_powers(12)  # => [2, 3, 4, 5, 7, 8, 9, 11]
```

## `smallest_prime_factors`

[ソース](../sieve.py#L184)

n までの最小素因数を返します。添字 0、1 にはそのまま 0、1 を置きます。

```python
smallest_prime_factors(n: int) -> list[int]
```

**時間計算量** — O(n).

## `SegmentedSieve`

[メソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L193)

[start, stop) 内の正整数について必要な表を構築します。

x に対する添字は x - start です。呼び出しごとに要求した表だけを作ります。

```python
SegmentedSieve(start: int, stop: int)
```

**空間計算量** — 上限を R、区間の幅を W として出力を除き O(sqrt(R) + W)。

**使用例**

```python
from cplib.mathematics import SegmentedSieve

s = SegmentedSieve(10, 14)
s.totient(), s.mobius(), s.sigma()  # => ([4, 10, 4, 12], [1, -1, 0, -1], [18, 12, 28, 14])
```

### `SegmentedSieve` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`factorizations`](#segmentedsievefactorizations) | 各整数に対し素因数をキー、指数を値とする辞書を返します。 | 上限を R、区間の幅を W として O((sqrt(R) + W) log log(R + 3))。 |
| [`multiplicative`](#segmentedsievemultiplicative) | f(1) = 1、f(p**e) = prime_power(p, e) を満たす乗法的関数 f の表を作ります。 | factorizations の計算量に加え、各整数の異なる素因数ごとに 1 回コールバックを呼び出します。 |
| [`totient`](#segmentedsievetotient) | オイラーの φ 関数の表を作ります。 | multiplicative と同じです。 |
| [`jordan_totient`](#segmentedsievejordan_totient) | 正の整数 k に対してジョルダンのトーシェント関数の表を作ります。 | multiplicative と同じで、整数の累乗を含みます。 |
| [`mobius`](#segmentedsievemobius) | メビウス関数の表を作ります。 | multiplicative と同じです。 |
| [`tau`](#segmentedsievetau) | 正の約数の個数の表を作ります。 | multiplicative と同じです。 |
| [`sigma`](#segmentedsievesigma) | 正の約数の k 乗和の表を作ります。 | multiplicative と同じで、整数の累乗を含みます。 |
| [`omega`](#segmentedsieveomega) | 各整数の素因数の個数を求めます。重複を含めるか指定できます。 | factorizations と同じです。 |
| [`liouville`](#segmentedsieveliouville) | 重複を含む素因数の個数を指数として、-1 をその指数乗した値の表を作ります。 | multiplicative と同じです。 |

### `SegmentedSieve.factorizations`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L228)

```python
factorizations() -> list[dict[int, int]]
```

各整数に対し素因数をキー、指数を値とする辞書を返します。

**時間計算量** — 上限を R、区間の幅を W として O((sqrt(R) + W) log log(R + 3))。

### `SegmentedSieve.multiplicative`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L239)

```python
multiplicative(prime_power: Callable[[int, int], int]) -> list[int]
```

f(1) = 1、f(p**e) = prime_power(p, e) を満たす乗法的関数 f の表を作ります。

**時間計算量** — factorizations の計算量に加え、各整数の異なる素因数ごとに 1 回コールバックを呼び出します。

### `SegmentedSieve.totient`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L250)

```python
totient() -> list[int]
```

オイラーの φ 関数の表を作ります。

**時間計算量** — multiplicative と同じです。

### `SegmentedSieve.jordan_totient`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L258)

```python
jordan_totient(k: int) -> list[int]
```

正の整数 k に対してジョルダンのトーシェント関数の表を作ります。

**時間計算量** — multiplicative と同じで、整数の累乗を含みます。

### `SegmentedSieve.mobius`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L268)

```python
mobius() -> list[int]
```

メビウス関数の表を作ります。

**時間計算量** — multiplicative と同じです。

### `SegmentedSieve.tau`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L276)

```python
tau() -> list[int]
```

正の約数の個数の表を作ります。

**時間計算量** — multiplicative と同じです。

### `SegmentedSieve.sigma`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L284)

```python
sigma(k: int = 1) -> list[int]
```

正の約数の k 乗和の表を作ります。

**時間計算量** — multiplicative と同じで、整数の累乗を含みます。

### `SegmentedSieve.omega`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L296)

```python
omega(*, multiplicity: bool = False) -> list[int]
```

各整数の素因数の個数を求めます。重複を含めるか指定できます。

**時間計算量** — factorizations と同じです。

### `SegmentedSieve.liouville`

[SegmentedSieve のメソッド](#segmentedsieve-メソッド) · [ソース](../sieve.py#L307)

```python
liouville() -> list[int]
```

重複を含む素因数の個数を指数として、-1 をその指数乗した値の表を作ります。

**時間計算量** — multiplicative と同じです。

## `LinearSieve`

[メソッド](#linearsieve-メソッド) · [ソース](../sieve.py#L316)

線形篩で n までの素数と最小素因数の表 spf を求めます。

1 から n までの整数をそのまま添字に使い、添字 0 には 0 を置きます。素因数分解の表では添字 0 に空の辞書を置きます。

```python
LinearSieve(n: int)
```

**時間計算量** — 構築は O(n)、コールバックが定数時間なら乗法的関数の表ごとに O(n)。

**空間計算量** — O(n).

**使用例**

```python
from cplib.mathematics import LinearSieve

LinearSieve(6).totient()  # => [0, 1, 1, 2, 2, 4, 2]
```

### `LinearSieve` メソッド

[`SegmentedSieve`](#segmentedsieve) のメソッドを継承します。

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`multiplicative`](#linearsievemultiplicative) | 最小素因数の冪を記録しながら乗法的関数の表を作ります。 | O(n) に加え、各素数冪で 1 回ずつコールバックを呼び出します。 |
| [`omega`](#linearsieveomega) | 各整数の素因数の個数を求めます。重複を含めるか指定できます。 | O(n). |

### `LinearSieve.multiplicative`

[LinearSieve のメソッド](#linearsieve-メソッド) · [ソース](../sieve.py#L362)

```python
multiplicative(prime_power: Callable[[int, int], int]) -> list[int]
```

最小素因数の冪を記録しながら乗法的関数の表を作ります。

**時間計算量** — O(n) に加え、各素数冪で 1 回ずつコールバックを呼び出します。

### `LinearSieve.omega`

[LinearSieve のメソッド](#linearsieve-メソッド) · [ソース](../sieve.py#L384)

```python
omega(*, multiplicity: bool = False) -> list[int]
```

各整数の素因数の個数を求めます。重複を含めるか指定できます。

**時間計算量** — O(n).
