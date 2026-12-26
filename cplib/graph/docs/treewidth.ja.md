<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.treewidth

[English](treewidth.md)

[パッケージガイド](../README.ja.md) · [ソース](../treewidth.py)

[`TreeDecomposition`](#treedecomposition) · [`tree_decomposition`](#tree_decomposition) · [`FrontierConnectivity`](#frontierconnectivity) · [`connected_grid_dp`](#connected_grid_dp)

## `TreeDecomposition`

[メソッド](#treedecomposition-メソッド) · [ソース](../treewidth.py#L15)

消去順に頂点ごとに 1 個のバッグを持つ木分解です。

バッグ i の先頭は手順 i で消去する頂点です。残りは親との共通部分で、消去順に並んでいます。親の番号は子より大きく、最後のバッグが根で親は -1 です。別の連結成分は共通部分を空にして根につなぎます。

```python
TreeDecomposition(bags: tuple[tuple[int, ...], ...], parent: tuple[int, ...])
```

**空間計算量** — 頂点数 n、幅 w に対して O(n (w+1))。

### `TreeDecomposition` メソッド

| メンバー | 概要 |
| --- | --- |
| [`order`](#treedecompositionorder) | 消去順に頂点を返します。 |
| [`width`](#treedecompositionwidth) | 最大のバッグの大きさから 1 を引いた値を返します。空グラフでは -1 です。 |

### `TreeDecomposition.order`

[TreeDecomposition のメソッド](#treedecomposition-メソッド) · [ソース](../treewidth.py#L49)

```python
order: tuple[int, ...]
```

消去順に頂点を返します。

### `TreeDecomposition.width`

[TreeDecomposition のメソッド](#treedecomposition-メソッド) · [ソース](../treewidth.py#L54)

```python
width: int
```

最大のバッグの大きさから 1 を引いた値を返します。空グラフでは -1 です。

## `tree_decomposition`

[ソース](../treewidth.py#L70)

残る隣接頂点間に辺を補いながら木分解を構築します。

頂点数と無向辺列を graph.n と graph.edges のように渡します。多重辺と自己ループは結果に影響しません。消去順を順列で指定できます。省略時は現在の次数が最小の頂点を選び、同じ次数なら頂点番号が小さい方を優先します。幅が max_width を超えた場合は頂点番号順も試します。None は試した消去順で上限を超えたことを表します。幅の最小性は保証しません。

```python
tree_decomposition(
    n: int,
    edges: Iterable[tuple[int, int]],
    *,
    order: Iterable[int] | None = None,
    max_width: int | None = None,
) -> TreeDecomposition | None
```

**時間計算量**

辺数 m、試した消去順での消去時の最大次数 w に対して期待 O(n+m+n (w+1) (w+log(n+1)))。

**空間計算量** — O(n+m+n w).

**使用例**

```python
from cplib.graph import tree_decomposition

t = tree_decomposition(4, [(0, 1), (1, 2), (2, 3), (3, 0)])
t.width, t.bags[0], t.parent  # => (2, (0, 1, 3), (1, 2, 3, -1))
```

## `FrontierConnectivity`

[メソッド](#frontierconnectivity-メソッド) · [ソース](../treewidth.py#L148)

境界上の使用中のスロットを連結成分ごとに分けて管理します。

状態 ID は同じインスタンス内で使い、操作後も以前の ID を再利用できます。スロットのラベルは空きなら 0、頂点があれば正の整数です。同じ正のラベルは、グラフの処理済み部分でつながっていることを表します。完成済みの成分に関する情報は DP のキーに別途保持します。

```python
FrontierConnectivity(width: int)
```

0 始まりのスロットを持つ空の境界を作ります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | width が負の場合。 |

**構築時間** — O(w + 1)

| 属性 | 説明 |
| --- | --- |
| `width` | 使用可能なスロットの数。 |
| `empty` | すべてのラベルが 0 の状態の ID。 |

**空間計算量** — 境界の幅を w、これまでに現れた異なる状態の数を S として O((w + 1) S)。

**使用例**

```python
from cplib.graph import FrontierConnectivity

f = FrontierConnectivity(3)
s = f.introduce(f.empty, 0)
t = f.introduce(s, 2)
f.labels(t), f.labels(f.merge(t, 0, 2))  # => ((1, 0, 2), (1, 0, 1))
f.forget(s, 0) == (f.empty, True)  # => True
```

### `FrontierConnectivity` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`state`](#frontierconnectivitystate) | 正のラベルを出現順に振り直し、状態 ID を返します。 | 期待 O(w + 1)。 |
| [`labels`](#frontierconnectivitylabels) | 状態の正規化済みラベルを返します。 | O(1) |
| [`introduce`](#frontierconnectivityintroduce) | 空きスロットに孤立頂点を置き、新しい状態 ID を返します。 | 期待 O(w)。 |
| [`merge`](#frontierconnectivitymerge) | 使用中の 2 スロットの成分を併合し、新しい状態 ID を返します。 | 期待 O(w)。 |
| [`forget`](#frontierconnectivityforget) | スロットを空け、その成分が境界から消えたかを返します。 | 期待 O(w)。 |
| [`grid_step`](#frontierconnectivitygrid_step) | 上から下、各行では左から右に 4 近傍のグリッドを 1 マス進めます。 | 初回は期待 O(w)、キャッシュ済みの遷移は期待 O(1)。 |

### `FrontierConnectivity.state`

[FrontierConnectivity のメソッド](#frontierconnectivity-メソッド) · [ソース](../treewidth.py#L192)

```python
state(labels: Sequence[int]) -> int
```

正のラベルを出現順に振り直し、状態 ID を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ラベルの個数が width と異なるか、負のラベルがある場合。 |

**時間計算量** — 期待 O(w + 1)。

**使用例**

```python
from cplib.graph import FrontierConnectivity

f = FrontierConnectivity(4)
f.state([4, 0, 7, 4]) == f.state([1, 0, 2, 1])  # => True
```

### `FrontierConnectivity.labels`

[FrontierConnectivity のメソッド](#frontierconnectivity-メソッド) · [ソース](../treewidth.py#L220)

```python
labels(state: int) -> tuple[int, ...]
```

状態の正規化済みラベルを返します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 状態 ID が範囲外の場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.graph import FrontierConnectivity

f = FrontierConnectivity(4)
f.labels(f.state([4, 0, 7, 4]))  # => (1, 0, 2, 1)
```

### `FrontierConnectivity.introduce`

[FrontierConnectivity のメソッド](#frontierconnectivity-メソッド) · [ソース](../treewidth.py#L242)

```python
introduce(state: int, slot: int) -> int
```

空きスロットに孤立頂点を置き、新しい状態 ID を返します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 状態 ID またはスロットが範囲外の場合。 |
| `ValueError` | スロットが使用中の場合。 |

**時間計算量** — 期待 O(w)。

**使用例**

```python
from cplib.graph import FrontierConnectivity

f = FrontierConnectivity(2)
f.labels(f.introduce(f.empty, 1))  # => (0, 1)
```

### `FrontierConnectivity.merge`

[FrontierConnectivity のメソッド](#frontierconnectivity-メソッド) · [ソース](../treewidth.py#L264)

```python
merge(state: int, a: int, b: int) -> int
```

使用中の 2 スロットの成分を併合し、新しい状態 ID を返します。

すでに両頂点が連結なら ID は変わりません。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 状態 ID またはいずれかのスロットが範囲外の場合。 |
| `ValueError` | どちらかのスロットが空いている場合。 |

**時間計算量** — 期待 O(w)。

**使用例**

```python
from cplib.graph import FrontierConnectivity

f = FrontierConnectivity(3)
f.labels(f.merge(f.state([1, 2, 1]), 0, 1))  # => (1, 1, 1)
```

### `FrontierConnectivity.forget`

[FrontierConnectivity のメソッド](#frontierconnectivity-メソッド) · [ソース](../treewidth.py#L291)

```python
forget(state: int, slot: int) -> tuple[int, bool]
```

スロットを空け、その成分が境界から消えたかを返します。

頂点に接続するすべての辺を処理してからその頂点を境界から外します。外した頂点を経由していたほかの頂点同士のつながりは保たれます。

**戻り値** — 新しい状態 ID と、成分の最後のスロットを空けたときだけ真になるフラグ。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 状態 ID またはスロットが範囲外の場合。 |

**時間計算量** — 期待 O(w)。

**使用例**

```python
from cplib.graph import FrontierConnectivity

f = FrontierConnectivity(3)
s, closed = f.forget(f.state([1, 2, 1]), 0)
f.labels(s), closed  # => ((0, 1, 2), False)
f.forget(s, 1)[1]  # => True
```

### `FrontierConnectivity.grid_step`

[FrontierConnectivity のメソッド](#frontierconnectivity-メソッド) · [ソース](../treewidth.py#L322)

```python
grid_step(state: int, col: int, selected: bool) -> tuple[int, bool]
```

上から下、各行では左から右に 4 近傍のグリッドを 1 マス進めます。

真上のマスに対応するスロットを現在のマスで置き換えます。現在のマスを選ぶ場合、上と左の選択済みのマスとつなぎます。列 0 は新しい行の先頭です。ほかの成分が境界上に残る場合も、消えた成分があればフラグを立てます。

**戻り値** — 新しい状態 ID と、境界から消えた成分があるかを示すフラグ。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 状態 ID または列番号が範囲外の場合。 |

**時間計算量** — 初回は期待 O(w)、キャッシュ済みの遷移は期待 O(1)。

**使用例**

```python
from cplib.graph import FrontierConnectivity

f = FrontierConnectivity(3)
s = f.state([1, 2, 2])
f.labels(f.grid_step(s, 1, True)[0])  # => (1, 1, 1)
f.grid_step(s, 0, False)[1]  # => True
```

## `connected_grid_dp`

[ソース](../treewidth.py#L370)

幅の狭い長方形グリッドで、空でない 4 近傍連結なマス集合を集約します。

短辺を境界とし、列数が行数以下なら行ごと、それ以外では列ごとに走査します。各マスで選ぶかどうかを 1 回ずつ決めます。成分が完成した後は、残りのマスをすべて選ばずに進みます。

```python
connected_grid_dp(
    grid: Sequence[Sequence[T]],
    initial: ValueT,
    transition: Callable[[ValueT, T, bool], ValueT | None],
    combine: Callable[[ValueT, ValueT], ValueT],
) -> ValueT | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `Sequence[Sequence[T]]` | 各マスのデータを持つ長方形グリッド。 |
| `initial` | `ValueT` | 走査前の DP 値。None は実行不能を表すために予約されています。 |
| `transition` | `Callable[[ValueT, T, bool], ValueT \| None]` | (現在の値, マスのデータ, 選択するか) から次の値を求めます。その選択を禁止する場合は None を返します。 |
| `combine` | `Callable[[ValueT, ValueT], ValueT]` | 同じ状態に至る結果を min、max、加算などで集約します。 |

**戻り値** — 有効な選び方全体の集約値。選び方がなければ None。

**注意点**

コールバックは副作用のない関数にします。combine は結合的かつ可換である必要があります。None を候補なしとして、各遷移は集約の前後どちらで適用しても結果が一致する必要があります。状態数は短辺の長さに対して指数的に増えることがあります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グリッドの行の長さが不揃い、または initial が None の場合。 |

**時間計算量** — 長辺を h、短辺を w、異なる境界状態の総数を S とし、コールバックが定数時間なら期待 O(h w S + w² S)。

**空間計算量** — 空でないグリッドでは、入力とコールバック内のデータを除いて O(w S)。

**使用例**

```python
from cplib.graph import connected_grid_dp

def cost(total: int, cell: str, take: bool) -> int | None:
    if cell == '#':
        return total if take else None
    return total + int(take)
connected_grid_dp(['#.#', '...'], 0, cost, min)  # => 1
connected_grid_dp(['...'], 1, lambda ways, cell, take: ways, lambda a, b: a + b)  # => 6
```
