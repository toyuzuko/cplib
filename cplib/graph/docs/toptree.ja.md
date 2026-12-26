<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.toptree

[English](toptree.md)

[パッケージガイド](../README.ja.md) · [ソース](../toptree.py)

[`TopTree`](#toptree) · [`StaticTopTree`](#statictoptree) · [`StaticTopTreeWithEdges`](#statictoptreewithedges) · [`TopTreeWithEdges`](#toptreewithedges)

## `TopTree`

[メソッド](#toptree-メソッド) · [ソース](../toptree.py#L22) · [Library Checker · dynamic_tree_vertex_add_subtree_sum.toptree](../../../test/library_checker/dynamic_tree_vertex_add_subtree_sum.toptree.test.py) · [Library Checker · dynamic_tree_vertex_set_path_composite.toptree](../../../test/library_checker/dynamic_tree_vertex_set_path_composite.toptree.test.py)

辺の連結・切断と頂点の値の一点更新に対応しながら、森の木 DP を管理します。

優先パスを compress 用のスプレイ木で表し、各頂点には仮想的な枝をまとめる rake 用のスプレイ木も持たせます。RerootingLinkCutTree と異なり、枝を取り除く際に逆元を必要としません。そのため ``rake`` には最大値を取る演算など任意の可換モノイド演算が使えます。``compress`` は結合的で、パス上の順序を保ちます。

コールバックは一貫した木 DP を定義する必要があります。優先パスや括弧付けが変わっても答えが変わってはいけません。互いに無関係なコールバックの結合性だけでは不十分です。``add_vertex`` は仮想枝を付けた 1 頂点のパスクラスタを作り、``add_edge`` はパスクラスタを親への寄与に変換します。1 頂点クラスタの値はパス反転で変わりません。コールバックは引数を変更してはいけません。返した集約値は内部で共有される場合があります。

``path_cluster_value`` はパスから分岐する部分木も含めて計算します。コールバックでその寄与を無視すれば、パス上の値だけを使って積を求められます。遅延伝播による区間更新には対応していません。頂点と辺の値を別々に扱うには、辺を内部的に追加の頂点で表す `TopTreeWithEdges` を使います。

```python
TopTree(
    values: Sequence[ValueT],
    point_identity: PointT,
    add_vertex: Callable[[PointT, ValueT], PathT],
    add_edge: Callable[[PathT], PointT],
    rake: Callable[[PointT, PointT], PointT],
    compress: Callable[[PathT, PathT], PathT],
)
```

初期値ごとに、その値を持つ孤立頂点を 1 つ作ります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[ValueT]` | 頂点の初期値（空列も可）。 |
| `point_identity` | `PointT` | 仮想枝の集約に使う単位元。 |
| `add_vertex` | `Callable[[PointT, ValueT], PathT]` | ``(point, value) -> path`` のコールバック。 |
| `add_edge` | `Callable[[PathT], PointT]` | ``path -> point`` のコールバック。 |
| `rake` | `Callable[[PointT, PointT], PointT]` | 可換な点クラスタの結合。逆演算は不要です。 |
| `compress` | `Callable[[PathT, PathT], PathT]` | 順序を保ってパスクラスタを連結します。 |

**構築時間** — コールバックが O(1) の場合、O(n)。

**空間計算量**

頂点の値と集約値のサイズが一定なら O(n)。rake 用の領域を再利用するため、クエリを繰り返しても使用量は増えません。

**使用例**

逆演算を使わずに、非負の頂点の値の最大値を管理する例です。

```python
from cplib.graph import TopTree

tree = TopTree([2, 7, 3], 0, max, lambda path: path, max, max)
tree.link(child=1, parent=0)
tree.link(child=2, parent=1)
tree.tree_value(0)  # => 7
tree.set(1, 1)
tree.tree_value(0)  # => 3
tree.subtree_value(1)  # => 3
tree.cut(1, 2)
tree.tree_value(0), tree.tree_value(2)  # => (2, 3)
```

### `TopTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`access`](#toptreeaccess) | 表現木の根から ``vertex`` までを 1 本の優先パスにまとめます。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`reroot`](#toptreereroot) | 頂点を表現木の根にします。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`link`](#toptreelink) | 子側の連結成分でその子を根にしてから、parent の下につなぎます。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`cut`](#toptreecut) | 既存の辺を、端点の順序を問わず切断します。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`cut_parent`](#toptreecut_parent) | 子を現在の親から切り離します。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`same`](#toptreesame) | 表現木の根を維持したまま連結性を確認します。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`root`](#toptreeroot) | 変更を加えずに表現木の根を返します。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`parent`](#toptreeparent) | 根を維持したまま、表現木における親を返します。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`set`](#toptreeset) | 表現木の根を保ったまま頂点の値を置き換えます。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`get`](#toptreeget) | 頂点の値を返します。 | O(1). |
| [`tree_value`](#toptreetree_value) | 頂点を根にしたときの木全体の DP 値を返します。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`subtree_value`](#toptreesubtree_value) | 表現木の部分木の DP 値を返します。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |
| [`path_cluster_value`](#toptreepath_cluster_value) | 仮想枝を含む、u から v への向きを保ったクラスタを返します。 | コールバックが O(1) の場合、償却計算量 O(log n)。 |

### `TopTree.access`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L328)

```python
access(vertex: int) -> int
```

表現木の根から ``vertex`` までを 1 本の優先パスにまとめます。

表現木の根は維持され、vertex は補助木の根になります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 頂点番号。 |

**戻り値**

RerootingLinkCutTree.access と同じく、優先パスをつなぐ際に最後に処理した頂点。木の根とは限りません。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.reroot`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L350)

```python
reroot(vertex: int) -> None
```

頂点を表現木の根にします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 新しい根となる頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.link`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L370)

```python
link(child: int, parent: int) -> None
```

子側の連結成分でその子を根にしてから、parent の下につなぎます。

親側の連結成分の元の根は維持されます。拒否された操作では、木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 接続前に根を変更する連結成分内の端点。 |
| `parent` | `int` | 根を維持する別の連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | 頂点がすでに連結している場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.cut`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L403)

```python
cut(u: int, v: int) -> None
```

既存の辺を、端点の順序を問わず切断します。

結果の木はそれぞれ u と v を根とします。失敗した操作では木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 辺の一方の端点。 |
| `v` | `int` | 辺のもう一方の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | 辺が存在しない場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.cut_parent`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L450)

```python
cut_parent(child: int) -> None
```

子を現在の親から切り離します。

子が新しい根となり、親側の連結成分では元の根を保ちます。切断が拒否されたときは木の構造、値、表現木の根は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `child` | `int` | 親との間の辺を削除する頂点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 子が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | 子がすでに根の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.same`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L479)

```python
same(u: int, v: int) -> bool
```

表現木の根を維持したまま連結性を確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の頂点。 |
| `v` | `int` | 2 つ目の頂点。 |

**戻り値** — 頂点が同じ木に属するかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.root`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L503)

```python
root(vertex: int) -> int
```

変更を加えずに表現木の根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 指定された連結成分内の頂点。 |

**戻り値** — 表現木の根となる頂点番号。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.parent`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L530)

```python
parent(vertex: int) -> int
```

根を維持したまま、表現木における親を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 親を取得する頂点。 |

**戻り値** — 親頂点の番号。頂点が表現木の根なら -1。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.set`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L560)

