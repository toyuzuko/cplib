<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.walk

[English](walk.md)

[パッケージガイド](../README.ja.md) · [ソース](../walk.py)

[`DepthFirstSearchResult`](#depthfirstsearchresult) · [`depth_first_search`](#depth_first_search) · [`CycleDetectionResult`](#cycledetectionresult) · [`cycle_detection`](#cycle_detection) · [`EulerianTrailResult`](#euleriantrailresult) · [`eulerian_trail`](#eulerian_trail) · [`k_shortest_walk`](#k_shortest_walk)

## `DepthFirstSearchResult`

[ソース](../walk.py#L16)

深さ優先探索でできる森の発見・終了情報。

```python
DepthFirstSearchResult(
    discovery: list[int],
    finish: list[int],
    parent: list[Node],
    order: list[Node],
)
```

| 属性 | 説明 |
| --- | --- |
| `discovery` | ``discovery[v]`` は頂点 ``v`` の発見時刻（1 始まり）。 |
| `finish` | ``finish[v]`` は DFS が頂点 ``v`` を離れる時刻（1 始まり）。 |
| `parent` | DFS でできる森での各頂点の親。根の場合は ``-1``。 |
| `order` | 発見順の頂点一覧。 |

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import Graph, depth_first_search

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
result = depth_first_search(graph)
result.order, result.parent  # => ([0, 1, 2], [-1, 0, 1])
```

## `depth_first_search`

[ソース](../walk.py#L44) · [AOJ · ALDS1_11_B](../../../test/aoj/ALDS1_11_B.test.py)

DFS を実行し、発見時刻と終了時刻を返します。

```python
depth_first_search(graph: Graph, starts: Sequence[Node] | None = None) -> DepthFirstSearchResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力グラフ。 |
| `starts` | `Sequence[Node] \| None` | DFS でできる森の根の候補。省略すると頂点を番号の昇順に調べます。 |

**戻り値** — DFS の探索情報。時刻は 1 始まりで、頂点を発見したときとその探索を終えたときに進みます。

**時間計算量** — O(n + m)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import Graph, depth_first_search

graph = Graph(2)
graph.add_edge(0, 1)
depth_first_search(graph).order  # => [0, 1]
```

## `CycleDetectionResult`

[ソース](../walk.py#L100)

閉路検出の結果。

```python
CycleDetectionResult(found: bool, length: int, nodes: list[Node], edges: list[EdgeNum])
```

| 属性 | 説明 |
| --- | --- |
| `found` | 閉路が見つかったかどうか。 |
| `length` | 返される閉路に含まれる頂点数。 |
| `nodes` | 見つかった閉路の 1 つについて、たどる順に並べた頂点。 |
| `edges` | その閉路上の辺番号を対応する順序で並べたもの。 |

``found`` が ``False`` の場合、残りのフィールドは空の閉路を表します。有向グラフでは辺の向きに沿った順序で、無向グラフではどちらか一方の向きで閉路を返します。

**空間計算量**

- 返す閉路の長さを ``k`` として ``O(k)``。

**使用例**

```python
from cplib.graph import Graph, cycle_detection

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
cycle = cycle_detection(graph)
cycle.found, cycle.length  # => (True, 3)
```

## `cycle_detection`

[ソース](../walk.py#L133) · [AOJ · GRL_4_A](../../../test/aoj/GRL_4_A.test.py) · [Library Checker · cycle_detection](../../../test/library_checker/cycle_detection.test.py) · [Library Checker · cycle_detection_undirected](../../../test/library_checker/cycle_detection_undirected.test.py)

グラフ内の閉路を 1 つ検出します。

```python
cycle_detection(graph: Graph) -> CycleDetectionResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力グラフ。 |

**戻り値** — CycleDetectionResult：閉路の有無と、存在する場合はその閉路。

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.graph import Graph, cycle_detection

graph = Graph(2)
graph.add_edge(0, 1)
cycle_detection(graph).found  # => False
```

## `EulerianTrailResult`

[ソース](../walk.py#L205)

オイラー路クエリの結果。

```python
EulerianTrailResult(exists: bool, path_v: list[Node], path_e: list[EdgeNum])
```

| 属性 | 説明 |
| --- | --- |
| `exists` | オイラー路が存在するかどうか。 |
| `path_v` | オイラー路の 1 つに含まれる頂点。 |
| `path_e` | 同じオイラー路を構成する辺の添字。 |

``exists`` が ``False`` の場合は両方の経路リストが空になります。経路が存在する場合、``path_e[i]`` は ``path_v[i]`` と ``path_v[i + 1]`` を結ぶ辺です。始点と終点が一致するときは閉路になることがあります。

**空間計算量**

- 返すオイラー路の領域として ``O(n + m)``。

**使用例**

```python
from cplib.graph import Graph, eulerian_trail

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
trail = eulerian_trail(graph)
trail.exists, len(trail.path_e)  # => (True, 3)
```

## `eulerian_trail`

[ソース](../walk.py#L236) · [Library Checker · eulerian_trail_directed](../../../test/library_checker/eulerian_trail_directed.test.py) · [Library Checker · eulerian_trail_undirected](../../../test/library_checker/eulerian_trail_undirected.test.py)

Hierholzer 法でオイラー路を 1 つ求めます。

```python
eulerian_trail(graph: Graph) -> EulerianTrailResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力グラフ。 |

**戻り値** — EulerianTrailResult：存在を示す値と、存在する場合はオイラー路。

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, eulerian_trail

graph = Graph(2)
graph.add_edge(0, 1)
result = eulerian_trail(graph)
(result.exists, result.path_v, result.path_e)  # => (True, [0, 1], [0])
```

## `k_shortest_walk`

[ソース](../walk.py#L335) · [Library Checker · k_shortest_walk](../../../test/library_checker/k_shortest_walk.test.py)

``source`` から ``target`` への歩道の長さを短い順に ``k`` 個返します。

辺の重みが非負の有向グラフを指定します。歩道では同じ頂点や辺を何度通っても構いません。返す長さは非減少順で、歩道が ``k`` 個未満なら返す要素も ``k`` 個未満になります。

この実装は Eppstein の迂回辺分解に基づきます。

```python
k_shortest_walk(graph: Graph, source: Node, target: Node, k: int) -> list[Weight]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 辺の重みが非負の有向グラフ。 |
| `source` | `Node` | 始点。 |
| `target` | `Node` | 終点。 |
| `k` | `int` | 列挙する歩道の長さの数。 |

**戻り値** — 短い順に並べた最初の ``k`` 個の歩道の長さ（list[Weight]）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフに負の重みの辺が含まれている場合。 |

**時間計算量**

- ``O((n + m) log n + k log k)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, k_shortest_walk

graph = Graph(2)
graph.add_edge(0, 1, 4)
k_shortest_walk(graph, 0, 1, 1)  # => [4]
```
