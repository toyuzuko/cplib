<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.cumulative

[English](cumulative.md)

[パッケージガイド](../README.ja.md) · [ソース](../cumulative.py)

[`Cumulative`](#cumulative) · [`CumulativeSum2D`](#cumulativesum2d) · [`Imos1D`](#imos1d) · [`Imos2D`](#imos2d)

## `Cumulative`

[メソッド](#cumulative-メソッド) · [ソース](../cumulative.py#L8) · [Library Checker · static_range_sum.cum](../../../test/library_checker/static_range_sum.cum.test.py)

更新のない配列の区間クエリに使う累積集約。

線形時間で構築した後、半開区間の集約値を O(1) で求めます。集約演算には結合性と、累積集約値から左側の接頭辞分を取り除く逆演算が必要です。

計算量の上限値は、O(1) のコールバック関数と固定サイズの集約値を前提としています。

```python
Cumulative(
    n: int,
    init: ValueT,
    op: Callable[[ValueT, ValueT], ValueT],
    inv_op: Callable[[ValueT, ValueT], ValueT],
)
```

累積集約値を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数。 |
| `init` | `ValueT` | 集約演算の単位元。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 値に対する結合的な二項演算。 |
| `inv_op` | `Callable[[ValueT, ValueT], ValueT]` | ``(whole_prefix, removed_prefix)`` から区間集約値を復元します。``inv_op(op(a, b), a) == b`` を満たす必要があります。群の場合は右消去ではなく、``op(inverse(removed_prefix), whole_prefix)`` を使います。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**構築時間** — O(n)

**使用例**

```python
from cplib.datastructure import Cumulative

cum = Cumulative(5, 0, lambda a, b: a + b, lambda a, b: a - b)
cum.build([1, 2, 3, 4, 5])
cum.prod(1, 4)  # => 9
```

**空間計算量** — O(n)

### `Cumulative` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#cumulativebuild) | ``arr`` から累積集約値を構築します。 | O(n) |
| [`prod`](#cumulativeprod) | ``[l, r)`` の集約値を返します。 | O(1) |

### `Cumulative.build`

[Cumulative のメソッド](#cumulative-メソッド) · [ソース](../cumulative.py#L56)

```python
build(arr: list[ValueT]) -> None
```

``arr`` から累積集約値を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[ValueT]` | 長さ ``n`` の入力配列。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``len(arr) != n`` の場合。格納済みの累積集約値は変わりません。 |

**時間計算量** — O(n)

### `Cumulative.prod`

[Cumulative のメソッド](#cumulative-メソッド) · [ソース](../cumulative.py#L77)

```python
prod(l: int, r: int) -> ValueT
```

``[l, r)`` の集約値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |

**戻り値** — ``arr[l:r]`` の集約値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が成立しない場合。 |

**注意点** — 区間クエリの前に ``build`` を呼んでください。

**時間計算量** — O(1)

## `CumulativeSum2D`

[メソッド](#cumulativesum2d-メソッド) · [ソース](../cumulative.py#L101)

2 次元累積和。``rectangle_sum`` クエリは O(1) 時間です。

整数の長方形グリッドを前処理し、軸平行な半開長方形の和を ``O(1)`` 時間で求めます。

```python
CumulativeSum2D(h: int, w: int)
```

空の 2 次元累積和テーブルを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `h` | `int` | 行数。 |
| `w` | `int` | 列数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの次元が負の場合。 |

**構築時間** — O(h * w)

**空間計算量** — O(h * w)

**使用例**

```python
from cplib.datastructure import CumulativeSum2D

cum = CumulativeSum2D(2, 3)
cum.build([[1, 2, 3], [4, 5, 6]])
cum.rectangle_sum(0, 1, 2, 3)  # => 16
```

### `CumulativeSum2D` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#cumulativesum2dbuild) | 2 次元累積和テーブルを構築します。 | O(h * w) |
| [`rectangle_sum`](#cumulativesum2drectangle_sum) | ``[top, bottom) x [left, right)`` の合計を返します。 | O(1) |

### `CumulativeSum2D.build`

[CumulativeSum2D のメソッド](#cumulativesum2d-メソッド) · [ソース](../cumulative.py#L141)

```python
build(grid: list[list[int]]) -> None
```

2 次元累積和テーブルを構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `list[list[int]]` | 形状が ``h x w`` の整数グリッド。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``grid`` が初期化された形状と一致しない場合。 |

**時間計算量** — O(h * w)

### `CumulativeSum2D.rectangle_sum`

[CumulativeSum2D のメソッド](#cumulativesum2d-メソッド) · [ソース](../cumulative.py#L167)

```python
rectangle_sum(top: int, left: int, bottom: int, right: int) -> int
```

``[top, bottom) x [left, right)`` の合計を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `top` | `int` | 上部境界。 |
| `left` | `int` | 左境界。 |
| `bottom` | `int` | 下端境界。 |
| `right` | `int` | 右境界。 |

**戻り値** — 長方形領域の値の合計。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 長方形の境界が逆順、またはグリッドの範囲外の場合。 |

**時間計算量** — O(1)

## `Imos1D`

[メソッド](#imos1d-メソッド) · [ソース](../cumulative.py#L191) · [AOJ · DSL_5_A](../../../test/aoj/DSL_5_A.test.py)

区間加算をまとめて処理する 1 次元差分配列（いもす法）。

半開区間に値を加算し、最後に累積処理を 1 回行って配列を確定します。

```python
Imos1D(n: int)
```

空の 1 次元差分テーブルを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**構築時間** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.datastructure import Imos1D

imos = Imos1D(5)
imos.add(1, 4, 2)
imos.add(2, 5, 3)
imos.build()  # => [0, 2, 5, 5, 3]
```

### `Imos1D` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#imos1dadd) | 区間 ``[left, right)`` に ``value`` を加算します。 | O(1) |
| [`build`](#imos1dbuild) | すべての区間加算を反映した配列を作ります。 | O(n) |

### `Imos1D.add`

[Imos1D のメソッド](#imos1d-メソッド) · [ソース](../cumulative.py#L230)

```python
add(left: int, right: int, value: int) -> None
```

区間 ``[left, right)`` に ``value`` を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `int` | 左境界。 |
| `right` | `int` | 右境界。 |
| `value` | `int` | 加算する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= left <= right <= n`` が成立しない場合。 |

**時間計算量** — O(1)

### `Imos1D.build`

[Imos1D のメソッド](#imos1d-メソッド) · [ソース](../cumulative.py#L252)

```python
build() -> list[int]
```

すべての区間加算を反映した配列を作ります。

**戻り値** — すべての保存済み更新を適用した後の配列。

**注意点** — 加算の記録は保持します。build は繰り返し呼び出せ、呼び出した後も加算できます。

**時間計算量** — O(n)

## `Imos2D`

[メソッド](#imos2d-メソッド) · [ソース](../cumulative.py#L273) · [AOJ · DSL_5_B](../../../test/aoj/DSL_5_B.test.py)

長方形領域への加算をまとめて処理する 2 次元差分配列（いもす法）。

半開長方形に値を加え、最後に累積処理を 1 回行ってグリッドを確定します。

```python
Imos2D(h: int, w: int)
```

空の 2 次元差分テーブルを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `h` | `int` | 行数。 |
| `w` | `int` | 列数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの次元が負の場合。 |

**構築時間** — O(h * w)

**空間計算量** — O(h * w)

**使用例**

```python
from cplib.datastructure import Imos2D

imos = Imos2D(3, 4)
imos.add(0, 0, 2, 3, 5)
imos.add(1, 1, 3, 4, 2)
grid = imos.build()
grid[1][2]  # => 7
```

### `Imos2D` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#imos2dadd) | 長方形 ``[top, bottom) x [left, right)`` に ``value`` を加算します。 | O(1) |
| [`build`](#imos2dbuild) | すべての長方形領域への加算を反映したグリッドを作ります。 | O(h * w) |

### `Imos2D.add`

[Imos2D のメソッド](#imos2d-メソッド) · [ソース](../cumulative.py#L315)

```python
add(top: int, left: int, bottom: int, right: int, value: int) -> None
```

長方形 ``[top, bottom) x [left, right)`` に ``value`` を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `top` | `int` | 上部境界。 |
| `left` | `int` | 左境界。 |
| `bottom` | `int` | 下端境界。 |
| `right` | `int` | 右境界。 |
| `value` | `int` | 加算する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 長方形の境界が逆順、またはグリッドの範囲外の場合。 |

**時間計算量** — O(1)

### `Imos2D.build`

[Imos2D のメソッド](#imos2d-メソッド) · [ソース](../cumulative.py#L342)

```python
build() -> list[list[int]]
```

すべての長方形領域への加算を反映したグリッドを作ります。

**戻り値** — 保存済みのすべての更新を適用した後の ``h x w`` グリッド。

**注意点** — 加算の記録は保持します。build は繰り返し呼び出せ、呼び出した後も加算できます。

**時間計算量** — O(h * w)