```python
set(vertex: int, value: ValueT) -> None
```

表現木の根を保ったまま頂点の値を置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 更新する頂点。 |
| `value` | `ValueT` | 新しい値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.get`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L585)

```python
get(vertex: int) -> ValueT
```

頂点の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 調べる頂点。 |

**戻り値** — 現在の値をコピーせずに返します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — O(1).

### `TopTree.tree_value`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L604)

```python
tree_value(vertex: int) -> PathT
```

頂点を根にしたときの木全体の DP 値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 表現木の根にする頂点。この変更は保持されます。 |

**戻り値**

vertex を根とする木全体のパスクラスタの値。根での答えは DP で定義したフィールドから取り出します。ほかのフィールドは現在の優先パスの情報を表すことがあります。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.subtree_value`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L635)

```python
subtree_value(vertex: int, root: int | None = None) -> PathT
```

表現木の部分木の DP 値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 結果に含める、対象部分木の根。 |
| `root` | `int \| None` | 表現木の新しい根として指定する同じ木の頂点（省略可）。変更した根は処理後も維持されます。省略時は現在の根を保ちます。 |

**戻り値** — 祖先と親側から入る辺を除いた部分木の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点番号が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | 根と頂点が非連結の場合。表現木の根は維持されます。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

### `TopTree.path_cluster_value`

