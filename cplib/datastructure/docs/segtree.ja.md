<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.segtree

[English](segtree.md)

[パッケージガイド](../README.ja.md) · [ソース](../segtree.py)

[`SegmentTree`](#segmenttree) · [`RangeMinPointSet`](#rangeminpointset) · [`RangeLinearAddRangeMin`](#rangelinearaddrangemin) · [`SegmentTreeBeats`](#segmenttreebeats) · [`SegmentTree2D`](#segmenttree2d) · [`DualSegmentTree`](#dualsegmenttree) · [`LazySegmentTree`](#lazysegmenttree) · [`RangeAffineRangeSum`](#rangeaffinerangesum) · [`MergeSortTree`](#mergesorttree)

## `SegmentTree`

[メソッド](#segmenttree-メソッド) · [ソース](../segtree.py#L12) · [AOJ · DSL_2_A](../../../test/aoj/DSL_2_A.test.py) · [Library Checker · majority_voting](../../../test/library_checker/majority_voting.test.py) · [Library Checker · point_set_range_composite](../../../test/library_checker/point_set_range_composite.test.py) · [Library Checker · staticrmq](../../../test/library_checker/staticrmq.test.py)

点更新と順序付き区間積に対応するセグメント木。

op は両側単位元 e を持つ結合演算である必要がありますが、可換である必要はありません。コールバックは入力を変更してはいけません。計算量は O(1) のコールバックと固定サイズの値を前提とします。初期状態では n 個の要素はすべて e です。

```python
SegmentTree(n: int, op: Callable[[ValueT, ValueT], ValueT], e: ValueT)
```

n 個の要素を持つセグメント木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | セグメント木内の要素数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 要素を結合する二項演算。結合的で、計算量は O(1) と仮定します。 |
| `e` | `ValueT` | 二項演算 `op` の単位元。 |

**構築時間** — 処理対象入力データまたは保存データのサイズに対して O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 容量が負の場合。 |

**空間計算量** — O(n + 1).

**使用例**

```python
from cplib.datastructure import SegmentTree

from operator import add
tree = SegmentTree(4, add, 0)
tree.build([2, 1, 4, 3])
tree.prod(1, 3)  # => 5
tree.set(2, 6)
tree.all_prod(), tree.max_right(0, lambda total: total <= 7)  # => (12, 2)
```

### `SegmentTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#segmenttreebuild) | 要素列からセグメント木を構築します。 | O(n) |
| [`set`](#segmenttreeset) | 位置 `p` の要素を `x` に設定します。 | O(log n) |
| [`get`](#segmenttreeget) | 位置 `p` にある要素を取得します。 | O(1) |
| [`prod`](#segmenttreeprod) | 区間 [l, r) に二項演算を適用した結果を返します。 | O(log n) |
| [`all_prod`](#segmenttreeall_prod) | セグメント全体に二項演算を適用した結果を求めます。 | O(1) |
| [`max_right`](#segmenttreemax_right) | `f(op(a[l], a[l+1], ..., a[r-1]))` が True となる最大の `r` を求めます。 | O(log n) |
| [`min_left`](#segmenttreemin_left) | `f(op(a[l], a[l+1], ..., a[r-1]))` が True となる最小の `l` を求めます。 | O(log n) |

### `SegmentTree.build`

[SegmentTree のメソッド](#segmenttree-メソッド) · [ソース](../segtree.py#L62)

```python
build(arr: Sequence[ValueT]) -> None
```

要素列からセグメント木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | 最大 n 個の要素。残りの位置は e に戻します。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``len(arr) <= n`` を満たさない場合。 |

**時間計算量** — O(n)

**戻り値** — なし。

### `SegmentTree.set`

[SegmentTree のメソッド](#segmenttree-メソッド) · [ソース](../segtree.py#L84)

```python
set(p: int, x: ValueT) -> None
```

位置 `p` の要素を `x` に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 設定する要素の添字。 |
| `x` | `ValueT` | 要素の新しい値。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` が偽の場合。 |

**時間計算量** — O(log n)

**戻り値** — なし。

### `SegmentTree.get`

[SegmentTree のメソッド](#segmenttree-メソッド) · [ソース](../segtree.py#L106)

```python
get(p: int) -> ValueT
```

位置 `p` にある要素を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 取得する要素の添字。 |

**戻り値** — ValueT: 位置 `p` の要素の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` が偽の場合。 |

**時間計算量** — O(1)

### `SegmentTree.prod`

[SegmentTree のメソッド](#segmenttree-メソッド) · [ソース](../segtree.py#L125)

```python
prod(l: int, r: int) -> ValueT
```

区間 [l, r) に二項演算を適用した結果を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端点（含む）。 |
| `r` | `int` | 右端点（含まない）。 |

**戻り値** — ValueT: 区間内で二項演算した結果。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量** — O(log n)

### `SegmentTree.all_prod`

[SegmentTree のメソッド](#segmenttree-メソッド) · [ソース](../segtree.py#L157)

```python
all_prod() -> ValueT
```

セグメント全体に二項演算を適用した結果を求めます。

**戻り値** — ValueT: 区間内で二項演算した結果。

**時間計算量** — O(1)

### `SegmentTree.max_right`

[SegmentTree のメソッド](#segmenttree-メソッド) · [ソース](../segtree.py#L169)

```python
max_right(l: int, f: Callable[[ValueT], bool]) -> int
```

`f(op(a[l], a[l+1], ..., a[r-1]))` が True となる最大の `r` を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端点（含む）。 |
| `f` | `Callable[[ValueT], bool]` | 条件を判定する述語。 |

**戻り値** — int: 最大の ``r``。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= n`` が成り立たない場合、または ``f(e)`` が False の場合。 |

**時間計算量** — O(log n)

**注意点**

述語は同じ値に常に同じ結果を返し、e を与えると True を返す必要があります。区間を広げる途中で False になったら、さらに広げても False でなければなりません。

### `SegmentTree.min_left`

[SegmentTree のメソッド](#segmenttree-メソッド) · [ソース](../segtree.py#L210)

```python
min_left(r: int, f: Callable[[ValueT], bool]) -> int
```

`f(op(a[l], a[l+1], ..., a[r-1]))` が True となる最小の `l` を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `r` | `int` | 右端点（含まない）。 |
| `f` | `Callable[[ValueT], bool]` | 条件を判定する述語。 |

**戻り値** — int: 最小の ``l``。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= r <= n`` が成り立たない場合、または ``f(e)`` が False の場合。 |

**時間計算量** — O(log n)

**注意点**

述語は同じ値に常に同じ結果を返し、e を与えると True を返す必要があります。区間を広げる途中で False になったら、さらに広げても False でなければなりません。

## `RangeMinPointSet`

[メソッド](#rangeminpointset-メソッド) · [ソース](../segtree.py#L252)

点更新と区間最小値に特化したセグメント木。

```python
RangeMinPointSet(n: int, inf: int = 1 << 30)
```

n 個の要素を持つ範囲最小値クエリ（RMQ）用セグメント木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | セグメント木内の要素数。 |
| `inf` | `int` | 最小値演算時に正の無限大として扱われる値。既定値は 1 << 30 です。 |

**構築時間** — O(n)

**空間計算量** — O(n + 1)。操作コストについては、継承されたメソッドを参照してください。

**使用例**

```python
from cplib.datastructure import RangeMinPointSet

tree = RangeMinPointSet(3)
tree.build([4, 1, 7])
tree.set(1, 5)
tree.prod(0, 2)  # => 4
```

### `RangeMinPointSet` メソッド

[`SegmentTree`](#segmenttree) のメソッドを継承します。

## `RangeLinearAddRangeMin`

[メソッド](#rangelinearaddrangemin-メソッド) · [ソース](../segtree.py#L286) · [Library Checker · range_linear_add_range_min](../../../test/library_checker/range_linear_add_range_min.test.py)

平方分割による区間一次式加算・区間最小値クエリ。

この構造は整数列 ``a`` を保持し、次の操作をサポートします：

- ``range_linear_add(l, r, b, c)``: ``[l, r)`` の各 ``a[i]`` に ``b * i + c`` を加算します。
- ``range_min(l, r)``: ``min(a[l:r])`` を返します。

各ブロックについて、遅延させる一次関数と、ブロック内の添字に対応する ``base[i] + slope * i`` の下側包絡線を保持します。現在のブロック最小値をキャッシュするため、更新後はブロック 1 個全体の最小値を定数時間で取得できます。

```python
RangeLinearAddRangeMin(values: Sequence[int], block_size: int | None = None)
```

初期値からデータ構造を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | 初期列。 |
| `block_size` | `int \| None` | 平方分割のブロックサイズ（省略可）。省略時は ``N, Q <= 10^5`` 向けに調整した値を使います。 |

**構築時間** — ``O(n)``

| 例外 | 説明 |
| --- | --- |
| `ValueError` | block_size が指定されており、かつ正の値でない場合。 |

**空間計算量** — ``O(n)``

**使用例**

```python
from cplib.datastructure import RangeLinearAddRangeMin

tree = RangeLinearAddRangeMin([5, 3, 7])
tree.range_linear_add(1, 3, b=2, c=-1)  # Add 2*i - 1.
tree.get(2), tree.range_min(0, 3)  # => (10, 4)
```

### `RangeLinearAddRangeMin` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`range_linear_add`](#rangelinearaddrangeminrange_linear_add) | i が ``[l, r)`` にある各 ``a[i]`` に ``b * i + c`` を加えます。 | ブロックサイズを B として最悪 O(B + n / B)。 |
| [`range_min`](#rangelinearaddrangeminrange_min) | ``a[l:r]`` の最小値を返します。 | ブロックサイズを B として最悪 ``O(B + (n / B) * log(B + 1))``。 |
| [`get`](#rangelinearaddrangeminget) | ``a[p]`` を返します。 | ``O(1)`` |

### `RangeLinearAddRangeMin.range_linear_add`

[RangeLinearAddRangeMin のメソッド](#rangelinearaddrangemin-メソッド) · [ソース](../segtree.py#L407)

```python
range_linear_add(l: int, r: int, b: int, c: int) -> None
```

i が ``[l, r)`` にある各 ``a[i]`` に ``b * i + c`` を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |
| `b` | `int` | 線形係数。 |
| `c` | `int` | 定数項。 |

**時間計算量** — ブロックサイズを B として最悪 O(B + n / B)。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 位置または区間が範囲外の場合。 |

**戻り値** — なし。

### `RangeLinearAddRangeMin.range_min`

[RangeLinearAddRangeMin のメソッド](#rangelinearaddrangemin-メソッド) · [ソース](../segtree.py#L449)

```python
range_min(l: int, r: int) -> int
```

``a[l:r]`` の最小値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |

**時間計算量** — ブロックサイズを B として最悪 ``O(B + (n / B) * log(B + 1))``。

**戻り値**

空区間では最小値は self.inf（2**80）。非空区間の値は self.inf に制限されません。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 位置または区間が範囲外の場合。 |

### `RangeLinearAddRangeMin.get`

[RangeLinearAddRangeMin のメソッド](#rangelinearaddrangemin-メソッド) · [ソース](../segtree.py#L498)

```python
get(p: int) -> int
```

``a[p]`` を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 添字。 |

**時間計算量** — ``O(1)``

**戻り値** — 点 p における現在の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 位置または区間が範囲外の場合。 |

## `SegmentTreeBeats`

[メソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L518) · [AOJ · DSL_2_F](../../../test/aoj/DSL_2_F.test.py) · [AOJ · DSL_2_G](../../../test/aoj/DSL_2_G.test.py) · [Library Checker · range_chmin_chmax_add_range_sum](../../../test/library_checker/range_chmin_chmax_add_range_sum.test.py)

``chmin/chmax/add/update`` と区間統計に対応する Segment Tree Beats。

初期配列は n 個のゼロです。build で省略した要素も 0 に戻します。整数の大きさに上限はありません。互換性のため空の min/max クエリはそれぞれ pinf/ninf を返しますが、実値を制限するものではありません。第 2 極値がない場合と保留中の代入は内部で None を使います。

整数配列に対する古典的な Segment Tree Beats 実装で、次に対応します：

- 区間 ``chmin``
- 区間 ``chmax``
- 区間 ``add``
- 区間代入。
- 区間 ``min`` / ``max`` / ``sum``

この実装は意図的に特化しており、過度な抽象化を避けています。Segment Tree Beats は最大値・第 2 最大値・最小値・第 2 最小値と各個数の連動する不変条件に依存します。汎用コールバックにすると、前提条件が分かりにくくなり、定数倍も悪化しがちです。

```python
SegmentTreeBeats(n: int)
```

n 個の要素を持つ Segment Tree Beats を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | セグメント木内の要素数。 |

**構築時間** — 処理対象入力データまたは保存データのサイズに対して O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 容量が負の場合。 |

| 属性 | 説明 |
| --- | --- |
| `n` | セグメント木内の要素数。 |
| `log` | 木の階層数。 |
| `size` | 内部配列のサイズ（2 の累乗）。 |
| `hi` | 区間の最大値。 |
| `lo` | 区間の最小値。 |
| `hi2` | 最大値より小さい値のうち最大のもの。すべての値が等しい場合は None。 |
| `lo2` | 最小値より大きい値のうち最小のもの。すべての値が等しい場合は None。 |
| `nhi` | 区間内の最大値の個数。 |
| `nlo` | 区間内の最小値の個数。 |
| `sum` | 区間内の値の合計。 |
| `added` | 区間加算に使う遅延更新値。 |
| `updated` | 保留中の代入値。代入が保留されていない場合は None。 |
| `lt` | 区間の左端点。 |
| `rt` | 区間の右端点。 |

**時間計算量**

- 構築に ``O(n)``。
- ``build``: ``O(n)``
- ``range_chmax`` / ``range_chmin``: 償却 ``O(log^2 n)``、最悪 ``O(n)``。
- ``range_add`` / ``range_set``: ``O(log n)``
- ``range_max`` / ``range_min`` / ``range_sum`` / ``get`` / ``set``: ``O(log n)``
- ``all_max`` / ``all_min`` / ``all_sum``: ``O(1)``

**空間計算量** — O(n + 1)。整数演算は O(1) とします。

**使用例**

```python
from cplib.datastructure import SegmentTreeBeats

tree = SegmentTreeBeats(4)
tree.build([1, 7, 4, 9])
tree.range_chmin(1, 4, 5)
tree.range_chmax(0, 2, 3)
tree.all_min(), tree.all_max(), tree.range_sum(0, 4)  # => (3, 5, 17)
```

### `SegmentTreeBeats` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#segmenttreebeatsbuild) | 初期配列から木を構築します。 | 処理対象入力データまたは保存データのサイズに対して O(n) |
| [`range_chmax`](#segmenttreebeatsrange_chmax) | ``a_i = max(a_i, x)`` を ``[l, r)`` に対して適用します。 | 償却 O(log^2 n)。単一更新の最悪計算量は O(n)。 |
| [`range_chmin`](#segmenttreebeatsrange_chmin) | 区間 ``[l, r)`` に ``a_i = min(a_i, x)`` を適用します。 | 償却 O(log^2 n)。単一更新の最悪計算量は O(n)。 |
| [`range_add`](#segmenttreebeatsrange_add) | ``[l, r)`` に ``x`` を加算します。 | O(log n) |
| [`range_set`](#segmenttreebeatsrange_set) | 区間 ``[l, r)`` の各要素に ``x`` を代入します。 | O(log n) |
| [`range_max`](#segmenttreebeatsrange_max) | ``[l, r)`` の範囲内で最大値を返します。 | O(log n) |
| [`all_max`](#segmenttreebeatsall_max) | 配列全体の最大値を返します。 | O(1) |
| [`range_min`](#segmenttreebeatsrange_min) | ``[l, r)`` の範囲内で最小値を返します。 | O(log n) |
| [`all_min`](#segmenttreebeatsall_min) | 配列全体の最小値を返します。 | O(1) |
| [`range_sum`](#segmenttreebeatsrange_sum) | ``[l, r)`` の合計を返します。 | O(log n) |
| [`all_sum`](#segmenttreebeatsall_sum) | 配列全体の合計を返します。 | O(1) |
| [`get`](#segmenttreebeatsget) | 添字 ``p`` の位置にある値を返します。 | O(log n) |
| [`set`](#segmenttreebeatsset) | 添字 ``p`` の値を ``x`` に設定します。 | O(log n) |

### `SegmentTreeBeats.build`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L611)

```python
build(arr: Sequence[int]) -> None
```

初期配列から木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 最大 n 個の値を指定可能です。未指定の位置は 0 にリセットされ、保留中の更新はすべてクリアされます。 |

**時間計算量** — 処理対象入力データまたは保存データのサイズに対して O(n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | len(arr) > n の場合。 |

**戻り値** — なし。

### `SegmentTreeBeats.range_chmax`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L763)

```python
range_chmax(l: int, r: int, x: int) -> None
```

``a_i = max(a_i, x)`` を ``[l, r)`` に対して適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |
| `x` | `int` | この演算で使用される整数値。 |

**時間計算量** — 償却 O(log^2 n)。単一更新の最悪計算量は O(n)。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合。 |

**戻り値** — なし。

### `SegmentTreeBeats.range_chmin`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L798)

```python
range_chmin(l: int, r: int, x: int) -> None
```

区間 ``[l, r)`` に ``a_i = min(a_i, x)`` を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |
| `x` | `int` | この演算で使用される整数値。 |

**時間計算量** — 償却 O(log^2 n)。単一更新の最悪計算量は O(n)。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合。 |

**戻り値** — なし。

### `SegmentTreeBeats.range_add`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L833)

```python
range_add(l: int, r: int, x: int) -> None
```

``[l, r)`` に ``x`` を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |
| `x` | `int` | この演算で使用される整数値。 |

**時間計算量** — O(log n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合。 |

**戻り値** — なし。

### `SegmentTreeBeats.range_set`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L867)

```python
range_set(l: int, r: int, x: int) -> None
```

区間 ``[l, r)`` の各要素に ``x`` を代入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |
| `x` | `int` | この演算で使用される整数値。 |

**時間計算量** — O(log n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合。 |

**戻り値** — なし。

### `SegmentTreeBeats.range_max`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L901)

```python
range_max(l: int, r: int) -> int
```

``[l, r)`` の範囲内で最大値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |

**時間計算量** — O(log n)

**戻り値** — 最大値。区間が空の場合は ninf。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合。 |

### `SegmentTreeBeats.all_max`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L934)

```python
all_max() -> int
```

配列全体の最大値を返します。

**時間計算量** — O(1)

**戻り値** — 最大値、または n == 0 の場合は ninf。

### `SegmentTreeBeats.range_min`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L945)

```python
range_min(l: int, r: int) -> int
```

``[l, r)`` の範囲内で最小値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |

**時間計算量** — O(log n)

**戻り値** — 最小値。区間が空の場合は pinf。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合。 |

### `SegmentTreeBeats.all_min`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L978)

```python
all_min() -> int
```

配列全体の最小値を返します。

**時間計算量** — O(1)

**戻り値** — 最小値、または n == 0 の場合は pinf。

### `SegmentTreeBeats.range_sum`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L989)

```python
range_sum(l: int, r: int) -> int
```

``[l, r)`` の合計を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |

**時間計算量** — O(log n)

**戻り値** — 区間の合計。空区間では 0。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合。 |

### `SegmentTreeBeats.all_sum`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L1020)

```python
all_sum() -> int
```

配列全体の合計を返します。

**時間計算量** — O(1)

**戻り値** — すべての値の合計。n == 0 の場合は 0 となります。

### `SegmentTreeBeats.get`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L1031)

```python
get(p: int) -> int
```

添字 ``p`` の位置にある値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 基本列内の添字位置。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` が偽の場合。 |

**時間計算量** — O(log n)

**戻り値** — p における値。

### `SegmentTreeBeats.set`

[SegmentTreeBeats のメソッド](#segmenttreebeats-メソッド) · [ソース](../segtree.py#L1057)

```python
set(p: int, x: int) -> None
```

添字 ``p`` の値を ``x`` に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 基本列内の添字位置。 |
| `x` | `int` | この演算で使用される整数値。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` が偽の場合。 |

**時間計算量** — O(log n)

**戻り値** — なし。

## `SegmentTree2D`

[メソッド](#segmenttree2d-メソッド) · [ソース](../segtree.py#L1077)

点更新と矩形積計算に対応した高密度 2 次元セグメント木。

op は単位元 e を持つ結合的かつ可換な演算でなければなりません。2 つの次元は独立に集約するため、非可換演算には対応しません。コールバックは入力を変更してはなりません。すべてのセルの初期値は e です。計算量は O(1) のコールバックと固定サイズの値を前提とし、空または要素 1 個の次元でも対数は少なくとも 1 とみなします。

```python
SegmentTree2D(n: int, m: int, op: Callable[[ValueT, ValueT], ValueT], e: ValueT)
```

n 行 m 列の 2 次元セグメント木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 行数。 |
| `m` | `int` | 列数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | セルに対する結合的かつ可換な演算。 |
| `e` | `ValueT` | op の両側単位元。 |

**構築時間** — 処理対象の入力データサイズまたは保存データサイズに対する O(nm)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 容量が負の場合。 |

**空間計算量** — O((n + 1) * (m + 1)).

**使用例**

```python
from cplib.datastructure import SegmentTree2D

from operator import add
tree = SegmentTree2D(2, 3, add, 0)
tree.build([[1, 2, 3], [4, 5, 6]])
tree.prod(0, 2, 1, 3)  # Both rows, last two columns.  => 16
```

### `SegmentTree2D` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#segmenttree2dbuild) | 要素の行列から 2 次元セグメント木を構築します。 | O(n * m) |
| [`set`](#segmenttree2dset) | 位置 ``(p, q)`` の要素を ``x`` に設定します。 | O(log n log m) |
| [`get`](#segmenttree2dget) | 位置 `(p, q)` にある要素を取得します。 | O(1) |
| [`prod`](#segmenttree2dprod) | 部分行列 [(l, u), (r, d)) に二項演算を適用した結果を返します。 | O(log n * log m) |
| [`prod_single_row`](#segmenttree2dprod_single_row) | 部分行 [u, d) に対して二項演算を適用した結果を計算します。 | O(log m) |
| [`all_prod`](#segmenttree2dall_prod) | 行列全体に二項演算を適用した結果を求めます。 | O(1) |

### `SegmentTree2D.build`

[SegmentTree2D のメソッド](#segmenttree2d-メソッド) · [ソース](../segtree.py#L1129)

```python
build(arr: Sequence[Sequence[ValueT]]) -> None
```

要素の行列から 2 次元セグメント木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[Sequence[ValueT]]` | 初期要素。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``len(arr) == n`` または ``all((len(row) == m for row in arr))`` のいずれかが偽の場合。 |

**時間計算量** — O(n * m)

**戻り値** — なし。

### `SegmentTree2D.set`

[SegmentTree2D のメソッド](#segmenttree2d-メソッド) · [ソース](../segtree.py#L1156)

```python
set(p: int, q: int, x: ValueT) -> None
```

位置 ``(p, q)`` の要素を ``x`` に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 行の添字。 |
| `q` | `int` | 列の添字。 |
| `x` | `ValueT` | 要素の新しい値。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` または ``0 <= q < m`` を満たさない場合。 |

**時間計算量** — O(log n log m)

**戻り値** — なし。

### `SegmentTree2D.get`

[SegmentTree2D のメソッド](#segmenttree2d-メソッド) · [ソース](../segtree.py#L1187)

```python
get(p: int, q: int) -> ValueT
```

位置 `(p, q)` にある要素を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 行の添字。 |
| `q` | `int` | 列の添字。 |

**戻り値** — ValueT: 位置 `(p, q)` の要素の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` または ``0 <= q < m`` を満たさない場合。 |

**時間計算量** — O(1)

### `SegmentTree2D.prod`

[SegmentTree2D のメソッド](#segmenttree2d-メソッド) · [ソース](../segtree.py#L1207)

```python
prod(l: int, r: int, u: int, d: int) -> ValueT
```

部分行列 [(l, u), (r, d)) に二項演算を適用した結果を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 行の添字の下限（含む）。 |
| `r` | `int` | 行の添字の上限（含まない）。 |
| `u` | `int` | 列の添字の下限（含む）。 |
| `d` | `int` | 列の添字の上限（含まない）。 |

**戻り値** — ValueT: 部分行列に二項演算を適用した結果。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` または ``0 <= u <= d <= m`` を満たさない場合。 |

**時間計算量** — O(log n * log m)

### `SegmentTree2D.prod_single_row`

[SegmentTree2D のメソッド](#segmenttree2d-メソッド) · [ソース](../segtree.py#L1255)

```python
prod_single_row(p: int, u: int, d: int) -> ValueT
```

部分行 [u, d) に対して二項演算を適用した結果を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 元の行列における 0 始まりの行添字。 |
| `u` | `int` | 列の添字の下限（含む）。 |
| `d` | `int` | 列の添字の上限（含まない）。 |

**戻り値** — ValueT: 部分行に二項演算を適用した結果。

**時間計算量** — O(log m)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | p または [u, d) が範囲外の場合。 |

### `SegmentTree2D.all_prod`

[SegmentTree2D のメソッド](#segmenttree2d-メソッド) · [ソース](../segtree.py#L1289)

```python
all_prod() -> ValueT
```

行列全体に二項演算を適用した結果を求めます。

**戻り値** — ValueT: 行列全体に二項演算を適用した結果。

**時間計算量** — O(1)

## `DualSegmentTree`

[メソッド](#dualsegmenttree-メソッド) · [ソース](../segtree.py#L1301) · [AOJ · DSL_2_D](../../../test/aoj/DSL_2_D.test.py)

区間更新・一点クエリに対応する双対セグメント木。

更新 f は対象の各値 x を op(f, x) に置き換えます。op は単位元 id を持つ結合的な演算で、op(f, g) は g、f の順に適用します。初期値はすべて id です。commutative=True では区間更新前の伝播を省略できるため、呼び出し側で可換性を保証してください。コールバックは入力を変更してはいけません。計算量はコールバックが O(1) で値のサイズが固定であると仮定しています。

```python
DualSegmentTree(
    n: int,
    op: Callable[[ValueT, ValueT], ValueT],
    id: ValueT,
    commutative: bool = False,
)
```

`n` 個の要素を持つ双対セグメント木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | セグメント木内の要素数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 要素を結合する二項演算。 |
| `id` | `ValueT` | 二項演算 `op` の単位元。 |
| `commutative` | `bool` | 演算が可換かどうか。既定値は False。True なら区間更新前の伝播を省略します（呼び出し側が可換性を保証してください）。 |

**構築時間** — 初期化: O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 容量が負の場合。 |

**空間計算量** — O(n + 1).

**使用例**

```python
from cplib.datastructure import DualSegmentTree

from operator import add
tree = DualSegmentTree(4, add, 0, commutative=True)
tree.range_apply(0, 3, 5)
tree.range_apply(2, 4, 1)
tree.get_all()  # => [5, 5, 6, 1]
```

### `DualSegmentTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#dualsegmenttreebuild) | 要素列からセグメント木を構築します。 | O(n) |
| [`get`](#dualsegmenttreeget) | 位置 `p` にある要素を取得します。 | O(log n) |
| [`range_apply`](#dualsegmenttreerange_apply) | 区間 [l, r) の各要素に対し、左から更新 `f` を op で合成します。 | O(log n) |
| [`all_apply`](#dualsegmenttreeall_apply) | セグメント木の全要素に関数を適用します。 | O(1) |
| [`get_all`](#dualsegmenttreeget_all) | セグメント木の全要素を取得します。 | O(n) |

### `DualSegmentTree.build`

[DualSegmentTree のメソッド](#dualsegmenttree-メソッド) · [ソース](../segtree.py#L1352)

```python
build(arr: Sequence[ValueT]) -> None
```

要素列からセグメント木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | ちょうど n 個の要素で置き換え、以前の値と保留中の更新をすべて破棄します。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``len(arr) == n`` を満たさない場合。 |

**時間計算量** — O(n)

**戻り値** — なし。

### `DualSegmentTree.get`

[DualSegmentTree のメソッド](#dualsegmenttree-メソッド) · [ソース](../segtree.py#L1382)

```python
get(p: int) -> ValueT
```

位置 `p` にある要素を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 取得する要素の添字。 |

**戻り値** — ValueT: 位置 `p` の要素の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` が偽の場合。 |

**時間計算量** — O(log n)

### `DualSegmentTree.range_apply`

[DualSegmentTree のメソッド](#dualsegmenttree-メソッド) · [ソース](../segtree.py#L1405)

```python
range_apply(l: int, r: int, f: ValueT) -> None
```

区間 [l, r) の各要素に対し、左から更新 `f` を op で合成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界。 |
| `r` | `int` | 右境界。 |
| `f` | `ValueT` | 適用する更新。指定範囲の要素は `op(f, current_value)` に更新されます。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量** — O(log n)

**戻り値** — なし。

### `DualSegmentTree.all_apply`

[DualSegmentTree のメソッド](#dualsegmenttree-メソッド) · [ソース](../segtree.py#L1445)

```python
all_apply(f: ValueT) -> None
```

セグメント木の全要素に関数を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `f` | `ValueT` | すべての要素に適用する関数。 |

**時間計算量** — O(1)

**戻り値** — なし。

### `DualSegmentTree.get_all`

[DualSegmentTree のメソッド](#dualsegmenttree-メソッド) · [ソース](../segtree.py#L1459)

```python
get_all() -> list[ValueT]
```

セグメント木の全要素を取得します。

**戻り値** — list[ValueT]: すべての要素のリスト。

**時間計算量** — O(n)

## `LazySegmentTree`

[メソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1473)

点・区間更新と順序付き区間積に対応する遅延伝播セグメント木。

op は単位元 e を持つ結合演算である必要があり、可換である必要はありません。mapping(f, op(a, b)) は op(mapping(f, a), mapping(f, b)) と一致し、mapping(f, e) は e と一致する必要があります。加算など更新が合計値と区間長に依存する場合は、区間長を ValueT に含めてください。composition(f, g) は g を先に、f を後に適用します。id は値を変えません。コールバックは入力を変更してはいけません。初期状態では全要素が e です。計算量は O(1) のコールバックと固定サイズの値を前提とします。

```python
LazySegmentTree(
    n: int,
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    mapping: Callable[[ActionT, ValueT], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    id: ActionT,
)
```

<details><summary>問題の解答例 (5)</summary>

- [AOJ · DSL_2_H](../../../test/aoj/DSL_2_H.test.py)
- [AOJ · DSL_2_I](../../../test/aoj/DSL_2_I.test.py)
- [AOJ · GRL_5_E](../../../test/aoj/GRL_5_E.test.py)
- [Library Checker · range_add_range_min](../../../test/library_checker/range_add_range_min.test.py)
- [Library Checker · range_set_range_composite](../../../test/library_checker/range_set_range_composite.test.py)

</details>

`n` 個の要素を持つ遅延セグメント木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | セグメント木内の要素数。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 要素を結合する二項演算。 |
| `e` | `ValueT` | 二項演算 `op` の単位元。 |
| `mapping` | `Callable[[ActionT, ValueT], ValueT]` | 更新を適用する写像関数。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | 複数の更新を合成する関数。 |
| `id` | `ActionT` | 更新の単位元。 |

**構築時間** — 初期化: O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 容量が負の場合。 |

**空間計算量** — O(n + 1).

**使用例**

区間加算による和の増分を区間長に応じて求められるよう、(sum, length) を保持します。

```python
from cplib.datastructure import LazySegmentTree

from operator import add
tree = LazySegmentTree(
    3, op=lambda a, b: (a[0] + b[0], a[1] + b[1]), e=(0, 0),
    mapping=lambda delta, x: (x[0] + delta * x[1], x[1]),
    composition=add, id=0,
)
tree.build([(v, 1) for v in [2, 3, 5]])
tree.range_apply(1, 3, 4)
tree.prod(0, 3)  # => (18, 3)
```

### `LazySegmentTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#lazysegmenttreebuild) | 要素列からセグメント木を構築します。 | O(n) |
| [`set`](#lazysegmenttreeset) | 位置 `p` の値を `x` に設定します。 | O(log n) |
| [`get`](#lazysegmenttreeget) | 位置 `p` の値を取得します。 | O(log n) |
| [`prod`](#lazysegmenttreeprod) | 二項演算を使い、範囲 [l, r) の積を求めます。 | O(log n) |
| [`all_prod`](#lazysegmenttreeall_prod) | セグメント木の全要素の積を求めます。 | O(1) |
| [`apply`](#lazysegmenttreeapply) | マッピング関数を使用して、位置 `p` の要素に更新 `f` を適用します。 | O(log n) |
| [`range_apply`](#lazysegmenttreerange_apply) | マッピング関数で更新 `f` を範囲 [l, r) の全要素に適用します。 | O(log n) |
| [`max_right`](#lazysegmenttreemax_right) | `g(op(a[l], a[l+1], ..., a[r-1]))` が True となる最大の `r` を求めます。 | O(log n) |
| [`min_left`](#lazysegmenttreemin_left) | `g(op(a[l], a[l+1], ..., a[r-1]))` が True となる最小の `l` を求めます。 | O(log n) |

### `LazySegmentTree.build`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1548)

```python
build(arr: Sequence[ValueT]) -> None
```

要素列からセグメント木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | ちょうど n 個の要素で置き換え、以前の値と保留中の更新をすべて破棄します。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``len(arr) == n`` を満たさない場合。 |

**時間計算量** — O(n)

**戻り値** — なし。

### `LazySegmentTree.set`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1570)

```python
set(p: int, x: ValueT) -> None
```

位置 `p` の値を `x` に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 位置。 |
| `x` | `ValueT` | 設定する値。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` が偽の場合。 |

**時間計算量** — O(log n)

**戻り値** — なし。

### `LazySegmentTree.get`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1594)

```python
get(p: int) -> ValueT
```

位置 `p` の値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 位置。 |

**戻り値** — ValueT: 位置 `p` の値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` が偽の場合。 |

**時間計算量** — O(log n)

### `LazySegmentTree.prod`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1616)

```python
prod(l: int, r: int) -> ValueT
```

二項演算を使い、範囲 [l, r) の積を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界。 |
| `r` | `int` | 右境界。 |

**戻り値** — ValueT: 計算した積。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量** — O(log n)

### `LazySegmentTree.all_prod`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1655)

```python
all_prod() -> ValueT
```

セグメント木の全要素の積を求めます。

**戻り値** — ValueT: 計算した積。

**時間計算量** — O(1)

### `LazySegmentTree.apply`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1667)

```python
apply(p: int, f: ActionT) -> None
```

マッピング関数を使用して、位置 `p` の要素に更新 `f` を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `int` | 位置。 |
| `f` | `ActionT` | 適用する更新。位置 `p` の要素は `mapping(f, current_value)` に更新されます。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= p < n`` が偽の場合。 |

**時間計算量** — O(log n)

**戻り値** — なし。

### `LazySegmentTree.range_apply`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1691)

```python
range_apply(l: int, r: int, f: ActionT) -> None
```

マッピング関数で更新 `f` を範囲 [l, r) の全要素に適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界。 |
| `r` | `int` | 右境界。 |
| `f` | `ActionT` | 適用する更新。指定範囲の要素は `mapping(f, current_value)` に更新されます。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量** — O(log n)

**戻り値** — なし。

### `LazySegmentTree.max_right`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1737)

```python
max_right(l: int, g: Callable[[ValueT], bool]) -> int
```

`g(op(a[l], a[l+1], ..., a[r-1]))` が True となる最大の `r` を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左端点（含む）。 |
| `g` | `Callable[[ValueT], bool]` | 条件を判定する述語。 |

**戻り値** — int: 最大の ``r``。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= n`` が成り立たない場合、または ``g(e)`` が False の場合。 |

**時間計算量** — O(log n)

**注意点**

述語は同じ値に常に同じ結果を返し、e を与えると True を返す必要があります。区間を広げる途中で False になったら、さらに広げても False でなければなりません。

### `LazySegmentTree.min_left`

[LazySegmentTree のメソッド](#lazysegmenttree-メソッド) · [ソース](../segtree.py#L1781)

```python
min_left(r: int, g: Callable[[ValueT], bool]) -> int
```

`g(op(a[l], a[l+1], ..., a[r-1]))` が True となる最小の `l` を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `r` | `int` | 右端点（含まない）。 |
| `g` | `Callable[[ValueT], bool]` | 条件を判定する述語。 |

**戻り値** — int: 最小の ``l``。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= r <= n`` が成り立たない場合、または ``g(e)`` が False の場合。 |

**時間計算量** — O(log n)

**注意点**

述語は同じ値に常に同じ結果を返し、e を与えると True を返す必要があります。区間を広げる途中で False になったら、さらに広げても False でなければなりません。

## `RangeAffineRangeSum`

[メソッド](#rangeaffinerangesum-メソッド) · [ソース](../segtree.py#L1826) · [Library Checker · range_affine_range_sum](../../../test/library_checker/range_affine_range_sum.test.py)

初期値 0 の配列に対する区間アフィン更新と区間和（法演算）。

このデータ構造は、和と区間長をそれぞれ mod() で割った余りの組と、アフィン係数を整数に詰めて保持します。mod はデータ構造を使っている間ずっと同じ正の整数を返し、2 * mod() <= 2**31 - 1 を満たす必要があります。初期値には任意の整数を指定でき、更新係数は [0, mod()) に限ります。

```python
RangeAffineRangeSum(n: int, mod: Callable[[], int])
```

区間アフィン変換と区間和クエリ用のデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数。 |
| `mod` | `Callable[[], int]` | 一定の法を返す関数。0 < 2 * mod() <= 2**31 - 1 を満たす必要があります。 |

**構築時間** — O(n)

**初期化の例**

```python
from cplib.datastructure import RangeAffineRangeSum

mod = lambda: 7
tree = RangeAffineRangeSum(5, mod)
tree.build([10, 20, 30, 40, 50])
# 150 mod 7 = 3
tree.range_sum(0, 5)  # => 3
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 容量が負の場合。 |
| `AssertionError` | 法が正でない、またはパッキング可能な上限を超える場合。 |

**空間計算量** — O(n + 1).

**使用例**

```python
from cplib.datastructure import RangeAffineRangeSum

tree = RangeAffineRangeSum(3, mod=lambda: 17)
tree.build([1, 2, 3])
tree.range_affine(0, 2, 3, 4)  # [7, 10, 3]
tree.range_sum(0, 3)  # => 3
```

### `RangeAffineRangeSum` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#rangeaffinerangesumbuild) | 要素列からデータ構造を構築します。 | O(n) |
| [`range_affine`](#rangeaffinerangesumrange_affine) | 範囲 [l, r) 内のすべての要素にアフィン変換を適用します。 | O(log n) |
| [`range_sum`](#rangeaffinerangesumrange_sum) | 範囲 [l, r) 内の要素の合計を計算します。 | O(log n) |

### `RangeAffineRangeSum.build`

[RangeAffineRangeSum のメソッド](#rangeaffinerangesum-メソッド) · [ソース](../segtree.py#L1897)

```python
build(arr: Sequence[int]) -> None
```

要素列からデータ構造を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | ちょうど n 個の整数。以前の値と保留中の更新をすべて置き換えます。 |

**時間計算量** — O(n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | len(arr) != n の場合。 |

**戻り値** — なし。

### `RangeAffineRangeSum.range_affine`

[RangeAffineRangeSum のメソッド](#rangeaffinerangesum-メソッド) · [ソース](../segtree.py#L1916)

```python
range_affine(l: int, r: int, a: int, b: int) -> None
```

範囲 [l, r) 内のすべての要素にアフィン変換を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界。 |
| `r` | `int` | 右境界。 |
| `a` | `int` | アフィン変換の乗数。 |
| `b` | `int` | アフィン変換の加算項。 |

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n``、``0 <= a < mod()``、``0 <= b < mod()`` のいずれかを満たさない場合。 |

**時間計算量** — O(log n)

**戻り値** — なし。

### `RangeAffineRangeSum.range_sum`

[RangeAffineRangeSum のメソッド](#rangeaffinerangesum-メソッド) · [ソース](../segtree.py#L1939)

```python
range_sum(l: int, r: int) -> int
```

範囲 [l, r) 内の要素の合計を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界。 |
| `r` | `int` | 右境界。 |

**戻り値** — int: 計算した合計値。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量** — O(log n)

## `MergeSortTree`

[メソッド](#mergesorttree-メソッド) · [ソース](../segtree.py#L1960) · [Library Checker · static_range_sum_with_upper_bound](../../../test/library_checker/static_range_sum_with_upper_bound.test.py)

更新のない配列で、区間内のしきい値以下の要素の個数と集約値を求めます。

各ノードに昇順の値とその累積集約値を保持します。キーの順序は < で判定します。ソートとグループ化で元の列の順序が変わるため、op は単位元 e を持つ結合的かつ可換な演算である必要があります。コールバックは入力を変更してはいけません。計算量は、比較とコールバックの実行がそれぞれ O(1) で、値のサイズが固定であると仮定します。構築前は全位置に値がなく、クエリは (0, e) を返します。

```python
MergeSortTree(n: int, op: Callable[[KeyT, KeyT], KeyT], e: KeyT)
```

空のマージソート木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 要素数。 |
| `op` | `Callable[[KeyT, KeyT], KeyT]` | 累積集約値を求める結合的かつ可換な演算。 |
| `e` | `KeyT` | ``op`` の単位元。 |

**構築時間** — O(n)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 容量が負の場合。 |

**空間計算量** — build 後は O(n log(n + 1) + 1)、build 前は O(n + 1)。

**使用例**

```python
from cplib.datastructure import MergeSortTree

from operator import add
tree = MergeSortTree(4, add, 0)
tree.build([4, 2, 1, 5])
tree.prod_le(0, 4, 3)  # Count and sum of values <= 3.  => (2, 3)
```

### `MergeSortTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build`](#mergesorttreebuild) | 初期列から木を構築します。 | O(n log n) |
| [`prod_le`](#mergesorttreeprod_le) | ``[l, r)`` にある ``x`` 以下の値を数え、集約します。 | O(log^2 n) |

### `MergeSortTree.build`

[MergeSortTree のメソッド](#mergesorttree-メソッド) · [ソース](../segtree.py#L2027)

```python
build(arr: list[KeyT]) -> None
```

初期列から木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[KeyT]` | 以前の値をすべて置き換える、ちょうど n 個の値。 |

**時間計算量** — O(n log n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | len(arr) != n の場合。 |

**戻り値** — なし。

### `MergeSortTree.prod_le`

[MergeSortTree のメソッド](#mergesorttree-メソッド) · [ソース](../segtree.py#L2053)

```python
prod_le(l: int, r: int, x: KeyT) -> tuple[int, KeyT]
```

``[l, r)`` にある ``x`` 以下の値を数え、集約します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端（含む）。 |
| `r` | `int` | 区間の右端（含まない）。 |
| `x` | `KeyT` | 含める値の上限。 |

**戻り値**

``(count, aggregate)`` の組。``count`` は ``[l, r)`` にある ``x`` 以下の値の個数、``aggregate`` はそれらを ``op`` で集約した値。

**時間計算量** — O(log^2 n)

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l <= r <= n が成立しない場合。 |
