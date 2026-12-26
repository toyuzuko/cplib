<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.flow

[English](flow.md)

[パッケージガイド](../README.ja.md) · [ソース](../flow.py)

[`MaximumFlowEdge`](#maximumflowedge) · [`MaximumFlowResult`](#maximumflowresult) · [`MinimumCostBFlowEdge`](#minimumcostbflowedge) · [`MinimumCostBFlowResult`](#minimumcostbflowresult) · [`MaximumFlow`](#maximumflow) · [`BipartiteMatching`](#bipartitematching) · [`MinimumCostBFlow`](#minimumcostbflow)

## `MaximumFlowEdge`

[ソース](../flow.py#L12)

最大流の結果に含まれる辺の情報。

```python
MaximumFlowEdge(source: Node, target: Node, capacity: Capacity, flow: Capacity)
```

| 属性 | 説明 |
| --- | --- |
| `source` | 辺の始点。 |
| `target` | 辺の終点。 |
| `capacity` | 元の有向辺の容量。 |
| `flow` | その辺に現在流れている流量。 |

ネットワークに追加した元の辺 1 本に対応する参照用の記録です。逆向きの残余辺は含みません。値の変更には使わないでください。

**空間計算量** — O(1)

**使用例**

```python
from cplib.graph import MaximumFlow

flow = MaximumFlow(2)
flow.add_edge(0, 1, 5)
edge = flow.solve(0, 1).edges[0]
edge.capacity, edge.flow  # => (5, 5)
```

## `MaximumFlowResult`

[ソース](../flow.py#L42)

最大流計算の結果。

```python
MaximumFlowResult(flow: Capacity, edges: list[MaximumFlowEdge])
```

| 属性 | 説明 |
| --- | --- |
| `flow` | 今回の ``solve`` の呼び出しで追加した流量。 |
| `edges` | 元のすべての辺と、それぞれに流れる累積流量。 |

``edges`` は辺の追加順を保ち、最終的な流量の割り当てを復元するのに使えます。再度呼び出すと前回の流量を引き継ぎ、``flow`` は増加分だけを示します。

**空間計算量** — O(m)。m は報告する辺の数です。

**使用例**

```python
from cplib.graph import MaximumFlow

flow = MaximumFlow(2)
flow.add_edge(0, 1, 5)
result = flow.solve(0, 1, flow_limit=3)
result.flow, result.edges[0].flow  # => (3, 3)
```

## `MinimumCostBFlowEdge`

[ソース](../flow.py#L68)

最小費用 b-flow の結果に含まれる辺の情報。

```python
MinimumCostBFlowEdge(
    source: Node,
    target: Node,
    lower: Capacity,
    upper: Capacity,
    cost: Cost,
    flow: Capacity,
)
```

| 属性 | 説明 |
| --- | --- |
| `source` | 辺の始点。 |
| `target` | 辺の終点。 |
| `lower` | 流量の下限。 |
| `upper` | 流量の上限。 |
| `cost` | 単位流量あたりのコスト。 |
| `flow` | 辺に現在割り当てられている流量。 |

このレコードはネットワークに追加した元の辺 1 本に対応します。

**空間計算量** — O(1)

**使用例**

```python
from cplib.graph import MinimumCostBFlow

flow = MinimumCostBFlow(2)
flow.add_excess(0, 2)
flow.add_excess(1, -2)
flow.add_edge(0, 1, 0, 5, 3)
edge = flow.solve().edges[0]
edge.flow, edge.cost  # => (2, 3)
```

## `MinimumCostBFlowResult`

[ソース](../flow.py#L102)

最小費用 b-flow 計算の結果。

```python
MinimumCostBFlowResult(feasible: bool, cost: Cost, edges: list[MinimumCostBFlowEdge])
```

| 属性 | 説明 |
| --- | --- |
| `feasible` | すべての制約を満たす実行可能なフローが存在するかどうか。 |
| `cost` | 実行可能な場合は総費用の最小値、そうでなければ ``0``。 |
| `edges` | 元の全辺と、それぞれに割り当てられた流量。 |

``edges`` は辺の追加順を保ちます。辺ごとの流量が意味を持つのは ``feasible`` が ``True`` の場合だけです。そのときの費用は実行可能解の中で最小です。

**空間計算量** — O(m)。m は報告する辺の数です。

**使用例**

```python
from cplib.graph import MinimumCostBFlow

flow = MinimumCostBFlow(2)
flow.add_excess(0, 2)
flow.add_excess(1, -2)
flow.add_edge(0, 1, 0, 5, 3)
result = flow.solve()
result.feasible, result.cost  # => (True, 6)
```

## `MaximumFlow`

[メソッド](#maximumflow-メソッド) · [ソース](../flow.py#L132) · [AOJ · GRL_6_A](../../../test/aoj/GRL_6_A.test.py)

探索を再開する辺を記録して高速化する、Dinic 法の最大流ソルバー。

Dinic 法で始点から終点への最大流を求めます。追加流量だけが必要なら `augment`、各辺の結果も取得するなら `solve`、残余グラフの到達可能集合を調べるなら `reachable` を使います。辺は `add_edge` で追加し、`edges` と `flow` は読み取り専用として扱ってください。

```python
MaximumFlow(n: int)
```

n 個の頂点を持つフローネットワークを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | フローネットワークの頂点数（頂点番号は 0 始まり） |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `flow_inf` | 1 回の呼び出しで追加する流量の既定の上限（2^60） |
| `n` | フローネットワークの頂点数 |
| `m` | ネットワークに追加済みの辺の数 |
| `edges` | (from, to, capacity) の形で辺を並べたリスト。 |
| `flow` | 各辺に現在流れている流量 |

**使用例**

```pycon
>>> from cplib.graph import MaximumFlow
>>> # Simple flow network: source -> a -> b -> target
>>> mf = MaximumFlow(4)
>>> source, a, b, target = 0, 1, 2, 3
>>> mf.add_edge(source, a, 10)
>>> mf.add_edge(a, b, 5)
>>> mf.add_edge(b, target, 7)
>>> mf.add_edge(a, target, 3)  # Direct path
>>> result = mf.solve(source, target)
>>> assert result.flow == 8  # 5 through a->b->target, 3 through a->target

>>> # Get flow on each edge
>>> for u, v, cap, flow in result.edges:
...     if flow > 0:
...         print(f"Edge {u}->{v}: {flow}/{cap}")
Edge 0->1: 8/10
Edge 1->2: 5/5
Edge 2->3: 5/7
Edge 1->3: 3/3
```

**計算量の記号**

n: 頂点の数。m: ``add_edge`` で追加された有向辺の数。

**空間計算量** — O(n + m)

### `MaximumFlow` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#maximumflowadd_edge) | 指定容量の有向辺をフローネットワークに追加します。 | O(1) |
| [`get_edge`](#maximumflowget_edge) | 指定した辺の情報を取得します。 | O(1) |
| [`get_edges`](#maximumflowget_edges) | ネットワーク内のすべての辺の情報を取得します。 | O(m) |
| [`augment`](#maximumflowaugment) | 全辺の結果を生成せずに追加の流量を送ります。 | O(n^2 m) |
| [`reachable`](#maximumflowreachable) | 現在の残余グラフで始点から到達できる頂点を求めます。 | O(n + m) |
| [`solve`](#maximumflowsolve) | Dinic 法で始点から終点への最大流を求めます。 | O(n^2 m) |

### `MaximumFlow.add_edge`

[MaximumFlow のメソッド](#maximumflow-メソッド) · [ソース](../flow.py#L207)

```python
add_edge(u: Node, v: Node, cap: Capacity) -> None
```

指定容量の有向辺をフローネットワークに追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 辺の始点（頂点番号は 0 始まり） |
| `v` | `Node` | 辺の終点（頂点番号は 0 始まり） |
| `cap` | `Capacity` | 辺の容量（非負） |

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 端点が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | ``cap`` が負の場合。 |

**戻り値** — ``None``.

**注意点**

- 残余辺を自動的に作成します。
- 更新を効率化するため、辺を辺番号とともに格納します。

**時間計算量** — O(1)

### `MaximumFlow.get_edge`

[MaximumFlow のメソッド](#maximumflow-メソッド) · [ソース](../flow.py#L238)

```python
get_edge(e: EdgeNum) -> tuple[Node, Node, Capacity, Capacity]
```

指定した辺の情報を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `e` | `EdgeNum` | 辺の番号（追加された順序） |

**戻り値** — タプル (from_vertex, to_vertex, capacity, flow)

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``e`` が ``[0, m)`` の範囲外の場合。 |

**時間計算量** — O(1)

### `MaximumFlow.get_edges`

[MaximumFlow のメソッド](#maximumflow-メソッド) · [ソース](../flow.py#L259)

```python
get_edges() -> list[tuple[Node, Node, Capacity, Capacity]]
```

ネットワーク内のすべての辺の情報を取得します。

**戻り値** — 各辺の ``(from_vertex, to_vertex, capacity, flow)`` タプル一覧。

**時間計算量** — O(m)

### `MaximumFlow.augment`

[MaximumFlow のメソッド](#maximumflow-メソッド) · [ソース](../flow.py#L388)

```python
augment(source: Node, target: Node, flow_limit: Capacity | None = None) -> Capacity
```

全辺の結果を生成せずに追加の流量を送ります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `source` | `Node` | 始点（頂点番号は 0 始まり） |
| `target` | `Node` | 終点（頂点番号は 0 始まり） |
| `flow_limit` | `Capacity \| None` | 今回の呼び出しで追加する流量の上限。既定値は ``flow_inf``（``2**60``）です。 |

**戻り値** — 今回の呼び出しで追加した流量。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``source`` または ``target`` が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | 端点が同じ場合、または ``flow_limit`` が負の場合。 |

**注意点**

- `augment` と `solve` は残余グラフを共有します。流量が 0 でない間は始点と終点を同じ組にしてください。
- 次の呼び出しまでに辺を追加できます。各辺の累積流量は `get_edge` で確認できます。

**時間計算量** — O(n^2 m)

**使用例**

```python
from cplib.graph import MaximumFlow

mf = MaximumFlow(2)
mf.add_edge(0, 1, 5)
mf.augment(0, 1, flow_limit=3)  # => 3
mf.solve(0, 1).flow  # => 2
```

### `MaximumFlow.reachable`

[MaximumFlow のメソッド](#maximumflow-メソッド) · [ソース](../flow.py#L443)

```python
reachable(source: Node) -> list[bool]
```

現在の残余グラフで始点から到達できる頂点を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `source` | `Node` | 始点（頂点番号は 0 始まり） |

**戻り値** — 頂点番号を添字とする真偽値のリスト。始点自身も到達可能です。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | `source` が `[0, n)` の範囲外の場合。 |

**注意点**

終点に到達できなくなった時点で、到達可能集合が最小カットの始点側になります。流量の上限で停止した場合は、終点への経路が残ることがあります。

**時間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import MaximumFlow

mf = MaximumFlow(3)
mf.add_edge(0, 1, 5)
mf.add_edge(1, 2, 3)
mf.augment(0, 2)  # => 3
mf.reachable(0)  # => [True, True, False]
```

### `MaximumFlow.solve`

[MaximumFlow のメソッド](#maximumflow-メソッド) · [ソース](../flow.py#L477)

```python
solve(source: Node, target: Node, flow_limit: Capacity | None = None) -> MaximumFlowResult
```

Dinic 法で始点から終点への最大流を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `source` | `Node` | 始点（頂点番号は 0 始まり） |
| `target` | `Node` | 終点（頂点番号は 0 始まり） |
| `flow_limit` | `Capacity \| None` | 今回の呼び出しで追加する流量の上限。既定値は ``flow_inf``（``2**60``）です。 |

**戻り値**

戻り値 MaximumFlowResult の各フィールド
- flow：この呼び出しで送られた追加流量
- edges：累積流量とともに返す全辺の一覧

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``source`` または ``target`` が ``[0, n)`` の範囲外の場合。 |
| `ValueError` | 端点が同じ場合、または ``flow_limit`` が負の場合。 |

**注意点**

- 繰り返し呼び出すと、現在の残余ネットワークから計算を再開します。流量が 0 でない間は、始点と終点を同じ組にしてください。
- 次の呼び出しまでに辺を追加できます。ネットワークが飽和しているときは、追加で流せるようになるまで追加流量は 0 です。
- 幅優先探索（BFS）でレベルグラフを構築し、深さ優先探索（DFS）でブロッキングフローを求めます。
- 探索を再開する辺を記録し、飽和した辺の再走査を避けます。

**時間計算量** — O(n^2 m)

## `BipartiteMatching`

[メソッド](#bipartitematching-メソッド) · [ソース](../flow.py#L515) · [Library Checker · bipartitematching.dinic](../../../test/library_checker/bipartitematching.dinic.test.py)

最大流アルゴリズムを使う二部マッチングソルバー。

二部グラフの最大マッチングを最大流問題に帰着して求めます。左右 2 つの頂点集合を持つ二部グラフで、どの 2 辺も頂点を共有しないように、できるだけ多くの辺を選びます。

マッチングの本数とペアだけが必要なら、`cplib.graph.matching` の `BipartiteMaximumMatching` を使うとフローネットワークの構築を省けます。

```python
BipartiteMatching(n1: int, n2: int)
```

二部マッチングのソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n1` | `int` | 左側の頂点数（添字は 0 始まりで ``0`` から ``n1 - 1``）。 |
| `n2` | `int` | 右側の頂点数（添字は 0 始まりで ``0`` から ``n2 - 1``）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの側の頂点数が負の場合。 |

**構築時間** — O(n1 + n2)

| 属性 | 説明 |
| --- | --- |
| `n1` | 左側の集合の頂点数 |
| `n2` | 右側の集合に属する頂点数 |
| `mf` | 内部で使う MaximumFlow インスタンス |
| `source` | 仮想の始点 |
| `target` | 仮想の終点 |

**使用例**

```python
from cplib.graph import BipartiteMatching

# Job assignment problem: assign workers to jobs
bm = BipartiteMatching(3, 3)  # 3 workers, 3 jobs
# Worker 0 can do jobs 0 and 1
bm.add_edge(0, 0)
bm.add_edge(0, 1)
# Worker 1 can do jobs 1 and 2
bm.add_edge(1, 1)
bm.add_edge(1, 2)
# Worker 2 can do job 0
bm.add_edge(2, 0)
result = bm.solve()
result.weight, sorted(result.edges)  # => (3, [(0, 1), (1, 2), (2, 0)])
```

**計算量の記号**

n1 は左側の頂点数、n2 は右側の頂点数、m は ``add_edge`` で左右の頂点間に追加した辺の数。

**空間計算量** — O(n1 + n2 + m)

### `BipartiteMatching` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#bipartitematchingadd_edge) | 左側の頂点 u から右側の頂点 v に辺を追加します。 | O(1) |
| [`solve`](#bipartitematchingsolve) | 最大二部マッチングを求めます。 | O((n1 + n2)^2 (n1 + n2 + m)) |

### `BipartiteMatching.add_edge`

[BipartiteMatching のメソッド](#bipartitematching-メソッド) · [ソース](../flow.py#L588)

```python
add_edge(u: Node, v: Node) -> None
```

左側の頂点 u から右側の頂点 v に辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 左側の集合に属する頂点（0 ≤ u < n1） |
| `v` | `Node` | 右側の集合の頂点（0 ≤ v < n2） |

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 端点が対応する側の頂点範囲外にある場合。 |

**戻り値** — ``None``.

**注意点**

- マッチングでは、すべての辺の容量を暗黙に 1 とします。
- 同じ頂点間の多重辺は許されますが、そのうち使う辺は 1 本だけです。

**時間計算量** — O(1)

### `BipartiteMatching.solve`

[BipartiteMatching のメソッド](#bipartitematching-メソッド) · [ソース](../flow.py#L613)

```python
solve() -> MatchingSuccess
```

最大二部マッチングを求めます。

**戻り値**

戻り値 MatchingSuccess の各フィールド
- `weight` は最大マッチングに含まれる辺の数です。
- `edges` はマッチングに含まれる辺を ``(left_vertex, right_vertex)`` の組で表したリストです。
- 二部グラフのマッチングには必ず解が存在するため、`success` は常に `True` です。

**注意点**

- マッチングの辺数が最大です。
- マッチングに含まれる辺は、各頂点につき最大 1 本です。
- Dinic の最大流アルゴリズムを使います。
- 辺は ``(left_vertex, right_vertex)`` の組で表します。左側と右側の頂点には、それぞれ独立に番号を付けます。
- 繰り返し呼び出すと全体のマッチングを返します。呼び出しの間に辺を追加できます。

**時間計算量** — O((n1 + n2)^2 (n1 + n2 + m))

## `MinimumCostBFlow`

[メソッド](#minimumcostbflow-メソッド) · [ソース](../flow.py#L643) · [AOJ · GRL_6_B](../../../test/aoj/GRL_6_B.test.py) · [Library Checker · min_cost_b_flow](../../../test/library_checker/min_cost_b_flow.test.py)

コストスケーリング法を使う最小費用 b-flow ソルバー。

```python
MinimumCostBFlow(n: int)
```

最小費用 b-flow ソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | フローネットワークの頂点数（頂点番号は 0 始まり） |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

**参考文献**

yosupo、https://judge.yosupo.jp/submission/32518。

辺の流量の上下限と頂点の供給・需要を指定する最小費用流問題（b-flow）を解きます。流量の上下限と各頂点の流量収支を満たすフローのうち、総費用が最小のものを求めます。

入力
- 頂点数 n の有向グラフ
- 流量の上下限と費用を持つ辺
- 各頂点の供給・需要を表す余剰量 b[v]

求めるフロー f の条件は次のとおりです。
- 各辺 e の流量制約 lower[e] ≤ f[e] ≤ upper[e] を満たす
- 各頂点 v の流量収支 ∑(out-flow) - ∑(in-flow) = b[v] を満たす
- 全辺についての総費用 ∑(f[e] * cost[e]) を最小にする

| 属性 | 説明 |
| --- | --- |
| `n` | フローネットワークの頂点数 |
| `m` | ネットワークに追加済みの辺の数 |
| `edges` | 辺タプルのリスト（from, to, lower, upper, cost） |
| `excess` | 各頂点の供給量または需要量（正なら供給、負なら需要） |
| `dual` | 頂点の双対変数（ポテンシャル） |
| `flow` | 各辺に現在流れている流量 |
| `cost` | 各辺の単位流量あたりのコスト |
| `maxcost` | すべての辺におけるコスト絶対値の最大値 |
| `eps` | epsilon 最適性を判定する現在の epsilon 値 |

**使用例**

```python
from cplib.graph import MinimumCostBFlow

# Transportation problem: minimize shipping cost
mcf = MinimumCostBFlow(4)
# Two factories (0, 1) and two warehouses (2, 3)
mcf.add_excess(0, 10)  # Factory 0 produces 10 units
mcf.add_excess(1, 15)  # Factory 1 produces 15 units
mcf.add_excess(2, -12) # Warehouse 2 needs 12 units
mcf.add_excess(3, -13) # Warehouse 3 needs 13 units
# Shipping routes with min/max capacity and cost per unit
mcf.add_edge(0, 2, 0, 20, 3)  # Factory 0 to Warehouse 2
mcf.add_edge(0, 3, 0, 20, 5)  # Factory 0 to Warehouse 3
mcf.add_edge(1, 2, 0, 20, 2)  # Factory 1 to Warehouse 2
mcf.add_edge(1, 3, 0, 20, 4)  # Factory 1 to Warehouse 3
result = mcf.solve()
result.feasible  # => True
result.cost  # => 86
```

**計算量の記号**

n: 頂点の数。m: ``add_edge`` で追加された辺の数。

**空間計算量** — O(n + m)

### `MinimumCostBFlow` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_edge`](#minimumcostbflowadd_edge) | 容量上下限とコストを指定して、有向辺を追加します。 | O(1) |
| [`add_excess`](#minimumcostbflowadd_excess) | 頂点の余剰量に指定した値を加えます。 | O(1) |
| [`solve`](#minimumcostbflowsolve) | 最小費用 b-flow 問題を解きます。 | 主な計算コストは、実行可能性を判定する最大流計算と、解を繰り返し改良する処理です。 |

### `MinimumCostBFlow.add_edge`

[MinimumCostBFlow のメソッド](#minimumcostbflow-メソッド) · [ソース](../flow.py#L731)

```python
add_edge(fr: Node, to: Node, lower: Capacity, upper: Capacity, cost: Cost) -> None
```

容量上下限とコストを指定して、有向辺を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `fr` | `Node` | 辺の始点（頂点番号は 0 始まり） |
| `to` | `Node` | 辺の終点（頂点番号は 0 始まり） |
| `lower` | `Capacity` | この辺を流れる流量の下限（負の値も可） |
| `upper` | `Capacity` | この辺を流れる流量の上限（負の値も可） |
| `cost` | `Cost` | この辺を流れる流量 1 単位あたりの費用 |

**戻り値** — なし。

**注意点**

- 下限・上限のどちらにも負の値を指定できます。
- この辺に流せる流量は [lower, upper] の範囲内で、流量に比例して費用がかかります。
- 自己ループの流量には費用が負なら上限、それ以外なら下限を使います。

**時間計算量** — O(1)

### `MinimumCostBFlow.add_excess`

[MinimumCostBFlow のメソッド](#minimumcostbflow-メソッド) · [ソース](../flow.py#L757)

```python
add_excess(v: Node, x: Capacity) -> None
```

頂点の余剰量に指定した値を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | 頂点番号（0 始まり） |
| `x` | `Capacity` | 頂点の余剰量に加える値（正なら供給、負なら需要） |

**戻り値** — なし。

**注意点**

- 余剰量が正なら、その頂点はフローを供給します。
- 余剰量が負なら、その頂点はフローを受け取ります。
- 呼び出しごとに既存の余剰量へ加算します。
- 実行可能解が存在するには、全頂点の余剰量の合計が 0 である必要があります。

**時間計算量** — O(1)

### `MinimumCostBFlow.solve`

[MinimumCostBFlow のメソッド](#minimumcostbflow-メソッド) · [ソース](../flow.py#L779)

```python
solve() -> MinimumCostBFlowResult
```

最小費用 b-flow 問題を解きます。

**戻り値**

戻り値 MinimumCostBFlowResult の各フィールド
- feasible：実行可能なフローが存在すれば True、そうでなければ False
- cost は実行可能なフローの最小費用。実行可能解がなければ 0。
- edges：流量とともに返すすべての辺

**アルゴリズム**

1. 各辺の下限を反映し、需給の差が残る場合は最大流で補います。
2. 負費用の残余辺がある場合は、コストスケーリング法で流量を最適化します。
3. O(n) 時間で各頂点の整数ポテンシャルを復元します。

**注意点**

- 次のいずれかを満たすと、実行可能解なしと判定します。
  - 余剰量の合計が 0 ではない
  - すべての制約を満たすフローが存在しない
  - ある辺の上限が下限を下回る
- 呼び出しごとに、登録済みの辺と余剰量を使って最初から解きます。次の呼び出しまでに辺や余剰量を追加できます。
- 求解しても登録済みの余剰量は変わりません。
- 実行可能な場合、u から v への残余辺の符号付き費用を c とすると、各残余辺について `c + dual[u] - dual[v] >= 0` が成り立ちます。

**時間計算量**

主な計算コストは、実行可能性を判定する最大流計算と、解を繰り返し改良する処理です。
