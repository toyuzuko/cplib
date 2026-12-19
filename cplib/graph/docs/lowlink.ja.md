<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.lowlink

[English](lowlink.md)

[パッケージガイド](../README.ja.md) · [ソース](../lowlink.py)

[`LowLinkResult`](#lowlinkresult) · [`LowLinkAnalysisResult`](#lowlinkanalysisresult) · [`analyze_lowlink`](#analyze_lowlink) · [`lowlink`](#lowlink) · [`BlockCutTreeResult`](#blockcuttreeresult) · [`BridgeTreeResult`](#bridgetreeresult) · [`biconnected_components`](#biconnected_components) · [`block_cut_tree`](#block_cut_tree) · [`two_edge_connected_components`](#two_edge_connected_components) · [`bridge_tree`](#bridge_tree)

## `LowLinkResult`

[ソース](../lowlink.py#L13)

無向グラフの lowlink 解析結果。

```python
LowLinkResult(
    order: list[int],
    low: list[int],
    articulation_points: list[Node],
    bridges: list[EdgeNum],
)
```

| 属性 | 説明 |
| --- | --- |
| `order` | 各頂点の DFS 発見順。 |
| `low` | 各頂点の lowlink 値。 |
| `articulation_points` | 頂点番号の昇順に並べた関節点。 |
| `bridges` | 辺番号の昇順に並べた橋の ID。 |

``lowlink`` が返す公開用の要約です。より詳しい成分情報は ``analyze_lowlink`` で取得できます。配列は元の頂点 ID で添字付けされています。

**空間計算量**

- ``O(n + b)`` となります。ここで ``b`` は橋の数を表します。

**使用例**

```python
from cplib.graph import Graph, lowlink

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
result = lowlink(graph)
result.articulation_points, sorted(result.bridges)  # => ([1], [0, 1])
```

## `LowLinkAnalysisResult`

[ソース](../lowlink.py#L45)

頂点二重連結成分を含む lowlink 解析。

```python
LowLinkAnalysisResult(
    order: list[int],
    low: list[int],
    articulation: list[bool],
    bridges: list[EdgeNum],
    biconnected_components: list[list[Node]],
)
```

| 属性 | 説明 |
| --- | --- |
| `order` | 各頂点の DFS 発見順。 |
| `low` | DFS 木の部分木内を下ってから後退辺を使って到達できる頂点の、最小の発見順番号。 |
| `articulation` | 各頂点が関節点かどうか。 |
| `bridges` | 昇順に並べた橋の元の辺番号。 |
| `biconnected_components` | 頂点二重連結成分ごとの頂点一覧。関節点は複数の成分に属することがあります。孤立頂点は単独成分になります。成分と頂点の順序は探索順に従い、ソートされているとは限りません。 |

**空間計算量** — 頂点数 n、辺数 m に対して O(n + m)。

**使用例**

```python
from cplib.graph import Graph, analyze_lowlink

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
analyze_lowlink(graph).articulation  # => [False, True, False]
```

## `analyze_lowlink`

[ソース](../lowlink.py#L101)

頂点二重連結成分を含む lowlink 解析を実行します。

```python
analyze_lowlink(graph: Graph) -> LowLinkAnalysisResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 解析する無向グラフ。 |

**戻り値**

DFS 順、lowlink 値、関節点のフラグ、橋、頂点二重連結成分を含む LowLinkAnalysisResult。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが有向の場合。 |

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, analyze_lowlink

graph = Graph(2)
graph.add_edge(0, 1)
analyze_lowlink(graph).bridges  # => [0]
```

## `lowlink`

[ソース](../lowlink.py#L197) · [AOJ · GRL_3_A](../../../test/aoj/GRL_3_A.test.py) · [AOJ · GRL_3_B](../../../test/aoj/GRL_3_B.test.py)

無向グラフの lowlink 情報を求めます。

```python
lowlink(graph: Graph) -> LowLinkResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 解析する無向グラフ。 |

**戻り値**

DFS 順、lowlink 値、関節点、橋の辺番号を含む ``LowLinkResult``。

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, lowlink

graph = Graph(2)
graph.add_edge(0, 1)
result = lowlink(graph)
(result.articulation_points, result.bridges)  # => ([], [0])
```

## `BlockCutTreeResult`

[ソース](../lowlink.py#L234)

ブロックカットフォレストの構築結果。

```python
BlockCutTreeResult(
    graph: list[list[int]],
    components: list[list[Node]],
    articulation_points: list[Node],
    component_node: list[int],
    articulation_node: list[int],
    vertex_node: list[int],
)
```

| 属性 | 説明 |
| --- | --- |
| `graph` | ブロックカットフォレストの隣接リスト。 |
| `components` | 成分ノード ID ごとの二重連結成分。 |
| `articulation_points` | 元のグラフの関節点。 |
| `component_node` | 成分ノードの ID をそのまま返す恒等写像。 |
| `articulation_node` | ``articulation_node[v]`` は関節点 ``v`` を表す森のノードです。``v`` が関節点でなければ ``-1``。 |
| `vertex_node` | 元の頂点 ``v`` に対応する森のノード。関節点なら対応する関節点ノード、それ以外なら所属する唯一の成分のノード。 |

**空間計算量** — 連結成分と頂点対応表を含めて O(n + m)。

**使用例**

```python
from cplib.graph import Graph, block_cut_tree

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
result = block_cut_tree(graph)
result.articulation_points, len(result.components)  # => ([1], 2)
```

## `BridgeTreeResult`

[ソース](../lowlink.py#L270)

2 辺連結成分を縮約して得られる橋の森の構築結果。

```python
BridgeTreeResult(
    graph: list[list[int]],
    components: list[list[Node]],
    component_id: list[int],
    bridges: list[EdgeNum],
)
```

| 属性 | 説明 |
| --- | --- |
| `graph` | 橋の森の隣接リスト。 |
| `components` | 2 辺連結成分。 |
| `component_id` | ``component_id[v]`` は頂点 ``v`` が属する 2 辺連結成分の番号です。 |
| `bridges` | 元のグラフで橋となる辺の添字。 |

森の各頂点は 1 つの 2 辺連結成分に対応します。各橋は、両端の頂点が属する成分どうしを結ぶ森の辺になります。

入力グラフが非連結なら、森は複数の連結成分を持つことがあります。

**空間計算量** — 成分と橋の森を含めて O(n)。

**使用例**

```python
from cplib.graph import Graph, bridge_tree

graph = Graph(3)
graph.add_edge(0, 1)
graph.add_edge(1, 2)
graph.add_edge(2, 0)
result = bridge_tree(graph)
result.bridges, len(result.components)  # => ([], 1)
```

## `biconnected_components`

[ソース](../lowlink.py#L305) · [Library Checker · biconnected_components](../../../test/library_checker/biconnected_components.test.py)

頂点二重連結成分を頂点集合として列挙します。

各成分を元の頂点番号のリストとして返します。孤立頂点は 1 頂点だけの成分になります。

```python
biconnected_components(graph: Graph) -> list[list[Node]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 分解する無向グラフ。 |

**戻り値** — 頂点二重連結成分の一覧。

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, biconnected_components

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
biconnected_components(g)  # => [[1, 2], [0, 1]]
```

## `block_cut_tree`

[ソース](../lowlink.py#L335) · [Library Checker · biconnected_components.block_cut](../../../test/library_checker/biconnected_components.block_cut.test.py)

無向グラフのブロックカットフォレストを構築します。

成分ノードは ``[0, bcc_count)`` に並び、関節点ノードはその後に追加されます。結果は森となるため、孤立頂点や非連結グラフも扱えます。

```python
block_cut_tree(graph: Graph) -> BlockCutTreeResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 縮約する無向グラフ。 |

**戻り値** — 縮約後の隣接リストと対応表を持つ ``BlockCutTreeResult``。

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, block_cut_tree

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
result = block_cut_tree(g)
len(result.components)  # => 2
```

## `two_edge_connected_components`

[ソース](../lowlink.py#L396) · [Library Checker · two_edge_connected_components](../../../test/library_checker/two_edge_connected_components.test.py)

2 辺連結成分を列挙します。

2 頂点が同じ 2 辺連結成分に属するのは、すべての橋を取り除いた後もその 2 頂点が連結である場合に限ります。

```python
two_edge_connected_components(graph: Graph) -> list[list[Node]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 分解する無向グラフ。 |

**戻り値** — 2 辺連結成分の一覧。

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, two_edge_connected_components

g = Graph(4)
g.add_edge(0, 1)
g.add_edge(1, 2)
g.add_edge(2, 0)
g.add_edge(2, 3)
two_edge_connected_components(g)  # => [[0, 2, 1], [3]]
```

## `bridge_tree`

[ソース](../lowlink.py#L449) · [Library Checker · two_edge_connected_components.bridge_tree](../../../test/library_checker/two_edge_connected_components.bridge_tree.test.py)

無向グラフの 2 辺連結成分を縮約して橋の森を構築します。

返す森では各ノードが 1 つの 2 辺連結成分を表し、元のグラフの橋が縮約後のノードを結ぶ辺になります。

```python
bridge_tree(graph: Graph) -> BridgeTreeResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 縮約する無向グラフ。 |

**戻り値** — 連結成分対応と縮約済み隣接リストを持つ ``BridgeTreeResult``。

**時間計算量**

- ``O(n + m)``

**空間計算量**

- ``O(n + m)``

**使用例**

```python
from cplib.graph import Graph, bridge_tree

g = Graph(3)
g.add_edge(0, 1)
g.add_edge(1, 2)
result = bridge_tree(g)
len(result.components)  # => 3
```
