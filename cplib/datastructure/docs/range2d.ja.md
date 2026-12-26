<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.range2d

[English](range2d.md)

[パッケージガイド](../README.ja.md) · [ソース](../range2d.py)

[`CompressedFenwickTree2D`](#compressedfenwicktree2d) · [`CompressedFenwickMax2D`](#compressedfenwickmax2d) · [`KDTree2D`](#kdtree2d) · [`LazyKDTree2D`](#lazykdtree2d) · [`PointAddRectangleSum`](#pointaddrectanglesum) · [`RectangleAddPointGet`](#rectangleaddpointget) · [`static_rectangle_union_area`](#static_rectangle_union_area) · [`static_rectangle_add_rectangle_sum`](#static_rectangle_add_rectangle_sum)

## `CompressedFenwickTree2D`

[メソッド](#compressedfenwicktree2d-メソッド) · [ソース](../range2d.py#L57)

疎な整数座標系におけるオフライン 2 次元 Fenwick 木。

更新する可能性がある点をすべて登録した後、一点更新と累積和クエリを処理します。クエリの境界には事前に登録していない座標も指定できます。座標と重みには任意の整数を使えます。計算量は整数演算の回数で、k は入力点数です。重複登録した点は 1 点として扱います。構築時に y 座標で一度だけソートし、整列済みの座標を Fenwick 木の各ノードに振り分けることで、ノードごとのソートを省きます。

```python
CompressedFenwickTree2D(points: Iterable[tuple[int, int]])
```

座標圧縮された 2 次元 Fenwick 木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `Iterable[tuple[int, int]]` | 今後更新する可能性のある点。 |

**構築時間** — O(k log k)

**空間計算量** — O(k log k)

**使用例**

```python
from cplib.datastructure import CompressedFenwickTree2D

bit = CompressedFenwickTree2D([(1, 2), (3, 4), (5, 1)])
bit.add(1, 2, 7)
bit.add(3, 4, 5)
bit.prefix_sum_lt(4, 5)  # => 12
```

### `CompressedFenwickTree2D` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#compressedfenwicktree2dadd) | 登録済みの点 ``(x, y)`` に ``delta`` を加算します。 | O(log^2 k) |
| [`prefix_sum_lt`](#compressedfenwicktree2dprefix_sum_lt) | ``x < x_upper`` かつ ``y < y_upper`` を満たす点の重みの和を返します。 | O(log^2 k) |
| [`prefix_sum_leq`](#compressedfenwicktree2dprefix_sum_leq) | ``x <= x_max`` かつ ``y <= y_max`` を満たす点の重みの和を返します。 | O(log^2 k) |

### `CompressedFenwickTree2D.add`

[CompressedFenwickTree2D のメソッド](#compressedfenwicktree2d-メソッド) · [ソース](../range2d.py#L99)

```python
add(x: int, y: int, delta: int) -> None
```

登録済みの点 ``(x, y)`` に ``delta`` を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 更新する点の X 座標。 |
| `y` | `int` | 更新する点の Y 座標。 |
| `delta` | `int` | 加算する値。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``(x, y)`` が構築時に登録されていなかった場合。 |

**戻り値** — なし。

**時間計算量** — O(log^2 k)

### `CompressedFenwickTree2D.prefix_sum_lt`

[CompressedFenwickTree2D のメソッド](#compressedfenwicktree2d-メソッド) · [ソース](../range2d.py#L126)

```python
prefix_sum_lt(x_upper: int, y_upper: int) -> int
```

``x < x_upper`` かつ ``y < y_upper`` を満たす点の重みの和を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x_upper` | `int` | x 座標の上限（含まない）。 |
| `y_upper` | `int` | y 座標の上限（含まない）。 |

**戻り値** — 指定した上限で切り取った長方形領域内の重みの和。

**時間計算量** — O(log^2 k)

### `CompressedFenwickTree2D.prefix_sum_leq`

[CompressedFenwickTree2D のメソッド](#compressedfenwicktree2d-メソッド) · [ソース](../range2d.py#L149)

```python
prefix_sum_leq(x_max: int, y_max: int) -> int
```

``x <= x_max`` かつ ``y <= y_max`` を満たす点の重みの和を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x_max` | `int` | x 座標の上端（含む）。 |
| `y_max` | `int` | y 座標の上端（含む）。 |

**戻り値** — 指定した上限で切り取った長方形領域内の重みの和。

**時間計算量** — O(log^2 k)

## `CompressedFenwickMax2D`

[メソッド](#compressedfenwickmax2d-メソッド) · [ソース](../range2d.py#L188) · [Library Checker · longest_increasing_subsequence.fenwick_max_2d](../../../test/library_checker/longest_increasing_subsequence.fenwick_max_2d.test.py)

疎な整数座標で点の chmax と累積最大値を扱います。

更新する可能性がある k 個の点を最初に登録します。問い合わせの上端には任意の整数を使えます。未更新の点は集計対象に含めないため、負の値にも特別な番兵値を用意せず対応できます。点の値を小さくする更新はできません。

```python
CompressedFenwickMax2D(points: Iterable[tuple[int, int]])
```

更新する座標を登録し、重複をまとめます。

**構築時間** — O(k log(k + 1))

**空間計算量** — O(k log(k + 1))

**使用例**

```python
from cplib.datastructure import CompressedFenwickMax2D

tree = CompressedFenwickMax2D([(1, 3), (5, 2)])
tree.chmax(1, 3, -7)
tree.chmax(5, 2, 4)
tree.prefix_max_lt(5, 4), tree.prefix_max_leq(5, 4)  # => (-7, 4)
```

### `CompressedFenwickMax2D` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`chmax`](#compressedfenwickmax2dchmax) | 点 (x, y) にこれまで指定した値のうち、最大のものを保存します。 | O(log²(k + 1)) |
| [`prefix_max_lt`](#compressedfenwickmax2dprefix_max_lt) | x < x_upper かつ y < y_upper の範囲の最大値を返します。対象が空なら None を返します。 | O(log²(k + 1)) |
| [`prefix_max_leq`](#compressedfenwickmax2dprefix_max_leq) | x <= x_max かつ y <= y_max の範囲の最大値を返します。対象が空なら None を返します。 | O(log²(k + 1)) |

### `CompressedFenwickMax2D.chmax`

[CompressedFenwickMax2D のメソッド](#compressedfenwickmax2d-メソッド) · [ソース](../range2d.py#L217)

```python
chmax(x: int, y: int, value: int) -> None
```

点 (x, y) にこれまで指定した値のうち、最大のものを保存します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 点が未登録の場合。 |

**時間計算量** — O(log²(k + 1))

**使用例**

```python
from cplib.datastructure import CompressedFenwickMax2D

tree = CompressedFenwickMax2D([(1, 2)])
tree.chmax(1, 2, 8)
tree.chmax(1, 2, 3)
tree.prefix_max_leq(1, 2)  # => 8
```

### `CompressedFenwickMax2D.prefix_max_lt`

[CompressedFenwickMax2D のメソッド](#compressedfenwickmax2d-メソッド) · [ソース](../range2d.py#L248)

```python
prefix_max_lt(x_upper: int, y_upper: int) -> int | None
```

x < x_upper かつ y < y_upper の範囲の最大値を返します。対象が空なら None を返します。

**時間計算量** — O(log²(k + 1))

**使用例**

```python
from cplib.datastructure import CompressedFenwickMax2D

tree = CompressedFenwickMax2D([(1, 3)])
tree.chmax(1, 3, 8)
tree.prefix_max_lt(1, 4) is None  # => True
```

### `CompressedFenwickMax2D.prefix_max_leq`

[CompressedFenwickMax2D のメソッド](#compressedfenwickmax2d-メソッド) · [ソース](../range2d.py#L262)

```python
prefix_max_leq(x_max: int, y_max: int) -> int | None
```

x <= x_max かつ y <= y_max の範囲の最大値を返します。対象が空なら None を返します。

**時間計算量** — O(log²(k + 1))

**使用例**

```python
from cplib.datastructure import CompressedFenwickMax2D

tree = CompressedFenwickMax2D([(1, 3)])
tree.chmax(1, 3, -8)
tree.prefix_max_leq(1, 3)  # => -8
```

## `KDTree2D`

[メソッド](#kdtree2d-メソッド) · [ソース](../range2d.py#L288) · [AOJ · DSL_2_C](../../../test/aoj/DSL_2_C.test.py)

点更新、矩形和クエリ、矩形内の点列挙に対応する静的 2 次元 k-d 木。

構築時に固定される点集合です。各点は整数の重みを持ち、次の操作に対応します：

- 元の添字を指定して点を更新します。
- 点の重みを取得します。
- 軸に平行な半開長方形内の重みを合計します。

重複する座標値も許容されます。これは、更新処理が座標ではなく添字によって管理されるためです。

```python
KDTree2D(points: Iterable[tuple[int, int]], values: Iterable[int] | None = None)
```

指定された点群に対して静的な k-d 木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `Iterable[tuple[int, int]]` | 点の座標。 |
| `values` | `Iterable[int] \| None` | 初期の重み（省略可）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``points`` と ``values`` の長さが異なる場合。 |

**構築時間** — O(n log^2 n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.datastructure import KDTree2D

tree = KDTree2D([(1, 2), (3, 4), (2, 1)], [5, 7, 11])
tree.rectangle_sum(0, 0, 3, 3)  # => 16
tree.set(0, 13)
tree.get(0)  # => 13
```

### `KDTree2D` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`get`](#kdtree2dget) | 点の現在の重みを返します。 | O(1) |
| [`set`](#kdtree2dset) | 1 点の重みを設定します。 | O(log n) |
| [`rectangle_sum`](#kdtree2drectangle_sum) | 半開長方形 ``[left, right) x [down, up)`` に含まれる点の重みの和を返します。 | O(n) |
| [`rectangle_indices`](#kdtree2drectangle_indices) | 半開長方形内にある点の元の添字を返します。 | 最悪時は O(n) となります。 |

### `KDTree2D.get`

[KDTree2D のメソッド](#kdtree2d-メソッド) · [ソース](../range2d.py#L427)

```python
get(point_id: int) -> int
```

点の現在の重みを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point_id` | `int` | 構築時の点列における元の添字。 |

**戻り値** — 点に格納されている重み。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | point_id が [0, n) の範囲外の場合。 |

**時間計算量** — O(1)

### `KDTree2D.set`

[KDTree2D のメソッド](#kdtree2d-メソッド) · [ソース](../range2d.py#L447)

```python
set(point_id: int, value: int) -> None
```

1 点の重みを設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point_id` | `int` | 構築時の点列における元の添字。 |
| `value` | `int` | 点の新しい重み。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | point_id が [0, n) の範囲外の場合。 |

**時間計算量** — O(log n)

### `KDTree2D.rectangle_sum`

[KDTree2D のメソッド](#kdtree2d-メソッド) · [ソース](../range2d.py#L472)

```python
rectangle_sum(left: int, down: int, right: int, up: int) -> int
```

半開長方形 ``[left, right) x [down, up)`` に含まれる点の重みの和を返します。

left >= right または down >= up の場合、長方形は空です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `int` | 長方形の左境界。 |
| `down` | `int` | 長方形の下辺境界。 |
| `right` | `int` | 長方形の右辺。 |
| `up` | `int` | 長方形の上辺。 |

**戻り値** — 長方形内にある全点の重みの合計。

**時間計算量** — O(n)

### `KDTree2D.rectangle_indices`

[KDTree2D のメソッド](#kdtree2d-メソッド) · [ソース](../range2d.py#L514)

```python
rectangle_indices(left: int, down: int, right: int, up: int) -> list[int]
```

半開長方形内にある点の元の添字を返します。

left >= right または down >= up の場合、長方形は空です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `int` | 長方形の左境界。 |
| `down` | `int` | 長方形の下辺境界。 |
| `right` | `int` | 長方形の右辺。 |
| `up` | `int` | 長方形の上辺。 |

**戻り値**

座標が ``[left, right) x [down, up)`` 内にある元の点の添字。順序は未規定です。

**時間計算量** — 最悪時は O(n) となります。

## `LazyKDTree2D`

[メソッド](#lazykdtree2d-メソッド) · [ソース](../range2d.py#L555) · [Library Checker · dynamic_point_set_rectangle_affine_rectangle_sum](../../../test/library_checker/dynamic_point_set_rectangle_affine_rectangle_sum.test.py)

矩形遅延更新と矩形クエリに対応する静的 2 次元 k-d 木。

点集合は構築時に固定です。各点は ValueT の値を持ち、木は各部分木の集約値を保持します。ActionT による矩形更新は遅延伝播します。

静的な点集合上の遅延セグメント木を 2 次元に拡張した構造です。将来存在し得る全点が事前に分かっている場合に適します。重複座標の点も入力添字で別々に扱います。非可換集約は固定された k-d 木の前順で行い、部分木クエリでも同じ順序を保ちます。計算量は O(1) のコールバックと固定サイズの値・更新を前提とします。中央値分割で点数が半減するため、構築再帰の深さは O(log n) です。

```python
LazyKDTree2D(
    points: Iterable[tuple[int, int]],
    values: Iterable[ValueT] | None,
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    mapping_prod: Callable[[ActionT, ValueT, int], ValueT],
    mapping_value: Callable[[ActionT, ValueT], ValueT],
    composition: Callable[[ActionT, ActionT], ActionT],
    id: ActionT,
)
```

指定した点集合から、静的な遅延伝播付き k-d 木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `Iterable[tuple[int, int]]` | 点の座標。 |
| `values` | `Iterable[ValueT] \| None` | 入力順に並べた各点の初期値。None ならすべての点の値を e にします。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | k-d 木の前順走査に従って集約値を結合する演算。集約値をこの走査順に依存させたくない場合は、可換な演算を使います。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `mapping_prod` | `Callable[[ActionT, ValueT, int], ValueT]` | count 個の点それぞれの値に mapping_value(action, value) を適用してから集約した結果は、mapping_prod(action, aggregate, count) と一致する必要があります。 |
| `mapping_value` | `Callable[[ActionT, ValueT], ValueT]` | 一点の値に遅延更新を適用します。 |
| `composition` | `Callable[[ActionT, ActionT], ActionT]` | composition(new, old) は old を先に、new を後に適用します。これは mapping_value を順に適用した結果と一致する必要があります。 |
| `id` | `ActionT` | 等値比較で識別できる単位更新。コールバックは入力を変更せず、id の適用で値が変わらない必要があります。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``points`` と ``values`` の長さが異なる場合。 |

**構築時間** — O(n log^2 n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.datastructure import LazyKDTree2D

from operator import add
tree = LazyKDTree2D(
    [(0, 0), (1, 2), (3, 1)], [1, 2, 3], op=add, e=0,
    mapping_prod=lambda delta, total, n: total + delta * n,
    mapping_value=add, composition=add, id=0,
)
tree.rectangle_apply(0, 0, 2, 3, 10)
tree.get(1), tree.rectangle_prod(0, 0, 4, 3)  # => (12, 26)
```

### `LazyKDTree2D` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`get`](#lazykdtree2dget) | 点の現在値を返します。 | O(log n) |
| [`set`](#lazykdtree2dset) | 1 点の値を設定します。 | O(log n) |
| [`rectangle_apply`](#lazykdtree2drectangle_apply) | 半開長方形に遅延更新を 1 回適用します。 | O(n) |
| [`rectangle_prod`](#lazykdtree2drectangle_prod) | 半開長方形内の値を集約します。 | O(n) |

### `LazyKDTree2D.get`

[LazyKDTree2D のメソッド](#lazykdtree2d-メソッド) · [ソース](../range2d.py#L759)

```python
get(point_id: int) -> ValueT
```

点の現在値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point_id` | `int` | 構築時の点列における元の添字。 |

**戻り値** — 点に現在格納されている値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | point_id が [0, n) の範囲外の場合。 |

**時間計算量** — O(log n)

### `LazyKDTree2D.set`

[LazyKDTree2D のメソッド](#lazykdtree2d-メソッド) · [ソース](../range2d.py#L786)

```python
set(point_id: int, value: ValueT) -> None
```

1 点の値を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `point_id` | `int` | 構築時の点列における元の添字。 |
| `value` | `ValueT` | 点の新しい値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | point_id が [0, n) の範囲外の場合。 |

**時間計算量** — O(log n)

### `LazyKDTree2D.rectangle_apply`

[LazyKDTree2D のメソッド](#lazykdtree2d-メソッド) · [ソース](../range2d.py#L817)

```python
rectangle_apply(left: int, down: int, right: int, up: int, lazy_value: ActionT) -> None
```

半開長方形に遅延更新を 1 回適用します。

left >= right または down >= up の場合、長方形は空です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `int` | 左境界。 |
| `down` | `int` | 下限値。 |
| `right` | `int` | 右境界。 |
| `up` | `int` | 上限値。 |
| `lazy_value` | `ActionT` | 適用する更新。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `LazyKDTree2D.rectangle_prod`

[LazyKDTree2D のメソッド](#lazykdtree2d-メソッド) · [ソース](../range2d.py#L863)

```python
rectangle_prod(left: int, down: int, right: int, up: int) -> ValueT
```

半開長方形内の値を集約します。

left >= right または down >= up の場合、長方形は空です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `int` | 左境界。 |
| `down` | `int` | 下限値。 |
| `right` | `int` | 右境界。 |
| `up` | `int` | 上限値。 |

**戻り値**

k-d 木の前順（ノード、左部分木、右部分木）で集約した、被覆点の値。元の入力順ではありません。空矩形なら e。

**時間計算量** — O(n)

## `PointAddRectangleSum`

[メソッド](#pointaddrectanglesum-メソッド) · [ソース](../range2d.py#L908) · [Library Checker · point_add_rectangle_sum](../../../test/library_checker/point_add_rectangle_sum.test.py)

疎な点集合での一点加算・長方形領域和クエリ用のデータ構造。

このラッパーは、更新される可能性のある点をすべて事前処理し、次の操作に対応します：

- 1 点に値を加算する。
- 軸に平行な半開長方形内の合計を問い合わせる。

```python
PointAddRectangleSum(points: Iterable[tuple[int, int]])
```

点加算・矩形和の構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `Iterable[tuple[int, int]]` | 今後更新する可能性のある点。 |

**構築時間** — O(k log k)

**空間計算量** — O(k log k)

**使用例**

```python
from cplib.datastructure import PointAddRectangleSum

ds = PointAddRectangleSum([(1, 2), (3, 4), (5, 6)])
ds.add_point(1, 2, 10)
ds.add_point(3, 4, 7)
ds.rectangle_sum(0, 0, 4, 5)  # => 17
```

### `PointAddRectangleSum` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_point`](#pointaddrectanglesumadd_point) | 点 ``(x, y)`` に ``delta`` を加算します。 | O(log^2 k) |
| [`rectangle_sum`](#pointaddrectanglesumrectangle_sum) | 半開長方形 ``[left, right) x [down, up)`` に含まれる点の重みの和を返します。 | O(log^2 k) |

### `PointAddRectangleSum.add_point`

[PointAddRectangleSum のメソッド](#pointaddrectanglesum-メソッド) · [ソース](../range2d.py#L944)

```python
add_point(x: int, y: int, delta: int) -> None
```

点 ``(x, y)`` に ``delta`` を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 更新された点の X 座標。 |
| `y` | `int` | 更新された点の Y 座標。 |
| `delta` | `int` | 点に加算する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | (x, y) が未登録の場合。構造は変更されません。 |

**時間計算量** — O(log^2 k)

### `PointAddRectangleSum.rectangle_sum`

[PointAddRectangleSum のメソッド](#pointaddrectanglesum-メソッド) · [ソース](../range2d.py#L965)

```python
rectangle_sum(left: int, down: int, right: int, up: int) -> int
```

半開長方形 ``[left, right) x [down, up)`` に含まれる点の重みの和を返します。

left >= right または down >= up の場合、長方形は空です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `int` | 長方形の左境界。 |
| `down` | `int` | 長方形の下辺境界。 |
| `right` | `int` | 長方形の右辺。 |
| `up` | `int` | 長方形の上辺。 |

**戻り値** — 長方形内にある全点の重みの合計。

**時間計算量** — O(log^2 k)

## `RectangleAddPointGet`

[メソッド](#rectangleaddpointget-メソッド) · [ソース](../range2d.py#L989) · [Library Checker · rectangle_add_point_get](../../../test/library_checker/rectangle_add_point_get.test.py)

疎な座標での長方形領域への加算・一点取得用のデータ構造。

今後の更新で使う可能性のある長方形の角をすべて前処理します。次の操作に対応します。

- 半開長方形内のすべての整数点に値を加算します。
- 点の値を問い合わせる。

`CompressedFenwickTree2D` の上に 2 次元差分配列を構築します。

```python
RectangleAddPointGet(rectangles: Iterable[tuple[int, int, int, int]])
```

長方形領域への加算と一点取得用のデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `rectangles` | `Iterable[tuple[int, int, int, int]]` | 今後の更新で使う可能性のある長方形。 |

**構築時間** — O(k log k)

**空間計算量** — O(k log k)

**使用例**

```python
from cplib.datastructure import RectangleAddPointGet

ds = RectangleAddPointGet([(1, 1, 4, 3), (0, 0, 2, 2)])
ds.add_rectangle(1, 1, 4, 3, 5)
ds.add_rectangle(0, 0, 2, 2, 2)
ds.point_get(1, 1)  # => 7
```

### `RectangleAddPointGet` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_rectangle`](#rectangleaddpointgetadd_rectangle) | ``[left, right) x [down, up)`` の各点に ``delta`` を加算します。 | O(log^2 k) |
| [`point_get`](#rectangleaddpointgetpoint_get) | 点 ``(x, y)`` における累積値を返します。 | O(log^2 k) |

### `RectangleAddPointGet.add_rectangle`

[RectangleAddPointGet のメソッド](#rectangleaddpointget-メソッド) · [ソース](../range2d.py#L1031)

```python
add_rectangle(left: int, down: int, right: int, up: int, delta: int) -> None
```

``[left, right) x [down, up)`` の各点に ``delta`` を加算します。

left >= right または down >= up の場合、長方形は空です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `int` | 長方形の左境界。 |
| `down` | `int` | 長方形の下辺境界。 |
| `right` | `int` | 長方形の右辺。 |
| `up` | `int` | 長方形の上辺。 |
| `delta` | `int` | 領域内のすべての点に加算する値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 空でない長方形の角が未登録の場合。失敗時はどの角も更新しません。角がすべて登録済みなら任意の長方形を受け付けます。 |

**時間計算量** — O(log^2 k)

### `RectangleAddPointGet.point_get`

[RectangleAddPointGet のメソッド](#rectangleaddpointget-メソッド) · [ソース](../range2d.py#L1065)

```python
point_get(x: int, y: int) -> int
```

点 ``(x, y)`` における累積値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | クエリ点の X 座標。 |
| `y` | `int` | クエリ点の Y 座標。 |

**戻り値** — 処理済みのすべての長方形更新後における点の値。

**時間計算量** — O(log^2 k)

## `static_rectangle_union_area`

[ソース](../range2d.py#L1082) · [AOJ · DSL_4_A](../../../test/aoj/DSL_4_A.test.py)

1 つ以上の半開長方形が覆う面積を返します。

```python
static_rectangle_union_area(rectangles: Iterable[tuple[int, int, int, int]]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `rectangles` | `Iterable[tuple[int, int, int, int]]` | 長方形 ``(left, down, right, up)``。 |

**戻り値**

長方形の和集合の面積。空の長方形（left >= right または down >= up）は無視します。

**時間計算量**

k を入力長方形数、n を空でない長方形数として O(k + n log(n + 1))。

**空間計算量** — O(n)

**使用例**

```python
from cplib.datastructure import static_rectangle_union_area

static_rectangle_union_area([(0, 0, 2, 2), (1, 1, 3, 3)])  # => 7
```

## `static_rectangle_add_rectangle_sum`

[ソース](../range2d.py#L1157) · [Library Checker · static_rectangle_add_rectangle_sum](../../../test/library_checker/static_rectangle_add_rectangle_sum.test.py)

静的な長方形加算・長方形和クエリをオフラインで処理します。

各更新では、半開長方形 ``[left, right) x [down, up)`` に含まれる各点に ``weight`` を加えます。各クエリでは、別の半開長方形内の重みの総和を求めます。更新とクエリは別々にまとめて与えられるため、y 軸方向の走査線でまとめて処理できます。座標は整数なので、領域内の格子点数は長方形の面積と一致します。空の更新・クエリ（left >= right または down >= up）の寄与は 0 です。mod が None の場合は整数で正確に計算します。

```python
static_rectangle_add_rectangle_sum(
    rectangles: Iterable[tuple[int, int, int, int, int]],
    queries: Iterable[tuple[int, int, int, int]],
    mod: int | None = None,
) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `rectangles` | `Iterable[tuple[int, int, int, int, int]]` | 更新する長方形 ``(left, down, right, up, weight)``。 |
| `queries` | `Iterable[tuple[int, int, int, int]]` | クエリ対象の長方形 ``(left, down, right, up)``。 |
| `mod` | `int \| None` | すべての演算に適用する正の法（省略可）。 |

**戻り値** — list[int]: ``queries`` と同じ順序の長方形和のリスト。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正でない場合。 |

**時間計算量** — O((n + q) log (n + q))

**空間計算量** — O(n + q)

**使用例**

```python
from cplib.datastructure import static_rectangle_add_rectangle_sum

updates = [(0, 0, 2, 2, 3), (1, 1, 3, 3, 5)]
static_rectangle_add_rectangle_sum(updates, [(1, 1, 2, 2), (0, 0, 3, 3)])  # => [8, 32]
```
