<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.reachability

[English](reachability.md)

[パッケージガイド](../README.ja.md) · [ソース](../reachability.py)

[`NodeGroupingResult`](#nodegroupingresult) · [`strongly_connected_components`](#strongly_connected_components) · [`strongly_connected_components_raw_csr`](#strongly_connected_components_raw_csr) · [`strongly_connected_components_csr`](#strongly_connected_components_csr) · [`topological_sort`](#topological_sort) · [`OfflineDagReachability`](#offlinedagreachability) · [`offline_reachability`](#offline_reachability) · [`earliest_reachability`](#earliest_reachability) · [`dominator_tree`](#dominator_tree) · [`complement_connected_components`](#complement_connected_components) · [`DilworthResult`](#dilworthresult) · [`dilworth`](#dilworth)

## `NodeGroupingResult`

[ソース](../reachability.py#L15)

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

[ソース](../reachability.py#L44) · [AOJ · GRL_3_C](../../../test/aoj/GRL_3_C.test.py) · [Library Checker · scc](../../../test/library_checker/scc.test.py)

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

[ソース](../reachability.py#L119)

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
from cplib.graph import strongly_connected_components_raw_csr

start, to = [0, 1, 3, 3], [1, 0, 2]  # 0 <-> 1 -> 2
strongly_connected_components_raw_csr(3, start, to).group  # => [0, 0, 1]
```

## `strongly_connected_components_csr`

[ソース](../reachability.py#L201) · [AOJ · GRL_3_C.csr](../../../test/aoj/GRL_3_C.csr.test.py)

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

[ソース](../reachability.py#L230) · [AOJ · GRL_4_B](../../../test/aoj/GRL_4_B.test.py)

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

[メソッド](#offlinedagreachability-メソッド) · [ソース](../reachability.py#L283)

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

[OfflineDagReachability のメソッド](#offlinedagreachability-メソッド) · [ソース](../reachability.py#L344)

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

[ソース](../reachability.py#L391)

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

## `earliest_reachability`

[ソース](../reachability.py#L464)

頂点を順に追加し、始点と終点の両方がそろって経路が初めてできるまでに追加した頂点数を求めます。

```python
earliest_reachability(
    graph: Graph | CSRGraph | Sequence[int],
    queries: Sequence[tuple[int, int]],
    *,
    order: Sequence[int] | None = None,
) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph \| CSRGraph \| Sequence[int]` | グラフまたは隣接先を表すビットマスクの列。行 u のビット v が 1 なら u から v に辺があります。 |
| `queries` | `Sequence[tuple[int, int]]` | 始点と終点の組の列。 |
| `order` | `Sequence[int] \| None` | 頂点を追加する順序を表す順列。省略時は頂点番号順です。 |

**戻り値**

到達可能になった時点の頂点数を 1 以上 n 以下の整数で返します。最後まで到達できなければ -1 です。各頂点は追加された時点で自分自身に到達できます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | order が順列でない場合、またはビットマスクが不正な場合。 |
| `IndexError` | 問い合わせの始点または終点が範囲外の場合。 |

**時間計算量**

入力辺数を m、問い合わせ数を q、n ビットの 1 行を格納するのに必要な計算機のワード数を B として O((n² + m + q) B)。ビットマスクで入力した場合はこの式で m = 0 とします。

**空間計算量** — O(n B + q)

**使用例**

```python
from cplib.graph import CSRGraph, earliest_reachability

g = CSRGraph(3, [(0, 2), (2, 1)], is_directed=True)
earliest_reachability(g, [(0, 1), (1, 0), (0, 0)])  # => [3, -1, 1]
earliest_reachability([4, 0, 2], [(0, 2)], order=[2, 0, 1])  # => [2]
```

## `dominator_tree`

[ソース](../reachability.py#L556) · [Library Checker · dominatortree](../../../test/library_checker/dominatortree.test.py)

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

[ソース](../reachability.py#L641) · [Library Checker · connected_components_of_complement_graph](../../../test/library_checker/connected_components_of_complement_graph.test.py)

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

## `DilworthResult`

[ソース](../reachability.py#L696)

鎖の本数と反鎖の要素数が一致する最小鎖分解と最大反鎖。

```python
DilworthResult(width: int, chains: list[list[Node]], antichain: list[Node])
```

| 属性 | 説明 |
| --- | --- |
| `width` | 鎖の本数。antichain の頂点数と一致します。 |
| `chains` | 全頂点を分割する鎖の列。各鎖は半順序の昇順に頂点を並べたリストです。 |
| `antichain` | どの 2 頂点も比較できない頂点集合。各鎖から 1 頂点ずつ選びます。 |

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import Graph, dilworth

result = dilworth(Graph(2, is_directed=True))
result.width, result.chains, result.antichain  # => (2, [[0], [1]], [0, 1])
```

## `dilworth`

[ソース](../reachability.py#L718) · [Library Checker · bipartitematching.dilworth](../../../test/library_checker/bipartitematching.dilworth.test.py)

DAG の到達可能性から最小鎖分解と最大反鎖を求めます。

u から v への長さ 1 以上のパスがあるとき u が v に先行します。鎖の隣り合う要素をつなぐパスは別の鎖の頂点を通っても構いません。二部マッチングで比較可能な組をすべて保持するため、疎な DAG でも頂点数の二乗に比例する空間を使うことがあります。

```python
dilworth(graph: Graph, *, require_transitive: bool = False) -> DilworthResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 各要素を頂点とする有向非巡回グラフ。辺の重みは無視します。 |
| `require_transitive` | `bool` | 狭義の順序関係をすべて列挙した入力として、推移律に必要な辺の欠落を検査します。 |

**戻り値** — 最小鎖分解、最大反鎖、半順序の幅。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 無向グラフの場合、自己ループを含む閉路がある場合、または検査対象の辺が欠けている場合。 |

**時間計算量** — O(n + m + Σ(u→v) reachable(v) + (n + p) √n)。総和は入力の各辺について取り、reachable(v) は v 自身を除き v から到達できる頂点数、p は比較可能な組の総数です。

**空間計算量** — 追加空間 O(n + p)。

**使用例**

```python
from cplib.graph import Graph, dilworth

g = Graph(5, is_directed=True)
for u, v in [(0, 2), (1, 2), (2, 3), (2, 4)]:
    g.add_edge(u, v)
result = dilworth(g)
result.width, len(result.chains), len(result.antichain)  # => (2, 2, 2)
```
