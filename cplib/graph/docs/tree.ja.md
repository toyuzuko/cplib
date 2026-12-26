<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.tree

[English](tree.md)

[パッケージガイド](../README.ja.md) · [ソース](../tree.py)

[`TreeDiameterResult`](#treediameterresult) · [`tree_diameter`](#tree_diameter) · [`tree_distance_frequency_table`](#tree_distance_frequency_table) · [`TreeHashContext`](#treehashcontext) · [`BinaryTreeInfo`](#binarytreeinfo) · [`BinaryTreeTraversal`](#binarytreetraversal) · [`binary_tree_info`](#binary_tree_info) · [`binary_tree_traversals`](#binary_tree_traversals) · [`reconstruct_postorder_from_preorder_inorder`](#reconstruct_postorder_from_preorder_inorder)

## `TreeDiameterResult`

[ソース](../tree.py#L17)

木の直径を求めるクエリの結果。

```python
TreeDiameterResult(start: Node, end: Node, distance: Weight, path: list[Node])
```

| 属性 | 説明 |
| --- | --- |
| `start` | 直径の一方の端点。 |
| `end` | 直径のもう一方の端点。 |
| `distance` | 直径上の重み付き距離。 |
| `path` | 直径となる、始点 ``start`` から終点 ``end`` への経路上の頂点。 |

経路は両端点を含みます。直径を達成する経路が複数あれば、そのうち 1 つを返します。距離の型は入力の木の重みと同じです。

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.graph import Tree, tree_diameter

tree = Tree(3)
tree.add_edge(0, 1, 2)
tree.add_edge(1, 2, 3)
tree.build()
result = tree_diameter(tree)
result.distance, sorted((result.start, result.end))  # => (5, [0, 2])
```

## `tree_diameter`

[ソース](../tree.py#L50) · [AOJ · GRL_5_A](../../../test/aoj/GRL_5_A.test.py) · [AOJ · GRL_5_B](../../../test/aoj/GRL_5_B.test.py) · [Library Checker · tree_diameter](../../../test/library_checker/tree_diameter.test.py)

辺の重みが非負の木の直径を求めます。

```python
tree_diameter(tree: Tree) -> TreeDiameterResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 直径を求める、辺の重みが非負の木。 |

**戻り値** — 直径の両端点、重み付き距離、直径を達成する経路 1 つを含む TreeDiameterResult。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 入力が空の場合、非連結の場合、木でない場合、または負の重みの辺がある場合。 |

**時間計算量**

- ``O(n)``

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.graph import Tree, tree_diameter

tree = Tree(3)
tree.add_edge(0, 1, 2)
tree.add_edge(1, 2, 3)
tree.build()
tree_diameter(tree).distance  # => 5
```

## `tree_distance_frequency_table`

[ソース](../tree.py#L131) · [Library Checker · frequency_table_of_tree_distance](../../../test/library_checker/frequency_table_of_tree_distance.test.py)

重みのない木で、順序を区別しない頂点対を距離ごとに数えます。

各重心で、子成分ごとに深さ別の頂点数を求め、配列の短い順に統合します。各配列の積から異なる子成分に属する頂点対を数え、統合後の配列から重心自身を含む頂点対を数えます。

```python
tree_distance_frequency_table(tree: Tree) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | 重みなし木。 |

**戻り値**

``ans[d]`` は、``u < v`` を満たし、``u`` から ``v`` への経路の辺数が ``d`` である頂点対 ``(u, v)`` の個数です。``ans[0]`` は常に ``0`` です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 入力が空、非連結、または辺数が ``n - 1`` でない場合。 |

**時間計算量** — ``O(n log^2 n)``。重心分解中の畳み込みが支配的です。

**空間計算量** — 重心分解、深さ別の頂点数の配列、変換バッファを含めて ``O(n)``。

**使用例**

```python
from cplib.graph import Tree, tree_distance_frequency_table

tree = Tree(3)
tree.add_edge(0, 1)
tree.add_edge(1, 2)
tree.build()
tree_distance_frequency_table(tree)  # => [0, 2, 1]
```

## `TreeHashContext`

[メソッド](#treehashcontext-メソッド) · [ソース](../tree.py#L259) · [Library Checker · rooted_tree_isomorphism_classification](../../../test/library_checker/rooted_tree_isomorphism_classification.test.py)

根付き・根なしのラベルなし木に対する、衝突のない正準 ID。

同じコンテキストで処理した木どうしでは ID の対応が一貫しているため、1 本の木の中で部分木を比較する場合にも、独立した複数の ``Tree`` インスタンスを比較する場合にも使えます。

```python
TreeHashContext()
```

空の正準形コンテキストを初期化します。

**構築時間** — O(1)

**空間計算量**

このコンテキストで登録した相異なる正準形の数を ``k`` として O(k)。

**使用例**

```python
from cplib.graph import Tree, TreeHashContext

first, second = Tree(3), Tree(3)
first.add_edge(0, 1)
first.add_edge(1, 2)
second.add_edge(0, 1)
second.add_edge(0, 2)
first.build()
second.build()
context = TreeHashContext()
context.are_unrooted_isomorphic(first, second)  # => True
```

### `TreeHashContext` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`rooted_subtree_ids`](#treehashcontextrooted_subtree_ids) | すべての根付き部分木の正準 ID を返します。 | O(n log n)。各頂点における子 ID のソート処理が支配的となります。 |
| [`rooted_tree_id`](#treehashcontextrooted_tree_id) | 根付き木の正準 ID を返します。 | O(n log n) |
| [`unrooted_tree_id`](#treehashcontextunrooted_tree_id) | 根なし木の正準 ID を返します。 | O(n log n) |
| [`are_rooted_isomorphic`](#treehashcontextare_rooted_isomorphic) | 2 つの根付き木が同型かどうかを返します。 | O((n + m) log(n + m)) |
| [`are_unrooted_isomorphic`](#treehashcontextare_unrooted_isomorphic) | 2 つの根なし木が同型かどうかを返します。 | O((n + m) log(n + m)) |

### `TreeHashContext.rooted_subtree_ids`

[TreeHashContext のメソッド](#treehashcontext-メソッド) · [ソース](../tree.py#L350)

```python
rooted_subtree_ids(tree: Tree, root: Node = Node(0)) -> list[int]
```

すべての根付き部分木の正準 ID を返します。

木の根を ``root`` とします。``u`` と ``v`` をそれぞれ根とする部分木が同型である場合に限り、それらの ID は等しくなります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | ラベルなし木。 |
| `root` | `Node` | 根となる頂点。 |

**戻り値** — 各頂点に対応する根付き部分木の正準 ID。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``tree`` が空、または辺数が ``n - 1`` でない場合。 |
| `IndexError` | ``root`` が ``[0, n)`` の範囲外にある場合。 |
| `ValueError` | ``tree`` が非連結の場合。 |

**時間計算量** — O(n log n)。各頂点における子 ID のソート処理が支配的となります。

**空間計算量** — O(n)

### `TreeHashContext.rooted_tree_id`

[TreeHashContext のメソッド](#treehashcontext-メソッド) · [ソース](../tree.py#L389)

```python
rooted_tree_id(tree: Tree, root: Node = Node(0)) -> int
```

根付き木の正準 ID を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | ラベルなし木。 |
| `root` | `Node` | 根となる頂点。 |

**戻り値** — 根付き木の正準 ID。

**時間計算量** — O(n log n)

**空間計算量** — O(n)

### `TreeHashContext.unrooted_tree_id`

[TreeHashContext のメソッド](#treehashcontext-メソッド) · [ソース](../tree.py#L432)

```python
unrooted_tree_id(tree: Tree) -> int
```

根なし木の正準 ID を返します。

このメソッドが返す ID は根付き木の ID とは別に管理します。2 本の根なし木の ID が等しいことと、両者が同型であることは同値です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | ラベルなし木。 |

**戻り値** — 根なし木の正準 ID。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``tree`` が空、非連結、または木でない場合。 |

**時間計算量** — O(n log n)

**空間計算量** — O(n)

### `TreeHashContext.are_rooted_isomorphic`

[TreeHashContext のメソッド](#treehashcontext-メソッド) · [ソース](../tree.py#L469)

```python
are_rooted_isomorphic(tree1: Tree, root1: Node, tree2: Tree, root2: Node) -> bool
```

2 つの根付き木が同型かどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree1` | `Tree` | 最初の木。 |
| `root1` | `Node` | 1 つ目の木の根。 |
| `tree2` | `Tree` | 2 番目の木。 |
| `root2` | `Node` | 2 つ目の木の根。 |

**戻り値** — 根付き木が同型なら True。

**時間計算量** — O((n + m) log(n + m))

**空間計算量** — O(n + m)

### `TreeHashContext.are_unrooted_isomorphic`

[TreeHashContext のメソッド](#treehashcontext-メソッド) · [ソース](../tree.py#L492)

```python
are_unrooted_isomorphic(tree1: Tree, tree2: Tree) -> bool
```

2 つの根なし木が同型かどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree1` | `Tree` | 最初の木。 |
| `tree2` | `Tree` | 2 番目の木。 |

**戻り値** — 根なし木が同型なら True。

**時間計算量** — O((n + m) log(n + m))

**空間計算量** — O(n + m)

## `BinaryTreeInfo`

[ソース](../tree.py#L514)

子配列で表現した二分木のメタデータ。

```python
BinaryTreeInfo(
    root: int,
    parent: list[int],
    sibling: list[int],
    degree: list[int],
    depth: list[int],
    height: list[int],
)
```

| 属性 | 説明 |
| --- | --- |
| `root` | 根頂点。木が空なら ``-1``。 |
| `parent` | 各頂点の親。根では ``-1``。 |
| `sibling` | 各頂点の兄弟。存在しない場合は ``-1``。 |
| `degree` | 各頂点の子の数。 |
| `depth` | 根から各頂点までの深さ。 |
| `height` | 各頂点の高さ。 |

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import binary_tree_info

info = binary_tree_info([1, -1], [-1, -1])
(info.root, info.parent, info.depth)  # => (0, [-1, 0], [0, 1])
```

## `BinaryTreeTraversal`

[ソース](../tree.py#L543)

二分木の探索順序。

```python
BinaryTreeTraversal(preorder: list[int], inorder: list[int], postorder: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `preorder` | 根・左・右の順。 |
| `inorder` | 左・根・右の順。 |
| `postorder` | 左・右・根の順。 |

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import binary_tree_traversals

result = binary_tree_traversals([1, -1], [-1, -1])
(result.preorder, result.inorder, result.postorder)  # => ([0, 1], [1, 0], [1, 0])
```

## `binary_tree_info`

[ソース](../tree.py#L566) · [AOJ · ALDS1_7_B](../../../test/aoj/ALDS1_7_B.test.py)

子配列で表した二分木のメタデータを求めます。

```python
binary_tree_info(left: Sequence[int], right: Sequence[int]) -> BinaryTreeInfo
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `Sequence[int]` | ``left[v]`` は ``v`` の左の子、子がなければ ``-1``。 |
| `right` | `Sequence[int]` | ``right[v]`` は ``v`` の右の子、子がなければ ``-1``。 |

**戻り値** — 根、各頂点の親、兄弟、子の数、深さ、高さを保持する BinaryTreeInfo。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``left`` と ``right`` の長さが異なる場合。 |

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import binary_tree_info

binary_tree_info([1, -1], [-1, -1]).height  # => [1, 0]
```

## `binary_tree_traversals`

[ソース](../tree.py#L644) · [AOJ · ALDS1_7_C](../../../test/aoj/ALDS1_7_C.test.py)

二分木の行きがけ順、通りがけ順、帰りがけ順の走査結果を返します。

```python
binary_tree_traversals(
    left: Sequence[int],
    right: Sequence[int],
    root: int | None = None,
) -> BinaryTreeTraversal
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `Sequence[int]` | ``left[v]`` は ``v`` の左の子、子がなければ ``-1``。 |
| `right` | `Sequence[int]` | ``right[v]`` は ``v`` の右の子、子がなければ ``-1``。 |
| `root` | `int \| None` | 根頂点。省略時は親子関係から推定します。 |

**戻り値** — 3 種類の探索順を格納する BinaryTreeTraversal。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``left`` と ``right`` の長さが異なる場合。 |

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import binary_tree_traversals

binary_tree_traversals([1, -1], [-1, -1]).postorder  # => [1, 0]
```

## `reconstruct_postorder_from_preorder_inorder`

[ソース](../tree.py#L714) · [AOJ · ALDS1_7_D](../../../test/aoj/ALDS1_7_D.test.py)

行きがけ順と通りがけ順から帰りがけ順を復元します。

入力木の頂点ラベルはすべて異なる必要があります。

```python
reconstruct_postorder_from_preorder_inorder(
    preorder: Sequence[T],
    inorder: Sequence[T],
) -> list[T]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `preorder` | `Sequence[T]` | 根・左・右の順。 |
| `inorder` | `Sequence[T]` | 左・根・右の順。 |

**戻り値** — 左・右・根の順。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 探索順の長さが異なる場合、または整合しない場合。 |

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import reconstruct_postorder_from_preorder_inorder

reconstruct_postorder_from_preorder_inorder([0, 1, 2], [1, 0, 2])  # => [1, 2, 0]
```
