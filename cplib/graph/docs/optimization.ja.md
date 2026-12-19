<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.optimization

[English](optimization.md)

[パッケージガイド](../README.ja.md) · [ソース](../optimization.py)

[`maximum_independent_set`](#maximum_independent_set) · [`maximum_clique`](#maximum_clique) · [`minimum_vertex_cover`](#minimum_vertex_cover) · [`bounded_vertex_cover`](#bounded_vertex_cover) · [`MinimumSteinerTreeResult`](#minimumsteinertreeresult) · [`minimum_steiner_tree`](#minimum_steiner_tree) · [`undirected_chinese_postman_problem`](#undirected_chinese_postman_problem) · [`bitonic_tsp`](#bitonic_tsp) · [`TravelingSalesmanResult`](#travelingsalesmanresult) · [`traveling_salesman_problem`](#traveling_salesman_problem)

## `maximum_independent_set`

[ソース](../optimization.py#L82)

単純無向グラフの最大独立集合を 1 つ求めます。

```python
maximum_independent_set(graph: Graph) -> list[Node]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 単純無向グラフ。 |

**戻り値** — 最大独立集合を構成する頂点。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向の場合、または自己ループを含む場合。 |

**時間計算量** — 最悪時は ``n`` に対して指数時間です。

**空間計算量** — 最悪時は ``n`` に対して指数時間です。

**使用例**

```python
from cplib.graph import Graph, maximum_independent_set

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
sorted(maximum_independent_set(graph))  # => [0, 2]
```

## `maximum_clique`

[ソース](../optimization.py#L113)

単純無向グラフの最大クリークを 1 つ求めます。

```python
maximum_clique(graph: Graph) -> list[Node]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 単純無向グラフ。 |

**戻り値** — 最大クリークを構成する頂点。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向の場合、または自己ループを含む場合。 |

**時間計算量** — 最悪時は ``n`` に対して指数時間です。

**空間計算量** — 最悪時は ``n`` に対して指数時間です。

**使用例**

```python
from cplib.graph import Graph, maximum_clique

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
sorted(maximum_clique(graph))  # => [0, 1, 2]
```

## `minimum_vertex_cover`

[ソース](../optimization.py#L147)

単純無向グラフの最小頂点被覆を 1 つ求めます。

```python
minimum_vertex_cover(graph: Graph) -> list[Node]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 単純無向グラフ。 |

**戻り値** — 最小頂点被覆を構成する頂点。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向の場合、または自己ループを含む場合。 |

**時間計算量** — 最悪時は ``n`` に対して指数時間です。

**空間計算量** — 最悪時は ``n`` に対して指数時間です。

**使用例**

```python
from cplib.graph import Graph, minimum_vertex_cover

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
minimum_vertex_cover(graph)  # => [1]
```

## `bounded_vertex_cover`

[ソース](../optimization.py#L178)

有界探索木法でサイズ ``k`` 以下の頂点被覆を求めます。

```python
bounded_vertex_cover(graph: Graph, k: int) -> list[Node] | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力となる無向グラフ。 |
| `k` | `int` | 頂点被覆のサイズ上限。 |

**戻り値**

サイズ ``k`` 以下の頂点被覆を構成する頂点。該当する頂点被覆がなければ ``None``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向、または ``k`` が負の場合。 |

**時間計算量** — 最悪計算量は O(2^k n m) です。

**空間計算量** — O(2^k + n + m)

**使用例**

```python
from cplib.graph import Graph, bounded_vertex_cover

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
bounded_vertex_cover(graph, k=1) is None  # => True
```

## `MinimumSteinerTreeResult`

[ソース](../optimization.py#L290)

最小シュタイナー木のクエリ結果。

```python
MinimumSteinerTreeResult(edges: list[EdgeNum], weight: Weight)
```

| 属性 | 説明 |
| --- | --- |
| `edges` | 最適なシュタイナー木に含まれる辺の番号。 |
| `weight` | その木の辺の重みの合計。 |

終端以外のシュタイナー頂点は、返す辺から読み取れます。返す辺はすべての終端頂点を含む連結部分グラフを構成します。最適なシュタイナー木を 1 つ返します。

**空間計算量**

- 返す辺の数を ``e`` として ``O(e)``。

**使用例**

```python
from cplib.graph import Graph, minimum_steiner_tree

graph = Graph(3)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
graph.add_edge(0, 2, 8)
result = minimum_steiner_tree(graph, [0, 2])
sorted(result.edges), result.weight  # => ([0, 1], 5)
```

## `minimum_steiner_tree`

[ソース](../optimization.py#L319) · [Library Checker · minimum_steiner_tree](../../../test/library_checker/minimum_steiner_tree.test.py)

すべての終端頂点を結ぶ最小シュタイナー木を求めます。

```python
minimum_steiner_tree(graph: Graph, terminals: list[Node]) -> MinimumSteinerTreeResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 負の重みを含まない重み付きグラフ。 |
| `terminals` | `list[Node]` | 互いに接続する必要がある終端頂点。 |

**戻り値**

最適なシュタイナー木 1 つの辺集合と、辺の重みの合計を含む MinimumSteinerTreeResult。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 負の重みの辺がある場合、または終端頂点が同じ連結成分に属していない場合。 |

**時間計算量**

- ``O(3^k n + 2^k m log n)`` となります。ここで ``k = len(terminals)`` です。

**空間計算量**

- ``O(2^k n)``

**使用例**

```python
from cplib.graph import Graph, minimum_steiner_tree

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
minimum_steiner_tree(graph, [0, 2]).weight  # => 2
```

## `undirected_chinese_postman_problem`

[ソース](../optimization.py#L409) · [AOJ · DPL_2_B](../../../test/aoj/DPL_2_B.test.py)

すべての辺を少なくとも 1 回通る最短の閉じた歩道の長さを返します。

孤立頂点は無視されます。少なくとも 1 つの辺に接続しているすべての頂点は、同じ連結成分に属している必要があります。

```python
undirected_chinese_postman_problem(graph: Graph) -> Weight
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 辺の重みが非負の無向グラフ。 |

**戻り値**

すべての辺を少なくとも 1 回通って出発点に戻る歩道の長さの最小値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向グラフ、負の重みの辺を含む、または辺を持つ連結成分が複数ある場合。 |

**時間計算量** — O(n^3 + k^2 2^k)、ここで ``k`` は奇数次数の頂点の数を表す。

**空間計算量** — O(n^2 + 2^k)

**使用例**

```python
from cplib.graph import Graph, undirected_chinese_postman_problem

graph = Graph(3)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
undirected_chinese_postman_problem(graph)  # Both edges are traversed twice.  => 10
```

## `bitonic_tsp`

[ソース](../optimization.py#L479) · [AOJ · DPL_2_C](../../../test/aoj/DPL_2_C.test.py)

平面上の点を通る最短ビトニック巡回路の長さを返します。

点は x 座標の昇順に並べます。ビトニック巡回路は、最も左の点から一方の経路を x 座標が増加する向きにたどって最も右の点まで進み、もう一方の経路を x 座標が減少する向きにたどって出発点に戻ります。各点は巡回路にちょうど 1 回ずつ現れます。

```python
bitonic_tsp(points: list[tuple[float, float]]) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `points` | `list[tuple[float, float]]` | x 座標の昇順に並んだ点。 |

**戻り値** — 最短のビトニック巡回路の長さ。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 点が 2 つ未満の場合、または x 座標が狭義単調増加でない場合。 |

**時間計算量** — ``n = len(points)`` として O(n^2)。

**空間計算量** — O(n^2)

**使用例**

```python
from cplib.graph import bitonic_tsp

bitonic_tsp([(0, 0), (3, 4), (6, 0)])  # => 16.0
```

## `TravelingSalesmanResult`

[ソース](../optimization.py#L540)

巡回セールスマン問題の 1 回のクエリ結果。

```python
TravelingSalesmanResult(path: list[Node], weight: Weight)
```

| 属性 | 説明 |
| --- | --- |
| `path` | 訪問頂点で表した最適なハミルトン閉路。 |
| `weight` | その巡回路の合計重み。 |

巡回路の頂点を ``0`` から訪問順に並べて返します。最後に ``0`` へ戻る辺の重みは ``weight`` に含みます。最適なハミルトン閉路を 1 つ返します。

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.graph import Graph, traveling_salesman_problem

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
tour = traveling_salesman_problem(graph)
tour.path, tour.weight  # => ([0, 1, 2], 3)
```

## `traveling_salesman_problem`

[ソース](../optimization.py#L569) · [AOJ · DPL_2_A](../../../test/aoj/DPL_2_A.test.py)

頂点 ``0`` を出発して ``0`` に戻る巡回セールスマン問題を解きます。

疎グラフと密グラフの両方に対応します。平行辺は最小重みの辺にまとめ、自己ループは無視します。頂点が 1 つの場合、コスト 0 の巡回路を返します。

```python
traveling_salesman_problem(graph: Graph) -> TravelingSalesmanResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 重み付きの有向または無向グラフ。巡回路の途中や全体の有限の費用は ``-Graph.dst_inf`` より大きく、``Graph.dst_inf`` より小さい必要があります。 |

**戻り値** — TravelingSalesmanResult：最小コストの巡回路と合計重み。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが空の場合、またはハミルトン閉路が存在しない場合。 |

**時間計算量**

- ``O(m + n^2 2^n)``

**空間計算量**

- ``O(n 2^n)``

**使用例**

```python
from cplib.graph import Graph, traveling_salesman_problem

graph = Graph(3)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
graph.add_edge(0, 2, 8)
traveling_salesman_problem(graph).weight  # => 13
```
