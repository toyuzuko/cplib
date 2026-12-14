<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.treedecomp

[English](treedecomp.md)

[パッケージガイド](../README.ja.md) · [ソース](../treedecomp.py)

[`HeavyLightDecomposition`](#heavylightdecomposition) · [`CentroidDecomposition`](#centroiddecomposition) · [`SparseTableLCA`](#sparsetablelca) · [`LinearTimeLCA`](#lineartimelca)

## `HeavyLightDecomposition`

[メソッド](#heavylightdecomposition-メソッド) · [ソース](../treedecomp.py#L15)

構築済みの根付き木に対する重軽分解（HLD）。

根付き木の頂点を、次の性質を満たすように一列に並べます。

- 各頂点を根とする部分木が連続した 1 つの半開区間になる
- 任意の単純パスを ``O(log n)`` 個の連続区間に分解できる。

競技プログラミングの HLD で使う以下の配列を利用できます。

- ``id[v]`` は頂点 ``v`` の HLD 順での位置。
- ``rev[i]`` は HLD 順で位置 i にある頂点の元の頂点番号。
- ``top[v]`` は頂点 ``v`` を含む重パスの先頭の頂点。
- ``nxt[v]`` は頂点 ``v`` の重い子。存在しなければ ``-1``。

これらの配列は通常、HLD 順に値を並べた Fenwick 木やセグメント木と組み合わせて使います。頂点 ID の型は ``Node``、HLD 順での位置や区間の端点の型は ``int`` です。分解を使っている間は木の辺や根を変更しないでください。

```python
HeavyLightDecomposition(tree: Tree)
```

<details><summary>問題の解答例 (5)</summary>

- [AOJ · GRL_5_B](../../../test/aoj/GRL_5_B.test.py)
- [AOJ · GRL_5_C](../../../test/aoj/GRL_5_C.test.py)
- [AOJ · GRL_5_D](../../../test/aoj/GRL_5_D.test.py)
- [AOJ · GRL_5_E](../../../test/aoj/GRL_5_E.test.py)
- [Library Checker · lca](../../../test/library_checker/lca.test.py)

</details>

根付き木を重軽分解します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 構築済みの根付き木。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``tree`` がまだ構築されていない場合。 |

**構築時間** — O(n)

**空間計算量**

- ``O(n)``

**計算量の記号** — ``n`` は頂点数です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木がまだ構築されていない場合。 |

**使用例**

```python
from cplib.graph import HeavyLightDecomposition, Node, Tree

tree = Tree(3)
tree.add_edge(Node(0), Node(1))
tree.add_edge(Node(1), Node(2))
tree.build(Node(2))
hld = HeavyLightDecomposition(tree)
hld.get_vertex(0)  # => 2
hld.lca(Node(0), Node(1))  # => 1
hld.convert_array(['a', 'b', 'c'])  # => ['c', 'b', 'a']
hld.subtree_range(Node(1))  # => (1, 3)
list(hld.path_ranges(Node(0), Node(2)))  # => [(0, 3)]
list(hld.path_ranges(Node(0), Node(2), edge_query=True))  # => [(1, 3)]
list(hld.path_ranges(Node(0), Node(0), edge_query=True))  # => [(3, 3)]
```

### `HeavyLightDecomposition` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`lca`](#heavylightdecompositionlca) | 2 頂点の最小共通祖先を返します。 | O(log n) |
| [`path_ranges`](#heavylightdecompositionpath_ranges) | ``u`` から ``v`` へのパスを覆う HLD 順の区間を列挙します。 | 区間の列挙全体で O(log n)。 |
| [`subtree_range`](#heavylightdecompositionsubtree_range) | 根付き部分木に対応する半開区間を返します。 | O(1) |
| [`dist`](#heavylightdecompositiondist) | 2 頂点間の重み付き距離を返します。 | O(log n) |
| [`hops`](#heavylightdecompositionhops) | 2 頂点間の経路に含まれる辺数を返します。 | O(log n) |
| [`convert_array`](#heavylightdecompositionconvert_array) | 頂点番号順の配列を HLD 順に並べ替えます。 | O(n) |
| [`get_vertex`](#heavylightdecompositionget_vertex) | HLD 順で指定した位置にある頂点の元の頂点番号を返します。 | O(1) |

### `HeavyLightDecomposition.lca`

[HeavyLightDecomposition のメソッド](#heavylightdecomposition-メソッド) · [ソース](../treedecomp.py#L125)

```python
lca(u: Node, v: Node) -> Node
```

2 頂点の最小共通祖先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 1 つ目の頂点。 |
| `v` | `Node` | 2 つ目の頂点。 |

**戻り値** — 最小共通祖先の元の頂点 ID（Node）。

**時間計算量** — O(log n)

### `HeavyLightDecomposition.path_ranges`

[HeavyLightDecomposition のメソッド](#heavylightdecomposition-メソッド) · [ソース](../treedecomp.py#L146)

```python
path_ranges(u: Node, v: Node, edge_query: bool = False) -> Iterator[tuple[int, int]]
```

``u`` から ``v`` へのパスを覆う HLD 順の区間を列挙します。

各区間は単純パスを重複なく覆います。区間が返る順序も、各区間内で位置を昇順にたどる順序も、``u -> v`` の向きに沿うとは限りません。可換な集約や、たどる順序に結果が依存しない更新に使ってください。向きを区別する非可換な集約には ``TreePathQuery.path_prod`` を使います。

辺クエリでは各辺を構築時の根に対する子頂点の位置に格納し、LCA の位置は除きます。最後の区間は空の場合があります。特に ``u == v`` なら辺クエリモードでは空区間 1 つを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 経路の一方の端点。 |
| `v` | `Node` | 経路のもう一方の端点。 |
| `edge_query` | `bool` | パスを頂点の区間と辺の区間のどちらで表すか。 |

**生成する値** — tuple[int, int]: HLD 順での半開区間 ``[l, r)``。

**時間計算量** — 区間の列挙全体で O(log n)。

**空間計算量** — 補助領域は O(1)。区間の収集には O(log n)。

### `HeavyLightDecomposition.subtree_range`

[HeavyLightDecomposition のメソッド](#heavylightdecomposition-メソッド) · [ソース](../treedecomp.py#L185)

```python
subtree_range(v: Node) -> tuple[int, int]
```

根付き部分木に対応する半開区間を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | クエリ対象の部分木の根。 |

**戻り値**

tuple[int, int]: HLD 順で ``v`` の部分木にちょうど対応する半開区間 ``[l, r)``。根は元の木の構築時に指定したものです。部分木内の辺だけを対象とするときは、各辺を子の位置に格納し、``[l + 1, r)`` を使います。

**時間計算量** — O(1)

### `HeavyLightDecomposition.dist`

[HeavyLightDecomposition のメソッド](#heavylightdecomposition-メソッド) · [ソース](../treedecomp.py#L204)

```python
dist(u: Node, v: Node) -> int
```

2 頂点間の重み付き距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 1 つ目の頂点。 |
| `v` | `Node` | 2 つ目の頂点。 |

**戻り値** — int：``u`` から ``v`` への経路上の辺重みの合計。

**時間計算量** — O(log n)

### `HeavyLightDecomposition.hops`

[HeavyLightDecomposition のメソッド](#heavylightdecomposition-メソッド) · [ソース](../treedecomp.py#L220)

```python
hops(u: Node, v: Node) -> int
```

2 頂点間の経路に含まれる辺数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 1 つ目の頂点。 |
| `v` | `Node` | 2 つ目の頂点。 |

**戻り値** — int: ノード ``u`` から ``v`` までの経路上の辺の数。

**時間計算量** — O(log n)

### `HeavyLightDecomposition.convert_array`

[HeavyLightDecomposition のメソッド](#heavylightdecomposition-メソッド) · [ソース](../treedecomp.py#L236)

```python
convert_array(arr: list[T]) -> list[T]
```

頂点番号順の配列を HLD 順に並べ替えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[T]` | 元の頂点 ID を添字とする配列。 |

**戻り値** — list[T]: 添字 ``i`` が頂点 ``rev[i]`` に対応するように並べ替えた配列。

**時間計算量** — O(n)

### `HeavyLightDecomposition.get_vertex`

[HeavyLightDecomposition のメソッド](#heavylightdecomposition-メソッド) · [ソース](../treedecomp.py#L251)

```python
get_vertex(i: int) -> Node
```

HLD 順で指定した位置にある頂点の元の頂点番号を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | HLD 順での位置。範囲は ``[0, n)`` です。 |

**戻り値** — Node：位置 ``i`` に対応する元の頂点 ID。

**時間計算量** — O(1)

## `CentroidDecomposition`

[メソッド](#centroiddecomposition-メソッド) · [ソース](../treedecomp.py#L267)

静的な木の重心分解。

残る各連結成分から重心を再帰的に選び、重心木の親子関係を記録します。公開するフィールドは重心分解を使うデータ構造向けで、特に分解後の各成分の DFS 順の区間が必要な場合に使えます。

```python
CentroidDecomposition(tree: Tree)
```

根付き木の重心分解を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 分解対象の構築済み根付き木。 |

**構築時間** — O(n log n)

| 属性 | 説明 |
| --- | --- |
| `tree` | 元の木。 |
| `n` | 頂点数。 |
| `cdpar` | 重心木上の各頂点の親。重心木の根では ``-1``。 |
| `used` | 頂点がすでに重心に選ばれているかどうか。 |
| `size` | 現在分解中の連結成分における一時的な部分木サイズ。 |
| `par` | 現在分解中の連結成分における一時的な親配列。 |
| `dep` | 現在の連結成分の根からの一時的な距離。 |

**空間計算量**

- ``O(n)``

**計算量の記号** — ``n`` は頂点数です。

**使用例**

```python
from cplib.graph import CentroidDecomposition, Tree

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build()
CentroidDecomposition(tree).cdpar  # => [1, -1, 1]
```

### `CentroidDecomposition` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build_with_callbacks`](#centroiddecompositionbuild_with_callbacks) | コールバックを呼び出しながら重心分解を構築します。 | ``O(n log n)`` に加え、コールバック呼び出しの合計コスト。 |

### `CentroidDecomposition.build_with_callbacks`

[CentroidDecomposition のメソッド](#centroiddecomposition-メソッド) · [ソース](../treedecomp.py#L379)

```python
CentroidDecomposition.build_with_callbacks(
    tree: Tree,
    process_centroid: Callable[['CentroidDecomposition', Node], None],
    process_child: Callable[['CentroidDecomposition', Node, Node, int, int], None],
) -> 'CentroidDecomposition'
```

コールバックを呼び出しながら重心分解を構築します。

分解途中の連結成分を前処理する必要がある、重心分解を使ったデータ構造向けの別のコンストラクタです。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 分解対象の構築済み根付き木。 |
| `process_centroid` | `Callable[['CentroidDecomposition', Node], None]` | 現在の連結成分を走査した後、選んだ重心ごとに 1 回呼び出すコールバック。構築途中の分解オブジェクトと重心の頂点が引数として渡されます。 |
| `process_child` | `Callable[['CentroidDecomposition', Node, Node, int, int], None]` | 現在の重心を取り除いてできる連結成分ごとに 1 回呼び出されるコールバック。引数は順に、(1) 分解オブジェクト、(2) 現在の重心、(3) 今回の DFS でその成分の根となる頂点、(4) ``cd.dfs_order`` でその成分が始まる位置、(5) その成分の最後の要素の次の位置です。``cd.dfs_order``、``cd.subtree_idx``、``cd.dep``、``cd.par``、``cd.size`` などの一時配列は、現在分解している連結成分だけを表し、以降の分解で上書きされます。 |

**戻り値** — CentroidDecomposition：構築済みの分解オブジェクト。

**時間計算量** — ``O(n log n)`` に加え、コールバック呼び出しの合計コスト。

## `SparseTableLCA`

[メソッド](#sparsetablelca-メソッド) · [ソース](../treedecomp.py#L440) · [Library Checker · lca.sparse](../../../test/library_checker/lca.sparse.test.py)

オイラーツアーとスパーステーブルによる最小共通祖先。

構築済みの根付き木を 1 回オイラーツアーで巡回し、深さの区間最小値から最小共通祖先を ``O(1)`` で求めます。

前処理は `HeavyLightDecomposition` の ``O(n)`` に対して ``O(n log n)`` かかりますが、各 LCA クエリは ``O(1)`` で処理できます。木が固定され、LCA クエリが多い場合は Python でも実用的です。

```python
SparseTableLCA(tree: Tree)
```

根付き木 1 本のオイラーツアー LCA 構造を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 構築済みの根付き木。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``tree`` がまだ構築されていない場合。 |

**構築時間** — O(n log n)

**空間計算量**

- ``O(n log n)``

**計算量の記号** — ``n`` は頂点数です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木がまだ構築されていない場合。 |

**使用例**

```python
from cplib.graph import SparseTableLCA, Tree

tree = Tree(3)
tree.add_edge(0, 1, 2)
tree.add_edge(0, 2, 3)
tree.build()
query = SparseTableLCA(tree)
query.lca(1, 2), query.dist(1, 2)  # => (0, 5)
```

### `SparseTableLCA` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`lca`](#sparsetablelcalca) | 2 頂点の最小共通祖先を返します。 | O(1) |
| [`dist`](#sparsetablelcadist) | 2 頂点間の重み付き距離を返します。 | O(1) |
| [`hops`](#sparsetablelcahops) | 2 頂点間の経路に含まれる辺数を返します。 | O(1) |

### `SparseTableLCA.lca`

[SparseTableLCA のメソッド](#sparsetablelca-メソッド) · [ソース](../treedecomp.py#L513)

```python
lca(u: Node, v: Node) -> int
```

2 頂点の最小共通祖先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 最初の頂点または端点の番号。 |
| `v` | `Node` | 2 番目の頂点または端点の番号。 |

**戻り値** — 木の根を基準として求めた最小共通祖先の頂点番号。

**時間計算量** — O(1)

### `SparseTableLCA.dist`

[SparseTableLCA のメソッド](#sparsetablelca-メソッド) · [ソース](../treedecomp.py#L533)

```python
dist(u: Node, v: Node) -> int
```

2 頂点間の重み付き距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 最初の頂点または端点の番号。 |
| `v` | `Node` | 2 番目の頂点または端点の番号。 |

**戻り値** — u と v を結ぶ一意な経路上の辺の重みの合計。

**時間計算量** — O(1)

### `SparseTableLCA.hops`

[SparseTableLCA のメソッド](#sparsetablelca-メソッド) · [ソース](../treedecomp.py#L549)

```python
hops(u: Node, v: Node) -> int
```

2 頂点間の経路に含まれる辺数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 最初の頂点または端点の番号。 |
| `v` | `Node` | 2 番目の頂点または端点の番号。 |

**戻り値** — u と v を結ぶ唯一の経路上の辺数。

**時間計算量** — O(1)

## `LinearTimeLCA`

[メソッド](#lineartimelca-メソッド) · [ソース](../treedecomp.py#L566) · [Library Checker · lca.linear](../../../test/library_checker/lca.linear.test.py)

線形時間の前処理と ``±1`` RMQ で求める最小共通祖先。

Farach-Colton と Bender による手法を使います。木のオイラーツアーで得た深さの列を小さなブロックに分けます。ブロック内の区間最小値は、深さの変化パターンごとに用意した表を参照して求めます。複数のブロックにまたがる部分には、各ブロックの最小値から構築したスパーステーブルを使います。

ブロックサイズを ``log n / 2`` 程度にして ``O(n)`` で前処理し、クエリに ``O(1)`` で答えます。

```python
LinearTimeLCA(tree: Tree)
```

根付き木の LCA 構造を線形時間で構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 構築済みの根付き木。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``tree`` がまだ構築されていない場合。 |

**構築時間** — O(n)

**空間計算量**

- ``O(n)``

**計算量の記号** — ``n`` は頂点数です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木がまだ構築されていない場合。 |

**使用例**

```python
from cplib.graph import LinearTimeLCA, Tree

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build()
query = LinearTimeLCA(tree)
query.lca(1, 2), query.hops(0, 2)  # => (1, 2)
```

### `LinearTimeLCA` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`lca`](#lineartimelcalca) | 2 頂点の最小共通祖先を返します。 | O(1) |
| [`dist`](#lineartimelcadist) | 2 頂点間の重み付き距離を返します。 | O(1) |
| [`hops`](#lineartimelcahops) | 2 頂点間の経路に含まれる辺数を返します。 | O(1) |

### `LinearTimeLCA.lca`

[LinearTimeLCA のメソッド](#lineartimelca-メソッド) · [ソース](../treedecomp.py#L717)

```python
lca(u: Node, v: Node) -> int
```

2 頂点の最小共通祖先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 最初の頂点または端点の番号。 |
| `v` | `Node` | 2 番目の頂点または端点の番号。 |

**戻り値** — 木の根を基準として求めた最小共通祖先の頂点番号。

**時間計算量** — O(1)

### `LinearTimeLCA.dist`

[LinearTimeLCA のメソッド](#lineartimelca-メソッド) · [ソース](../treedecomp.py#L737)

```python
dist(u: Node, v: Node) -> int
```

2 頂点間の重み付き距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 最初の頂点または端点の番号。 |
| `v` | `Node` | 2 番目の頂点または端点の番号。 |

**戻り値** — u と v を結ぶ一意な経路上の辺の重みの合計。

**時間計算量** — O(1)

### `LinearTimeLCA.hops`

[LinearTimeLCA のメソッド](#lineartimelca-メソッド) · [ソース](../treedecomp.py#L753)

```python
hops(u: Node, v: Node) -> int
```

2 頂点間の経路に含まれる辺数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 最初の頂点または端点の番号。 |
| `v` | `Node` | 2 番目の頂点または端点の番号。 |

**戻り値** — u と v を結ぶ唯一の経路上の辺数。

**時間計算量** — O(1)
