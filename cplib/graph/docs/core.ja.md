<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.core

[English](core.md)

[パッケージガイド](../README.ja.md) · [ソース](../core.py)

[`Graph`](#graph) · [`CSRGraph`](#csrgraph) · [`Tree`](#tree)

## `Graph`

[メソッド](#graph-メソッド) · [ソース](../core.py#L11)

競技プログラミング向けのグラフデータ構造。

重み付きの有向・無向グラフを扱います。効率的な格納に加え、最短経路や最小全域木などのグラフアルゴリズムを提供します。

辺は挿入順に格納されます。無向グラフでは各論理辺を ``edges`` / ``wt`` に 1 回だけ格納し、``graph`` では両端点から参照します。

```python
Graph(n: int, is_directed: bool = False, connectivity_check: bool = False)
```

<details><summary>問題の解答例 (45)</summary>

- [AOJ · ALDS1_11_A](../../../test/aoj/ALDS1_11_A.test.py)
- [AOJ · ALDS1_11_B](../../../test/aoj/ALDS1_11_B.test.py)
- [AOJ · ALDS1_11_C](../../../test/aoj/ALDS1_11_C.test.py)
- [AOJ · ALDS1_12_A](../../../test/aoj/ALDS1_12_A.test.py)
- [AOJ · ALDS1_12_B](../../../test/aoj/ALDS1_12_B.test.py)
- [AOJ · ALDS1_12_C](../../../test/aoj/ALDS1_12_C.test.py)
- [AOJ · DPL_2_A](../../../test/aoj/DPL_2_A.test.py)
- [AOJ · DPL_2_B](../../../test/aoj/DPL_2_B.test.py)
- [AOJ · GRL_1_A](../../../test/aoj/GRL_1_A.test.py)
- [AOJ · GRL_1_B](../../../test/aoj/GRL_1_B.test.py)
- [AOJ · GRL_1_C.report_and_run](../../../test/aoj/GRL_1_C.report_and_run.test.py)
- [AOJ · GRL_1_C](../../../test/aoj/GRL_1_C.test.py)
- [AOJ · GRL_2_A](../../../test/aoj/GRL_2_A.test.py)
- [AOJ · GRL_2_B](../../../test/aoj/GRL_2_B.test.py)
- [AOJ · GRL_3_A](../../../test/aoj/GRL_3_A.test.py)
- [AOJ · GRL_3_B](../../../test/aoj/GRL_3_B.test.py)
- [AOJ · GRL_3_C](../../../test/aoj/GRL_3_C.test.py)
- [AOJ · GRL_4_A](../../../test/aoj/GRL_4_A.test.py)
- [AOJ · GRL_4_B](../../../test/aoj/GRL_4_B.test.py)
- [Library Checker · biconnected_components.block_cut](../../../test/library_checker/biconnected_components.block_cut.test.py)
- [Library Checker · biconnected_components](../../../test/library_checker/biconnected_components.test.py)
- [Library Checker · bipartitematching.dilworth](../../../test/library_checker/bipartitematching.dilworth.test.py)
- [Library Checker · chromatic_number](../../../test/library_checker/chromatic_number.test.py)
- [Library Checker · chromatic_polynomial](../../../test/library_checker/chromatic_polynomial.test.py)
- [Library Checker · connected_components_of_complement_graph](../../../test/library_checker/connected_components_of_complement_graph.test.py)
- [Library Checker · counting_eulerian_circuits](../../../test/library_checker/counting_eulerian_circuits.test.py)
- [Library Checker · counting_spanning_tree_directed](../../../test/library_checker/counting_spanning_tree_directed.test.py)
- [Library Checker · counting_spanning_tree_undirected](../../../test/library_checker/counting_spanning_tree_undirected.test.py)
- [Library Checker · cycle_detection](../../../test/library_checker/cycle_detection.test.py)
- [Library Checker · cycle_detection_undirected](../../../test/library_checker/cycle_detection_undirected.test.py)
- [Library Checker · directedmst](../../../test/library_checker/directedmst.test.py)
- [Library Checker · dominatortree](../../../test/library_checker/dominatortree.test.py)
- [Library Checker · eulerian_trail_directed](../../../test/library_checker/eulerian_trail_directed.test.py)
- [Library Checker · eulerian_trail_undirected](../../../test/library_checker/eulerian_trail_undirected.test.py)
- [Library Checker · k_shortest_walk](../../../test/library_checker/k_shortest_walk.test.py)
- [Library Checker · minimum_diameter_spanning_tree](../../../test/library_checker/minimum_diameter_spanning_tree.test.py)
- [Library Checker · minimum_spanning_tree.kruskal_reconstruction_tree](../../../test/library_checker/minimum_spanning_tree.kruskal_reconstruction_tree.test.py)
- [Library Checker · minimum_spanning_tree](../../../test/library_checker/minimum_spanning_tree.test.py)
- [Library Checker · minimum_steiner_tree](../../../test/library_checker/minimum_steiner_tree.test.py)
- [Library Checker · scc](../../../test/library_checker/scc.test.py)
- [Library Checker · shortest_path.radix_heap](../../../test/library_checker/shortest_path.radix_heap.test.py)
- [Library Checker · shortest_path](../../../test/library_checker/shortest_path.test.py)
- [Library Checker · two_edge_connected_components.bridge_tree](../../../test/library_checker/two_edge_connected_components.bridge_tree.test.py)
- [Library Checker · two_edge_connected_components](../../../test/library_checker/two_edge_connected_components.test.py)
- [Library Checker · unionfind.kruskal_reconstruction_tree](../../../test/library_checker/unionfind.kruskal_reconstruction_tree.test.py)

</details>

``n`` 個の頂点を持つ空のグラフを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | グラフの頂点数。 |
| `is_directed` | `bool` | グラフが有向かどうか。 |
| `connectivity_check` | `bool` | 辺の追加に伴い、連結性情報をオンラインで管理するかどうか。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `dst_inf (Weight)` | 到達不能な距離を表す整数の番兵値（既定値 ``2**60``）。最短経路アルゴリズムでは、有限距離と途中の有限な経路和が ``-dst_inf`` より大きく ``dst_inf`` より小さい必要があります。``-dst_inf`` は負閉路の影響を示します。辺の格納には重みの上限はありません。 |
| `n (int)` | グラフの頂点数。 |
| `m (int)` | グラフの辺数。 |
| `edges (list[Edge])` | すべての辺の一覧。 |
| `graph (list[list[tuple[Node, EdgeNum]]])` | 隣接リスト表現。 |
| `deg (list[int])` | 各頂点の入次数。 |
| `wt (list[Weight])` | 各辺の重み。 |
| `is_directed (bool)` | グラフが有向かどうか。 |
| `is_weighted (bool)` | グラフに重み付き辺があるかどうか。 |
| `has_negative_edge (bool)` | グラフに負の重みの辺があるかどうか。 |
| `connectivity_check (bool)` | 辺の追加に伴って DSU を保持するかどうか。 |
| `is_connected (bool)` | ``connectivity_check`` が有効なとき、すべての頂点が連結かどうか。 |

**計算量の記号**

n：頂点数、m：辺数。

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph

# Create an undirected graph with 4 vertices
g = Graph(4)
g.add_edge(0, 1, 5)
g.add_edge(1, 2, 3)
g.add_edge(2, 3, 2)
# Find shortest distances from vertex 0
from cplib.graph.shortest import dijkstra
distances = dijkstra(g, 0)
distances  # => [0, 5, 8, 10]
```

### `Graph` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#graphadd_edge) | グラフに辺を追加します。 | 連結性を確認する場合は償却 O(alpha(n))、省略する場合は O(1)。 |
| [`adjacency_matrix`](#graphadjacency_matrix) | 辺の重みを無視した隣接行列を返します。 | O(n^2 + m) |

### `Graph.add_edge`

[Graph のメソッド](#graph-メソッド) · [ソース](../core.py#L103)

```python
add_edge(u: Node, v: Node, w: Weight = Weight(1)) -> None
```

グラフに辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 始点（頂点番号は 0 始まり）。 |
| `v` | `Node` | 終点（頂点番号は 0 始まり）。 |
| `w` | `Weight` | 辺の重み。既定は Weight(1) です。 |

| 例外 | 説明 |
| --- | --- |
| `IndexError` | u または v が [0, n) の範囲外の場合。 |

**戻り値** — ``None``.

**注意点**

無向グラフでは辺を両方向に追加します。重みが 1 でない辺があるとグラフを重み付きとし、負の重みの辺があると ``has_negative_edge`` を設定します。

**注意**

無向グラフでは、負の重みを持つ辺を往復するだけで負閉路ができ、何度でもたどれます。

**時間計算量** — 連結性を確認する場合は償却 O(alpha(n))、省略する場合は O(1)。

### `Graph.adjacency_matrix`

[Graph のメソッド](#graph-メソッド) · [ソース](../core.py#L149)

```python
adjacency_matrix() -> list[list[int]]
```

辺の重みを無視した隣接行列を返します。

返す行列の成分は、``u`` から ``v`` への辺が 1 本以上あれば ``1``、なければ ``0`` です。無向グラフでは隣接リストが対称なので、行列も対称になります。

**戻り値** — ``n x n`` の隣接行列。

**時間計算量** — O(n^2 + m)

**空間計算量** — O(n^2)

## `CSRGraph`

[メソッド](#csrgraph-メソッド) · [ソース](../core.py#L174) · [AOJ · GRL_1_A](../../../test/aoj/GRL_1_A.test.py) · [AOJ · GRL_3_C.csr](../../../test/aoj/GRL_3_C.csr.test.py) · [Library Checker · shortest_path.csr](../../../test/library_checker/shortest_path.csr.test.py)

Compressed Sparse Row 形式による静的グラフ表現。

辺を列挙するイテラブルからグラフを構築します。頂点 ``v`` の出辺は ``to[start[v]:start[v + 1]]`` に連続して格納されます。無向辺は、同じ辺 ID を持つ互いに逆向きの 2 本の有向辺として格納します。

```python
CSRGraph(
    n: int,
    edges: Iterable[tuple[Node, Node] | tuple[Node, Node, Weight]],
    is_directed: bool = False,
)
```

辺を列挙するイテラブルから CSR グラフを構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `edges` | `Iterable[tuple[Node, Node] \| tuple[Node, Node, Weight]]` | 辺を入力順に 1 回だけ読み取ります。各辺は ``(u, v)`` または ``(u, v, w)`` で、重みの既定値は 1 です。 |
| `is_directed` | `bool` | グラフが有向かどうか。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |
| `IndexError` | 辺の端点が ``[0, n)`` の範囲外にある場合。 |

**構築時間** — O(n + m)

| 属性 | 説明 |
| --- | --- |
| `n` | 頂点数。 |
| `m` | 論理辺の数。 |
| `start` | 長さ ``n + 1`` のオフセット配列。 |
| `to` | 各有向辺の到着先頂点。 |
| `edge_id` | 各有向辺に対応する論理辺 ID。 |
| `weight` | 各有向辺の重み。 |
| `edges` | 入力順に並んだ論理辺。 |
| `is_directed` | グラフが有向かどうか。 |
| `is_weighted` | 重みが ``1`` でない辺があるかどうか。 |
| `has_negative_edge` | いずれかの論理辺の重みが負かどうか。 |

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import CSRGraph

graph = CSRGraph(3, [(0, 1, 4), (0, 2, 7)], is_directed=True)
list(graph.neighbors(0)), graph.out_degree(1)  # => ([1, 2], 0)
```

### `CSRGraph` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_graph`](#csrgraphfrom_graph) | 既存の `Graph` から CSR グラフを構築します。 | O(n + m) |
| [`adjacent_range`](#csrgraphadjacent_range) | 頂点 ``v`` の出辺に対応する添字の範囲を返します。 | O(1) |
| [`out_degree`](#csrgraphout_degree) | ``v`` の出次数を返します。 | O(1) |
| [`neighbors`](#csrgraphneighbors) | 頂点 ``v`` の出辺の終点を列挙します。 | O(out_degree(v)) |
| [`neighbor_edges`](#csrgraphneighbor_edges) | 頂点 ``v`` から出る辺を ``(to, edge_id)`` の組として列挙します。 | O(out_degree(v)) |
| [`weighted_neighbor_edges`](#csrgraphweighted_neighbor_edges) | 頂点 ``v`` の出辺を ``(to, edge_id, weight)`` の形で列挙します。 | O(out_degree(v)) |

### `CSRGraph.from_graph`

[CSRGraph のメソッド](#csrgraph-メソッド) · [ソース](../core.py#L285)

```python
CSRGraph.from_graph(graph: Graph) -> 'CSRGraph'
```

既存の `Graph` から CSR グラフを構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力グラフ。 |

**戻り値** — 論理辺と重みが同じ CSR 表現。

**時間計算量** — O(n + m)

### `CSRGraph.adjacent_range`

[CSRGraph のメソッド](#csrgraph-メソッド) · [ソース](../core.py#L301)

```python
adjacent_range(v: Node) -> range
```

頂点 ``v`` の出辺に対応する添字の範囲を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | 頂点。 |

**戻り値** — ``range(start[v], start[v + 1])``.

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — O(1)

### `CSRGraph.out_degree`

[CSRGraph のメソッド](#csrgraph-メソッド) · [ソース](../core.py#L322)

```python
out_degree(v: Node) -> int
```

``v`` の出次数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | 頂点。 |

**戻り値** — 頂点 ``v`` から出る辺の数。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``v`` が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — O(1)

### `CSRGraph.neighbors`

[CSRGraph のメソッド](#csrgraph-メソッド) · [ソース](../core.py#L343)

```python
neighbors(v: Node) -> Iterator[Node]
```

頂点 ``v`` の出辺の終点を列挙します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | 頂点。 |

**戻り値** — 到着先の頂点を列挙するイテレータ。

**時間計算量** — O(out_degree(v))

### `CSRGraph.neighbor_edges`

[CSRGraph のメソッド](#csrgraph-メソッド) · [ソース](../core.py#L359)

```python
neighbor_edges(v: Node) -> Iterator[tuple[Node, EdgeNum]]
```

頂点 ``v`` から出る辺を ``(to, edge_id)`` の組として列挙します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | 頂点。 |

**戻り値** — 到着先の頂点と論理辺 ID のイテレータ。

**時間計算量** — O(out_degree(v))

### `CSRGraph.weighted_neighbor_edges`

[CSRGraph のメソッド](#csrgraph-メソッド) · [ソース](../core.py#L375)

```python
weighted_neighbor_edges(v: Node) -> Iterator[tuple[Node, EdgeNum, Weight]]
```

頂点 ``v`` の出辺を ``(to, edge_id, weight)`` の形で列挙します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | 頂点。 |

**戻り値** — 到着先頂点、論理辺 ID、重みのイテレータ。

**時間計算量** — O(out_degree(v))

## `Tree`

[メソッド](#tree-メソッド) · [ソース](../core.py#L392)

親、深さ、部分木の情報を保持する根付き木のデータ構造。

辺を ``n - 1`` 本追加してから ``build`` を呼ぶと、辺が根から遠ざかる向きにそろい、探索順序、親との間の辺、深さ、根からのコスト、部分木のサイズが求まります。

``build(root)`` を呼んだ後は、以下の配列を利用できます。

- ``par_v[v]``：``v`` の親。根では ``-1``。
- ``par_e[v]``：親から ``v`` への辺の添字。
- ``dep[v]`` は根から数えた辺の本数。
- ``cost[v]`` は根からの重み付き距離。
- ``size[v]`` は頂点 ``v`` を根とする部分木のサイズ。
- ``ord`` は根からの探索で頂点を記録した順序です。各頂点は親より後に現れます。

```python
Tree(n: int, connectivity_check: bool = False)
```

<details><summary>問題の解答例 (19)</summary>

- [AOJ · GRL_5_A](../../../test/aoj/GRL_5_A.test.py)
- [AOJ · GRL_5_B](../../../test/aoj/GRL_5_B.test.py)
- [AOJ · GRL_5_C](../../../test/aoj/GRL_5_C.test.py)
- [AOJ · GRL_5_D](../../../test/aoj/GRL_5_D.test.py)
- [AOJ · GRL_5_E](../../../test/aoj/GRL_5_E.test.py)
- [Library Checker · frequency_table_of_tree_distance](../../../test/library_checker/frequency_table_of_tree_distance.test.py)
- [Library Checker · lca.linear](../../../test/library_checker/lca.linear.test.py)
- [Library Checker · lca.sparse](../../../test/library_checker/lca.sparse.test.py)
- [Library Checker · lca](../../../test/library_checker/lca.test.py)
- [Library Checker · point_set_tree_path_composite_sum_fixed_root.generic](../../../test/library_checker/point_set_tree_path_composite_sum_fixed_root.generic.test.py)
- [Library Checker · point_set_tree_path_composite_sum_fixed_root.static_top_tree](../../../test/library_checker/point_set_tree_path_composite_sum_fixed_root.static_top_tree.test.py)
- [Library Checker · rooted_tree_isomorphism_classification](../../../test/library_checker/rooted_tree_isomorphism_classification.test.py)
- [Library Checker · rooted_tree_topological_order_with_minimum_inversions](../../../test/library_checker/rooted_tree_topological_order_with_minimum_inversions.test.py)
- [Library Checker · tree_diameter](../../../test/library_checker/tree_diameter.test.py)
- [Library Checker · tree_path_composite_sum](../../../test/library_checker/tree_path_composite_sum.test.py)
- [Library Checker · vertex_add_path_sum](../../../test/library_checker/vertex_add_path_sum.test.py)
- [Library Checker · vertex_add_range_contour_sum_on_tree](../../../test/library_checker/vertex_add_range_contour_sum_on_tree.test.py)
- [Library Checker · vertex_get_range_contour_add_on_tree](../../../test/library_checker/vertex_get_range_contour_add_on_tree.test.py)
- [Library Checker · vertex_set_path_composite](../../../test/library_checker/vertex_set_path_composite.test.py)

</details>

``n`` 個の頂点を持つ空の木を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `connectivity_check` | `bool` | 閉路を作る辺を拒否するかどうか。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**構築時間** — O(n)

**計算量の記号** — n：頂点数。

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.graph import Tree

tree = Tree(3)
tree.add_edge(0, 1, 2)
tree.add_edge(1, 2, 3)
tree.build()
tree.par_v, tree.dep, tree.cost  # => ([-1, 0, 1], [0, 1, 2], [0, 2, 5])
```

### `Tree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#treeadd_edge) | 無向辺を 1 本追加します。 | 連結性を確認する場合は償却 O(alpha(n))、省略する場合は O(1)。 |
| [`build`](#treebuild) | 根を設定し、探索順などの情報を前計算します。 | O(n) |

### `Tree.add_edge`

[Tree のメソッド](#tree-メソッド) · [ソース](../core.py#L456)

```python
add_edge(u: Node, v: Node, w: Weight = Weight(1)) -> None
```

無向辺を 1 本追加します。

連結性チェックで拒否された辺を追加しても、木の状態は変わりません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 一方の端点。 |
| `v` | `Node` | もう一方の端点。 |
| `w` | `Weight` | 辺の重み。 |

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 端点が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | ``connectivity_check`` が有効で、追加辺が閉路を作る場合。 |

**戻り値** — ``None``.

**時間計算量** — 連結性を確認する場合は償却 O(alpha(n))、省略する場合は O(1)。

### `Tree.build`

[Tree のメソッド](#tree-メソッド) · [ソース](../core.py#L490)

```python
build(r: Node = Node(0)) -> None
```

根を設定し、探索順などの情報を前計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `r` | `Node` | 根となる頂点。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフの辺数がちょうど ``n - 1`` でない場合。 |
| `IndexError` | ``r`` が ``[0, n)`` の範囲外の場合。 |

**戻り値** — ``None``.

**時間計算量** — O(n)
