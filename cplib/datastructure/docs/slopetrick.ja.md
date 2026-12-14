<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.slopetrick

[English](slopetrick.md)

[パッケージガイド](../README.ja.md) · [ソース](../slopetrick.py)

[`SlopeTrick`](#slopetrick)

## `SlopeTrick`

[メソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L23)

Slope Trick で凸区分線形関数を管理します。

初期状態では、実数全体で一定値 ``minimum`` を取ります。競技プログラミングでよく使う次の操作に対応します。

- ``max(x - a, 0)`` を加算します。
- ``max(a - x, 0)`` を加算します。
- ``abs(x - a)`` を加算します。
- 関数を水平方向にシフトします。
- スライディングウィンドウ最小値を取得する

関数は内部で次の形に表されます：

``minimum + sum(max(li - x, 0)) + sum(max(x - ri, 0))``

折れ点 ``li`` と ``ri`` は、オフセットを遅延適用する 2 つのヒープで管理します。初期状態では実数全体で最小値を取るため、``minimum_interval()`` は ``(None, None)`` を返します。

n は保持中の折れ点数です。ヒンジを 1 つ追加すると折れ点は最大 1 つ、add_abs では 2 つ増えます。計算量は整数演算を定数時間として数えます。

```python
SlopeTrick(minimum: int = 0)
```

定数関数として初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `minimum` | `int` | 実数全体で取る初期の定数値。 |

**構築時間** — O(1)

**空間計算量** — O(n)

**使用例**

```python
from cplib.datastructure import SlopeTrick

st = SlopeTrick()
st.add_abs(3)
st.add_x_minus_a(5)
st.minimum()  # => 0
st.minimum_interval()  # => (3, 3)
```

### `SlopeTrick` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_const`](#slopetrickadd_const) | 格納された関数に定数を加えます。 | O(1) |
| [`add_x_minus_a`](#slopetrickadd_x_minus_a) | 保持している関数に ``max(x - a, 0)`` を加算します。 | O(log n) |
| [`add_a_minus_x`](#slopetrickadd_a_minus_x) | 保持している関数に ``max(a - x, 0)`` を加算します。 | O(log n) |
| [`add_abs`](#slopetrickadd_abs) | 格納された関数に ``abs(x - a)`` を加えます。 | O(log n) |
| [`shift`](#slopetrickshift) | 関数を ``g(x) = f(x - delta)`` に平行移動します。 | O(1) |
| [`sliding_window_min`](#slopetricksliding_window_min) | 関数をスライディングウィンドウ最小値に置き換えます。 | O(1) |
| [`prefix_min`](#slopetrickprefix_min) | 関数を ``g(x) = min_{y <= x} f(y)`` に置き換えます。 | O(n) |
| [`suffix_min`](#slopetricksuffix_min) | 関数を ``g(x) = min_{y >= x} f(y)`` に置き換えます。 | O(n) |
| [`minimum`](#slopetrickminimum) | 格納された関数の最小値を返します。 | O(1) |
| [`minimum_interval`](#slopetrickminimum_interval) | 最小値を取る区間を返します。 | O(1) |
| [`evaluate`](#slopetrickevaluate) | 格納された関数を 1 点で評価します。 | O(n) |

### `SlopeTrick.add_const`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L102)

```python
add_const(value: int) -> None
```

格納された関数に定数を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `int` | 加算する定数値。 |

**戻り値** — なし。

**時間計算量** — O(1)

### `SlopeTrick.add_x_minus_a`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L117)

```python
add_x_minus_a(a: int) -> None
```

保持している関数に ``max(x - a, 0)`` を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 折れ線関数の折れ点。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `SlopeTrick.add_a_minus_x`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L138)

```python
add_a_minus_x(a: int) -> None
```

保持している関数に ``max(a - x, 0)`` を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 折れ線関数の折れ点。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `SlopeTrick.add_abs`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L159)

```python
add_abs(a: int) -> None
```

格納された関数に ``abs(x - a)`` を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 絶対値項の中心。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `SlopeTrick.shift`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L175)

```python
shift(delta: int) -> None
```

関数を ``g(x) = f(x - delta)`` に平行移動します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `delta` | `int` | 水平方向のシフト量。 |

**戻り値** — なし。

**時間計算量** — O(1)

### `SlopeTrick.sliding_window_min`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L191)

```python
sliding_window_min(left: int, right: int) -> None
```

関数をスライディングウィンドウ最小値に置き換えます。

新しい関数は次のとおりです：

``g(x) = min_{x - right <= y <= x - left} f(y)``

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `int` | 許容オフセット区間の左端。 |
| `right` | `int` | 許容オフセット区間の右端。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``left > right`` の場合。 |

**戻り値** — なし。

**時間計算量** — O(1)

### `SlopeTrick.prefix_min`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L217)

```python
prefix_min() -> None
```

関数を ``g(x) = min_{y <= x} f(y)`` に置き換えます。

右側のヒープを捨て、関数の増加部分を削除します。

**戻り値** — なし。

**時間計算量** — O(n)

### `SlopeTrick.suffix_min`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L231)

```python
suffix_min() -> None
```

関数を ``g(x) = min_{y >= x} f(y)`` に置き換えます。

左のヒープを破棄し、関数の減少部分を削除します。

**戻り値** — なし。

**時間計算量** — O(n)

### `SlopeTrick.minimum`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L245)

```python
minimum() -> int
```

格納された関数の最小値を返します。

**戻り値** — 最小関数値。

**時間計算量** — O(1)

### `SlopeTrick.minimum_interval`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L257)

```python
minimum_interval() -> tuple[int | None, int | None]
```

最小値を取る区間を返します。

**戻り値**

最小値を取る閉区間の両端を表す組 ``(left, right)``。``None`` はその側に区間の端がないことを表します。

**時間計算量** — O(1)

### `SlopeTrick.evaluate`

[SlopeTrick のメソッド](#slopetrick-メソッド) · [ソース](../slopetrick.py#L270)

```python
evaluate(x: int) -> int
```

格納された関数を 1 点で評価します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | クエリの対象となる点。 |

**戻り値** — ``x`` における関数の厳密な値。

**時間計算量** — O(n)
