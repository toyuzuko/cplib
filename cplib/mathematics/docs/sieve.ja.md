<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.sieve

[English](sieve.md)

[パッケージガイド](../README.ja.md) · [ソース](../sieve.py)

[`enumerate_primes`](#enumerate_primes) · [`enumerate_primes_by_index`](#enumerate_primes_by_index)

## `enumerate_primes`

[ソース](../sieve.py#L6)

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

[ソース](../sieve.py#L33) · [Library Checker · enumerate_primes](../../../test/library_checker/enumerate_primes.test.py)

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
