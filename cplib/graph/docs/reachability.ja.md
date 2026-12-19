<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.reachability

[English](reachability.md)

[パッケージガイド](../README.ja.md) · [ソース](../reachability.py)

[`NodeGroupingResult`](#nodegroupingresult) · [`strongly_connected_components`](#strongly_connected_components) · [`strongly_connected_components_raw_csr`](#strongly_connected_components_raw_csr) · [`strongly_connected_components_csr`](#strongly_connected_components_csr) · [`topological_sort`](#topological_sort) · [`OfflineDagReachability`](#offlinedagreachability) · [`offline_reachability`](#offline_reachability) · [`dominator_tree`](#dominator_tree) · [`complement_connected_components`](#complement_connected_components)

## `NodeGroupingResult`

[ソース](../reachability.py#L14)

頂点をグループに分割した結果。

```python
NodeGroupingResult(n: int, group: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `n` | グループ数。 |
| `group` | ``group[v]`` は、頂点 ``v`` に割り当てられたグループ ID です。 |

グループの番号付けはアルゴリズムによって異なります。グループ ID は ``[0, n)`` 内の連番です。この結果型は複数の分解アルゴリズムで共用します。

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.graph import Graph, strongly_connected_components

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
components = strongly_connected_components(graph)
components.n, components.group  # => (1, [0, 0, 0])
```

## `strongly_connected_components`

[ソース](../reachability.py#L43) · [AOJ · GRL_3_C](../../../test/aoj/GRL_3_C.test.py) · [Library Checker · scc](../../../test/library_checker/scc.test.py)

有向グラフの強連結成分を求めます。

```python
strongly_connected_components(graph: Graph) -> NodeGroupingResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向グラフ。 |

**戻り値** — 強連結成分の数と各頂点の強連結成分 ID を含む NodeGroupingResult。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が無向グラフの場合。 |

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, strongly_connected_components

graph = Graph(2, is_directed=True)
graph.add_edge(0, 1)
result = strongly_connected_components(graph)
(result.n, result.group)  # => (2, [0, 1])
```

## `strongly_connected_components_raw_csr`

[ソース](../reachability.py#L178)

CSR を構成する配列を直接受け取り、強連結成分を求めます。

```python
strongly_connected_components_raw_csr(
    n: int,
    start: Sequence[int],
    to: Sequence[int],
) -> NodeGroupingResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 頂点数。 |
| `start` | `Sequence[int]` | 長さ ``n + 1`` の CSR オフセット配列。 |
| `to` | `Sequence[int]` | CSR の到着先配列。 |

**戻り値** — 強連結成分の数と各頂点の強連結成分 ID を含む NodeGroupingResult。

**時間計算量** — O(n + m)、ここで ``m = len(to)``。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph.reachability import strongly_connected_components_raw_csr

start, to = [0, 1, 3, 3], [1, 0, 2]  # 0 <-> 1 -> 2
strongly_connected_components_raw_csr(3, start, to).group  # => [0, 0, 1]
```

## `strongly_connected_components_csr`

[ソース](../reachability.py#L204) · [AOJ · GRL_3_C.csr](../../../test/aoj/GRL_3_C.csr.test.py)

有向 CSR グラフの強連結成分を求めます。

```python
strongly_connected_components_csr(graph: CSRGraph) -> NodeGroupingResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `CSRGraph` | 有向 CSR グラフ。 |

**戻り値** — 強連結成分の数と各頂点の強連結成分 ID を含む NodeGroupingResult。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が無向グラフの場合。 |

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import CSRGraph, strongly_connected_components_csr

graph = CSRGraph(3, [(0, 1), (1, 0), (1, 2)], is_directed=True)
strongly_connected_components_csr(graph).group  # => [0, 0, 1]
```

## `topological_sort`

[ソース](../reachability.py#L233) · [AOJ · GRL_4_B](../../../test/aoj/GRL_4_B.test.py)

有向非巡回グラフのトポロジカル順序を 1 つ返します。

```python
topological_sort(graph: Graph) -> list[Node]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向グラフ。 |

**戻り値** — list[Node]：トポロジカル順に並んだ頂点。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が無向の場合、または閉路を含む場合。 |

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.graph import Graph, topological_sort

graph = Graph(2, is_directed=True)
graph.add_edge(0, 1)
topological_sort(graph)  # => [0, 1]
```

## `OfflineDagReachability`

[メソッド](#offlinedagreachability-メソッド) · [ソース](../reachability.py#L286)

DAG 上のオフライン到達可能性クエリ。

すべてのクエリを事前に用意します。クエリの終点を複数まとめてビットセットに詰め、トポロジカル順序と逆順に伝播させて答えを求めます。

```python
OfflineDagReachability(
    graph: Graph,
    topological_order: Sequence[Node] | None = None,
    block_size: int = 4096,
)
```

オフライン DAG 到達可能性ソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向非巡回グラフ（DAG）。 |
| `topological_order` | `Sequence[Node] \| None` | トポロジカル順序。省略すると ``graph`` から求めます。 |
| `block_size` | `int` | 1 つのビットセットにまとめるクエリ数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が無向の場合、閉路がある場合、または ``block_size`` が正でない場合。 |

**構築時間** — O(n + m)

**空間計算量**

``B = block_size``、``w`` を Python 整数で使われるワード幅として、O(nB / w)。

**使用例**

```python
from cplib.graph import Graph, OfflineDagReachability

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
solver = OfflineDagReachability(graph)
solver.solve([(0, 2), (2, 0), (1, 1)])  # => [True, False, True]
```

### `OfflineDagReachability` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`solve`](#offlinedagreachabilitysolve) | 到達可能性クエリに回答します。 | ``B = block_size`` として、O(ceil(q / B) * (n + m) * B / w + q)。 |

### `OfflineDagReachability.solve`

[OfflineDagReachability のメソッド](#offlinedagreachability-メソッド) · [ソース](../reachability.py#L347)

```python
solve(queries: Sequence[tuple[Node, Node]]) -> list[bool]
```

到達可能性クエリに回答します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `queries` | `Sequence[tuple[Node, Node]]` | ``(source, target)`` の組。頂点はそれ自身から到達可能です。 |

**戻り値** — ``queries`` と同じ順序で並べた真偽値の列。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | クエリ頂点が範囲 ``[0, n)`` の外にある場合。 |

**時間計算量**

``B = block_size`` として、O(ceil(q / B) * (n + m) * B / w + q)。

**空間計算量** — O(nB / w + q)

## `offline_reachability`

[ソース](../reachability.py#L394)

有向グラフのオフライン到達可能性クエリ。

まず強連結成分ごとに頂点を縮約し、得られた DAG 上で ``OfflineDagReachability`` を使って到達可能性を判定します。

```python
offline_reachability(
    graph: Graph,
    queries: Sequence[tuple[Node, Node]],
    block_size: int = 4096,
) -> list[bool]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向グラフ。 |
| `queries` | `Sequence[tuple[Node, Node]]` | ``(source, target)`` の組。 |
| `block_size` | `int` | 1 つのビットセットにまとめるクエリ数。 |

**戻り値** — ``queries`` と同じ順序で並べた真偽値の列。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が無向の場合、またはクエリで指定した頂点が無効な場合。 |

**時間計算量**

強連結成分の縮約で得られる DAG の頂点数を ``c``、辺数を ``e`` として、O(n + m + ceil(q / B) * (c + e) * B / w + q)。

**空間計算量** — O(n + m + cB / w + q)

**使用例**

```python
from cplib.graph import Graph, offline_reachability

graph = Graph(3, is_directed=True)
graph.add_edge(0, 1)
graph.add_edge(1, 0)
graph.add_edge(1, 2)
offline_reachability(graph, [(1, 0), (2, 0)])  # => [True, False]
```

## `dominator_tree`

[ソース](../reachability.py#L467) · [Library Checker · dominatortree](../../../test/library_checker/dominatortree.test.py)

1 つの根を起点として、各頂点の直接支配頂点を求めます。

``root`` から到達可能な有向グラフに Lengauer–Tarjan 法を適用します。

```python
dominator_tree(graph: Graph, root: Node) -> list[Node]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向グラフ。 |
| `root` | `Node` | フローグラフの始点。 |

**戻り値**

``idom[v]`` が頂点 v の直接支配頂点を表す配列 ``idom``（list[Node]）。到達不能な頂点では ``-1``、根では ``idom[root] = root`` です。

**時間計算量**

- ほぼ線形。通常は ``O((n + m) alpha(n))``。

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, dominator_tree

graph = Graph(4, is_directed=True)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
dominator_tree(graph, root=0)  # => [0, 0, 1, -1]
```

## `complement_connected_components`

[ソース](../reachability.py#L552) · [Library Checker · connected_components_of_complement_graph](../../../test/library_checker/connected_components_of_complement_graph.test.py)

無向グラフの補グラフの連結成分を求めます。

```python
complement_connected_components(graph: Graph) -> NodeGroupingResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 無向グラフ。 |

**戻り値**

NodeGroupingResult：補グラフの連結成分数と各頂点の連結成分 ID。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``graph`` が有向グラフの場合。 |

**時間計算量** — 処理する入力または格納しているデータの大きさを n とすると `O(n^2)`。

**空間計算量** — 新たに確保する出力領域または補助領域の大きさは O(n + m)。

**使用例**

```python
from cplib.graph import Graph, complement_connected_components

graph = Graph(2)
complement_connected_components(graph).n  # => 1
```
