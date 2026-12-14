<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.convex

[English](convex.md)

[パッケージガイド](../README.ja.md) · [ソース](../convex.py)

[`LiChaoTree`](#lichaotree) · [`MonotoneConvexHullTrick`](#monotoneconvexhulltrick)

## `LiChaoTree`

[メソッド](#lichaotree-メソッド) · [ソース](../convex.py#L8) · [Library Checker · line_add_get_min](../../../test/library_checker/line_add_get_min.test.py) · [Library Checker · segment_add_get_min](../../../test/library_checker/segment_add_get_min.test.py)

アフィン関数の最小値クエリ用 Li Chao 木。

一次関数の集合を保持し、事前に指定した x 座標での最小値を求めます。座標と係数には任意の整数を使えます。計算量は整数演算の回数で評価します。

```python
LiChaoTree(variables: list[int])
```

固定された x 座標の集合に対して木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `variables` | `list[int]` | 狭義単調増加のクエリ座標。空のリストも指定できます。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``variables`` が厳密に増加していない場合。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `variables` | 最大座標を繰り返してパディングした座標のコピー。 |
| `n` | 異なるクエリ座標の数。 |
| `size` | 内部のセグメント木の葉の数。 |

**使用例**

```python
from cplib.datastructure import LiChaoTree

lichao = LiChaoTree([1, 2, 3, 4, 5])
lichao.add_line(2, 3)
lichao.add_line(-1, 10)
lichao.get_min(3)  # => 7
```

**空間計算量** — O(n)

### `LiChaoTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_line`](#lichaotreeadd_line) | 一次関数 ax + b を木に追加します。 | O(log n) |
| [`add_segment`](#lichaotreeadd_segment) | 区間 [l, r) 内の x に対してのみ一次関数 ax + b を追加します。 | O(log^2 n) |
| [`get_min`](#lichaotreeget_min) | x 座標におけるすべての関数の中で最小値を取得します。 | O(log n) |

### `LiChaoTree.add_line`

[LiChaoTree のメソッド](#lichaotree-メソッド) · [ソース](../convex.py#L89)

```python
add_line(a: int, b: int) -> None
```

一次関数 ax + b を木に追加します。

空の座標領域は変更されません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 直線の傾き。 |
| `b` | `int` | 直線の切片。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `LiChaoTree.add_segment`

[LiChaoTree のメソッド](#lichaotree-メソッド) · [ソース](../convex.py#L108)

```python
add_segment(a: int, b: int, l: int, r: int) -> None
```

区間 [l, r) 内の x に対してのみ一次関数 ax + b を追加します。

境界は登録済みのクエリ座標でなくても構いません。空区間や登録座標を含まない区間は無視します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 線分の傾き。 |
| `b` | `int` | 線分の切片。 |
| `l` | `int` | 左端（含む）。 |
| `r` | `int` | 右端（含まない）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | l > r の場合。 |

**戻り値** — なし。

**時間計算量** — O(log^2 n)

### `LiChaoTree.get_min`

[LiChaoTree のメソッド](#lichaotree-メソッド) · [ソース](../convex.py#L150)

```python
get_min(x: int) -> int | None
```

x 座標におけるすべての関数の中で最小値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | クエリ座標。 |

**戻り値**

``x`` をカバーするすべての保存済み関数の最小値、または該当する関数が存在しない場合は ``None``。ゼロや符号付き 64 ビット範囲外の値を含む、あらゆる整数が有効な結果となります。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | x が登録済みの座標でない場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.datastructure import LiChaoTree

tree = LiChaoTree([0, 1, 2])
tree.get_min(1) is None  # => True
tree.add_segment(0, 2**63 - 1, 1, 2)
tree.get_min(1)  # => 9223372036854775807
tree.get_min(2) is None  # => True
```

## `MonotoneConvexHullTrick`

[メソッド](#monotoneconvexhulltrick-メソッド) · [ソース](../convex.py#L191)

傾きとクエリが単調な場合に使う、デックを用いた Convex Hull Trick。

一次関数 ``f(x) = a x + b`` を保持します。最小値クエリには 2 つの単調性の条件があります。

- 追加する直線の傾きは単調であること。
- クエリで指定する x 座標は単調であること。

この条件下では、挿入とクエリはいずれも償却 ``O(1)`` で、単調性条件が使える場合は通常 `LiChaoTree` より高速です。

```python
MonotoneConvexHullTrick(slope_increasing: bool = False, query_increasing: bool = True)
```

単調性を利用する Convex Hull Trick を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `slope_increasing` | `bool` | 追加する直線の傾きが単調非減少かどうか。 |
| `query_increasing` | `bool` | クエリで指定する x 座標が単調非減少かどうか。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 傾きの変化とクエリ座標の変化が同じ向きに設定されている場合。 |

**構築時間** — O(1)

**空間計算量** — O(n)

**使用例**

```python
from cplib.datastructure import MonotoneConvexHullTrick

cht = MonotoneConvexHullTrick()
cht.add_line(3, 1)
cht.add_line(1, 5)
cht.get_min(0)  # => 1
```

### `MonotoneConvexHullTrick` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_line`](#monotoneconvexhulltrickadd_line) | 直線 ``f(x) = a x + b`` を追加します。 | 償却 O(1) 時間 |
| [`get_min`](#monotoneconvexhulltrickget_min) | x における最小値を返します。 | 償却 O(1) 時間 |

### `MonotoneConvexHullTrick.add_line`

[MonotoneConvexHullTrick のメソッド](#monotoneconvexhulltrick-メソッド) · [ソース](../convex.py#L252)

```python
add_line(a: int, b: int) -> None
```

直線 ``f(x) = a x + b`` を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 直線の傾き。 |
| `b` | `int` | 直線の切片。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 傾きが指定した単調性を満たさない場合。 |

**時間計算量** — 償却 O(1) 時間

### `MonotoneConvexHullTrick.get_min`

[MonotoneConvexHullTrick のメソッド](#monotoneconvexhulltrick-メソッド) · [ソース](../convex.py#L284)

```python
get_min(x: int) -> int
```

x における最小値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | クエリの対象となる点。 |

**戻り値** — 登録済みのすべての直線が ``x`` で取る値のうち、最小のもの。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 直線が存在しない場合、またはクエリの単調性に違反する場合。 |

**時間計算量** — 償却 O(1) 時間
