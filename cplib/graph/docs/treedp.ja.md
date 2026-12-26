<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.treedp

[English](treedp.md)

[パッケージガイド](../README.ja.md) · [ソース](../treedp.py)

[`rerooting_dp`](#rerooting_dp) · [`FixedRootTreeDP`](#fixedroottreedp)

## `rerooting_dp`

[ソース](../treedp.py#L19) · [Library Checker · tree_path_composite_sum](../../../test/library_checker/tree_path_composite_sum.test.py)

全方位木 DP で全頂点を根とした場合の DP 値を求めます。

```python
rerooting_dp(
    tree: Tree,
    ie: ValueT,
    merge: Callable[[ValueT, ValueT], ValueT],
    put_edge: Callable[[ValueT, EdgeNum], ValueT],
    put_vertex: Callable[[ValueT, Node], ValueT],
) -> list[ValueT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 全方位木 DP を実行する構築済み根付き木。 |
| `ie` | `ValueT` | ``merge`` の単位元。 |
| `merge` | `Callable[[ValueT, ValueT], ValueT]` | 隣接頂点からの寄与を隣接リスト順に集約する結合的な演算。可換性は不要です。 |
| `put_edge` | `Callable[[ValueT, EdgeNum], ValueT]` | 子の DP 値を、その子との間の辺を通した寄与に変換します。 |
| `put_vertex` | `Callable[[ValueT, Node], ValueT]` | 各頂点について、寄与をまとめた値からその頂点の DP 値を確定します。 |

**戻り値**

list[ValueT]: 各頂点を根としたときの DP の答え。``tree`` を構築するときに選んだ根には依存しません。

**注意点**

各辺について両方向の寄与を 1 回ずつ求めます。頂点間で中間値を共有するため、コールバックでは引数を変更しないでください。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``tree`` がまだ構築されていない場合。 |

**時間計算量**

- ``O(n)`` となります。各コールバックが ``O(1)`` の時間で実行されると仮定した場合です。

**空間計算量**

- ``O(n)``

**計算量の記号** — ``n`` は頂点数です。

**使用例**

```python
from cplib.graph import Tree, rerooting_dp

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build(0)
rerooting_dp(tree, 0, max, lambda value, _edge: value + 1, lambda value, _vertex: value)  # => [2, 1, 2]
```

## `FixedRootTreeDP`

[メソッド](#fixedroottreedp-メソッド) · [ソース](../treedp.py#L121) · [Library Checker · point_set_tree_path_composite_sum_fixed_root.generic](../../../test/library_checker/point_set_tree_path_composite_sum_fixed_root.generic.test.py)

根と構造が固定された木で、頂点や辺の値の更新に応じて DP 値を管理します。

構築後は木の構造と表現木の根を固定します。古い寄与を取り除くときにその位置を考慮しないため、``merge`` は ``value_identity`` を単位元、``inv`` を逆演算とする可換群の演算である必要があります。

各頂点で次の 3 つを組み合わせる木 DP に使います。

1. その頂点自身の値
2. すべての軽い子からの寄与を 1 つにまとめた値
3. 重い子をたどるパスからの寄与を表す変換

重パスごとに変換を合成する二分木を構築します。各頂点の重みは、その頂点自身と軽い子の部分木に含まれる全頂点の合計です。この重みに応じて二分木を平衡化することで、1 回の更新に必要な合成回数を全重パスの合計で ``O(log n)`` に抑えます。軽い辺からの寄与は保存して再利用します。入力の木は固定し、コールバックでは引数を変更しないでください。

各コールバックの役割は次のとおりです。

- ``put_vertex(vertex_value, vertex) -> ValueT`` は、頂点自身の値からその頂点の DP の初期値を求めます。
- ``put_edge(child_value, edge_value, edge_id) -> ValueT`` は、子の部分木の DP 値を親への寄与に変換します。
- ``merge(left, right) -> ValueT``：可換群演算で寄与を結合します。
- ``inv(value) -> ValueT`` は、`merge` に関する `value` の逆元を返します。更新前の寄与を集約値から取り除くときに使います。
- ``make_transform(...) -> TransformT``：頂点に格納する重パス遷移を構築します。
- ``compose`` と ``apply`` は重パス上の遷移をそれぞれ合成、評価します。

固定根のパス合成和、根付き木上のアフィン DP、ある子を特別扱いし残りの子を独立に統合できる問題などに使えます。

```python
FixedRootTreeDP(
    tree: Tree,
    vertex_values: Sequence[VertexValueT],
    edge_values: Sequence[EdgeValueT],
    value_identity: ValueT,
    merge: Callable[[ValueT, ValueT], ValueT],
    inv: Callable[[ValueT], ValueT],
    put_vertex: Callable[[VertexValueT, Node], ValueT],
    put_edge: Callable[[ValueT, EdgeValueT, EdgeNum], ValueT],
    transform_identity: TransformT,
    compose: Callable[[TransformT, TransformT], TransformT],
    apply: Callable[[TransformT, ValueT], ValueT],
    make_transform: Callable[[VertexValueT, ValueT, Node, EdgeValueT | None, EdgeNum | None], TransformT],
)
```

根を固定した動的 DP クエリに備え、根付き木を前処理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 構築済みの根付き木。``tree`` の根を DP の根として固定します。 |
| `vertex_values` | `Sequence[VertexValueT]` | 頂点番号順に並べた各頂点の初期値。 |
| `edge_values` | `Sequence[EdgeValueT]` | 辺番号順に並べた各辺の初期値。 |
| `value_identity` | `ValueT` | ``merge`` の単位元。 |
| `merge` | `Callable[[ValueT, ValueT], ValueT]` | ``ValueT`` 型の子の寄与を結合する二項演算。結合的かつ可換で、単位元は ``value_identity``、逆演算は ``inv`` である必要があります。 |
| `inv` | `Callable[[ValueT], ValueT]` | ``merge`` に関する逆元を返す関数。軽い子からの寄与をまとめた集約値から、更新前の寄与を 1 つ取り除くために使います。 |
| `put_vertex` | `Callable[[VertexValueT, Node], ValueT]` | 子からの寄与を加える前に、各頂点の値をその頂点の DP の初期値に変換します。 |
| `put_edge` | `Callable[[ValueT, EdgeValueT, EdgeNum], ValueT]` | 子の部分木の DP 値を、辺を通した親への寄与に変換します。 |
| `transform_identity` | `TransformT` | ``compose`` の単位元。 |
| `compose` | `Callable[[TransformT, TransformT], TransformT]` | 重パス上の変換を合成する結合的な演算。``compose(upper, lower)`` は ``lower`` を適用した後に ``upper`` を適用する変換を返します。 |
| `apply` | `Callable[[TransformT, ValueT], ValueT]` | ``ValueT`` の値に合成済みの重パス変換を適用します。 |
| `make_transform` | `Callable[[VertexValueT, ValueT, Node, EdgeValueT \| None, EdgeNum \| None], TransformT]` | 各頂点に格納する変換を構築します。引数は順に (1) 頂点自身のデータ、(2) ``put_vertex`` が返す頂点の初期値にすべての軽い子からの寄与を併合した値、(3) 頂点番号、(4) 重い辺のデータ、(5) 重い辺の番号です。重い子がない場合、(4) と (5) にはそれぞれ ``None`` が渡されます。重い子の DP 値にこの変換を適用した結果は、その子からの ``put_edge`` の寄与と第 2 引数を併合した値である必要があります。重い子がない場合は ``value_identity`` に適用した結果が第 2 引数と一致する必要があります。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``tree`` がまだ構築されていない場合。 |
| `ValueError` | ``vertex_values`` または ``edge_values`` のサイズが不正な場合。 |

**構築時間** — O(n)

**空間計算量**

- ``O(n)``

**計算量の記号**

``n`` は頂点の数です。各コールバック関数は ``O(1)`` の時間で実行されると仮定します。

**使用例**

```python
from cplib.graph import FixedRootTreeDP, Tree

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build()
from operator import add, neg
dp = FixedRootTreeDP(
    tree, [1, 2, 3], [4, 5], value_identity=0, merge=add, inv=neg,
    put_vertex=lambda value, v: value, put_edge=lambda s, w, e: s + w,
    transform_identity=0, compose=add, apply=add,
    make_transform=lambda value, base, v, w, e: base + (w or 0),
)
dp.set_vertex(2, 6)
dp.subtree_value(1), dp.tree_value()  # => (13, 18)
```

### `FixedRootTreeDP` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_vertex`](#fixedroottreedpset_vertex) | 頂点の値を上書きし、依存する DP 値を更新します。 | O(log n) |
| [`get_vertex`](#fixedroottreedpget_vertex) | 頂点に現在格納されている値を返します。 | O(1) |
| [`set_edge`](#fixedroottreedpset_edge) | 辺の値を上書きし、依存する DP 値を更新します。 | O(log n) |
| [`get_edge`](#fixedroottreedpget_edge) | 辺に現在格納されている値を返します。 | O(1) |
| [`subtree_value`](#fixedroottreedpsubtree_value) | ``vertex`` を根とする部分木の現在の DP 値を返します。 | O(log n) |
| [`tree_value`](#fixedroottreedptree_value) | 木全体の現在の DP 値を返します。 | O(1) |

### `FixedRootTreeDP.set_vertex`

[FixedRootTreeDP のメソッド](#fixedroottreedp-メソッド) · [ソース](../treedp.py#L377)

```python
set_vertex(vertex: int, value: VertexValueT) -> None
```

頂点の値を上書きし、依存する DP 値を更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 更新する頂点。 |
| `value` | `VertexValueT` | その頂点に設定する新しい値。 |

**戻り値** — ``None``.

**時間計算量** — O(log n)

### `FixedRootTreeDP.get_vertex`

[FixedRootTreeDP のメソッド](#fixedroottreedp-メソッド) · [ソース](../treedp.py#L398)

```python
get_vertex(vertex: int) -> VertexValueT
```

頂点に現在格納されている値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | クエリ対象の頂点。 |

**戻り値** — ``vertex`` に現在設定されている値（``VertexValueT``）。

**時間計算量** — O(1)

### `FixedRootTreeDP.set_edge`

[FixedRootTreeDP のメソッド](#fixedroottreedp-メソッド) · [ソース](../treedp.py#L413)

```python
set_edge(edge_id: int, value: EdgeValueT) -> None
```

辺の値を上書きし、依存する DP 値を更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 更新する辺。 |
| `value` | `EdgeValueT` | その辺に設定する新しい値。 |

**戻り値** — ``None``.

**時間計算量** — O(log n)

### `FixedRootTreeDP.get_edge`

[FixedRootTreeDP のメソッド](#fixedroottreedp-メソッド) · [ソース](../treedp.py#L434)

```python
get_edge(edge_id: int) -> EdgeValueT
```

辺に現在格納されている値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | クエリ対象の辺。 |

**戻り値** — ``edge_id`` に現在設定されている値（``EdgeValueT``）。

**時間計算量** — O(1)

### `FixedRootTreeDP.subtree_value`

[FixedRootTreeDP のメソッド](#fixedroottreedp-メソッド) · [ソース](../treedp.py#L449)

```python
subtree_value(vertex: int) -> ValueT
```

``vertex`` を根とする部分木の現在の DP 値を返します。

根は固定したまま、親から入る辺を除いた部分木の値を返します。重パスの先頭では保存済みの値を ``O(1)`` で取得できます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | クエリ対象の部分木の根。 |

**戻り値** — ValueT：``vertex`` を根とする部分木に現在割り当てられている DP 値。

**時間計算量** — O(log n)

### `FixedRootTreeDP.tree_value`

[FixedRootTreeDP のメソッド](#fixedroottreedp-メソッド) · [ソース](../treedp.py#L478)

```python
tree_value() -> ValueT
```

木全体の現在の DP 値を返します。

**戻り値** — ValueT：``tree`` の固定根における DP 値。

**時間計算量** — O(1)
