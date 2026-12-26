<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.scheduling

[English](scheduling.md)

[パッケージガイド](../README.ja.md) · [ソース](../scheduling.py)

[`constrained_topological_sort`](#constrained_topological_sort) · [`optimal_scheduling_on_tree`](#optimal_scheduling_on_tree) · [`optimal_scheduling_on_dag`](#optimal_scheduling_on_dag)

## `constrained_topological_sort`

[ソース](../scheduling.py#L14)

頂点ごとの位置の下限と上限を満たすトポロジカル順序を求めます。

```python
constrained_topological_sort(
    graph: Graph,
    lower: Sequence[int],
    upper: Sequence[int],
) -> list[Node] | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph` | 有向グラフ。 |
| `lower` | `Sequence[int]` | 各頂点を置ける最初の位置（0 始まり）。 |
| `upper` | `Sequence[int]` | 各頂点を置ける最後の位置（0 始まり）。 |

**戻り値** — 頂点を順に並べたリスト。閉路がある場合や位置の制約を満たせない場合は None。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 無向グラフの場合、上下限の配列の長さが不正な場合、または位置が ``[0, n)`` の範囲外の場合。 |

**時間計算量** — O(n log(n + 1) + m)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import Graph, constrained_topological_sort

g = Graph(3, is_directed=True)
g.add_edge(0, 1)
constrained_topological_sort(g, [0, 0, 0], [2, 1, 2])  # => [0, 1, 2]
constrained_topological_sort(g, [1, 0, 0], [2, 1, 2]) is None  # => True
```

## `optimal_scheduling_on_tree`

[ソース](../scheduling.py#L82) · [Library Checker · rooted_tree_topological_order_with_minimum_inversions](../../../test/library_checker/rooted_tree_topological_order_with_minimum_inversions.test.py)

先行関係の制約が根付き木を形成するジョブに対して、最適なスケジューリング順序を求めます。

各頂点はジョブを表します。根付き木は親が子に先行する制約を表し、親の処理後にのみ子を処理できます。有効な順序のうち、返される順序は重み付き完了時刻の総和 ``sum(weight[v] * completion_time[v])`` を最小化します。

返す ``acc`` は重み付き待ち時間の総和 ``sum(weight[v] * (completion_time[v] - proc_time[v]))`` です。重み付き完了時刻の総和は ``acc + sum(weight[v] * proc_time[v] for v in range(n))`` です。

Smith の比率（weight / processing_time）に基づく貪欲法を使います。木の制約を守りつつ、優先順位順にジョブを併合します。

```python
optimal_scheduling_on_tree(tree: Tree, proc_time: list[int], weight: list[int])
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `tree` | `Tree` | ジョブの先行関係を表す Tree。事前に ``tree.build()`` を呼び出して構築しておく必要があります。 |
| `proc_time` | `list[int]` | 各ジョブの処理時間。proc_time[i] はジョブ i 自体の処理にかかる時間です。 |
| `weight` | `list[int]` | 各ジョブの重み（重要度）。weight[i] はジョブ i の完了時刻に対するペナルティ係数です。 |

**戻り値**

以下の要素を含む組（tuple[int, list[int]]）。
    - acc（int）は重み付き待ち時間の総和の最小値
    - order（list[int]）は最適な順序に並べたジョブの頂点番号

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 木がまだ構築されていない場合 (tree.root == -1) |

**使用例**

リリースパイプラインでは、各パッケージの処理より先に根にあたるセットアップを実行し、各パッケージの処理を終えてからそのパッケージのチェックを実行します。求める順序は、これらの依存関係を守りながら重み付き完了時刻の総和を最小にします。

```python
from cplib.graph import Node, Tree, optimal_scheduling_on_tree

tree = Tree(6)
tree.add_edge(Node(0), Node(1))
tree.add_edge(Node(0), Node(2))
tree.add_edge(Node(1), Node(3))
tree.add_edge(Node(1), Node(4))
tree.add_edge(Node(2), Node(5))
tree.build(Node(0))
proc_time = [3, 2, 4, 1, 2, 1]
weight = [4, 8, 3, 6, 2, 5]
cost, order = optimal_scheduling_on_tree(tree, proc_time, weight)
cost  # => 144
order  # => [0, 1, 3, 2, 5, 4]
cost + sum(t * w for t, w in zip(proc_time, weight))  # => 199
```

**注意点**

木の依存関係を保ちながら、重みを処理時間で割った比に基づいて優先度付きキューからジョブを選び、貪欲に併合します。

**時間計算量** — 処理する入力または格納しているデータの大きさを n とすると `O(n^2)`。

**空間計算量** — 新たに確保する出力領域または補助領域の大きさは O(n)

## `optimal_scheduling_on_dag`

[ソース](../scheduling.py#L210)

先行関係制約を持つ有向非巡回グラフ（DAG）上のジョブに対する最適なスケジューリング順序を決定します。

部分集合 DP を使い、単一機械の重み付き完了時刻最小化問題 ``(1 | prec(DAG) | Σ w_j C_j)`` を解きます。

```python
optimal_scheduling_on_dag(
    g: Graph,
    proc_time: list[int],
    weight: list[int],
) -> tuple[int, list[int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `g` | `Graph` | ジョブの先行制約を表す有向非巡回グラフ。``g.n == len(proc_time) == len(weight)`` を満たす必要があります。 |
| `proc_time` | `list[int]` | 各ジョブの処理時間。proc_time[i] はジョブ i 自体の処理にかかる時間です。 |
| `weight` | `list[int]` | 各ジョブの重み（重要度）。weight[i] はジョブ i の完了時刻に対するペナルティ係数です。 |

**戻り値**

以下の要素を含む組（tuple[int, list[int]]）。
    - 重み付き完了時刻の総和 (Σ w_j C_j) の最小値
    - 最適なジョブ実行順（ジョブ番号の一覧）

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | グラフが有向でない場合、または入力サイズが一致しない場合。 |
| `ValueError` | グラフに閉路がある場合（DAG ではない場合）。 |

**使用例**

ビルドグラフには 2 つの独立したソース生成ジョブが存在します。どちらのジョブもパッケージング前に完了している必要があり、最終的な公開ジョブはパッケージングとドキュメント作成が完了するまで待機します。

```python
from cplib.graph import Graph, Node, optimal_scheduling_on_dag

g = Graph(5, is_directed=True)
g.add_edge(Node(0), Node(2))  # generate API before package
g.add_edge(Node(1), Node(2))  # compile assets before package
g.add_edge(Node(1), Node(3))  # compile assets before docs
g.add_edge(Node(2), Node(4))  # package before publish
g.add_edge(Node(3), Node(4))  # docs before publish
proc_time = [3, 1, 2, 4, 2]
weight = [4, 6, 5, 2, 8]
cost, order = optimal_scheduling_on_dag(g, proc_time, weight)
cost  # => 168
order  # => [1, 0, 2, 3, 4]
```

**時間計算量** — O(n^2 2^n)

**空間計算量** — O(2^n)
