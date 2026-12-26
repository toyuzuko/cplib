<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.treequery

[English](treequery.md)

[パッケージガイド](../README.ja.md) · [ソース](../treequery.py)

[`DSUOnTree`](#dsuontree) · [`VirtualTreeResult`](#virtualtreeresult) · [`VirtualTreeBuilder`](#virtualtreebuilder) · [`TreePathQuery`](#treepathquery) · [`RangeContourSum`](#rangecontoursum) · [`RangeContourAdd`](#rangecontouradd)

## `DSUOnTree`

[メソッド](#dsuontree-メソッド) · [ソース](../treequery.py#L22)

根付き木の部分木クエリを繰り返し処理する実行クラス。

DSU on Tree（sack 法）は、対象の頂点集合に対する集計状態を 1 つ更新しながら各部分木クエリに答えます。``add(v)`` で頂点を追加し、``remove(v)`` で頂点を削除し、``answer(v)`` で頂点 ``v`` の答えを取り出すように、3 つのコールバックを指定します。

``run()`` は、``answer(v)`` の呼び出し時の集計対象が v の部分木の頂点とちょうど一致する順序で、各コールバックを呼び出します。例えば次のような部分木の集計に使えます。

- 各部分木に含まれる色の種類数
- 各部分木における最大頻度
- 部分木の頂点に対する和、カウンターなどの変更可能な集約値

```python
DSUOnTree(tree: Tree)
```

DSU on Tree の走査用に根付き木を前処理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 根付き木構造です。``tree.build()`` メソッドはすでに呼び出されている必要があります。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木がまだ構築されていない場合。 |

**構築時間**

- ``O(n)``

| 属性 | 説明 |
| --- | --- |
| `euler` | 頂点のオイラーツアー順。 |
| `tin` | ``euler`` における各頂点の開始時刻。 |
| `tout` | 半開区間の右端を表す、``euler`` における各頂点の退出時刻。 |
| `heavy` | 各頂点の重い子。葉では ``-1``。 |

**計算量の記号** — n：木の頂点数。

**空間計算量**

- ``O(n)``

**使用例**

各部分木に含まれる色の種類を数えます。

```python
from cplib.graph import DSUOnTree, Node, Tree

tree = Tree(5)
tree.add_edge(Node(0), Node(1))
tree.add_edge(Node(0), Node(2))
tree.add_edge(Node(1), Node(3))
tree.add_edge(Node(1), Node(4))
tree.build(Node(0))
colors = [1, 2, 1, 2, 3]
freq: dict[int, int] = {}
distinct = [0]
solver = DSUOnTree[int](tree)
def add(v: Node) -> None:
    color = colors[v]
    freq[color] = freq.get(color, 0) + 1
    if freq[color] == 1:
        distinct[0] += 1
def remove(v: Node) -> None:
    color = colors[v]
    freq[color] -= 1
    if freq[color] == 0:
        distinct[0] -= 1
        del freq[color]
def answer(_: Node) -> int:
    return distinct[0]
solver.run(add, remove, answer)  # => [3, 2, 1, 1, 1]
```

### `DSUOnTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`subtree_range`](#dsuontreesubtree_range) | 部分木のオイラーツアー区間を返します。 | ``O(1)`` |
| [`run`](#dsuontreerun) | DSU on Tree の走査を実行し、結果を集めます。 | コールバックの呼び出し回数は合計 ``O(n log n)``。計算時間には各コールバック自体の実行時間も加わります。 |

### `DSUOnTree.subtree_range`

[DSUOnTree のメソッド](#dsuontree-メソッド) · [ソース](../treequery.py#L128)

```python
subtree_range(v: Node) -> tuple[int, int]
```

部分木のオイラーツアー区間を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | 部分木の根。 |

**戻り値** — ``euler[l:r]`` が部分木の頂点にちょうど対応する組 ``(l, r)``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が ``[0, n)`` の範囲外の場合。 |

**時間計算量**

- ``O(1)``

### `DSUOnTree.run`

[DSUOnTree のメソッド](#dsuontree-メソッド) · [ソース](../treequery.py#L148)

```python
run(
    add: Callable[[Node], None],
    remove: Callable[[Node], None],
    answer: Callable[[Node], ValueT],
) -> list[ValueT]
```

DSU on Tree の走査を実行し、結果を集めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `add` | `Callable[[Node], None]` | 集計対象に頂点を 1 つ追加します。 |
| `remove` | `Callable[[Node], None]` | 集計対象から頂点を 1 つ削除します。 |
| `answer` | `Callable[[Node], ValueT]` | 部分木全体を追加してから、その根の頂点の結果を返します。この時点の集計対象は、その部分木の頂点とちょうど一致します。 |

**戻り値** — ``res[v] = answer(v)`` を満たすリスト ``res``。

**時間計算量**

- コールバックの呼び出し回数は合計 ``O(n log n)``。計算時間には各コールバック自体の実行時間も加わります。

**使用例**

```python
from cplib.graph import DSUOnTree, Node, Tree

tree = Tree(2)
tree.add_edge(Node(0), Node(1))
tree.build(Node(0))
solver = DSUOnTree[int](tree)
active = set()
solver.run(active.add, active.remove, lambda v: len(active))  # => [2, 1]
```

## `VirtualTreeResult`

[ソース](../treequery.py#L215)

仮想木の構築結果。

```python
VirtualTreeResult(tree: Tree, original: list[Node], virtual_id: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `tree` | 仮想ノード番号で表した縮約根付き木。 |
| `original` | ``original[i]`` は仮想ノード ``i`` に対応する元の頂点です。 |
| `virtual_id` | ``virtual_id[v]`` は元の頂点 ``v`` の仮想ノード番号です。結果に含まれない場合は ``-1``。 |

返す木は、元の木の経路の長さを辺の重みとして保持します。

**空間計算量**

- ``O(n + k)``。``n`` は元の頂点数、``k`` は仮想ノード数です。``virtual_id`` の長さは常に ``n`` です。

**使用例**

```python
from cplib.graph import Tree, VirtualTreeBuilder

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(0, 2)
tree.build()
result = VirtualTreeBuilder(tree).build([1, 2])
sorted(result.original)  # The LCA is included.  => [0, 1, 2]
```

## `VirtualTreeBuilder`

[メソッド](#virtualtreebuilder-メソッド) · [ソース](../treequery.py#L247)

1 つの根付き木に対する部分集合クエリから仮想木を繰り返し構築します。

根付き木を 1 回前処理すると、以下の操作を利用できます。

- 最小共通祖先（LCA）クエリ
- ``tin`` / ``tout`` による DFS 順のソート
- LCA を自動で追加した縮約木の構築。

```python
VirtualTreeBuilder(tree: Tree)
```

今後の仮想木クエリに備えて、根付き木を前処理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | ``Tree.build()`` で構築した根付き木。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木がまだ構築されていない場合。 |

**構築時間**

- ``O(n)``

| 属性 | 説明 |
| --- | --- |
| `tree` | 元の根付き木。 |
| `root` | 元の木の根。 |
| `hld` | 最小共通祖先（LCA）クエリに使う重軽分解。 |
| `depth` | 元の各頂点の深さ。 |
| `order` | 元の頂点の DFS 順。 |
| `tin` | ``order`` における各頂点の入場時刻。 |
| `tout` | 各頂点の終了時刻（半開区間の終端）。 |

**空間計算量**

- ``O(n)``。n は元の木の頂点数です。

**使用例**

```python
from cplib.graph import Node, Tree, VirtualTreeBuilder

tree = Tree(10)
tree.add_edge(Node(0), Node(1))
tree.add_edge(Node(0), Node(2))
tree.add_edge(Node(1), Node(3))
tree.add_edge(Node(1), Node(4))
tree.add_edge(Node(3), Node(5))
tree.add_edge(Node(3), Node(6))
tree.add_edge(Node(2), Node(7))
tree.add_edge(Node(7), Node(8))
tree.add_edge(Node(7), Node(9))
tree.build(Node(0))
builder = VirtualTreeBuilder(tree)
result = builder.build([Node(5), Node(6), Node(8), Node(9)])
result.original  # => [0, 3, 5, 6, 7, 8, 9]
```

### `VirtualTreeBuilder` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`lca`](#virtualtreebuilderlca) | 2 頂点の最小共通祖先を返します。 | ``O(log n)`` |
| [`build`](#virtualtreebuilderbuild) | 指定頂点が誘導する仮想木を構築します。 | 元の頂点数を ``n``、入力の長さを ``k`` として ``O(n + k log k + k log n)``。入力が空でも、元の全頂点に対応する ``virtual_id`` の構築には ``O(n)`` かかります。 |

### `VirtualTreeBuilder.lca`

[VirtualTreeBuilder のメソッド](#virtualtreebuilder-メソッド) · [ソース](../treequery.py#L314)

```python
lca(u: int, v: int) -> int
```

2 頂点の最小共通祖先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 1 つ目の頂点。 |
| `v` | `int` | 2 つ目の頂点。 |

**戻り値** — ``u`` と ``v`` の最小共通祖先。

**時間計算量**

- ``O(log n)``

### `VirtualTreeBuilder.build`

[VirtualTreeBuilder のメソッド](#virtualtreebuilder-メソッド) · [ソース](../treequery.py#L332)

```python
build(vertices: Sequence[int]) -> VirtualTreeResult
```

指定頂点が誘導する仮想木を構築します。

入力頂点の重複を除いて DFS 順に並べ、頂点をつなぐために必要な LCA を加えます。その結果に含まれる頂点のうち、元の木で根に最も近い頂点を返す木の根にします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertices` | `Sequence[int]` | 縮約木に残す頂点。 |

**戻り値**

縮約木と、元の頂点 ID と仮想ノード ID の相互対応を含む ``VirtualTreeResult``。入力が空の場合は、未構築の ``Tree(0)``、空の ``original``、全要素が ``-1`` の長さ ``n`` の ``virtual_id`` を返します。

**時間計算量**

- 元の頂点数を ``n``、入力の長さを ``k`` として ``O(n + k log k + k log n)``。入力が空でも、元の全頂点に対応する ``virtual_id`` の構築には ``O(n)`` かかります。

**空間計算量**

- 返される対応配列を含めて ``O(n + k)``。

## `TreePathQuery`

[メソッド](#treepathquery-メソッド) · [ソース](../treequery.py#L434) · [Library Checker · vertex_add_path_sum](../../../test/library_checker/vertex_add_path_sum.test.py) · [Library Checker · vertex_set_path_composite](../../../test/library_checker/vertex_set_path_composite.test.py)

静的な根付き木のパス・部分木集約を扱います。

値は頂点または辺に格納できます。内部では HLD 順に配置し、セグメント木に順方向・逆方向の積を保持することで、パスクエリの向きを扱います。

```python
TreePathQuery(
    tree: Tree,
    values: Sequence[ValueT],
    op: Callable[[ValueT, ValueT], ValueT],
    e: ValueT,
    edge_query: bool = False,
)
```

静的な木のパスクエリ用データ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 構築済みの根付き木。 |
| `values` | `Sequence[ValueT]` | 初期値。頂点クエリの場合は長さが ``tree.n``、辺クエリの場合は ``tree.m`` である必要があります。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 格納した値を集約する結合的な演算。 |
| `e` | `ValueT` | ``op`` の単位元。 |
| `edge_query` | `bool` | ``False`` なら頂点に値を格納し、``True`` なら辺に格納します。後者ではパス・部分木クエリも辺を対象に解釈します。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``tree`` が未構築の場合、または ``values`` の長さが不正な場合。 |

**構築時間** — O(n)

**空間計算量**

- ``O(n)``

**計算量の記号** — ``n`` は頂点数です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木が未構築の場合、または values の長さが正しくない場合。 |

**使用例**

```python
from cplib.graph import Tree, TreePathQuery

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build()
from operator import add
query = TreePathQuery(tree, [1, 2, 3], add, 0)
query.set(1, 5)
query.path_prod(0, 2), query.subtree_prod(1)  # => (9, 8)
```

### `TreePathQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set`](#treepathqueryset) | 保存された頂点値または辺の値を上書きします。 | O(log n) |
| [`get`](#treepathqueryget) | 保存された頂点値または辺の値を返します。 | O(log n) |
| [`path_prod`](#treepathquerypath_prod) | ``u`` と ``v`` の間の単純パス上の値を集約します。 | O(log^2 n) |
| [`subtree_prod`](#treepathquerysubtree_prod) | ``vertex`` を根とする部分木の値を HLD 順に集約します。 | O(log n) |

### `TreePathQuery.set`

[TreePathQuery のメソッド](#treepathquery-メソッド) · [ソース](../treequery.py#L539)

```python
set(index: int, value: ValueT) -> None
```

保存された頂点値または辺の値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | ``edge_query`` に応じて頂点番号または辺番号。 |
| `value` | `ValueT` | 新しい格納値。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `TreePathQuery.get`

[TreePathQuery のメソッド](#treepathquery-メソッド) · [ソース](../treequery.py#L556)

```python
get(index: int) -> ValueT
```

保存された頂点値または辺の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | ``edge_query`` に応じて頂点番号または辺番号。 |

**戻り値** — ValueT：``index`` に格納された値。

**時間計算量** — O(log n)

### `TreePathQuery.path_prod`

[TreePathQuery のメソッド](#treepathquery-メソッド) · [ソース](../treequery.py#L572)

```python
path_prod(u: int, v: int) -> ValueT
```

``u`` と ``v`` の間の単純パス上の値を集約します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `int` | 経路の一方の端点。 |
| `v` | `int` | 経路のもう一方の端点。 |

**戻り値** — ``u`` から ``v`` に向かう順にパス上の値を集約した結果（ValueT）。

**時間計算量** — O(log^2 n)

### `TreePathQuery.subtree_prod`

[TreePathQuery のメソッド](#treepathquery-メソッド) · [ソース](../treequery.py#L626)

```python
subtree_prod(vertex: int) -> ValueT
```

``vertex`` を根とする部分木の値を HLD 順に集約します。

非可換な演算も使えます。集約の順序は HLD 順での位置の昇順です。頂点番号や隣接リストの並び順とは異なる場合があります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vertex` | `int` | クエリ対象の部分木の根。 |

**戻り値**

ValueT：``vertex`` の部分木における集約値。辺クエリモードでは、``vertex`` の親からの辺を除きます。

**時間計算量** — O(log n)

## `RangeContourSum`

[メソッド](#rangecontoursum-メソッド) · [ソース](../treequery.py#L667) · [Library Checker · vertex_add_range_contour_sum_on_tree](../../../test/library_checker/vertex_add_range_contour_sum_on_tree.test.py)

木上の一点加算と、距離の範囲で指定した頂点の集約。

クエリ ``aggregate(v, l, r)`` は、``v`` からの距離が半開区間 ``[l, r)`` にあるすべての頂点の値を集約します。更新は頂点 1 つへの一点加算です。

距離とは、経路上の辺の数を指します。保存されている辺の重みは無視されます。集約演算は可換群を形成する必要があります。

重心の子成分ごとに、重心からの距離別の集約値を Fenwick 木に格納します。子成分が 2 個以下なら、照会元の頂点を含まない側を直接参照できます。3 個以上なら全体の集約値から照会元を含む成分の寄与を引きます。

```python
RangeContourSum(
    tree: Tree,
    values: Sequence[ValueT],
    op: Callable[[ValueT, ValueT], ValueT],
    inv: Callable[[ValueT], ValueT],
    e: ValueT,
)
```

距離の範囲で指定した頂点の値を集約するデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 構築済みの根付き木。 |
| `values` | `Sequence[ValueT]` | 頂点番号順の初期頂点値。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 集約に使う可換群演算。 |
| `inv` | `Callable[[ValueT], ValueT]` | ``op`` に関する逆演算。 |
| `e` | `ValueT` | ``op`` の単位元。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``len(values)`` が ``tree.n`` と等しくない場合。 |

**構築時間** — O(n log n)

**空間計算量**

- ``O(n log n)``

**計算量の記号** — ``n`` は頂点数です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | len(values) が tree.n と異なる場合。 |

**使用例**

```python
from cplib.graph import RangeContourSum, Tree

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build()
from operator import add, neg
query = RangeContourSum(tree, [1, 2, 3], add, neg, 0)
query.aggregate(1, 1, 2)  # Vertices at distance one from vertex 1.  => 4
```

### `RangeContourSum` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#rangecontoursumadd) | 頂点 1 つに ``value`` を加えます。 | O(log^2 n) |
| [`get`](#rangecontoursumget) | 頂点に格納された現在値を返します。 | O(1) |
| [`set`](#rangecontoursumset) | 頂点の値を上書きします。 | O(log^2 n) |
| [`aggregate`](#rangecontoursumaggregate) | ``v`` からの距離が指定範囲内の頂点の値を集約します。 | O(log^2 n) |

### `RangeContourSum.add`

[RangeContourSum のメソッド](#rangecontoursum-メソッド) · [ソース](../treequery.py#L813)

```python
add(v: int, value: ValueT) -> None
```

頂点 1 つに ``value`` を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 更新する頂点。 |
| `value` | `ValueT` | ``op`` による増分。 |

**戻り値** — ``None``.

**時間計算量** — O(log^2 n)

### `RangeContourSum.get`

[RangeContourSum のメソッド](#rangecontoursum-メソッド) · [ソース](../treequery.py#L835)

```python
get(v: int) -> ValueT
```

頂点に格納された現在値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 頂点番号。 |

**戻り値** — 現在の頂点値。

**時間計算量** — O(1)

### `RangeContourSum.set`

[RangeContourSum のメソッド](#rangecontoursum-メソッド) · [ソース](../treequery.py#L850)

```python
set(v: int, value: ValueT) -> None
```

頂点の値を上書きします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 頂点番号。 |
| `value` | `ValueT` | 新しい頂点値。 |

**戻り値** — ``None``.

**時間計算量** — O(log^2 n)

### `RangeContourSum.aggregate`

[RangeContourSum のメソッド](#rangecontoursum-メソッド) · [ソース](../treequery.py#L866)

```python
aggregate(v: int, l: int, r: int) -> ValueT
```

``v`` からの距離が指定範囲内の頂点の値を集約します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 中心となる頂点。 |
| `l` | `int` | パスの辺数で測る距離の下限。この値と同じ距離も含めます。 |
| `r` | `int` | パスの辺数で測る距離の上限。この値と同じ距離は含めません。 |

**戻り値**

ValueT: ``v`` からのパスに含まれる辺数が ``l`` 以上 ``r`` 未満の全頂点の集約値。

**時間計算量** — O(log^2 n)

## `RangeContourAdd`

[メソッド](#rangecontouradd-メソッド) · [ソース](../treequery.py#L918) · [Library Checker · vertex_get_range_contour_add_on_tree](../../../test/library_checker/vertex_get_range_contour_add_on_tree.test.py)

木上で距離の範囲を指定する加算と一点取得。

``add(v, l, r, value)`` は、``v`` からの距離が ``[l, r)`` に入る各頂点に ``value`` を加えます。クエリでは、これまでの加算をすべて反映した頂点 1 つの値を返します。

距離とは、経路上に存在する辺の数を指します。格納されている辺の重みは無視されます。累積演算は可換群を形成する必要があります。

各重心からの距離を添字とする差分配列を Fenwick 木で管理します。子成分が 2 個以下なら対象となる子成分を直接更新します。3 個以上なら全体に加算し、加算の中心となる頂点を含む子成分でその加算を打ち消します。

```python
RangeContourAdd(
    tree: Tree,
    values: Sequence[ValueT],
    op: Callable[[ValueT, ValueT], ValueT],
    inv: Callable[[ValueT], ValueT],
    e: ValueT,
)
```

距離の範囲で指定した頂点に加算するデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 構築済みの根付き木。 |
| `values` | `Sequence[ValueT]` | 頂点番号順の初期頂点値。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 累積に使う可換群演算。 |
| `inv` | `Callable[[ValueT], ValueT]` | ``op`` に関する逆演算。 |
| `e` | `ValueT` | ``op`` の単位元。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``len(values)`` が ``tree.n`` と等しくない場合。 |

**構築時間** — O(n log n)

**空間計算量**

- ``O(n log n)``

**計算量の記号** — ``n`` は頂点数です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | len(values) が tree.n と異なる場合。 |

**使用例**

```python
from cplib.graph import RangeContourAdd, Tree

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build()
from operator import add, neg
query = RangeContourAdd(tree, [1, 2, 3], add, neg, 0)
query.add(1, 1, 2, 10)
[query.get(v) for v in range(3)]  # => [11, 2, 13]
```

### `RangeContourAdd` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#rangecontouraddadd) | ``v`` からの距離が ``[l, r)`` の範囲内にあるすべての頂点に ``value`` を加えます。 | O(log^2 n) |
| [`get`](#rangecontouraddget) | 頂点に格納された現在値を返します。 | O(log^2 n) |

### `RangeContourAdd.add`

[RangeContourAdd のメソッド](#rangecontouradd-メソッド) · [ソース](../treequery.py#L1044)

```python
add(v: int, l: int, r: int, value: ValueT) -> None
```

``v`` からの距離が ``[l, r)`` の範囲内にあるすべての頂点に ``value`` を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 距離範囲を指定して加算するときの中心の頂点。 |
| `l` | `int` | パスの辺数で測る距離の下限。この値と同じ距離も含めます。 |
| `r` | `int` | パスの辺数で測る距離の上限。この値と同じ距離は含めません。 |
| `value` | `ValueT` | 対象の各頂点に加える値。 |

**戻り値** — ``None``.

**時間計算量** — O(log^2 n)

### `RangeContourAdd.get`

[RangeContourAdd のメソッド](#rangecontouradd-メソッド) · [ソース](../treequery.py#L1095)

```python
get(v: int) -> ValueT
```

頂点に格納された現在値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `int` | 頂点番号。 |

**戻り値** — 現在の頂点値。

**時間計算量** — O(log^2 n)
