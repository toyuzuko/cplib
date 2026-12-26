<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.utility

[English](utility.md)

[パッケージガイド](../README.ja.md) · [ソース](../utility.py)

[`integer_nth_root`](#integer_nth_root) · [`absolute`](#absolute) · [`sign`](#sign) · [`clamp`](#clamp) · [`xorshift64`](#xorshift64) · [`generate_quotient`](#generate_quotient) · [`floor_sum`](#floor_sum) · [`floor_sum_moments`](#floor_sum_moments)

## `integer_nth_root`

[ソース](../utility.py#L10)

実数の k 乗根を負の無限大方向に丸めた整数を返します。k が奇数なら負の n も扱えます。

```python
integer_nth_root(n: int, k: int) -> int
```

**時間計算量** — 整数の累乗 O(1 + log(2 + abs(n)) / k) 回。

**使用例**

```python
from cplib.mathematics import integer_nth_root

integer_nth_root(10**60-1, 3), integer_nth_root(-9, 3)  # => (99999999999999999999, -3)
```

## `absolute`

[ソース](../utility.py#L42)

任意の整数の絶対値を返します。

```python
absolute(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 整数。 |

**戻り値** — int: 整数の絶対値。

**使用例**

```python
from cplib.mathematics import absolute

absolute(-5)  # => 5
```

**時間計算量** — O(1)

**空間計算量** — O(1) の補助記憶領域

## `sign`

[ソース](../utility.py#L65)

任意の整数の符号に応じて -1、0、1 のいずれかを返します。

```python
sign(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 整数。 |

**戻り値** — int: 整数の符号（-1, 0, または 1）

**使用例**

```python
from cplib.mathematics import sign

sign(-5)  # => -1
sign(0)  # => 0
sign(5)  # => 1
```

**時間計算量** — O(1)

**空間計算量** — O(1) の補助記憶領域

## `clamp`

[ソース](../utility.py#L92)

任意の整数を閉区間 [a, b] に収めます。

```python
clamp(x: int, a: int, b: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | クランプする整数。 |
| `a` | `int` | 下限。 |
| `b` | `int` | 上限。 |

**戻り値** — int: 範囲内に収めた値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | a > b の場合。 |

**使用例**

```python
from cplib.mathematics import clamp

clamp(5, 1, 10)  # => 5
clamp(0, 1, 10)  # => 1
```

**時間計算量** — O(1)

**空間計算量** — O(1) の補助記憶領域

## `xorshift64`

[ソース](../utility.py#L124)

64 ビット xorshift 乱数生成器を 1 ステップ進めます。

```python
xorshift64(state: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 符号なし 64 ビット状態。0 は 0 のままです。 |

**戻り値** — 次の内部状態。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | state が [0, 2**64) の範囲外の場合。 |

**時間計算量** — ``O(1)``.

**空間計算量** — O(1) の補助記憶領域

**使用例**

```python
from cplib.mathematics import xorshift64

xorshift64(1)  # => 129
```

## `generate_quotient`

[ソース](../utility.py#L154)

[1, n] の各 i に対する floor(n/i) の異なる値をすべて生成します。

i = 1, 2, ..., n に対する floor(n/i) が同じ値になる連続区間をまとめて処理し、相異なる商を列挙します。すべての i を 1 つずつ調べずに済みます。

```python
generate_quotient(n: int) -> Iterator[tuple[int, int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 非負の被除数。0 の場合は範囲を生成しません。 |

**生成する値**

tuple[int, int, int]: (q, l, r) の形式のタプルで、次を表します：
    - q: i が [l, r) にあるときの商 floor(n/i)。
    - l: 範囲の左端（含む）
    - r: 範囲の右端（含まない）

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合、イテレータを消費した時点で送出されます。 |

**使用例**

```python
from cplib.mathematics import generate_quotient

list(generate_quotient(10))  # => [(1, 6, 11), (2, 4, 6), (3, 3, 4), (5, 2, 3), (10, 1, 2)]
```

これは次のことを意味します：
- i が [6, 11) のとき floor(10/6) から floor(10/10) までは 1。
- i が [4, 6) のとき floor(10/4) = floor(10/5) = 2。
- i が [3, 4) のとき floor(10/3) = 3。
- floor(10/2) = 5 は i が範囲 [2, 3) の場合。
- i が [1, 2) のとき floor(10/1) = 10。

**時間計算量** — ``O(sqrt(n))``

**空間計算量** — O(1) の補助記憶領域

## `floor_sum`

[ソース](../utility.py#L202) · [Library Checker · sum_of_floor_of_linear](../../../test/library_checker/sum_of_floor_of_linear.test.py)

sum((a * i + b) // m for i in range(n)) を返します。

```python
floor_sum(n: int, m: int, a: int, b: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 項数（非負）。 |
| `m` | `int` | 正の除数。 |
| `a` | `int` | 傾き（負数を含む整数）。 |
| `b` | `int` | 切片（負数を含む整数）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n < 0 または m <= 0 の場合。 |

**使用例**

```python
from cplib.mathematics import floor_sum

floor_sum(4, 10, 6, 3)  # => 3
floor_sum(3, 5, -2, -1)  # => -3
```

**時間計算量** — ビット長の影響を除き、O(log(m + 1)) 回の整数演算。

**空間計算量** — 補助変数として O(1) 個の整数を使います。

## `floor_sum_moments`

[ソース](../utility.py#L241)

0 <= i < n にわたる i**p と floor((a*i+b)/m)**q の積の総和を返します。

結果は p + q <= degree を満たす [p][q] を添字とする三角形の表です。傾きと切片には負の値も指定できます。両方の 0 乗で 0**0 = 1 とします。

```python
floor_sum_moments(n: int, m: int, a: int, b: int, degree: int = 2) -> list[list[int]]
```

**時間計算量** — 整数演算 O((degree + 1)³ log(m + 1)) 回。

**空間計算量** — 整数 O((degree + 1)² + log(m + 1)) 個。

**使用例**

```python
from cplib.mathematics import floor_sum_moments

floor_sum_moments(4, 2, 1, 0)  # => [[4, 2, 2], [6, 5], [14]]
```
