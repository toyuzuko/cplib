<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.spanning

[English](spanning.md)

[パッケージガイド](../README.ja.md) · [ソース](../spanning.py)

[`MinimumSpanningTreeResult`](#minimumspanningtreeresult) · [`minimum_spanning_tree`](#minimum_spanning_tree) · [`directed_minimum_spanning_tree`](#directed_minimum_spanning_tree) · [`MinimumDiameterSpanningTreeResult`](#minimumdiameterspanningtreeresult) · [`minimum_diameter_spanning_tree`](#minimum_diameter_spanning_tree)

## `MinimumSpanningTreeResult`

[ソース](../spanning.py#L14)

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

[ソース](../spanning.py#L42) · [AOJ · ALDS1_12_A](../../../test/aoj/ALDS1_12_A.test.py) · [AOJ · GRL_2_A](../../../test/aoj/GRL_2_A.test.py) · [Library Checker · minimum_spanning_tree](../../../test/library_checker/minimum_spanning_tree.test.py)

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

## `directed_minimum_spanning_tree`

[ソース](../spanning.py#L92) · [AOJ · GRL_2_B](../../../test/aoj/GRL_2_B.test.py) · [Library Checker · directedmst](../../../test/library_checker/directedmst.test.py)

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

[ソース](../spanning.py#L188)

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

[ソース](../spanning.py#L216) · [Library Checker · minimum_diameter_spanning_tree](../../../test/library_checker/minimum_diameter_spanning_tree.test.py)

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
