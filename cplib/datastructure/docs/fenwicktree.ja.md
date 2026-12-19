<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.fenwicktree

[English](fenwicktree.md)

[パッケージガイド](../README.ja.md) · [ソース](../fenwicktree.py)

[`FenwickTree`](#fenwicktree) · [`GroupFenwickTree`](#groupfenwicktree) · [`RangeAddPointGet`](#rangeaddpointget) · [`GroupRangeAddPointGet`](#grouprangeaddpointget) · [`RangeSetBIT`](#rangesetbit) · [`RangeMultisetBIT`](#rangemultisetbit) · [`SortedSetBIT`](#sortedsetbit) · [`SortedMultisetBIT`](#sortedmultisetbit)

## `FenwickTree`

[メソッド](#fenwicktree-メソッド) · [ソース](../fenwicktree.py#L9) · [AOJ · DSL_2_B](../../../test/aoj/DSL_2_B.test.py) · [Library Checker · static_range_inversions_query.hilbert_mo](../../../test/library_checker/static_range_inversions_query.hilbert_mo.test.py) · [Library Checker · static_range_inversions_query.mo](../../../test/library_checker/static_range_inversions_query.mo.test.py) · [Library Checker · static_range_inversions_query](../../../test/library_checker/static_range_inversions_query.test.py)

累積和クエリを効率よく処理する Fenwick 木（Binary Indexed Tree）。

一点更新と累積和クエリを O(log n) で処理するデータ構造。Binary Indexed Tree（BIT）とも呼ばれます。更新付き区間和クエリに便利です。

```python
FenwickTree(n: int)
```

n 個の要素を持つ Fenwick 木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 木の要素数 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

**初期化の例**

```python
from cplib.datastructure import FenwickTree

ft = FenwickTree(5)
len(ft.data)  # => 5
```

| 属性 | 説明 |
| --- | --- |
| `n` | 木内の要素数。 |
| `data` | Fenwick 木の値を格納する内部配列。 |

**使用例**

```python
from cplib.datastructure import FenwickTree

ft = FenwickTree(5)
ft.build([1, 2, 3, 4, 5])
print(ft.sum(3))  # Sum of first 3 elements: 1+2+3 = 6
ft.add(1, 10)     # Add 10 to element at index 1
print(ft.range_sum(1, 4))  # Sum of elements [1,4): (2+10)+3+4 = 19
print(ft.bisect_left(10))  # First prefix length with sum >= 10  => 2
```

**注意点**

添字はすべて 0 始まりです。区間クエリを効率よく処理するため、内部では累積和を管理します。

**空間計算量** — O(n)

### `FenwickTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#fenwicktreebuild) | 初期データ列から Fenwick 木を構築します。 | O(n) |
| [`add`](#fenwicktreeadd) | データの位置 p に値 x を加算します。 | O(log n) |
| [`sum`](#fenwicktreesum) | 先頭から r 個の要素の累積和を返します。 | O(log n) |
| [`get`](#fenwicktreeget) | p 番目の位置にある値を取得します。 | O(log n) |
| [`set`](#fenwicktreeset) | p 番目の位置の値を x に設定します。 | O(log n) |
| [`range_sum`](#fenwicktreerange_sum) | 区間 [l, r) の値の合計を計算します。 | O(log n) |
| [`bisect_left`](#fenwicktreebisect_left) | 累積和が x 以上となる最短の接頭辞の長さを求めます。 | O(log n) |

### `FenwickTree.build`

[FenwickTree のメソッド](#fenwicktree-メソッド) · [ソース](../fenwicktree.py#L65)

```python
build(arr: Sequence[int]) -> None
```

初期データ列から Fenwick 木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 木を初期化するための整数列 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | len(arr) > n の場合。 |

**注意点** — 以前の値をすべて置き換えます。省略した位置は 0 に戻します。

**戻り値** — なし。

**時間計算量** — O(n)

### `FenwickTree.add`

[FenwickTree のメソッド](#fenwicktree-メソッド) · [ソース](../fenwicktree.py#L93)

```python
add(p: int, x: int) -> None
```

データの位置 p に値 x を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 値を加えるデータ位置。 |
| `x` | `int` | 加算する値 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | p が範囲 [0, n) の外にある場合 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `FenwickTree.sum`

[FenwickTree のメソッド](#fenwicktree-メソッド) · [ソース](../fenwicktree.py#L116)

```python
sum(r: int) -> int
```

先頭から r 個の要素の累積和を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `r` | `int` | 累積和を求める区間の右端（含まない）。 |

**戻り値** — int: 要素 [0, r) の累積和。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | r が範囲 [0, n] 外にある場合 |

**時間計算量** — O(log n)

### `FenwickTree.get`

[FenwickTree のメソッド](#fenwicktree-メソッド) · [ソース](../fenwicktree.py#L139)

```python
get(p: int) -> int
```

p 番目の位置にある値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 値を取得する位置 |

**戻り値** — int: p 番目の位置の値。

**時間計算量** — O(log n)

### `FenwickTree.set`

[FenwickTree のメソッド](#fenwicktree-メソッド) · [ソース](../fenwicktree.py#L154)

```python
set(p: int, x: int) -> None
```

p 番目の位置の値を x に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 値を設定する位置 |
| `x` | `int` | 設定する値 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `FenwickTree.range_sum`

[FenwickTree のメソッド](#fenwicktree-メソッド) · [ソース](../fenwicktree.py#L170)

```python
range_sum(l: int, r: int) -> int
```

区間 [l, r) の値の合計を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 範囲の開始値（含む） |
| `r` | `int` | 区間の右端（含まない）。 |

**戻り値** — int: 範囲 [l, r) の値の合計。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | l > r の場合、または添字が範囲外の場合。 |

**時間計算量** — O(log n)

### `FenwickTree.bisect_left`

[FenwickTree のメソッド](#fenwicktree-メソッド) · [ソース](../fenwicktree.py#L190)

```python
bisect_left(x: int) -> int
```

累積和が x 以上となる最短の接頭辞の長さを求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 目標とする累積和。 |

**戻り値** — int: sum(p) >= x を満たす最小の接頭辞長 p。そのような p がなければ n+1。

**使用例**

```python
from cplib.datastructure import FenwickTree

ft = FenwickTree(5)
ft.build([1, 2, 3, 4, 5])
ft.bisect_left(6)  # First position where prefix sum >= 6  => 3
```

**注意点**

累積和が単調非減少になるよう、各要素の値は非負でなければなりません。この前提は検査しません。x <= 0 なら 0 を返します。sum() を繰り返し呼び出す代わりにダブリングで位置を求めます。

**時間計算量** — O(log n)

## `GroupFenwickTree`

[メソッド](#groupfenwicktree-メソッド) · [ソース](../fenwicktree.py#L227)

アーベル群上の Fenwick 木。

`FenwickTree` をアーベル群に一般化したデータ構造です。アーベル群の要素からなる列を保持し、一点更新・接頭辞積・区間積を対数時間で処理します。

```python
GroupFenwickTree(
    n: int,
    op: Callable[[ValueT, ValueT], ValueT],
    inv: Callable[[ValueT], ValueT],
    e: ValueT,
)
```

GroupFenwickTree を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 群演算。 |
| `inv` | `Callable[[ValueT], ValueT]` | ``op`` に対する逆演算。 |
| `e` | `ValueT` | 群の単位元。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 木内の要素数。 |
| `op` | 群演算。 |
| `inv` | 群の逆元を求める演算。 |
| `e` | 群の単位元。 |
| `data` | Fenwick 木の値を格納する内部配列。 |

**時間計算量**

- 構築に ``O(n)``。
- ``build``: ``O(n)``
- ``add`` / ``prefix_prod`` / ``prod`` / ``get`` / ``set``: ``O(log n)``

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.datastructure import GroupFenwickTree

ft = GroupFenwickTree(3, lambda a, b: a + b, lambda x: -x, 0)
ft.build([1, 2, 3])
ft.prod(0, 3)  # => 6
```

### `GroupFenwickTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#groupfenwicktreebuild) | 初期列から Fenwick 木を構築します。 | O(n) |
| [`add`](#groupfenwicktreeadd) | 添字 ``p`` の値に ``value`` を群演算で作用させます。 | O(log n) |
| [`prefix_prod`](#groupfenwicktreeprefix_prod) | 接頭辞 ``[0, r)`` の積を返します。 | O(log n) |
| [`get`](#groupfenwicktreeget) | 添字 ``p`` の位置にある値を返します。 | O(log n) |
| [`set`](#groupfenwicktreeset) | 添字 ``p`` の位置に値を設定します。 | O(log n) |
| [`prod`](#groupfenwicktreeprod) | 範囲 ``[l, r)`` の積を返します。 | O(log n) |

### `GroupFenwickTree.build`

[GroupFenwickTree のメソッド](#groupfenwicktree-メソッド) · [ソース](../fenwicktree.py#L284)

```python
build(arr: Sequence[ValueT]) -> None
```

初期列から Fenwick 木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | 接頭辞積構造の初期値。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``len(arr) > n`` の場合。 |

**注意点** — 以前の値をすべて置き換えます。省略した位置は単位元に戻します。

**戻り値** — なし。

**時間計算量** — O(n)

### `GroupFenwickTree.add`

[GroupFenwickTree のメソッド](#groupfenwicktree-メソッド) · [ソース](../fenwicktree.py#L313)

```python
add(p: int, value: ValueT) -> None
```

添字 ``p`` の値に ``value`` を群演算で作用させます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 更新する添字。 |
| `value` | `ValueT` | ``a[p]`` に群演算で作用させる値。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``p`` が範囲外の場合。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `GroupFenwickTree.prefix_prod`

[GroupFenwickTree のメソッド](#groupfenwicktree-メソッド) · [ソース](../fenwicktree.py#L336)

```python
prefix_prod(r: int) -> ValueT
```

接頭辞 ``[0, r)`` の積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `r` | `int` | 区間の右端（含まない）。 |

**戻り値** — ``[0, r)`` の値の積。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``r`` が範囲外の場合。 |

**時間計算量** — O(log n)

### `GroupFenwickTree.get`

[GroupFenwickTree のメソッド](#groupfenwicktree-メソッド) · [ソース](../fenwicktree.py#L359)

```python
get(p: int) -> ValueT
```

添字 ``p`` の位置にある値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 基本列内の添字位置。 |

**戻り値** — 添字 ``p`` の値。

**時間計算量** — O(log n)

### `GroupFenwickTree.set`

[GroupFenwickTree のメソッド](#groupfenwicktree-メソッド) · [ソース](../fenwicktree.py#L374)

```python
set(p: int, value: ValueT) -> None
```

添字 ``p`` の位置に値を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 基本列内の添字位置。 |
| `value` | `ValueT` | 保存する新しい値。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `GroupFenwickTree.prod`

[GroupFenwickTree のメソッド](#groupfenwicktree-メソッド) · [ソース](../fenwicktree.py#L390)

```python
prod(l: int, r: int) -> ValueT
```

範囲 ``[l, r)`` の積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |

**戻り値** — ``[l, r)`` の範囲における値の積。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 区間が配列の範囲外の場合。 |

**時間計算量** — O(log n)

## `RangeAddPointGet`

[メソッド](#rangeaddpointget-メソッド) · [ソース](../fenwicktree.py#L411) · [AOJ · DSL_2_E](../../../test/aoj/DSL_2_E.test.py) · [AOJ · GRL_5_D](../../../test/aoj/GRL_5_D.test.py)

Fenwick 木による区間加算・一点取得のデータ構造。

差分配列で効率よく区間加算と点クエリを処理します。値そのものではなく隣接要素間の差を保持します。

```python
RangeAddPointGet(n: int)
```

区間加算・一点取得の構造を初期化します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数 |

**時間計算量**

- `range_add` は `O(log n)`。
- `get` は `O(log n)`。

**使用例**

```python
from cplib.datastructure import RangeAddPointGet

rapg = RangeAddPointGet(5)
rapg.range_add(1, 4, 3)  # Add 3 to range [1, 4)
rapg.range_add(0, 2, 5)  # Add 5 to range [0, 2)
print(rapg.get(1))  # Get value at position 1: 3 + 5 = 8
```

**注意点**

差分配列を使います。[l, r) に x を加えるには、位置 l に x を加え、位置 r から x を引きます。

**空間計算量** — O(n)

### `RangeAddPointGet` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`range_add`](#rangeaddpointgetrange_add) | 範囲 [l, r) 内のすべての要素に x を加算します。 | O(log n) |
| [`get`](#rangeaddpointgetget) | 位置 p における現在の値を取得します。 | O(log n) |
| [`build`](#rangeaddpointgetbuild) | 初期配列から構造を構築します。 | 処理対象入力データまたは保存データのサイズに対して O(n) |

### `RangeAddPointGet.range_add`

[RangeAddPointGet のメソッド](#rangeaddpointget-メソッド) · [ソース](../fenwicktree.py#L459)

```python
range_add(l: int, r: int, x: int) -> None
```

範囲 [l, r) 内のすべての要素に x を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界（含む） |
| `r` | `int` | 右端（含まない）。 |
| `x` | `int` | 加算する値 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合、内容は変更されません。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `RangeAddPointGet.get`

[RangeAddPointGet のメソッド](#rangeaddpointget-メソッド) · [ソース](../fenwicktree.py#L483)

```python
get(p: int) -> int
```

位置 p における現在の値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | クエリする位置。 |

**戻り値** — int: 位置 p における現在の値

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | p が [0, n) の範囲外にある場合。 |

**時間計算量** — O(log n)

### `RangeAddPointGet.build`

[RangeAddPointGet のメソッド](#rangeaddpointget-メソッド) · [ソース](../fenwicktree.py#L502)

```python
build(arr: Sequence[int]) -> None
```

初期配列から構造を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 初期値の配列 |

**注意点**

区間更新を効率化するため、配列を差分配列形式に変換します。

以前の値をすべて置き換えます。省略した位置は 0 に戻します。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | len(arr) > n の場合、配列の内容は変更されません。 |

**戻り値** — なし。

**時間計算量** — 処理対象入力データまたは保存データのサイズに対して O(n)

## `GroupRangeAddPointGet`

[メソッド](#grouprangeaddpointget-メソッド) · [ソース](../fenwicktree.py#L533)

アーベル群上の区間加算・一点取得。

この構造体は差分配列を `GroupFenwickTree` 内に保持し、標準的な半開区間加算 API を提供します。

```python
GroupRangeAddPointGet(
    n: int,
    op: Callable[[ValueT, ValueT], ValueT],
    inv: Callable[[ValueT], ValueT],
    e: ValueT,
)
```

データ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 位置の数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 群演算。 |
| `inv` | `Callable[[ValueT], ValueT]` | ``op`` に対する逆演算。 |
| `e` | `ValueT` | 群の単位元。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

**時間計算量**

- 構築に ``O(n)``。
- ``range_add`` / ``get``: ``O(log n)``
- ``build``: ``O(n)``

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.datastructure import GroupRangeAddPointGet

ds = GroupRangeAddPointGet(3, lambda a, b: a + b, lambda x: -x, 0)
ds.build([1, 2, 3])
ds.range_add(1, 3, 10)
ds.get(2)  # => 13
```

### `GroupRangeAddPointGet` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`range_add`](#grouprangeaddpointgetrange_add) | ``[l, r)`` の全位置に ``value`` を適用します。 | O(log n) |
| [`get`](#grouprangeaddpointgetget) | 添字 ``p`` の現在の値を返します。 | O(log n) |
| [`build`](#grouprangeaddpointgetbuild) | 初期列から構造を構築します。 | 処理対象入力データまたは保存データのサイズに対して O(n) |

### `GroupRangeAddPointGet.range_add`

[GroupRangeAddPointGet のメソッド](#grouprangeaddpointget-メソッド) · [ソース](../fenwicktree.py#L583)

```python
range_add(l: int, r: int, value: ValueT) -> None
```

``[l, r)`` の全位置に ``value`` を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |
| `value` | `ValueT` | 各位置に結合する値。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 区間が配列の範囲外の場合。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `GroupRangeAddPointGet.get`

[GroupRangeAddPointGet のメソッド](#grouprangeaddpointget-メソッド) · [ソース](../fenwicktree.py#L607)

```python
get(p: int) -> ValueT
```

添字 ``p`` の現在の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 基本列内の添字位置。 |

**戻り値** — ``p`` における現在の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``p`` が範囲外の場合。 |

**時間計算量** — O(log n)

### `GroupRangeAddPointGet.build`

[GroupRangeAddPointGet のメソッド](#grouprangeaddpointget-メソッド) · [ソース](../fenwicktree.py#L626)

```python
build(arr: Sequence[ValueT]) -> None
```

初期列から構造を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | 初期値。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``len(arr) > n`` の場合。 |

**注意点** — 以前の値をすべて置き換えます。省略した位置は単位元に戻します。

**戻り値** — なし。

**時間計算量** — 処理対象入力データまたは保存データのサイズに対して O(n)

## `RangeSetBIT`

[メソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L655) · [Library Checker · predecessor_problem.bit](../../../test/library_checker/predecessor_problem.bit.test.py)

順序統計量を扱える、整数の値域を固定した Fenwick 木による集合。

[0, n) の整数集合を管理し、次の操作に対応します：
- 要素の追加・削除
- k 番目に小さい要素を求める
- 所属を確認します。
- 直前・直後の要素を求める

```python
RangeSetBIT(n: int)
```

[0, n) の整数を格納できる集合を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 格納できる値の上限（含まない）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

**時間計算量**

- `add`・`discard` は `O(log n)`。
- `__contains__` は `O(log n)`。
- `__getitem__`（k 番目の要素の取得）は `O(log n)`。
- `predecessor`・`successor` は `O(log n)`。

**使用例**

```python
from cplib.datastructure import RangeSetBIT

s = RangeSetBIT(10)
s.add(3)  # => True
s.add(7)  # => True
s.add(1)  # => True
print(len(s))  # 3
print(s[0])    # 1 (smallest element)
print(s[1])    # 3 (second smallest)
print(7 in s)  # True
```

**注意点**

要素は範囲 [0, n) 内の整数である必要があります。効率的な k 番目のクエリに対応するため、要素を昇順に保持します。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

### `RangeSetBIT` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#rangesetbitbuild) | 真偽値配列からセットを構築します。 | O(n) |
| [`add`](#rangesetbitadd) | 要素 v を集合に追加します。 | O(log n) |
| [`discard`](#rangesetbitdiscard) | 指定した値が存在する場合に削除します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`remove`](#rangesetbitremove) | 指定された値を削除します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`pop`](#rangesetbitpop) | i 番目に小さい要素を削除して返します。 | O(log n) |
| [`index`](#rangesetbitindex) | 要素を昇順に並べたとき、``v`` が最初に現れる位置の添字を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`bisect_left`](#rangesetbitbisect_left) | ``v`` より厳密に小さい要素の数を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`bisect_right`](#rangesetbitbisect_right) | ``v`` 以下の要素の数を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`max`](#rangesetbitmax) | 集合内の最大要素を取得します。 | O(log n) |
| [`min`](#rangesetbitmin) | 集合内の最小要素を取得します。 | O(log n) |
| [`median`](#rangesetbitmedian) | 集合の中央値を取得します。 | O(log n) |
| [`predecessor`](#rangesetbitpredecessor) | ``v`` 以下の最大の格納値を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`successor`](#rangesetbitsuccessor) | ``v`` 以上の最小の格納値を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`__str__`](#rangesetbit__str__) | 集合の文字列表現を返します。 | m を格納要素数、n を容量として O(m log(n + 1))。 |
| [`__len__`](#rangesetbit__len__) | 集合内の要素数を取得します。 | O(log n) |
| [`__contains__`](#rangesetbit__contains__) | 値 v が集合に含まれるか確認します。 | O(log n) |
| [`__getitem__`](#rangesetbit__getitem__) | 集合内の i 番目に小さい要素を取得します。 | O(log n) |
| [`__iter__`](#rangesetbit__iter__) | ソート順に要素を走査します。 | m を格納要素数、n を容量として O(m log(n + 1))。 |

### `RangeSetBIT.build`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L784)

```python
build(arr: Sequence[bool]) -> None
```

真偽値配列からセットを構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[bool]` | arr[i] が i の所属を示す真偽値配列。 |

**注意点** — すべての以前の値を置き換えます。省略された位置は False にリセットされます。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | len(arr) > n の場合、配列の内容は変更されません。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `RangeSetBIT.add`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L805)

```python
add(v: int) -> bool
```

要素 v を集合に追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 追加する要素（[0, n) の範囲）。 |

**戻り値** — bool: 要素を追加した場合 True、すでに存在した場合 False。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | v が [0, n) の範囲外にある場合。 |

**時間計算量** — O(log n)

### `RangeSetBIT.discard`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L825)

```python
discard(v: int) -> bool
```

指定した値が存在する場合に削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 削除する値。 |

**戻り値** — 削除した場合は True、そうでなければ False。

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeSetBIT.remove`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L848)

```python
remove(v: int) -> None
```

指定された値を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 削除する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | 値が存在しない場合。 |

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeSetBIT.pop`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L870)

```python
pop(i: int) -> int
```

i 番目に小さい要素を削除して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 削除する要素の添字 |

**戻り値** — int: 削除した要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | i が [0, len(self)) の範囲外の場合。内容は変更されません。 |

**時間計算量** — O(log n)

### `RangeSetBIT.index`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L892)

```python
index(v: int) -> int
```

要素を昇順に並べたとき、``v`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合。 |

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeSetBIT.bisect_left`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L915)

```python
bisect_left(v: int) -> int
```

``v`` より厳密に小さい要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeSetBIT.bisect_right`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L937)

```python
bisect_right(v: int) -> int
```

``v`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeSetBIT.max`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L959)

```python
max() -> int
```

集合内の最大要素を取得します。

**戻り値** — int: 最大要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | コンテナが空の場合。 |

**時間計算量** — O(log n)

### `RangeSetBIT.min`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L974)

```python
min() -> int
```

集合内の最小要素を取得します。

**戻り値** — int: 最小要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | コンテナが空の場合。 |

**時間計算量** — O(log n)

### `RangeSetBIT.median`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L989)

```python
median(upper: bool = False) -> int
```

集合の中央値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `upper` | `bool` | True の場合、要素数が偶数なら上側の中央値を返します。False なら下側を返します。 |

**戻り値** — int: 中央値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 集合が空の場合。 |

**時間計算量** — O(log n)

### `RangeSetBIT.predecessor`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L1010)

```python
predecessor(v: int, inclusive: bool = True) -> int | None
```

``v`` 以下の最大の格納値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。存在しない場合や格納範囲外の場合もあります。 |
| `inclusive` | `bool` | False の場合、v より厳密に小さい値を要求します。 |

**戻り値** — 一致する格納値。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索値と順序同値な値をすべて飛ばします。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

**空間計算量** — O(1) の補助記憶領域。

### `RangeSetBIT.successor`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L1036)

```python
successor(v: int, inclusive: bool = True) -> int | None
```

``v`` 以上の最小の格納値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。存在しない場合や格納範囲外の場合もあります。 |
| `inclusive` | `bool` | False の場合、v より厳密に大きい値を要求します。 |

**戻り値** — 一致する格納値。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索値と順序同値な値をすべて飛ばします。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

**空間計算量** — O(1) の補助記憶領域。

### `RangeSetBIT.__str__`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L717)

```python
__str__() -> str
```

集合の文字列表現を返します。

**戻り値** — 要素を昇順に並べた文字列表現

**時間計算量** — m を格納要素数、n を容量として O(m log(n + 1))。

### `RangeSetBIT.__len__`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L729)

```python
__len__() -> int
```

集合内の要素数を取得します。

**時間計算量** — O(log n)

**戻り値** — int: 集合の要素数

### `RangeSetBIT.__contains__`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L740)

```python
__contains__(v: int) -> bool
```

値 v が集合に含まれるか確認します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 確認する値 |

**戻り値** — bool: v が集合に含まれる場合は True。格納範囲外も含め、それ以外の場合は False。

### `RangeSetBIT.__getitem__`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L754)

```python
__getitem__(i: int) -> int
```

集合内の i 番目に小さい要素を取得します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 取得する要素の添字（0 始まり） |

**戻り値** — int: i 番目に小さい要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | i が [0, len(self)) の範囲外の場合。 |

### `RangeSetBIT.__iter__`

[RangeSetBIT のメソッド](#rangesetbit-メソッド) · [ソース](../fenwicktree.py#L773)

```python
__iter__() -> Iterator[int]
```

ソート順に要素を走査します。

**時間計算量** — m を格納要素数、n を容量として O(m log(n + 1))。

**戻り値** — Iterator[int]: 要素を昇順に走査するイテレータ。

## `RangeMultisetBIT`

[メソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1063)

Fenwick 木ベースの値域付き多重集合。

RangeSetBIT に似ていますが、同じ要素を複数個格納できます。[0, n) の整数の多重集合を管理し、次の操作に対応します：
- 個数を指定した要素の追加・削除。
- k 番目に小さい要素を求める
- 所属を確認します。
- 順序統計量

```python
RangeMultisetBIT(n: int)
```

`[0, n)` の整数を格納できる多重集合を初期化します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 格納できる値の上限（含まない）。 |

**時間計算量**

- `add`・`discard` は `O(log n)`。
- `__contains__` は `O(log n)`。
- `__getitem__`（k 番目の要素の取得）は `O(log n)`。
- `count` は `O(log n)`。

**使用例**

```python
from cplib.datastructure import RangeMultisetBIT

ms = RangeMultisetBIT(10)
ms.add(3, 2)  # Add two copies of 3  => 2
ms.add(7, 1)  # Add one copy of 7  => 1
ms.add(3, 1)  # Add one more copy of 3  => 1
print(len(ms))     # 4 (total elements)
print(ms[0])       # 3 (smallest)
print(ms[1])       # 3 (second smallest)
print(ms[2])       # 3 (third smallest)
print(ms[3])       # 7 (largest)
print(ms.count(3)) # 3 (count of element 3)  # => 3
```

**注意点**

`[0, n)` の整数を格納します。同じ値を複数個登録できます。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

### `RangeMultisetBIT` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#rangemultisetbitbuild) | 値ごとの個数を表す配列から多重集合を構築します。 | O(n) |
| [`add`](#rangemultisetbitadd) | 指定した値を多重集合に ``count`` 個追加します。 | 値域の大きさを n とすると O(log n)。`count` が 0 なら O(1)。 |
| [`discard`](#rangemultisetbitdiscard) | 指定した値を最大 ``count`` 個削除します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`remove`](#rangemultisetbitremove) | 指定した値をちょうど ``count`` 個削除します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`pop`](#rangemultisetbitpop) | i 番目に小さい要素を削除して返します。 | O(log n) |
| [`count`](#rangemultisetbitcount) | 多重集合内の要素 v の出現回数を取得します。 | O(log n) |
| [`index`](#rangemultisetbitindex) | 要素を昇順に並べたとき、``v`` が最初に現れる位置の添字を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`bisect_left`](#rangemultisetbitbisect_left) | ``v`` より厳密に小さい要素の数を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`bisect_right`](#rangemultisetbitbisect_right) | ``v`` 以下の要素の数を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`max`](#rangemultisetbitmax) | 多重集合内の最大要素を取得します。 | O(log n) |
| [`min`](#rangemultisetbitmin) | 多重集合内の最小要素を取得します。 | O(log n) |
| [`median`](#rangemultisetbitmedian) | 多重集合の中央値を取得します。 | O(log n) |
| [`predecessor`](#rangemultisetbitpredecessor) | ``v`` 以下の最大の格納値を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`successor`](#rangemultisetbitsuccessor) | ``v`` 以上の最小の格納値を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`__str__`](#rangemultisetbit__str__) | 多重集合の文字列表現を返します。 | m を格納要素数、n を容量として O(m log(n + 1))。 |
| [`__len__`](#rangemultisetbit__len__) | 多重集合内の要素の総数を取得します。 | O(log n) |
| [`__contains__`](#rangemultisetbit__contains__) | 多重集合内に値 v が存在するかどうかを確認します。 | O(log n) |
| [`__getitem__`](#rangemultisetbit__getitem__) | 多重集合内の i 番目に小さい要素を取得します。 | O(log n) |
| [`__iter__`](#rangemultisetbit__iter__) | 重複を含む全要素を昇順に走査します。 | m を格納要素数、n を容量として O(m log(n + 1))。 |

### `RangeMultisetBIT.build`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1194)

```python
build(arr: Sequence[int]) -> None
```

値ごとの個数を表す配列から多重集合を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | arr[i] が要素 i の個数を示す配列。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | `len(arr) != n` の場合、または個数に負の値が含まれる場合。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `RangeMultisetBIT.add`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1216)

```python
add(v: int, count: int = 1) -> int
```

指定した値を多重集合に ``count`` 個追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 追加する値。`count` が正の場合は `[0, n)` の範囲内に限ります。 |
| `count` | `int` | 追加する個数。0 なら `v` が範囲外でも何もしません。 |

**戻り値** — 追加した個数（``count`` と同じ）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``count`` が負の場合。内容は変更されません。 |
| `AssertionError` | count が正で、v が [0, n) の範囲外の場合。 |

**時間計算量** — 値域の大きさを n とすると O(log n)。`count` が 0 なら O(1)。

### `RangeMultisetBIT.discard`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1241)

```python
discard(v: int, count: int = 1) -> int
```

指定した値を最大 ``count`` 個削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 削除する値。 |
| `count` | `int` | 削除する個数の上限。0 なら何もしません。 |

**戻り値** — 実際に削除した個数。指定した値がなければ 0。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``count`` が負の場合。 |

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeMultisetBIT.remove`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1272)

```python
remove(v: int, count: int = 1, validity_check: bool = True) -> None
```

指定した値をちょうど ``count`` 個削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 削除する値。 |
| `count` | `int` | 削除する個数。0 なら何もしません。 |
| `validity_check` | `bool` | `False` を指定する場合は、対象の値が ``count`` 個以上あることを呼び出し側で保証してください。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | `validity_check=True` で、指定した個数に満たない場合。多重集合の内容は変わりません。 |
| `ValueError` | ``count`` が負の場合。 |

**注意点**

``validity_check=False`` を指定すると個数の確認を省略します。指定した個数を削除できることを呼び出し側で保証してください。どちらの設定でも負の個数は指定できません。

**使用例**

```pycon
>>> from cplib.datastructure import RangeMultisetBIT
>>> values = RangeMultisetBIT(8)
>>> _ = values.add(5, 3)
>>> values.discard(5, count=2)
2
>>> values.remove(5, count=2)
Traceback (most recent call last):
    ...
KeyError: 5
>>> values.count(5)
1
>>> values.remove(5, validity_check=False)
>>> values.count(5)
0
```

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeMultisetBIT.pop`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1319)

```python
pop(i: int) -> int
```

i 番目に小さい要素を削除して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 削除する要素の添字 |

**戻り値** — int: 削除した要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | i が [0, len(self)) の範囲外の場合。 |

**時間計算量** — O(log n)

### `RangeMultisetBIT.count`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1340)

```python
count(v: int) -> int
```

多重集合内の要素 v の出現回数を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 個数を調べる値。 |

**戻り値** — int: 登録数。v が [0, n) の範囲外なら 0。

**時間計算量** — O(log n)

### `RangeMultisetBIT.index`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1355)

```python
index(v: int) -> int
```

要素を昇順に並べたとき、``v`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合。 |

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeMultisetBIT.bisect_left`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1378)

```python
bisect_left(v: int) -> int
```

``v`` より厳密に小さい要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。 |

**戻り値** — 重複を個別に数えたソート順での挿入位置。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeMultisetBIT.bisect_right`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1400)

```python
bisect_right(v: int) -> int
```

``v`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。 |

**戻り値** — 重複を個別に数えたソート順での挿入位置。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `RangeMultisetBIT.max`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1422)

```python
max() -> int
```

多重集合内の最大要素を取得します。

**戻り値** — int: 最大要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | コンテナが空の場合。 |

**時間計算量** — O(log n)

### `RangeMultisetBIT.min`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1437)

```python
min() -> int
```

多重集合内の最小要素を取得します。

**戻り値** — int: 最小要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | コンテナが空の場合。 |

**時間計算量** — O(log n)

### `RangeMultisetBIT.median`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1452)

```python
median(upper: bool = False) -> int
```

多重集合の中央値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `upper` | `bool` | True の場合、要素数が偶数なら上側の中央値を返します。False なら下側を返します。 |

**戻り値** — int: 中央値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 多重集合が空の場合。 |

**時間計算量** — O(log n)

### `RangeMultisetBIT.predecessor`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1473)

```python
predecessor(v: int, inclusive: bool = True) -> int | None
```

``v`` 以下の最大の格納値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。存在しない場合や格納範囲外の場合もあります。 |
| `inclusive` | `bool` | False の場合、v より厳密に小さい値を要求します。 |

**戻り値** — 一致する格納値。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索値と順序同値な値をすべて飛ばします。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

**空間計算量** — O(1) の補助記憶領域。

### `RangeMultisetBIT.successor`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1499)

```python
successor(v: int, inclusive: bool = True) -> int | None
```

``v`` 以上の最小の格納値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 検索値。存在しない場合や格納範囲外の場合もあります。 |
| `inclusive` | `bool` | False の場合、v より厳密に大きい値を要求します。 |

**戻り値** — 一致する格納値。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索値と順序同値な値をすべて飛ばします。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

**空間計算量** — O(1) の補助記憶領域。

### `RangeMultisetBIT.__str__`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1129)

```python
__str__() -> str
```

多重集合の文字列表現を返します。

**時間計算量** — m を格納要素数、n を容量として O(m log(n + 1))。

**戻り値** — str: 要素を昇順に並べた文字列表現

### `RangeMultisetBIT.__len__`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1140)

```python
__len__() -> int
```

多重集合内の要素の総数を取得します。

**時間計算量** — O(log n)

**戻り値** — int: 要素の総数（重複を含む）

### `RangeMultisetBIT.__contains__`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1151)

```python
__contains__(v: int) -> bool
```

多重集合内に値 v が存在するかどうかを確認します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 確認する値 |

**戻り値** — bool: v が存在する（個数が 0 より大きい）場合は True。格納範囲外を含め、それ以外は False。

### `RangeMultisetBIT.__getitem__`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1165)

```python
__getitem__(i: int) -> int
```

多重集合内の i 番目に小さい要素を取得します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 取得する要素の添字（0 始まり） |

**戻り値** — int: 重複を個別に数えたときの i 番目に小さい要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | i が [0, len(self)) の範囲外の場合。 |

### `RangeMultisetBIT.__iter__`

[RangeMultisetBIT のメソッド](#rangemultisetbit-メソッド) · [ソース](../fenwicktree.py#L1183)

```python
__iter__() -> Iterator[int]
```

重複を含む全要素を昇順に走査します。

**時間計算量** — m を格納要素数、n を容量として O(m log(n + 1))。

**戻り値** — Iterator[int]: すべての要素に対するイテレータ

## `SortedSetBIT`

[メソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1526) · [Library Checker · ordered_set](../../../test/library_checker/ordered_set.test.py)

Fenwick 木を用いた、比較可能な任意の要素向け順序付き集合。

要素を昇順に保持し、効率的な順序統計量計算をサポートする実装です。整数に限らず、あらゆる比較可能な型で動作します。

```python
SortedSetBIT(variables: list[KeyT])
```

候補値の一覧から順序付き集合を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `variables` | `list[KeyT]` | 集合内に存在し得るすべての可能な値を昇順に並べたリスト |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | variables が < に関して狭義単調増加でない場合。 |

**注意点** — 候補一覧をコピーします。同値性は < のみで判定するため、__eq__ は不要です。

**構築時間** — 入力リストのサイズに対して O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 候補値の種類数（variables の長さ）。 |
| `variables` | 集合内に存在し得るすべての可能な値を昇順に並べたリスト。 |
| `bit` | 候補値が現在集合に含まれているかを管理する Fenwick 木。 |

**時間計算量**

- `add`・`discard` は `O(log n)`。
- `__contains__` は `O(log n)`。
- `__getitem__`（k 番目の要素の取得）は `O(log n)`。
- `index`・`bisect_left` は `O(log n)`。
- `predecessor`・`successor` は `O(log n)`。

**使用例**

```python
from cplib.datastructure import SortedSetBIT

# String set
s = SortedSetBIT(['apple', 'banana', 'cherry', 'date'])
s.add('banana')  # => True
s.add('date')  # => True
print(len(s))  # 2
print(s[0])    # 'banana' (smallest)  => banana
print('cherry' in s)  # False

# Float set
s = SortedSetBIT([1.1, 2.5, 3.7, 4.2, 5.9])
s.add(2.5)  # => True
s.add(4.2)  # => True
print(s.index(4.2))  # Index of 4.2 in the set  => 1
```

**注意点**

すべての候補値を初期化時に指定してください。集合に追加できるのは variables 一覧の値だけです。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

### `SortedSetBIT` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#sortedsetbitbuild) | 各候補値が集合に含まれるかどうかを表す真偽値配列から集合を構築します。 | O(n) |
| [`add`](#sortedsetbitadd) | 要素 v を集合に追加します。 | O(log n) |
| [`discard`](#sortedsetbitdiscard) | 指定した値が存在する場合に削除します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`remove`](#sortedsetbitremove) | 指定された値を削除します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`pop`](#sortedsetbitpop) | i 番目に小さい要素を削除して返します。 | O(log n) |
| [`index`](#sortedsetbitindex) | 要素を昇順に並べたとき、``v`` が最初に現れる位置の添字を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`bisect_left`](#sortedsetbitbisect_left) | ``v`` より厳密に小さい要素の数を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`bisect_right`](#sortedsetbitbisect_right) | ``v`` 以下の要素の数を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`max`](#sortedsetbitmax) | 集合内の最大要素を取得します。 | O(log n) |
| [`min`](#sortedsetbitmin) | 集合内の最小要素を取得します。 | O(log n) |
| [`median`](#sortedsetbitmedian) | 集合の中央値を取得します。 | O(log n) |
| [`predecessor`](#sortedsetbitpredecessor) | ``v`` 以下の最大の格納値を返します。 | O(log n)、ここで n は登録された値の数です。 |
| [`successor`](#sortedsetbitsuccessor) | ``v`` 以上の最小の格納値を返します。 | O(log n)、ここで n は登録された値の数です。 |
| [`__str__`](#sortedsetbit__str__) | 集合の文字列表現を返します。 | m を格納要素数、n を容量として O(m log(n + 1))。 |
| [`__len__`](#sortedsetbit__len__) | 集合内の要素数を取得します。 | O(log n) |
| [`__contains__`](#sortedsetbit__contains__) | 値 v が集合に含まれるか確認します。 | O(log n) |
| [`__getitem__`](#sortedsetbit__getitem__) | 集合内の i 番目に小さい要素を取得します。 | O(log n) |
| [`__iter__`](#sortedsetbit__iter__) | ソート順に要素を走査します。 | m を格納要素数、n を容量として O(m log(n + 1))。 |

### `SortedSetBIT.build`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1617)

```python
build(arr: Sequence[bool]) -> None
```

各候補値が集合に含まれるかどうかを表す真偽値配列から集合を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[bool]` | arr[i] が variables[i] の所属を示す真偽値配列。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | arr の長さが variables のリスト長と異なる場合。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `SortedSetBIT.add`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1704)

```python
add(v: KeyT) -> bool
```

要素 v を集合に追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 追加する要素 |

**戻り値** — bool: 要素を追加した場合 True、すでに存在した場合 False。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | v がソート済み variables に含まれない場合 |

**時間計算量** — O(log n)

### `SortedSetBIT.discard`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1726)

```python
discard(v: KeyT) -> bool
```

指定した値が存在する場合に削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 削除する値。 |

**戻り値** — 削除した場合は True、そうでなければ False。

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedSetBIT.remove`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1750)

```python
remove(v: KeyT) -> None
```

指定された値を削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 削除する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | 値が存在しない場合。 |

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedSetBIT.pop`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1772)

```python
pop(i: int) -> KeyT
```

i 番目に小さい要素を削除して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 削除する要素の添字 |

**戻り値** — KeyT: 削除した要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | i が [0, len(self)) の範囲外の場合。 |

**時間計算量** — O(log n)

### `SortedSetBIT.index`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1794)

```python
index(v: KeyT) -> int
```

要素を昇順に並べたとき、``v`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合。 |

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedSetBIT.bisect_left`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1818)

```python
bisect_left(v: KeyT) -> int
```

``v`` より厳密に小さい要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedSetBIT.bisect_right`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1841)

```python
bisect_right(v: KeyT) -> int
```

``v`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。 |

**戻り値** — ソート順での挿入位置（0 からサイズまで）。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedSetBIT.max`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1864)

```python
max() -> KeyT
```

集合内の最大要素を取得します。

**戻り値** — KeyT: 最大要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | コンテナが空の場合。 |

**時間計算量** — O(log n)

### `SortedSetBIT.min`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1879)

```python
min() -> KeyT
```

集合内の最小要素を取得します。

**戻り値** — KeyT: 最小要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | コンテナが空の場合。 |

**時間計算量** — O(log n)

### `SortedSetBIT.median`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1894)

```python
median(upper: bool = False) -> KeyT
```

集合の中央値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `upper` | `bool` | True の場合、要素数が偶数なら上側の中央値を返します。False なら下側を返します。 |

**戻り値** — KeyT: 中央値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 集合が空の場合。 |

**時間計算量** — O(log n)

### `SortedSetBIT.predecessor`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1915)

```python
predecessor(v: KeyT, inclusive: bool = True) -> KeyT | None
```

``v`` 以下の最大の格納値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。候補に含まれない値や候補の値域外の値も指定できます。 |
| `inclusive` | `bool` | False の場合、v より厳密に小さい値を要求します。 |

**戻り値** — 一致する格納値。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索値と順序同値な値をすべて飛ばします。

**時間計算量** — O(log n)、ここで n は登録された値の数です。

**空間計算量** — O(1) の補助記憶領域。

### `SortedSetBIT.successor`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1941)

```python
successor(v: KeyT, inclusive: bool = True) -> KeyT | None
```

``v`` 以上の最小の格納値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。候補に含まれない値や候補の値域外の値も指定できます。 |
| `inclusive` | `bool` | False の場合、v より厳密に大きい値を要求します。 |

**戻り値** — 一致する格納値。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索値と順序同値な値をすべて飛ばします。

**時間計算量** — O(log n)、ここで n は登録された値の数です。

**空間計算量** — O(1) の補助記憶領域。

### `SortedSetBIT.__str__`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1637)

```python
__str__() -> str
```

集合の文字列表現を返します。

**時間計算量** — m を格納要素数、n を容量として O(m log(n + 1))。

**戻り値** — str: 要素を昇順に並べた文字列表現

### `SortedSetBIT.__len__`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1648)

```python
__len__() -> int
```

集合内の要素数を取得します。

**時間計算量** — O(log n)

**戻り値** — int: 集合の要素数

### `SortedSetBIT.__contains__`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1659)

```python
__contains__(v: KeyT) -> bool
```

値 v が集合に含まれるか確認します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 確認する値 |

**戻り値** — bool: v が集合に含まれる場合は True。格納範囲外も含め、それ以外の場合は False。

### `SortedSetBIT.__getitem__`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1675)

```python
__getitem__(i: int) -> KeyT
```

集合内の i 番目に小さい要素を取得します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 取得する要素の添字（0 始まり） |

**戻り値** — KeyT: i 番目に小さい要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | i が [0, len(self)) の範囲外の場合。 |

### `SortedSetBIT.__iter__`

[SortedSetBIT のメソッド](#sortedsetbit-メソッド) · [ソース](../fenwicktree.py#L1693)

```python
__iter__() -> Iterator[KeyT]
```

ソート順に要素を走査します。

**時間計算量** — m を格納要素数、n を容量として O(m log(n + 1))。

**戻り値** — Iterator[KeyT]: 要素を昇順に走査するイテレータ。

## `SortedMultisetBIT`

[メソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L1968) · [Library Checker · double_ended_priority_queue.fenwick](../../../test/library_checker/double_ended_priority_queue.fenwick.test.py)

Fenwick 木を用いた、比較可能な任意の要素向け順序付き多重集合。

SortedSetBIT と同様ですが、同じ要素を複数個保持することが可能です。要素をソートされた状態で保持し、順序統計量や重複数の計算をサポートします。

```python
SortedMultisetBIT(variables: list[KeyT])
```

候補値のリストから順序付き多重集合を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `variables` | `list[KeyT]` | 多重集合に格納可能な値のソート済みリスト。厳密に増加する順序である必要があります。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | variables が < に関して狭義単調増加でない場合。 |

**注意点** — 候補一覧をコピーします。同値性は < のみで判定するため、__eq__ は不要です。

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `n` | 候補値の種類数（variables の長さ）。 |
| `variables` | 格納可能な値をソートした一覧 |
| `bit` | 各候補値の登録数を管理する Fenwick 木。 |

**時間計算量**

- `add`・`discard` は `O(log n)`。
- `__contains__` は `O(log n)`。
- `__getitem__`（k 番目の要素の取得）は `O(log n)`。
- `count` は `O(log n)`。
- `index`・`bisect_left`・`bisect_right` は `O(log n)`。
- `range_count` は `O(log n)`。

**使用例**

```python
from cplib.datastructure import SortedMultisetBIT

# String multiset
ms = SortedMultisetBIT(['apple', 'banana', 'cherry'])
ms.add('banana')  # => 1
ms.add('banana')  # Add duplicate  => 1
ms.add('apple')  # => 1
print(len(ms))  # 3 (total elements)
print(ms.count('banana'))  # 2 (count of 'banana')
print(ms[1])  # Second element: 'banana'  => banana
print(ms.range_count('apple', 'cherry'))  # Count in range  => 3
```

**注意点**

候補値を初期化時にすべて指定します。SortedSetBIT と異なり、重複要素を扱えます。

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

### `SortedMultisetBIT` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#sortedmultisetbitbuild) | 値ごとの個数を表す配列から多重集合を構築します。 | O(n) |
| [`add`](#sortedmultisetbitadd) | 指定した値を多重集合に ``count`` 個追加します。 | n を登録値の数として O(log n)。count が 0 なら O(1)。 |
| [`discard`](#sortedmultisetbitdiscard) | 指定した値を最大 ``count`` 個削除します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`remove`](#sortedmultisetbitremove) | 指定した値をちょうど ``count`` 個削除します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`pop`](#sortedmultisetbitpop) | i 番目に小さい要素を削除して返します。 | O(log n) |
| [`count`](#sortedmultisetbitcount) | 多重集合内の要素 v の出現回数を取得します。 | O(log n) |
| [`index`](#sortedmultisetbitindex) | 要素を昇順に並べたとき、``v`` が最初に現れる位置の添字を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`bisect_left`](#sortedmultisetbitbisect_left) | ``v`` より厳密に小さい要素の数を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`bisect_right`](#sortedmultisetbitbisect_right) | ``v`` 以下の要素の数を返します。 | O(log n)、ここで n は設定された容量を表します。 |
| [`max`](#sortedmultisetbitmax) | 多重集合内の最大要素を取得します。 | O(log n) |
| [`min`](#sortedmultisetbitmin) | 多重集合内の最小要素を取得します。 | O(log n) |
| [`median`](#sortedmultisetbitmedian) | 多重集合の中央値を取得します。 | O(log n) |
| [`predecessor`](#sortedmultisetbitpredecessor) | ``v`` 以下の最大の格納値を返します。 | O(log n)、ここで n は登録された値の数です。 |
| [`successor`](#sortedmultisetbitsuccessor) | ``v`` 以上の最小の格納値を返します。 | O(log n)、ここで n は登録された値の数です。 |
| [`range_count`](#sortedmultisetbitrange_count) | 値が [l, r) に入る要素の個数を数えます。 | O(log n) |
| [`__str__`](#sortedmultisetbit__str__) | 多重集合の文字列表現を返します。 | m を格納要素数、n を容量として O(m log(n + 1))。 |
| [`__len__`](#sortedmultisetbit__len__) | 多重集合内の要素の総数を取得します。 | O(log n) |
| [`__contains__`](#sortedmultisetbit__contains__) | 多重集合内に値 v が存在するかどうかを確認します。 | O(log n) |
| [`__getitem__`](#sortedmultisetbit__getitem__) | 多重集合内の i 番目に小さい要素を取得します。 | O(log n) |
| [`__iter__`](#sortedmultisetbit__iter__) | 重複を含む全要素を昇順に走査します。 | m を格納要素数、n を容量として O(m log(n + 1))。 |

### `SortedMultisetBIT.build`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2056)

```python
build(arr: Sequence[int]) -> None
```

値ごとの個数を表す配列から多重集合を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | arr[i] は variables[i] の個数を表します。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 長さが variables の一覧と異なる、またはいずれかの個数が負の場合。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `SortedMultisetBIT.add`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2145)

```python
add(v: KeyT, count: int = 1) -> int
```

指定した値を多重集合に ``count`` 個追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 追加する値。count が正の場合は構築時に登録した候補値に限ります。 |
| `count` | `int` | 追加する個数。0 なら `v` が未登録でも何もしません。 |

**戻り値** — 追加した個数（``count`` と同じ）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``count`` が負の場合。内容は変更されません。 |
| `KeyError` | count が正で、v が昇順の候補値一覧にない場合。 |

**時間計算量** — n を登録値の数として O(log n)。count が 0 なら O(1)。

### `SortedMultisetBIT.discard`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2172)

```python
discard(v: KeyT, count: int = 1) -> int
```

指定した値を最大 ``count`` 個削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 削除する値。 |
| `count` | `int` | 削除する個数の上限。0 なら何もしません。 |

**戻り値** — 実際に削除した個数。指定した値がなければ 0。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``count`` が負の場合。 |

**注意点** — 格納範囲外の値や未登録の候補値は存在しないものとして扱います。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedMultisetBIT.remove`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2204)

```python
remove(v: KeyT, count: int = 1, validity_check: bool = True) -> None
```

指定した値をちょうど ``count`` 個削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 削除する値。 |
| `count` | `int` | 削除する個数。0 なら何もしません。 |
| `validity_check` | `bool` | `False` を指定する場合は、対象の値が ``count`` 個以上あることを呼び出し側で保証してください。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `KeyError` | `validity_check=True` で、指定した個数に満たない場合。多重集合の内容は変わりません。 |
| `ValueError` | ``count`` が負の場合。 |

**注意点**

``validity_check=False`` を指定すると個数の確認を省略します。指定した個数を削除できることを呼び出し側で保証してください。どちらの設定でも負の個数は指定できません。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedMultisetBIT.pop`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2237)

```python
pop(i: int) -> KeyT
```

i 番目に小さい要素を削除して返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 削除する要素の添字 |

**戻り値** — KeyT: 削除した要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | i が [0, len(self)) の範囲外の場合。 |

**時間計算量** — O(log n)

### `SortedMultisetBIT.count`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2259)

```python
count(v: KeyT) -> int
```

多重集合内の要素 v の出現回数を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 個数を調べる値。 |

**戻り値** — int: 多重集合内での v の出現回数

**時間計算量** — O(log n)

### `SortedMultisetBIT.index`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2276)

```python
index(v: KeyT) -> int
```

要素を昇順に並べたとき、``v`` が最初に現れる位置の添字を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。 |

**戻り値** — 最初に出現する位置の添字（0 始まり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が存在しない場合。 |

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedMultisetBIT.bisect_left`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2300)

```python
bisect_left(v: KeyT) -> int
```

``v`` より厳密に小さい要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。 |

**戻り値** — 重複を個別に数えたソート順での挿入位置。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedMultisetBIT.bisect_right`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2323)

```python
bisect_right(v: KeyT) -> int
```

``v`` 以下の要素の数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。 |

**戻り値** — 重複を個別に数えたソート順での挿入位置。

**注意点**

検索値には未登録の値や格納範囲外の値も指定できます。すべての格納値より小さければ 0、大きければ要素数を返します。

**空間計算量** — O(1) の補助記憶領域。

**時間計算量** — O(log n)、ここで n は設定された容量を表します。

### `SortedMultisetBIT.max`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2346)

```python
max() -> KeyT
```

多重集合内の最大要素を取得します。

**戻り値** — KeyT: 最大要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | コンテナが空の場合。 |

**時間計算量** — O(log n)

### `SortedMultisetBIT.min`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2361)

```python
min() -> KeyT
```

多重集合内の最小要素を取得します。

**戻り値** — KeyT: 最小要素

| 例外 | 説明 |
| --- | --- |
| `IndexError` | コンテナが空の場合。 |

**時間計算量** — O(log n)

### `SortedMultisetBIT.median`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2376)

```python
median(upper: bool = False) -> KeyT
```

多重集合の中央値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `upper` | `bool` | True の場合、要素数が偶数なら上側の中央値を返します。False なら下側を返します。 |

**戻り値** — KeyT: 中央値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 多重集合が空の場合。 |

**時間計算量** — O(log n)

### `SortedMultisetBIT.predecessor`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2397)

```python
predecessor(v: KeyT, inclusive: bool = True) -> KeyT | None
```

``v`` 以下の最大の格納値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。候補に含まれない値や候補の値域外の値も指定できます。 |
| `inclusive` | `bool` | False の場合、v より厳密に小さい値を要求します。 |

**戻り値** — 一致する格納値。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索値と順序同値な値をすべて飛ばします。

**時間計算量** — O(log n)、ここで n は登録された値の数です。

**空間計算量** — O(1) の補助記憶領域。

### `SortedMultisetBIT.successor`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2423)

```python
successor(v: KeyT, inclusive: bool = True) -> KeyT | None
```

``v`` 以上の最小の格納値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 検索値。候補に含まれない値や候補の値域外の値も指定できます。 |
| `inclusive` | `bool` | False の場合、v より厳密に大きい値を要求します。 |

**戻り値** — 一致する格納値。なければ None。

**注意点**

順序判定には < だけを使います。inclusive=False の場合、検索値と順序同値な値をすべて飛ばします。

**時間計算量** — O(log n)、ここで n は登録された値の数です。

**空間計算量** — O(1) の補助記憶領域。

### `SortedMultisetBIT.range_count`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2449)

```python
range_count(l: KeyT, r: KeyT) -> int
```

値が [l, r) に入る要素の個数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `KeyT` | 左境界（含む） |
| `r` | `KeyT` | 右端（含まない）。 |

**戻り値** — int: 範囲 [l, r) 内の要素数

| 例外 | 説明 |
| --- | --- |
| `KeyError` | l または r がソート済み variables に含まれない場合。 |

**時間計算量** — O(log n)

### `SortedMultisetBIT.__str__`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2078)

```python
__str__() -> str
```

多重集合の文字列表現を返します。

**時間計算量** — m を格納要素数、n を容量として O(m log(n + 1))。

**戻り値** — str: 要素を昇順に並べた文字列表現

### `SortedMultisetBIT.__len__`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2089)

```python
__len__() -> int
```

多重集合内の要素の総数を取得します。

**時間計算量** — O(log n)

**戻り値** — int: 要素の総数（重複を含む）

### `SortedMultisetBIT.__contains__`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2100)

```python
__contains__(v: KeyT) -> bool
```

多重集合内に値 v が存在するかどうかを確認します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `KeyT` | 確認する値 |

**戻り値** — bool: v が存在する（個数が 0 より大きい）場合は True。格納範囲外を含め、それ以外は False。

### `SortedMultisetBIT.__getitem__`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2116)

```python
__getitem__(i: int) -> KeyT
```

多重集合内の i 番目に小さい要素を取得します。

**時間計算量** — O(log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 取得する要素の添字（0 始まり） |

**戻り値** — KeyT: 重複を個別に数えたときの i 番目に小さい要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | i が [0, len(self)) の範囲外の場合。 |

### `SortedMultisetBIT.__iter__`

[SortedMultisetBIT のメソッド](#sortedmultisetbit-メソッド) · [ソース](../fenwicktree.py#L2134)

```python
__iter__() -> Iterator[KeyT]
```

重複を含む全要素を昇順に走査します。

**時間計算量** — m を格納要素数、n を容量として O(m log(n + 1))。

**戻り値** — Iterator[KeyT]: すべての要素を順に取得するイテレータ