[TopTree のメソッド](#toptree-メソッド) · [ソース](../toptree.py#L662)

```python
path_cluster_value(u: int, v: int) -> PathT
```

仮想枝を含む、u から v への向きを保ったクラスタを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 始点と新しい表現木の根。根の変更は保持されます。 |
| `v` | `int` | 同じ木に属する終点。 |

**戻り値** — 経路外の枝の寄与を含む、順序付きパスクラスタ DP。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの頂点が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | u と v が非連結の場合。表現木の根は維持されます。 |

**時間計算量** — コールバックが O(1) の場合、償却計算量 O(log n)。

## `StaticTopTree`

[メソッド](#statictoptree-メソッド) · [ソース](../toptree.py#L842)

根と構造が固定された木で、頂点を更新しながら木 DP を管理します。

コールバックは `TopTree` と同じです。``add_vertex(point, value)`` は頂点クラスタを作り、``add_edge(path)`` は子パスを点に変換し、``rake`` は点を結合し、``compress`` は親から子へのパスを連結します。``point_identity`` は ``rake`` の単位元です。コールバックは引数を変更してはいけません。

静的版では根と優先パスを固定します。部分木が最大の子を先頭に移した後、rake で結合するときは他の子の順序を保つため、rake は可換でなくても構いません。静的版と動的版でコールバックを共用するには、可換な rake と、優先パスの分解方法によらず同じ答えを返す演算を指定します。

クラスタは部分木の重みで平衡化されます。長い重パスが入れ子になった木でも、各頂点のクラスタ祖先数は O(log n) です。構築に使った `Tree` は、その後に再構築したり変更したりしないでください。辺にも値を持たせる場合は `StaticTopTreeWithEdges` を使えます。

```python
StaticTopTree(
    tree: Tree,
    values: Sequence[ValueT],
    point_identity: PointT,
    add_vertex: Callable[[PointT, ValueT], PathT],
    add_edge: Callable[[PathT], PointT],
    rake: Callable[[PointT, PointT], PointT],
    compress: Callable[[PathT, PathT], PathT],
)
```

重み付きかつ順序を保つ rake・compress クラスタを構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 木の構造と根を固定した構築済み根付き木。 |
| `values` | `Sequence[ValueT]` | 頂点ごとの初期値。 |
| `point_identity` | `PointT` | 枝が空集合の場合の rake の単位元。 |
| `add_vertex` | `Callable[[PointT, ValueT], PathT]` | ``(point, value) -> path`` のコールバック。 |
| `add_edge` | `Callable[[PathT], PointT]` | ``path -> point`` のコールバック。 |
| `rake` | `Callable[[PointT, PointT], PointT]` | point_identity を単位元とする結合的な点併合。 |
| `compress` | `Callable[[PathT, PathT], PathT]` | 結合的で順序を保つ経路併合。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木が未構築、または初期値の個数が不正な場合。 |

**構築時間** — コールバックが O(1) の場合、O(n)。

**空間計算量** — 値と集約値のサイズが O(1) の場合、O(n)。

**使用例**

```python
from cplib.graph import StaticTopTree, Tree

from cplib.graph.base import Node
from operator import add
graph = Tree(2)
graph.add_edge(Node(0), Node(1))
graph.build(Node(0))
tree = StaticTopTree(graph, [2, 3], 0, add, lambda path: path, add, add)
tree.tree_value(), tree.subtree_value(1)  # => (5, 3)
tree.set(1, 7)
tree.get(1), tree.tree_value()  # => (7, 9)
```

### `StaticTopTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set`](#statictoptreeset) | 頂点の値を置き換え、祖先クラスタを更新します。 | コールバックが O(1) の場合、O(log n)。 |
| [`get`](#statictoptreeget) | 頂点の値をコピーせずに返します。 | O(1). |
| [`tree_value`](#statictoptreetree_value) | 固定した根に対する木全体のクラスタ値を返します。 | O(1). |
| [`subtree_value`](#statictoptreesubtree_value) | 根を固定した木の部分木について、クラスタ値を返します。 | コールバックが O(1) の場合、O(log n)。 |

### `StaticTopTree.set`

[StaticTopTree のメソッド](#statictoptree-メソッド) · [ソース](../toptree.py#L902)

```python
set(vertex: int, value: ValueT) -> None
```

頂点の値を置き換え、祖先クラスタを更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 更新する頂点。 |
| `value` | `ValueT` | 新しい値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、O(log n)。

### `StaticTopTree.get`

[StaticTopTree のメソッド](#statictoptree-メソッド) · [ソース](../toptree.py#L920)

```python
get(vertex: int) -> ValueT
```

頂点の値をコピーせずに返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 調べる頂点。 |

**戻り値** — 現在の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が [0, n) の範囲外の場合。 |

**時間計算量** — O(1).

### `StaticTopTree.tree_value`

[StaticTopTree のメソッド](#statictoptree-メソッド) · [ソース](../toptree.py#L939)

```python
tree_value() -> PathT
```

固定した根に対する木全体のクラスタ値を返します。

**戻り値** — 木全体のパスクラスタ。答えを保持するフィールドは DP の定義によって異なります。

**時間計算量** — O(1).

### `StaticTopTree.subtree_value`

[StaticTopTree のメソッド](#statictoptree-メソッド) · [ソース](../toptree.py#L950)

```python
subtree_value(vertex: int) -> PathT
```

根を固定した木の部分木について、クラスタ値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 結果に含める、対象部分木の根。 |

**戻り値** — 祖先と親側から入る辺を除いた部分木クラスタ。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、O(log n)。

## `StaticTopTreeWithEdges`

[メソッド](#statictoptreewithedges-メソッド) · [ソース](../toptree.py#L970) · [Library Checker · point_set_tree_path_composite_sum_fixed_root.static_top_tree](../../../test/library_checker/point_set_tree_path_composite_sum_fixed_root.static_top_tree.test.py)

根と木の構造を固定し、頂点と辺にそれぞれ値を持たせて木 DP の結果を管理します。

コールバックは TopTreeWithEdges と共通です。辺は両端点の間にある追加の頂点とみなします。根が固定なので、枝のない辺のクラスタを子頂点のクラスタと直接 compress で結合できます。展開した Tree や追加のクラスタ階層の領域は確保しません。

この実装で辺のコールバックに渡されるのは point_identity です。動的版ではパスの変化に伴って仮想部分木の集約値が渡されることもあります。どちらの分解でも同じ DP になるように定義してください。コールバックは引数を変更してはいけません。rake は StaticTopTree と同様に軽い辺でつながる子の順序を保ちます。動的版との互換性が必要なら rake を可換にしてください。構築後に渡した Tree を再構築したり変更したりしないでください。

```python
StaticTopTreeWithEdges(
    tree: Tree,
    vertex_values: Sequence[VertexValueT],
    edge_values: Sequence[EdgeValueT],
    point_identity: PointT,
    vertex_cluster: Callable[[PointT, VertexValueT], PathT],
    edge_cluster: Callable[[PointT, EdgeValueT], PathT],
    add_edge: Callable[[PathT], PointT],
    rake: Callable[[PointT, PointT], PointT],
    compress: Callable[[PathT, PathT], PathT],
)
```

頂点の値と辺の値に別々の型を使う木 DP を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 木の構造と根が固定された構築済み根付き木。 |
| `vertex_values` | `Sequence[VertexValueT]` | 頂点 [0, n) の初期値。 |
| `edge_values` | `Sequence[EdgeValueT]` | 木の辺 ID 順に並べた初期値。 |
| `point_identity` | `PointT` | 枝が空集合の場合の rake の単位元。 |
| `vertex_cluster` | `Callable[[PointT, VertexValueT], PathT]` | (point, vertex_value) -> path のコールバック。 |
| `edge_cluster` | `Callable[[PointT, EdgeValueT], PathT]` | 辺ノード用のコールバック (point, edge_value) -> path。 |
| `add_edge` | `Callable[[PathT], PointT]` | 経路の集約値を点への寄与に変換するコールバック。 |
| `rake` | `Callable[[PointT, PointT], PointT]` | 点の結合演算は結合的である必要があり、動的 DP では可換性も必要です。 |
| `compress` | `Callable[[PathT, PathT], PathT]` | 結合的で順序を保つ経路併合。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木が未構築の場合、または初期値の個数が不正な場合。 |

**構築時間** — コールバックが O(1) の場合、O(n)。

**空間計算量** — 頂点や辺の値と集約値のサイズが一定なら O(n)。

**使用例**

```python
from cplib.graph import StaticTopTreeWithEdges, Tree

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build()
from operator import add
top = StaticTopTreeWithEdges(
    tree, [1, 2, 3], [4, 5], 0, add, add, lambda path: path, add, add,
)
top.set_edge(0, 7)
top.tree_value()  # => 18
```

### `StaticTopTreeWithEdges` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_vertex`](#statictoptreewithedgesset_vertex) | 木の構造や根を変えずに頂点の値を置き換えます。 | コールバックが O(1) の場合、O(log n)。 |
| [`get_vertex`](#statictoptreewithedgesget_vertex) | 頂点の値をコピーせずに返します。 | O(1). |
| [`set_edge`](#statictoptreewithedgesset_edge) | 木の構造や根を変えずに辺の値を置き換えます。 | コールバックが O(1) の場合、O(log n)。 |
| [`get_edge`](#statictoptreewithedgesget_edge) | 辺の値をコピーせずに返します。 | O(1). |
| [`tree_value`](#statictoptreewithedgestree_value) | 根を固定した木全体の DP クラスタを返します。 | O(1). |
| [`subtree_value`](#statictoptreewithedgessubtree_value) | 親側から入る辺を除いた部分木のクラスタを返します。 | コールバックが O(1) の場合、O(log n)。 |

### `StaticTopTreeWithEdges.set_vertex`

[StaticTopTreeWithEdges のメソッド](#statictoptreewithedges-メソッド) · [ソース](../toptree.py#L1046)

```python
set_vertex(vertex: int, value: VertexValueT) -> None
```

木の構造や根を変えずに頂点の値を置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 元の頂点番号。 |
| `value` | `VertexValueT` | 新しい値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、O(log n)。

### `StaticTopTreeWithEdges.get_vertex`

[StaticTopTreeWithEdges のメソッド](#statictoptreewithedges-メソッド) · [ソース](../toptree.py#L1067)

```python
get_vertex(vertex: int) -> VertexValueT
```

頂点の値をコピーせずに返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 元の頂点番号。 |

**戻り値** — 現在の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が [0, n) の範囲外の場合。 |

**時間計算量** — O(1).

### `StaticTopTreeWithEdges.set_edge`

[StaticTopTreeWithEdges のメソッド](#statictoptreewithedges-メソッド) · [ソース](../toptree.py#L1086)

```python
set_edge(edge_id: int, value: EdgeValueT) -> None
```

木の構造や根を変えずに辺の値を置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 辺スロットの番号。 |
| `value` | `EdgeValueT` | 新しい値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | edge_id が [0, m) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、O(log n)。

### `StaticTopTreeWithEdges.get_edge`

[StaticTopTreeWithEdges のメソッド](#statictoptreewithedges-メソッド) · [ソース](../toptree.py#L1108)

```python
get_edge(edge_id: int) -> EdgeValueT
```

辺の値をコピーせずに返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 辺スロットの番号。 |

**戻り値** — 現在の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | edge_id が [0, m) の範囲外の場合。 |

**時間計算量** — O(1).

### `StaticTopTreeWithEdges.tree_value`

[StaticTopTreeWithEdges のメソッド](#statictoptreewithedges-メソッド) · [ソース](../toptree.py#L1127)

```python
tree_value() -> PathT
```

根を固定した木全体の DP クラスタを返します。

**戻り値** — 木全体のパスクラスタ。DP の定義で答えを格納するフィールドから結果を取り出します。

**時間計算量** — O(1).

### `StaticTopTreeWithEdges.subtree_value`

[StaticTopTreeWithEdges のメソッド](#statictoptreewithedges-メソッド) · [ソース](../toptree.py#L1138)

```python
subtree_value(vertex: int) -> PathT
```

親側から入る辺を除いた部分木のクラスタを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 対象部分木の根である元の頂点。 |

**戻り値** — 根を固定した木の部分木のクラスタ。その部分木の頂点と内部の辺を含みます。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、O(log n)。

## `TopTreeWithEdges`

[メソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1161) · [Library Checker · dynamic_tree_vertex_add_subtree_sum.edge_toptree](../../../test/library_checker/dynamic_tree_vertex_add_subtree_sum.edge_toptree.test.py) · [Library Checker · point_set_tree_path_composite_sum.toptree](../../../test/library_checker/point_set_tree_path_composite_sum.toptree.test.py)

頂点と辺の値を分けて扱う動的木 DP を管理します。

各辺を内部頂点 1 つで表します。頂点用と辺用のコールバックは、向きを反転しても値が変わらない 1 ノードのクラスタを作り、TopTree と同じ add_edge、rake、compress で扱えるようにする必要があります。rake は可換モノイド演算で、逆演算は不要です。コールバックは引数を変更してはいけません。元の辺は無向なので、edge_cluster はどちらの端点から見ても同じ演算を表す必要があります。

各辺には入力順に固定の ID を割り当てます。`cut_edge` で切り離した辺は、値を保持したまま `link_edge` でつなぎ直せます。公開 API の頂点番号は元の頂点だけを指し、辺を表す内部ノードは含みません。木の構造を変える操作に失敗しても、根、木の構造、各頂点と辺の値は変わりません。

```python
TopTreeWithEdges(
    vertex_values: Sequence[VertexValueT],
    edges: Sequence[tuple[int, int]],
    edge_values: Sequence[EdgeValueT],
    point_identity: PointT,
    vertex_cluster: Callable[[PointT, VertexValueT], PathT],
    edge_cluster: Callable[[PointT, EdgeValueT], PathT],
    add_edge: Callable[[PathT], PointT],
    rake: Callable[[PointT, PointT], PointT],
    compress: Callable[[PathT, PathT], PathT],
)
```

頂点の値と辺の値に別々の型を使う木 DP を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex_values` | `Sequence[VertexValueT]` | 頂点 [0, n) の初期値。 |
| `edges` | `Sequence[tuple[int, int]]` | 初期状態の無向の森を構成する辺を辺 ID 順に並べたもの。各 (u, v) を入力順に処理し、v が属する成分の根を保ったまま、u の成分を v の下につなぎます。 |
| `edge_values` | `Sequence[EdgeValueT]` | 辺スロットごとの初期値。 |
| `point_identity` | `PointT` | 枝が空集合の場合の rake の単位元。 |
| `vertex_cluster` | `Callable[[PointT, VertexValueT], PathT]` | (point, vertex_value) -> path のコールバック。 |
| `edge_cluster` | `Callable[[PointT, EdgeValueT], PathT]` | 辺ノード用のコールバック (point, edge_value) -> path。 |
| `add_edge` | `Callable[[PathT], PointT]` | 経路の集約値を点への寄与に変換するコールバック。 |
| `rake` | `Callable[[PointT, PointT], PointT]` | 点の結合演算は結合的である必要があり、動的 DP では可換性も必要です。 |
| `compress` | `Callable[[PathT, PathT], PathT]` | 結合的で順序を保つ経路併合。 |

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 端点が [0, n) の範囲外の場合。 |
| `ValueError` | 辺の本数と初期値の個数が一致しない場合、または辺が閉路を作る場合。 |

**構築時間** — コールバックが O(1) の場合、O(n + m log(n + m))。

**空間計算量** — 元の頂点数を n、辺スロットの数を m として O(n + m)。値のサイズは O(1) とします。

**使用例**

```python
from cplib.graph import TopTreeWithEdges

from operator import add
tree = TopTreeWithEdges([2, 3], [(0, 1)], [10], 0,
                        add, add, lambda path: path, add, add)
tree.tree_value(0), tree.subtree_value(1)  # => (15, 3)
tree.cut_edge(0)
tree.set_edge(0, 20)
tree.get_edge(0), tree.same(0, 1)  # => (20, False)
tree.link_edge(0, child=1, parent=0)
tree.tree_value(0)  # => 25
```

### `TopTreeWithEdges` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_vertex`](#toptreewithedgesset_vertex) | 木の構造や根を変えずに頂点の値を置き換えます。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`get_vertex`](#toptreewithedgesget_vertex) | 頂点の値をコピーせずに返します。 | O(1). |
| [`set_edge`](#toptreewithedgesset_edge) | 木の構造や根を変えずに辺の値を置き換えます。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`get_edge`](#toptreewithedgesget_edge) | 辺の値をコピーせずに返します。 | O(1). |
| [`cut_edge`](#toptreewithedgescut_edge) | 辺スロットを切り離し、保存された端点をそれぞれの連結成分の根にします。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`link_edge`](#toptreewithedgeslink_edge) | 切り離した辺スロットを再利用して 2 つの連結成分をつなぎます。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`same`](#toptreewithedgessame) | 元の 2 頂点が連結しているかどうかを調べます。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`root`](#toptreewithedgesroot) | 変更を加えずに表現木の根を返します。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`parent`](#toptreewithedgesparent) | 内部の辺ノードを飛ばして、表現木における親を返します。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`reroot`](#toptreewithedgesreroot) | 元の頂点を表現木の根にします。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`tree_value`](#toptreewithedgestree_value) | 頂点を根にしたときの木全体の DP 値を返します。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`subtree_value`](#toptreewithedgessubtree_value) | 親側から入る辺を除いた部分木 DP を返します。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |
| [`path_cluster_value`](#toptreewithedgespath_cluster_value) | 経路外の枝を含む、向きを保った u から v へのクラスタを返します。 | コールバックが O(1) の場合、償却 O(log(n + m))。 |

### `TopTreeWithEdges.set_vertex`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1240)

```python
set_vertex(vertex: int, value: VertexValueT) -> None
```

木の構造や根を変えずに頂点の値を置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 元の頂点番号。 |
| `value` | `VertexValueT` | 新しい値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.get_vertex`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1261)

```python
get_vertex(vertex: int) -> VertexValueT
```

頂点の値をコピーせずに返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 元の頂点番号。 |

**戻り値** — 現在の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 頂点が [0, n) の範囲外の場合。 |

**時間計算量** — O(1).

### `TopTreeWithEdges.set_edge`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1280)

```python
set_edge(edge_id: int, value: EdgeValueT) -> None
```

木の構造や根を変えずに辺の値を置き換えます。

切り離した辺スロットの値は保持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 辺スロットの番号。 |
| `value` | `EdgeValueT` | 新しい値。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | edge_id が [0, m) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.get_edge`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1304)

```python
get_edge(edge_id: int) -> EdgeValueT
```

コピーせずに辺の値を返します。切り離されたスロットは元の値を保持します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 辺スロットの番号。 |

**戻り値** — 現在の値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | edge_id が [0, m) の範囲外の場合。 |

**時間計算量** — O(1).

### `TopTreeWithEdges.cut_edge`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1323)

```python
cut_edge(edge_id: int) -> None
```

辺スロットを切り離し、保存された端点をそれぞれの連結成分の根にします。

切り離した辺の ID と値は `link_edge` で再利用できます。登録された辺 `(u, v)` を切ると、分かれた 2 つの連結成分の根はそれぞれ `u` と `v` になります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 切り離す辺のスロット。現在つながっている辺を指定します。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | edge_id が [0, m) の範囲外の場合。 |
| `ValueError` | スロットがすでに切り離されている場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.link_edge`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1353)

```python
link_edge(edge_id: int, child: int, parent: int) -> None
```

切り離した辺スロットを再利用して 2 つの連結成分をつなぎます。

child 側の連結成分の根を child に変更し、parent の下につなぎます。parent 側の表現木の根は変わりません。記録される端点は (child, parent) になり、辺の値はそのまま保持されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `edge_id` | `int` | 再利用する切り離し済みの辺スロット。 |
| `child` | `int` | 根を変更する連結成分内の端点。 |
| `parent` | `int` | 根を維持する連結成分内の端点。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 辺または頂点の番号が有効範囲外の場合。 |
| `ValueError` | スロットが使用中の場合、または端点が連結している場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.same`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1388)

```python
same(u: int, v: int) -> bool
```

元の 2 頂点が連結しているかどうかを調べます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の元の頂点。 |
| `v` | `int` | 2 つ目の元の頂点。 |

**戻り値** — u と v が同じ木に属するかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 元の頂点番号が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.root`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1408)

```python
root(vertex: int) -> int
```

変更を加えずに表現木の根を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 調べる元の頂点。 |

**戻り値** — 連結成分の根である元の頂点の番号。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 元の頂点番号が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.parent`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1427)

```python
parent(vertex: int) -> int
```

内部の辺ノードを飛ばして、表現木における親を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 調べる元の頂点。 |

**戻り値** — 元の親頂点。連結成分の根では -1。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 元の頂点番号が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.reroot`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1447)

```python
reroot(vertex: int) -> None
```

元の頂点を表現木の根にします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 新しい根を設定します。変更は以後も保持されます。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 元の頂点番号が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.tree_value`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1466)

```python
tree_value(vertex: int) -> PathT
```

頂点を根にしたときの木全体の DP 値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 新しい根を設定します。変更は以後も保持されます。 |

**戻り値**

連結成分内の全頂点と全辺の値を含む木全体のクラスタ。答えを格納するフィールドは DP の定義によって異なります。ほかのフィールドはパスの情報を表すことがあります。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 元の頂点番号が [0, n) の範囲外の場合。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.subtree_value`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1486)

```python
subtree_value(vertex: int, root: int | None = None) -> PathT
```

親側から入る辺を除いた部分木 DP を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | 対象部分木の根である元の頂点。 |
| `root` | `int \| None` | 表現木の新しい根（省略可）。変更に成功した場合は、その根を処理後も使います。 |

**戻り値** — 部分木の頂点と内部辺を含むクラスタ。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 元の頂点番号が [0, n) の範囲外の場合。 |
| `ValueError` | 根と頂点が非連結の場合。表現木の根は維持されます。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。

### `TopTreeWithEdges.path_cluster_value`

[TopTreeWithEdges のメソッド](#toptreewithedges-メソッド) · [ソース](../toptree.py#L1507)

```python
path_cluster_value(u: int, v: int) -> PathT
```

経路外の枝を含む、向きを保った u から v へのクラスタを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | パスの始点と新しい根。変更は保持されます。 |
| `v` | `int` | 同じ木に属する経路の終点。 |

**戻り値** — 頂点・辺・枝の寄与を含む、順序付きパスクラスタ。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 元の頂点番号が [0, n) の範囲外の場合。 |
| `ValueError` | u と v が非連結の場合。表現木の根は維持されます。 |

**時間計算量** — コールバックが O(1) の場合、償却 O(log(n + m))。
