<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.spanning

[English](spanning.md)

[パッケージガイド](../README.ja.md) · [ソース](../spanning.py)

[`MinimumSpanningTreeResult`](#minimumspanningtreeresult) · [`minimum_spanning_tree`](#minimum_spanning_tree) · [`boruvka`](#boruvka) · [`directed_minimum_spanning_tree`](#directed_minimum_spanning_tree) · [`MinimumDiameterSpanningTreeResult`](#minimumdiameterspanningtreeresult) · [`minimum_diameter_spanning_tree`](#minimum_diameter_spanning_tree) · [`KruskalReconstructionTree`](#kruskalreconstructiontree)

## `MinimumSpanningTreeResult`

[ソース](../spanning.py#L15)

最小全域木を求めた結果。

```python
MinimumSpanningTreeResult(edges: list[EdgeNum], weight: Weight)
```

| 属性 | 説明 |
| --- | --- |
| `edges (list[EdgeNum])` | 最小全域木または有向全域木に含まれる辺を、元のグラフの辺番号で並べたリスト。並び順は規定しません。 |
| `weight (Weight)` | 最小全域木または有向全域木に含まれる辺の重みの合計。 |

この結果型は有向・無向の両方の実装で使われます。

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import Graph, minimum_spanning_tree

graph = Graph(3)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
graph.add_edge(0, 2, 8)
result = minimum_spanning_tree(graph)
result.weight, sorted(result.edges)  # => (5, [0, 1])
```

## `minimum_spanning_tree`

[ソース](../spanning.py#L43) · [AOJ · ALDS1_12_A](../../../test/aoj/ALDS1_12_A.test.py) · [AOJ · GRL_2_A](../../../test/aoj/GRL_2_A.test.py) · [Library Checker · minimum_spanning_tree](../../../test/library_checker/minimum_spanning_tree.test.py)

Kruskal 法で最小全域木を求めます。

```python
minimum_spanning_tree(graph: Graph) -> MinimumSpanningTreeResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 無向グラフ。 |

**戻り値**

戻り値 MinimumSpanningTreeResult の各フィールド
    - edges：MST に含まれる辺の番号
    - weight：最小全域木の合計重み

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが有向、または連結でない場合。 |

**使用例**

```python
from cplib.graph import Graph, minimum_spanning_tree

g = Graph(3)
g.add_edge(0, 1, 10)
g.add_edge(1, 2, 5)
g.add_edge(0, 2, 15)
result = minimum_spanning_tree(g)
print(result.weight)  # 15
```

**空間計算量** — O(n + m)

**時間計算量** — O(m log m)

## `boruvka`

[ソース](../spanning.py#L93)

辺を必要に応じて生成する無向グラフの最小全域森を求めます。

```python
boruvka(
    n: int,
    candidates: Callable[[Sequence[int]], Iterable[tuple[int, int, int]]],
) -> list[tuple[int, int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `candidates` | `Callable[[Sequence[int]], Iterable[tuple[int, int, int]]]` | 各段階で 1 回、各頂点の連結成分 ID の列を受け取る関数です。外に出る辺がある成分ごとに、そのうち最も軽い辺を少なくとも 1 本含むように (u, v, 重み) を列挙します。ほかの辺も含められます。 |

**戻り値**

選んだ辺を表す (u, v, 重み) のリスト。連結成分 ID は 0 以上 n 未満の代表頂点です。自己ループ、重複、同じ重みの辺を許します。必要な候補が各成分についてそろうことは呼び出し側で保証してください。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |
| `IndexError` | 候補辺の端点が範囲外の場合。 |

**時間計算量**

反復は O(log(n + 1)) 回です。1 回の候補辺数を c として、コールバックの処理を除き各回 O(n α(n) + c) です。

**空間計算量** — コールバックを除き O(n)。

**使用例**

```python
from cplib.graph import boruvka

edges = [(0, 1, 5), (0, 2, 1), (1, 2, 3)]
sorted(boruvka(4, lambda component: edges))  # => [(0, 2, 1), (1, 2, 3)]
```

## `directed_minimum_spanning_tree`

[ソース](../spanning.py#L153) · [AOJ · GRL_2_B](../../../test/aoj/GRL_2_B.test.py) · [Library Checker · directedmst](../../../test/library_checker/directedmst.test.py)

有向グラフの最小有向全域木を求めます。

指定した頂点を根とする有向全域木のうち、辺の重みの合計が最小のものを求めます。最小費用有向全域木や最小分岐とも呼ばれます。

```python
directed_minimum_spanning_tree(graph: Graph, root: Node) -> MinimumSpanningTreeResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向グラフ。 |
| `root` | `Node` | 有向全域木の根（0 始まり）。 |

**戻り値**

戻り値 MinimumSpanningTreeResult の各フィールド
    - edges：最小有向全域木に含まれる辺の番号
    - weight は最小有向全域木の辺の重みの合計

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが無向の場合。 |
| `ValueError` | 指定した頂点を根とする有向全域木が存在しない場合。 |

**空間計算量** — O(n + m)

**時間計算量** — O((n + m) log n)

**使用例**

```python
from cplib.graph import Graph, directed_minimum_spanning_tree

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
graph.add_edge(0, 2, 8)
directed_minimum_spanning_tree(graph, root=0).weight  # => 5
```

## `MinimumDiameterSpanningTreeResult`

[ソース](../spanning.py#L249)

最小直径全域木を求めた結果。

```python
MinimumDiameterSpanningTreeResult(edges: list[EdgeNum], diameter: Weight)
```

| 属性 | 説明 |
| --- | --- |
| `edges` | 返される直径を達成する全域木を構成する辺番号。 |
| `diameter` | その全域木の直径。 |

辺番号は元のグラフ上の番号で、順序は未規定です。返された辺は元のグラフの全域木を構成します。最適解が複数ある場合はいずれかを返します。

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.graph import Graph, minimum_diameter_spanning_tree

graph = Graph(3)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
result = minimum_diameter_spanning_tree(graph)
result.diameter, sorted(result.edges)  # => (5, [0, 1])
```

## `minimum_diameter_spanning_tree`

[ソース](../spanning.py#L277) · [Library Checker · minimum_diameter_spanning_tree](../../../test/library_checker/minimum_diameter_spanning_tree.test.py)

直径が最小の全域木を求めます。

```python
minimum_diameter_spanning_tree(graph: Graph) -> MinimumDiameterSpanningTreeResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 辺の重みが非負の連結無向グラフ。 |

**戻り値**

MinimumDiameterSpanningTreeResult：最適な全域木の辺集合と直径。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向グラフ、非連結、または負の重みの辺を含む場合。 |

**時間計算量**

- 全始点からの Dijkstra 法が支配的で、通常 ``O(n m log n + n^3)`` です。

**空間計算量**

- ``O(n^2)``

**使用例**

```python
from cplib.graph import Graph, minimum_diameter_spanning_tree

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
minimum_diameter_spanning_tree(graph).diameter  # => 2
```

## `KruskalReconstructionTree`

[メソッド](#kruskalreconstructiontree-メソッド) · [ソース](../spanning.py#L400) · [Library Checker · minimum_spanning_tree.kruskal_reconstruction_tree](../../../test/library_checker/minimum_spanning_tree.kruskal_reconstruction_tree.test.py) · [Library Checker · unionfind.kruskal_reconstruction_tree](../../../test/library_checker/unionfind.kruskal_reconstruction_tree.test.py)

辺の重みの上限を上げたときの連結成分の併合を記録します。

元の頂点は 0 から n-1 の葉です。内部ノードは各重みで併合される 2 個以上の成分をまとめます。親の ID は子より大きいので、ID の昇順に処理すると子から親への木 DP ができます。非連結グラフでは森になります。

```python
KruskalReconstructionTree(graph: Graph)
```

併合の履歴を表す森を構築し、重軽分解でクエリの準備をします。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが有向の場合。 |

**構築時間** — O(n + m log(m + 1))

| 属性 | 説明 |
| --- | --- |
| `n` | 元の頂点数。 |
| `roots` | 最終的な連結成分ごとに 1 個の根。 |
| `parent` | 親ノードの ID。根では -1。 |
| `children` | 各ノードの子の ID のリスト。葉では空。 |
| `weight` | 併合時の重み。葉では None。 |
| `size` | 各成分に含まれる元の頂点数。 |
| `edges` | 最小全域森の一例を構成する元の辺の添字。 |

**空間計算量** — 保持する空間は O(n)、構築中は O(n + m)。

**使用例**

```python
from cplib.graph import Graph, KruskalReconstructionTree

g = Graph(4)
g.add_edge(0, 1, 5)
g.add_edge(1, 2, 5)
tree = KruskalReconstructionTree(g)
node = tree.component(0, 5)
tree.size[node], sorted(tree.children[node])  # => (3, [0, 1, 2])
```

### `KruskalReconstructionTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`component`](#kruskalreconstructiontreecomponent) | 重みが limit 以下の辺で vertex とつながる連結成分のノードを返します。 | O(log(n + 1)) |
| [`merge_node`](#kruskalreconstructiontreemerge_node) | 初めて同じ成分になるノードを返します。u == v ならその葉、非連結なら None を返します。 | O(log(n + 1)) |

### `KruskalReconstructionTree.component`

[KruskalReconstructionTree のメソッド](#kruskalreconstructiontree-メソッド) · [ソース](../spanning.py#L497)

```python
component(vertex: int, limit: int) -> int
```

重みが limit 以下の辺で vertex とつながる連結成分のノードを返します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | vertex が元の頂点でない場合。 |

**時間計算量** — O(log(n + 1))

**使用例**

```python
from cplib.graph import Graph, KruskalReconstructionTree

g = Graph(2)
g.add_edge(0, 1, -4)
tree = KruskalReconstructionTree(g)
tree.component(1, -5), tree.component(1, -4)  # => (1, 2)
```

### `KruskalReconstructionTree.merge_node`

[KruskalReconstructionTree のメソッド](#kruskalreconstructiontree-メソッド) · [ソース](../spanning.py#L535)

```python
merge_node(u: int, v: int) -> int | None
```

初めて同じ成分になるノードを返します。u == v ならその葉、非連結なら None を返します。

異なる 2 頂点が連結なら、このノードの重みは両者を結ぶパス上の最大辺重みの最小値です。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | どちらかの端点が元の頂点でない場合。 |

**時間計算量** — O(log(n + 1))

**使用例**

```python
from cplib.graph import Graph, KruskalReconstructionTree

g = Graph(3)
g.add_edge(0, 1, 7)
tree = KruskalReconstructionTree(g)
tree.merge_node(0, 1), tree.merge_node(1, 1), tree.merge_node(0, 2)  # => (3, 1, None)
```
