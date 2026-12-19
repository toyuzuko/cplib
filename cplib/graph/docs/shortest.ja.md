<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.shortest

[English](shortest.md)

[パッケージガイド](../README.ja.md) · [ソース](../shortest.py)

[`dijkstra_with_prev`](#dijkstra_with_prev) · [`radix_dijkstra_with_prev`](#radix_dijkstra_with_prev) · [`zero_one_bfs_with_prev`](#zero_one_bfs_with_prev) · [`zero_one_bfs`](#zero_one_bfs) · [`simplify_graph`](#simplify_graph) · [`dijkstra`](#dijkstra) · [`radix_dijkstra`](#radix_dijkstra) · [`bfs`](#bfs) · [`bellman_ford`](#bellman_ford) · [`ShortestPathResult`](#shortestpathresult) · [`shortest_path`](#shortest_path) · [`warshall_floyd`](#warshall_floyd) · [`report_and_run`](#report_and_run) · [`update_dist_matrix`](#update_dist_matrix)

## `dijkstra_with_prev`

[ソース](../shortest.py#L22)

Dijkstra 法を実行し、直前頂点の情報も保持します。

```python
dijkstra_with_prev(graph: Graph | CSRGraph, source: Node) -> tuple[list[Weight], list[Node]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph \| CSRGraph` | 辺の重みが非負の隣接リスト形式または CSR 形式のグラフ。 |
| `source` | `Node` | 始点。 |

**戻り値** — tuple[list[Weight], list[Node]]：距離と直前頂点の配列。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` に負の重みの辺が含まれる場合。 |

**時間計算量**

- ``O((n + m) log n)``

**空間計算量**

- ``O(n + m)`` の補助記憶領域を使用します。これには、キューに格納された距離候補も含まれます。

**使用例**

```python
from cplib.graph import Graph, dijkstra_with_prev

graph = Graph(3)
graph.add_edge(0, 1, 4)
graph.add_edge(1, 2, 2)
distances, previous = dijkstra_with_prev(graph, 0)
(distances, previous)  # => ([0, 4, 6], [-1, 0, 1])
```

## `radix_dijkstra_with_prev`

[ソース](../shortest.py#L86) · [Library Checker · shortest_path.radix_heap](../../../test/library_checker/shortest_path.radix_heap.test.py)

基数ヒープを使って Dijkstra 法を実行します。

辺の重みは非負の整数でなければなりません。二分ヒープ方式と比較すると、最短経路距離が実用的な整数範囲内に収まる場合、こちらの方が処理速度が向上する可能性があります。

```python
radix_dijkstra_with_prev(graph: Graph, source: Node) -> tuple[list[Weight], list[Node]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 辺の重みが非負整数の重み付きグラフ。 |
| `source` | `Node` | 始点。 |

**戻り値** — tuple[list[Weight], list[Node]]：距離と直前頂点の配列。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` に負の重みの辺が含まれる場合。 |

**時間計算量** — 最短距離の最大値を ``C`` として、O((n + m) log C)。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import Graph, radix_dijkstra_with_prev

graph = Graph(2)
graph.add_edge(0, 1, 3)
radix_dijkstra_with_prev(graph, 0)  # => ([0, 3], [-1, 0])
```

## `zero_one_bfs_with_prev`

[ソース](../shortest.py#L136)

辺の重みが 0 または 1 のグラフで最短距離と直前の頂点を求めます。

```python
zero_one_bfs_with_prev(graph: Graph, source: Node) -> tuple[list[Weight], list[Node]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | すべての辺の重みが 0 または 1 の有向または無向グラフ。 |
| `source` | `Node` | 始点。 |

**戻り値**

各頂点への距離と直前の頂点。到達不能な頂点の距離は ``Graph.dst_inf``、始点と到達不能な頂点の直前の頂点は ``-1`` です。同距離の場合、ダイクストラ法と異なる最短路木を返すことがあります。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 始点が ``[0, graph.n)`` の範囲外の場合。 |
| `ValueError` | 到達不能な辺も含め、重みが 0 でも 1 でもない辺がある場合。 |

**注意点**

重みが 0 または 1 に限られるときに明示的に呼び出します。``shortest_path`` はこの条件を自動判定しません。

**時間計算量** — すべての辺の重みの検査を含めて O(n + m)。

**空間計算量** — キュー内の距離候補も含めて O(n + m)。

**使用例**

```python
from cplib.graph import Graph, zero_one_bfs_with_prev

g = Graph(3, is_directed=True)
g.add_edge(0, 1, 1)
g.add_edge(0, 2, 0)
g.add_edge(2, 1, 0)
zero_one_bfs_with_prev(g, 0)  # => ([0, 0, 0], [-1, 2, 0])
```

## `zero_one_bfs`

[ソース](../shortest.py#L195)

辺の重みが 0 または 1 のグラフで最短距離を求めます。

`zero_one_bfs_with_prev` と同じ入力検査と距離の番兵値を使います。``shortest_path`` はこの関数を自動選択しません。

```python
zero_one_bfs(graph: Graph, source: Node) -> list[Weight]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | すべての辺の重みが 0 または 1 の有向または無向グラフ。 |
| `source` | `Node` | 始点。 |

**戻り値** — 最短距離の一覧。到達不能な頂点には ``Graph.dst_inf`` を使います。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 始点が ``[0, graph.n)`` の範囲外の場合。 |
| `ValueError` | 辺の重みが 0 でも 1 でもない場合。 |

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

## `simplify_graph`

[ソース](../shortest.py#L297)

自己ループを除き、平行辺は最小重みの辺にまとめます。

```python
simplify_graph(graph: Graph) -> Graph
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力グラフ。 |

**戻り値** — 同じ頂点集合を持つ簡略化したグラフ（Graph）。

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(m)``

**使用例**

```python
from cplib.graph import Graph, simplify_graph

graph = Graph(2)
graph.add_edge(0, 0, 1)
graph.add_edge(0, 1, 5)
graph.add_edge(0, 1, 2)
simplified = simplify_graph(graph)
simplified.m, simplified.wt  # => (1, [2])
```

## `dijkstra`

[ソース](../shortest.py#L342) · [AOJ · ALDS1_12_B](../../../test/aoj/ALDS1_12_B.test.py) · [AOJ · ALDS1_12_C](../../../test/aoj/ALDS1_12_C.test.py) · [AOJ · GRL_1_A](../../../test/aoj/GRL_1_A.test.py)

Dijkstra 法で ``source`` からの最短距離を返します。

```python
dijkstra(graph: Graph | CSRGraph, source: Node) -> list[Weight]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph \| CSRGraph` | 辺の重みが非負の隣接リスト形式または CSR 形式のグラフ。 |
| `source` | `Node` | 始点。 |

**戻り値** — list[Weight]：``source`` から各頂点への距離。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` に負の重みの辺が含まれる場合。 |

**時間計算量** — O((n + m) log n)

**空間計算量** — キュー内の距離候補も含めて O(n + m)。

**使用例**

```python
from cplib.graph import Graph, dijkstra

graph = Graph(2)
graph.add_edge(0, 1, 7)
dijkstra(graph, 0)  # => [0, 7]
```

## `radix_dijkstra`

[ソース](../shortest.py#L372)

基数ヒープを使った Dijkstra 法で ``source`` からの最短距離を求めます。

```python
radix_dijkstra(graph: Graph, source: Node) -> list[Weight]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 辺の重みが非負整数のグラフ。 |
| `source` | `Node` | 始点。 |

**戻り値** — list[Weight]：``source`` から各頂点への距離。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` に負の重みの辺が含まれる場合。 |

**時間計算量** — 最短距離の最大値を ``C`` として、O((n + m) log C)。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import Graph, radix_dijkstra

graph = Graph(2)
graph.add_edge(0, 1, 7)
radix_dijkstra(graph, 0)  # => [0, 7]
```

## `bfs`

[ソース](../shortest.py#L401) · [AOJ · ALDS1_11_C](../../../test/aoj/ALDS1_11_C.test.py)

重みなしグラフで ``source`` からの最短距離を返します。

すべての辺はコスト ``1`` として扱われます。保存されている辺の重みは無視されます。

```python
bfs(graph: Graph, source: Node) -> list[Weight]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | すべての辺のコストを 1 とみなすグラフ。 |
| `source` | `Node` | 始点。 |

**戻り値** — list[Weight]：``source`` から各頂点への距離。

**時間計算量** — O(n + m)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import Graph, bfs

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
bfs(graph, 0)  # => [0, 1, 2]
```

## `bellman_ford`

[ソース](../shortest.py#L431) · [AOJ · GRL_1_B](../../../test/aoj/GRL_1_B.test.py)

Bellman-Ford 法で ``source`` からの最短距離を返します。

到達可能な負閉路の影響を受ける頂点には ``-Graph.dst_inf`` を設定します。

```python
bellman_ford(graph: Graph, source: Node) -> list[Weight]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力グラフ。 |
| `source` | `Node` | 始点。 |

**戻り値** — list[Weight]：``source`` から各頂点への距離。

**時間計算量** — O(n m)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import Graph, bellman_ford

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, -1)
bellman_ford(graph, 0)  # => [0, 2, 1]
```

## `ShortestPathResult`

[ソース](../shortest.py#L461)

最短経路計算の結果。

```python
ShortestPathResult(distance: Weight, path: list[Node])
```

| 属性 | 説明 |
| --- | --- |
| `distance` | 始点から終点までの最短距離。 |
| `path` | 始点から終点への最短経路上の頂点。 |

経路は最短経路のうちの 1 つで、両端点を含みます。距離の型はグラフと同じ ``Weight`` です。

**空間計算量**

- ``O(k)`` となります。ここで ``k`` は経路の長さを表します。

**使用例**

```python
from cplib.graph import Graph, shortest_path

graph = Graph(3)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
graph.add_edge(0, 2, 8)
result = shortest_path(graph, 0, 2)
result.distance, result.path  # => (5, [0, 1, 2])
```

## `shortest_path`

[ソース](../shortest.py#L490) · [Library Checker · shortest_path.csr](../../../test/library_checker/shortest_path.csr.test.py) · [Library Checker · shortest_path](../../../test/library_checker/shortest_path.test.py)

``source`` から ``target`` への最短経路を 1 つ返します。

グラフのフラグに応じて BFS、Dijkstra 法、Bellman-Ford 法を自動選択します。BFS と Dijkstra 法は終点の距離が確定すると終了します。

```python
shortest_path(graph: Graph | CSRGraph, source: Node, target: Node) -> ShortestPathResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph \| CSRGraph` | 隣接リスト形式または CSR 形式のグラフ。 |
| `source` | `Node` | 始点。 |
| `target` | `Node` | 終点。 |

**戻り値** — ShortestPathResult：最短距離と、その距離を達成する経路。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 経路がない場合、または終点が負閉路の影響を受ける場合。 |

**時間計算量**

選択した単一始点最短経路アルゴリズムが計算量を決めます。
    - 重みなしグラフに対する BFS は O(n + m)
    - 辺の重みが非負のグラフに対する Dijkstra 法は O((n + m) log n)。
    - 負の重みの辺を含むグラフに対する Bellman-Ford 法は O(n m)。

**空間計算量** — 二分ヒープを使う場合は O(n + m)、BFS または Bellman-Ford 法を使う場合は O(n) です。

**使用例**

```pycon
>>> from cplib.graph import CSRGraph, shortest_path
>>> graph = CSRGraph(3, [(0, 1, 4), (1, 2, 1)], is_directed=True)
>>> result = shortest_path(graph, 0, 2)
>>> result.distance, result.path
(5, [0, 1, 2])
>>> shortest_path(graph, 2, 0)
Traceback (most recent call last):
    ...
ValueError: No path exists from the source to the target
```

## `warshall_floyd`

[ソース](../shortest.py#L549) · [AOJ · GRL_1_C](../../../test/aoj/GRL_1_C.test.py)

全頂点対間の最短距離を返します。

```python
warshall_floyd(graph: Graph) -> list[list[Weight]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 入力グラフ。 |

**戻り値**

``dist[u][v]`` が ``u`` から ``v`` への最短距離を表す行列 ``dist``（list[list[Weight]]）。負閉路の影響を受ける組は ``-Graph.dst_inf``、到達不能な組は ``Graph.dst_inf``。

**時間計算量** — O(n^3)

**空間計算量** — O(n^2)

**使用例**

```python
from cplib.graph import Graph, warshall_floyd

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
graph.add_edge(0, 2, 8)
dist = warshall_floyd(graph)
dist[0][2], dist[2][0] == Graph.dst_inf  # => (5, True)
```

## `report_and_run`

[ソース](../shortest.py#L781) · [AOJ · GRL_1_C.report_and_run](../../../test/aoj/GRL_1_C.report_and_run.test.py)

ブロック化した Report-and-Run 法で全頂点対間の最短距離を返します。

```python
report_and_run(graph: Graph) -> list[list[Weight]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 整数の重みを持つ有向または無向グラフ。出力する有限の距離は -Graph.dst_inf より大きく、Graph.dst_inf より小さい必要があります。 |

**戻り値**

始点と終点を添字とする行列。到達不能な組の値は Graph.dst_inf、対角成分は 0 です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの連結成分に負閉路がある場合。 |

**時間計算量**

整数演算を数えて O((n + m)^2)、または m = O(n) なら O(n^2)。ブロック化フェーズは Report 辺の走査を O(n(n + m)) に抑えます。基本フォールバックでは、各始点から O(m) 回の緩和成功と候補追加が起きます。各候補を入辺へ報告する処理は、全始点を通じて O(m^2) です。

**空間計算量** — 基本手順に切り替えた場合に使う候補のスタックも含めて O(n(n + m))。

**参考文献**

河原林健一・小原優「Report-and-Run：疎グラフにおける全対最短経路問題に対する簡潔な最適アルゴリズム」 https://arxiv.org/abs/2612.03886

**使用例**

```python
from cplib.graph import Graph, report_and_run

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1, 2)
graph.add_edge(1, 2, 3)
graph.add_edge(0, 2, 8)
dist = report_and_run(graph)
dist[0][2], dist[2][0] == Graph.dst_inf  # => (5, True)
```

## `update_dist_matrix`

[ソース](../shortest.py#L865)

辺を 1 本追加した後の全頂点対間距離行列を更新します。

```python
update_dist_matrix(
    dist_matrix: list[list[Weight]],
    u: Node,
    v: Node,
    w: Weight,
    is_directed: bool = True,
) -> None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `dist_matrix` | `list[list[Weight]]` | 負閉路のないグラフの厳密な全頂点対最短距離行列。到達不能な頂点の組には ``Graph.dst_inf`` を使います。 |
| `u` | `Node` | 新しい辺の始点。 |
| `v` | `Node` | 新しい辺の終点。 |
| `w` | `Weight` | 新しい辺の重み。``-Graph.dst_inf`` より大きく、``Graph.dst_inf`` より小さい値を指定します。 |
| `is_directed` | `bool` | 追加する辺を有向辺として扱うかどうか。 |

**戻り値**

``None``。渡した行列を直接更新します。更新前後の有限の距離は ``-Graph.dst_inf`` より大きく、``Graph.dst_inf`` より小さい必要があります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列がすでに負閉路の影響を含む場合、新しい辺によって負閉路が生じる場合、または ``w`` が対応範囲外の場合。いずれの場合も行列は変化しません。 |

**時間計算量** — 処理する入力または格納しているデータの大きさを n とすると `O(n^2)`。

**空間計算量** — 渡した距離行列を直接更新するため、追加領域は O(1)。

**使用例**

```python
from cplib.graph import Graph, update_dist_matrix

dist = [[0, 5], [Graph.dst_inf, 0]]
update_dist_matrix(dist, 0, 1, 2)
dist[0][1], dist[1][0] == Graph.dst_inf  # => (2, True)
```
