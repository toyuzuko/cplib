<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph

[English](README.md)

`cplib.graph` には、グラフおよび木のアルゴリズムが含まれています。

グラフと木の API は `cplib.graph` からまとめてインポートできます。各モジュールから直接インポートすることもできます。

シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

## クイックスタート

[`Graph`](docs/core.ja.md#graph) の頂点番号は 0 始まりです。辺の重みが非負の場合、[`dijkstra_with_prev`](docs/shortest.ja.md#dijkstra_with_prev) は距離と直前の頂点の両方を返します。ここでは、頂点 0 から 2 への最短経路は頂点 1 を経由します。

```python
from cplib.graph import Graph, dijkstra_with_prev

graph = Graph(3)
graph.add_edge(0, 2, 9)
graph.add_edge(0, 1, 4)
graph.add_edge(1, 2, 2)
distance, previous = dijkstra_with_prev(graph, 0)
assert distance[2] == 6 and previous[2] == 1
```

重みのないグラフで最短距離を求めるには [`bfs`](docs/shortest.ja.md#bfs) を使います。負の重みを持つ辺がある場合は [`bellman_ford`](docs/shortest.ja.md#bellman_ford) を参照してください。有限の経路長は `-Graph.dst_inf` より大きく、`Graph.dst_inf` より小さい必要があります。頂点・辺・重みの共通型は [`base`](base.py) で定義しています。

## アルゴリズムの選び方

- `core` はグラフと木を表すクラス、`base` は共通の型を提供します。
- `walk` では深さ優先探索や閉路・歩道の探索を扱います。`reachability` では強連結成分分解、DAG のトポロジカル順序、到達可能性の判定、支配関係を扱います。
- `lowlink` では無向グラフの分解と、成分を縮約した森の構築を扱います。
- `planarity` では平面性の判定、各頂点の周りの辺を時計回りに並べた平面埋め込み、面の境界の列挙、重み付き双対グラフの構築を扱います。
- 静的な木の基本操作には `tree`、木の分解や最小共通祖先（LCA）の計算には `treedecomp`、木上のクエリには `treequery` を使います。`treedp` は全方位木 DP と根を固定した木 DP に対応します。
- 森への辺の追加や削除には `linkcut` と `eulertourtree`、トップツリーを使った静的・動的な木 DP には `toptree`、辺が増減するグラフの連結性判定には `connectivity` を使います。

[tree_decomposition](docs/treewidth.ja.md#tree_decomposition) は無向グラフの木分解を構築します。現在の次数が最小の頂点を取り除き、残る隣接頂点同士をすべて結ぶ操作を繰り返します。消去順は `order` で指定できます。自動選択で幅が `max_width` を超えた場合は頂点番号順も試します。得られた幅は木幅の上界です。`None` が返っても、上限内の木分解が存在する可能性があります。

```python
from cplib.graph import tree_decomposition

edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
tree = tree_decomposition(4, edges, max_width=2)
assert tree is not None and tree.width == 2
assert tree.bags[0] == (0, 1, 3) and tree.parent[0] == 1
```

`Namori`（別名 `Pseudotree`）は、閉路をちょうど 1 つ持つ連結な無向グラフを扱います。以前の `Pseudotree` クラスは `Pseudoforest` に改名されました。こちらは非連結なグラフや、木になっている連結成分も扱えます。

`planar_embedding(graph)` は平面埋め込みのスナップショットを返します。平面グラフでなければ `None` を返します。結果は `planar_faces` や `planar_dual` に渡せます。半辺 `2*e` は元の辺の端点順で、`2*e+1` はその逆順です。面 0 は外面として選んだ面で、グラフが非連結なら各連結成分の外面を兼ねます。そのため、面の境界が複数の歩道からなることがあります。双対グラフの辺は元の辺 ID と重みを保持します。`is_planar` を含む平面性関連の 4 操作は、いずれも時間・空間計算量が `O(n + m)` です。

`TopTree` は、可換な rake モノイドを使った動的木 DP に対応し、逆元は不要です。逆元が使える場合は `RerootingLinkCutTree` も利用できます。トップツリーの各実装は `toptree` にあります。

| 値を持たせる対象 | 木の構造と根が固定の場合 | 動的な森 |
| --- | --- | --- |
| 頂点 | `StaticTopTree` | `TopTree` |
| 頂点と辺 | `StaticTopTreeWithEdges` | `TopTreeWithEdges` |

頂点だけに値を持たせる実装では `point_identity`、`add_vertex(point, value)`、`add_edge(path)`、`rake`、`compress`、`set`/`get` を共通で使います。辺にも値を持たせる実装では `vertex_cluster(point, vertex_value)`、`edge_cluster(point, edge_value)`、`set_vertex`/`get_vertex`/`set_edge`/`get_edge` を使います。静的版のコンストラクタには構築済みの `Tree` を渡します。辺にも値を持たせる動的版には、端点の組を辺 ID 順に並べて渡します。`cut_edge(edge_id)` で辺を切り離した後、`link_edge(edge_id, child, parent)` で同じ辺 ID を再利用できます。

静的版の `tree_value()` は固定した根を使い、動的版の `tree_value(vertex)` は表現木の根を変更します。部分木の集約には親から入る辺を含めません。動的版の `path_cluster_value(u, v)` はパスから分岐する枝も含みます。どのように分解しても同じ DP になるようにコールバックを定義してください。軽い子の順序を固定して非可換な rake を使えるのは静的版だけです。

```python
from cplib.graph import EulerTourTree, HeavyLightDecomposition, LinkCutTree, StaticTopTree, TopTree
```

## API リファレンス

### [`connectivity.py`](docs/connectivity.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`UndoableDSUWithComponentAggregate`](docs/connectivity.ja.md#undoabledsuwithcomponentaggregate) | class | 連結成分の集約値に対応したロールバック可能な DSU。 |
| [`UndoableDSUWithLazyAggregate`](docs/connectivity.ja.md#undoabledsuwithlazyaggregate) | class | 頂点更新と連結成分単位の遅延更新に対応するロールバック可能な DSU。 |
| [`OfflineDynamicConnectivity`](docs/connectivity.ja.md#offlinedynamicconnectivity) | class | 連結性クエリをオフラインで処理する動的連結性のデータ構造。 |
| [`SimpleOnlineDynamicConnectivity`](docs/connectivity.ja.md#simpleonlinedynamicconnectivity) | class | 連結成分の集約値に対応する簡易なオンライン動的連結性のデータ構造。 |
| [`HDLTOnlineDynamicConnectivity`](docs/connectivity.ja.md#hdltonlinedynamicconnectivity) | class | 連結成分の集約値に対応する HDLT 方式のオンライン動的連結性のデータ構造。 |

### [`core.py`](docs/core.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Graph`](docs/core.ja.md#graph) | class | 競技プログラミング向けのグラフデータ構造。 |
| [`CSRGraph`](docs/core.ja.md#csrgraph) | class | Compressed Sparse Row 形式による静的グラフ表現。 |
| [`Tree`](docs/core.ja.md#tree) | class | 親、深さ、部分木の情報を保持する根付き木のデータ構造。 |

### [`counting.py`](docs/counting.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`chromatic_number`](docs/counting.ja.md#chromatic_number) | function | 単純無向グラフの彩色数を返します。 |
| [`chromatic_polynomial`](docs/counting.ja.md#chromatic_polynomial) | function | ``mod`` を法とする彩色多項式の係数を返します。 |
| [`count_spanning_trees`](docs/counting.ja.md#count_spanning_trees) | function | 無向グラフにおける全域木の数を数えるための `kirchhoff_theorem` の別名。 |
| [`count_rooted_arborescences`](docs/counting.ja.md#count_rooted_arborescences) | function | 有向グラフの根付き有向全域木を数える ``kirchhoff_theorem`` の別名。 |
| [`kirchhoff_theorem`](docs/counting.ja.md#kirchhoff_theorem) | function | キルヒホッフの行列木定理で全域木の個数を求めます。 |
| [`induced_subgraph`](docs/counting.ja.md#induced_subgraph) | function | 指定した頂点集合が誘導する部分グラフを返します。 |
| [`count_eulerian_circuits`](docs/counting.ja.md#count_eulerian_circuits) | function | 有向グラフのオイラー閉路を数える `best_theorem` の別名。 |
| [`best_theorem`](docs/counting.ja.md#best_theorem) | function | BEST 定理で有向グラフのオイラー閉路数を求めます。 |

### [`eulertourtree.py`](docs/eulertourtree.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`EulerTourTree`](docs/eulertourtree.ja.md#eulertourtree) | class | 連結成分の集約値に対応する、動的な森向けのオイラーツアー木。 |

### [`families.py`](docs/families.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FunctionalGraph`](docs/families.ja.md#functionalgraph) | class | 閉路に分解でき、オプションで歩道上の値を集約できる関数グラフ。 |
| [`Namori`](docs/families.ja.md#namori) | class | 単純閉路をちょうど 1 つ持つ連結無向グラフ。 |
| [`Pseudoforest`](docs/families.ja.md#pseudoforest) | class | 各連結成分が高々 1 つの閉路を持つ無向グラフ。 |
| [`CactusGraph`](docs/families.ja.md#cactusgraph) | class | 無向カクタスグラフの分解。 |

### [`flow.py`](docs/flow.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`MaximumFlowEdge`](docs/flow.ja.md#maximumflowedge) | class | 最大流の結果に含まれる辺の情報。 |
| [`MaximumFlowResult`](docs/flow.ja.md#maximumflowresult) | class | 最大流計算の結果。 |
| [`MinimumCostBFlowEdge`](docs/flow.ja.md#minimumcostbflowedge) | class | 最小費用 b-flow の結果に含まれる辺の情報。 |
| [`MinimumCostBFlowResult`](docs/flow.ja.md#minimumcostbflowresult) | class | 最小費用 b-flow 計算の結果。 |
| [`MaximumFlow`](docs/flow.ja.md#maximumflow) | class | 探索を再開する辺を記録して高速化する、Dinic 法の最大流ソルバー。 |
| [`BipartiteMatching`](docs/flow.ja.md#bipartitematching) | class | 最大流アルゴリズムを使う二部マッチングソルバー。 |
| [`MinimumCostBFlow`](docs/flow.ja.md#minimumcostbflow) | class | コストスケーリング法を使う最小費用 b-flow ソルバー。 |

### [`grid.py`](docs/grid.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`GridComponentsResult`](docs/grid.ja.md#gridcomponentsresult) | class | グリッド内の通行可能セルの連結成分。 |
| [`grid_index`](docs/grid.ja.md#grid_index) | function | グリッドの座標を一次元の添字に変換します。 |
| [`grid_position`](docs/grid.ja.md#grid_position) | function | 一次元の添字をグリッドの座標に変換します。 |
| [`grid_neighbors4`](docs/grid.ja.md#grid_neighbors4) | function | グリッド内の 4 近傍セルを列挙します。 |
| [`grid_neighbors8`](docs/grid.ja.md#grid_neighbors8) | function | グリッド内の 8 近傍セルを列挙します。 |
| [`grid_bfs`](docs/grid.ja.md#grid_bfs) | function | 暗黙に表現したグリッドグラフで、辺に重みがない場合の最短距離を返します。 |
| [`grid_connected_components`](docs/grid.ja.md#grid_connected_components) | function | 暗黙のグリッドグラフにおける通行可能セルの連結成分を求めます。 |

### [`linkcut.py`](docs/linkcut.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`LinkCutTree`](docs/linkcut.ja.md#linkcuttree) | class | パスの向きに依存しない集約に対応する、動的な森向けの Link-Cut Tree。 |
| [`BidirectionalLinkCutTree`](docs/linkcut.ja.md#bidirectionallinkcuttree) | class | パスの向きに応じた集約に対応する、動的な森向けの Link-Cut Tree。 |
| [`LazyPathLinkCutTree`](docs/linkcut.ja.md#lazypathlinkcuttree) | class | 遅延パス更新とパスクエリに対応する Link-Cut Tree。 |
| [`LazySubtreeLinkCutTree`](docs/linkcut.ja.md#lazysubtreelinkcuttree) | class | 部分木への遅延更新と可換集約に対応する Link-Cut Tree。 |
| [`DynamicTreeAddTreeSum`](docs/linkcut.ja.md#dynamictreeaddtreesum) | class | 部分木への加算と、部分木の総和クエリに対応する動的木。 |
| [`RerootingLinkCutTree`](docs/linkcut.ja.md#rerootinglinkcuttree) | class | 動的な木に対する全方位木 DP の集約を扱う Link-Cut Tree。 |
| [`RerootingLinkCutTreeWithEdges`](docs/linkcut.ja.md#rerootinglinkcuttreewithedges) | class | 頂点と辺の値を使った全方位木 DP に対応する、動的な森の Link-Cut Tree。 |

### [`lowlink.py`](docs/lowlink.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`LowLinkResult`](docs/lowlink.ja.md#lowlinkresult) | class | 無向グラフの lowlink 解析結果。 |
| [`LowLinkAnalysisResult`](docs/lowlink.ja.md#lowlinkanalysisresult) | class | 頂点二重連結成分を含む lowlink 解析。 |
| [`analyze_lowlink`](docs/lowlink.ja.md#analyze_lowlink) | function | 頂点二重連結成分を含む lowlink 解析を実行します。 |
| [`lowlink`](docs/lowlink.ja.md#lowlink) | function | 無向グラフの lowlink 情報を求めます。 |
| [`BlockCutTreeResult`](docs/lowlink.ja.md#blockcuttreeresult) | class | ブロックカットフォレストの構築結果。 |
| [`BridgeTreeResult`](docs/lowlink.ja.md#bridgetreeresult) | class | 2 辺連結成分を縮約して得られる橋の森の構築結果。 |
| [`biconnected_components`](docs/lowlink.ja.md#biconnected_components) | function | 頂点二重連結成分を頂点集合として列挙します。 |
| [`block_cut_tree`](docs/lowlink.ja.md#block_cut_tree) | function | 無向グラフのブロックカットフォレストを構築します。 |
| [`two_edge_connected_components`](docs/lowlink.ja.md#two_edge_connected_components) | function | 2 辺連結成分を列挙します。 |
| [`bridge_tree`](docs/lowlink.ja.md#bridge_tree) | function | 無向グラフの 2 辺連結成分を縮約して橋の森を構築します。 |

### [`matching.py`](docs/matching.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`MatchingSuccess`](docs/matching.ja.md#matchingsuccess) | class | マッチングに成功したときの結果。 |
| [`MatchingFailure`](docs/matching.ja.md#matchingfailure) | class | マッチングに失敗したときの結果。 |
| [`MaximumMatching`](docs/matching.ja.md#maximummatching) | class | 一般無向グラフの最大マッチングを求めます。 |
| [`MaximumWeightMatching`](docs/matching.ja.md#maximumweightmatching) | class | 一般の無向グラフに対する重み付きマッチングアルゴリズム。 |
| [`MinimumWeightPerfectMatching`](docs/matching.ja.md#minimumweightperfectmatching) | class | 一般グラフ（非二部グラフ）の最小重み**完全**マッチング。 |
| [`BipartiteMaximumMatching`](docs/matching.ja.md#bipartitemaximummatching) | class | 貪欲法、DFS、Hopcroft–Karp 法を組み合わせて二部グラフの最大マッチングを求めます。 |
| [`linear_sum_assignment`](docs/matching.ja.md#linear_sum_assignment) | function | 長方形の整数行列に対する最適な割り当てを求めます。 |
| [`BipartiteMinimumWeightMaximumMatching`](docs/matching.ja.md#bipartiteminimumweightmaximummatching) | class | 二部グラフの最大マッチングのうち、重みの合計が最小のものを求めます。 |
| [`EdgeCoverResult`](docs/matching.ja.md#edgecoverresult) | class | 重みの合計が最小の辺被覆です。 |
| [`minimum_weight_bipartite_edge_cover`](docs/matching.ja.md#minimum_weight_bipartite_edge_cover) | function | 二部グラフの全頂点を覆う辺を、費用の合計が最小になるように選びます。 |
| [`BipartiteMaximumWeightMatching`](docs/matching.ja.md#bipartitemaximumweightmatching) | class | 二部グラフの最大マッチングのうち、重みの合計が最大のものを求めます。 |

### [`optimization.py`](docs/optimization.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`maximum_independent_set`](docs/optimization.ja.md#maximum_independent_set) | function | 単純無向グラフの最大独立集合を 1 つ求めます。 |
| [`maximum_clique`](docs/optimization.ja.md#maximum_clique) | function | 単純無向グラフの最大クリークを 1 つ求めます。 |
| [`minimum_vertex_cover`](docs/optimization.ja.md#minimum_vertex_cover) | function | 単純無向グラフの最小頂点被覆を 1 つ求めます。 |
| [`bounded_vertex_cover`](docs/optimization.ja.md#bounded_vertex_cover) | function | 有界探索木法でサイズ ``k`` 以下の頂点被覆を求めます。 |
| [`MinimumSteinerTreeResult`](docs/optimization.ja.md#minimumsteinertreeresult) | class | 最小シュタイナー木のクエリ結果。 |
| [`minimum_steiner_tree`](docs/optimization.ja.md#minimum_steiner_tree) | function | すべての終端頂点を結ぶ最小シュタイナー木を求めます。 |
| [`undirected_chinese_postman_problem`](docs/optimization.ja.md#undirected_chinese_postman_problem) | function | すべての辺を少なくとも 1 回通る最短の閉じた歩道の長さを返します。 |
| [`bitonic_tsp`](docs/optimization.ja.md#bitonic_tsp) | function | 平面上の点を通る最短ビトニック巡回路の長さを返します。 |
| [`TravelingSalesmanResult`](docs/optimization.ja.md#travelingsalesmanresult) | class | 巡回セールスマン問題の 1 回のクエリ結果。 |
| [`traveling_salesman_problem`](docs/optimization.ja.md#traveling_salesman_problem) | function | 頂点 ``0`` を出発して ``0`` に戻る巡回セールスマン問題を解きます。 |

### [`planarity.py`](docs/planarity.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`PlanarEmbeddingResult`](docs/planarity.ja.md#planarembeddingresult) | class | 元の辺 ID を保持する平面埋め込みのスナップショット。 |
| [`PlanarFacesResult`](docs/planarity.ja.md#planarfacesresult) | class | 平面埋め込みにおける面境界と半辺から面への対応。 |
| [`is_planar`](docs/planarity.ja.md#is_planar) | function | 無向グラフが平面埋め込みを持つかどうかを返します。 |
| [`planar_embedding`](docs/planarity.ja.md#planar_embedding) | function | 可能であれば無向グラフの平面埋め込みを構築します。 |
| [`planar_faces`](docs/planarity.ja.md#planar_faces) | function | すべての面を列挙し、各連結成分の外面を面 0 に統合します。 |
| [`planar_dual`](docs/planarity.ja.md#planar_dual) | function | 元の辺 ID を保った重み付き平面双対グラフを構築します。 |

### [`reachability.py`](docs/reachability.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`NodeGroupingResult`](docs/reachability.ja.md#nodegroupingresult) | class | 頂点をグループに分割した結果。 |
| [`strongly_connected_components`](docs/reachability.ja.md#strongly_connected_components) | function | 有向グラフの強連結成分を求めます。 |
| [`strongly_connected_components_raw_csr`](docs/reachability.ja.md#strongly_connected_components_raw_csr) | function | CSR を構成する配列を直接受け取り、強連結成分を求めます。 |
| [`strongly_connected_components_csr`](docs/reachability.ja.md#strongly_connected_components_csr) | function | 有向 CSR グラフの強連結成分を求めます。 |
| [`topological_sort`](docs/reachability.ja.md#topological_sort) | function | 有向非巡回グラフのトポロジカル順序を 1 つ返します。 |
| [`OfflineDagReachability`](docs/reachability.ja.md#offlinedagreachability) | class | DAG 上のオフライン到達可能性クエリ。 |
| [`offline_reachability`](docs/reachability.ja.md#offline_reachability) | function | 有向グラフのオフライン到達可能性クエリ。 |
| [`earliest_reachability`](docs/reachability.ja.md#earliest_reachability) | function | 両端を含む経路が初めて使えるのは、先頭から何頂点を追加した時点かを求めます。 |
| [`dominator_tree`](docs/reachability.ja.md#dominator_tree) | function | 1 つの根を起点として、各頂点の直接支配頂点を求めます。 |
| [`complement_connected_components`](docs/reachability.ja.md#complement_connected_components) | function | 無向グラフの補グラフの連結成分を求めます。 |
| [`DilworthResult`](docs/reachability.ja.md#dilworthresult) | class | 鎖の本数と反鎖の要素数が一致する最小鎖分解と最大反鎖。 |
| [`dilworth`](docs/reachability.ja.md#dilworth) | function | DAG の到達可能性から最小鎖分解と最大反鎖を求めます。 |

### [`scheduling.py`](docs/scheduling.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`constrained_topological_sort`](docs/scheduling.ja.md#constrained_topological_sort) | function | 頂点ごとの位置の下限と上限を満たすトポロジカル順序を求めます。 |
| [`optimal_scheduling_on_tree`](docs/scheduling.ja.md#optimal_scheduling_on_tree) | function | 先行関係の制約が根付き木を形成するジョブに対して、最適なスケジューリング順序を求めます。 |
| [`optimal_scheduling_on_dag`](docs/scheduling.ja.md#optimal_scheduling_on_dag) | function | 先行関係制約を持つ有向非巡回グラフ（DAG）上のジョブに対する最適なスケジューリング順序を決定します。 |

### [`shortest.py`](docs/shortest.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`dijkstra_with_prev`](docs/shortest.ja.md#dijkstra_with_prev) | function | Dijkstra 法を実行し、直前頂点の情報も保持します。 |
| [`multi_source_dijkstra`](docs/shortest.ja.md#multi_source_dijkstra) | function | 各頂点までの最短距離、最寄りの始点、経路上の直前の頂点を求めます。 |
| [`radix_dijkstra_with_prev`](docs/shortest.ja.md#radix_dijkstra_with_prev) | function | 基数ヒープを使って Dijkstra 法を実行します。 |
| [`zero_one_bfs_with_prev`](docs/shortest.ja.md#zero_one_bfs_with_prev) | function | 辺の重みが 0 または 1 のグラフで最短距離と直前の頂点を求めます。 |
| [`zero_one_bfs`](docs/shortest.ja.md#zero_one_bfs) | function | 辺の重みが 0 または 1 のグラフで最短距離を求めます。 |
| [`simplify_graph`](docs/shortest.ja.md#simplify_graph) | function | 自己ループを除き、平行辺は最小重みの辺にまとめます。 |
| [`dijkstra`](docs/shortest.ja.md#dijkstra) | function | Dijkstra 法で ``source`` からの最短距離を返します。 |
| [`radix_dijkstra`](docs/shortest.ja.md#radix_dijkstra) | function | 基数ヒープを使った Dijkstra 法で ``source`` からの最短距離を求めます。 |
| [`bfs`](docs/shortest.ja.md#bfs) | function | 重みなしグラフで ``source`` からの最短距離を返します。 |
| [`bellman_ford`](docs/shortest.ja.md#bellman_ford) | function | Bellman-Ford 法で ``source`` からの最短距離を返します。 |
| [`ShortestCycleResult`](docs/shortest.ja.md#shortestcycleresult) | class | 指定頂点を通る閉路のうち、重みの合計が最小のものを 1 つ格納します。 |
| [`shortest_cycle_through`](docs/shortest.ja.md#shortest_cycle_through) | function | 無向グラフで root を通る単純閉路のうち、重みの合計が最小のものを求めます。 |
| [`ShortestPathResult`](docs/shortest.ja.md#shortestpathresult) | class | 最短経路計算の結果。 |
| [`shortest_path`](docs/shortest.ja.md#shortest_path) | function | ``source`` から ``target`` への最短経路を 1 つ返します。 |
| [`warshall_floyd`](docs/shortest.ja.md#warshall_floyd) | function | 全頂点対間の最短距離を返します。 |
| [`report_and_run`](docs/shortest.ja.md#report_and_run) | function | ブロック化した Report-and-Run 法で全頂点対間の最短距離を返します。 |
| [`update_dist_matrix`](docs/shortest.ja.md#update_dist_matrix) | function | 辺を 1 本追加した後の全頂点対間距離行列を更新します。 |

### [`spanning.py`](docs/spanning.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`MinimumSpanningTreeResult`](docs/spanning.ja.md#minimumspanningtreeresult) | class | 最小全域木を求めた結果。 |
| [`minimum_spanning_tree`](docs/spanning.ja.md#minimum_spanning_tree) | function | Kruskal 法で最小全域木を求めます。 |
| [`boruvka`](docs/spanning.ja.md#boruvka) | function | 辺を必要に応じて生成する無向グラフの最小全域森を求めます。 |
| [`directed_minimum_spanning_tree`](docs/spanning.ja.md#directed_minimum_spanning_tree) | function | 有向グラフの最小有向全域木を求めます。 |
| [`MinimumDiameterSpanningTreeResult`](docs/spanning.ja.md#minimumdiameterspanningtreeresult) | class | 最小直径全域木を求めた結果。 |
| [`minimum_diameter_spanning_tree`](docs/spanning.ja.md#minimum_diameter_spanning_tree) | function | 直径が最小の全域木を求めます。 |
| [`KruskalReconstructionTree`](docs/spanning.ja.md#kruskalreconstructiontree) | class | 辺の重みの上限を上げたときの連結成分の併合を記録します。 |

### [`toptree.py`](docs/toptree.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`TopTree`](docs/toptree.ja.md#toptree) | class | 辺の連結・切断と頂点の値の一点更新に対応しながら、森の木 DP を管理します。 |
| [`StaticTopTree`](docs/toptree.ja.md#statictoptree) | class | 根と構造が固定された木で、頂点を更新しながら木 DP を管理します。 |
| [`StaticTopTreeWithEdges`](docs/toptree.ja.md#statictoptreewithedges) | class | 根と木の構造を固定し、頂点と辺にそれぞれ値を持たせて木 DP の結果を管理します。 |
| [`TopTreeWithEdges`](docs/toptree.ja.md#toptreewithedges) | class | 頂点と辺の値を分けて扱う動的木 DP を管理します。 |

### [`tree.py`](docs/tree.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`TreeDiameterResult`](docs/tree.ja.md#treediameterresult) | class | 木の直径を求めるクエリの結果。 |
| [`tree_diameter`](docs/tree.ja.md#tree_diameter) | function | 辺の重みが非負の木の直径を求めます。 |
| [`tree_distance_frequency_table`](docs/tree.ja.md#tree_distance_frequency_table) | function | 重みのない木で、順序を区別しない頂点対を距離ごとに数えます。 |
| [`TreeHashContext`](docs/tree.ja.md#treehashcontext) | class | 根付き・根なしのラベルなし木に対する、衝突のない正準 ID。 |
| [`BinaryTreeInfo`](docs/tree.ja.md#binarytreeinfo) | class | 子配列で表現した二分木のメタデータ。 |
| [`BinaryTreeTraversal`](docs/tree.ja.md#binarytreetraversal) | class | 二分木の探索順序。 |
| [`binary_tree_info`](docs/tree.ja.md#binary_tree_info) | function | 子配列で表した二分木のメタデータを求めます。 |
| [`binary_tree_traversals`](docs/tree.ja.md#binary_tree_traversals) | function | 二分木の行きがけ順、通りがけ順、帰りがけ順の走査結果を返します。 |
| [`reconstruct_postorder_from_preorder_inorder`](docs/tree.ja.md#reconstruct_postorder_from_preorder_inorder) | function | 行きがけ順と通りがけ順から帰りがけ順を復元します。 |

### [`treedecomp.py`](docs/treedecomp.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`HeavyLightDecomposition`](docs/treedecomp.ja.md#heavylightdecomposition) | class | 構築済みの根付き木に対する重軽分解（HLD）。 |
| [`CentroidDecomposition`](docs/treedecomp.ja.md#centroiddecomposition) | class | 静的な木の重心分解。 |
| [`SparseTableLCA`](docs/treedecomp.ja.md#sparsetablelca) | class | DFS の行きがけ順とスパーステーブルによる最小共通祖先。 |
| [`LinearTimeLCA`](docs/treedecomp.ja.md#lineartimelca) | class | 線形時間の前処理と ``±1`` RMQ で求める最小共通祖先。 |

### [`treedp.py`](docs/treedp.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`rerooting_dp`](docs/treedp.ja.md#rerooting_dp) | function | 全方位木 DP で全頂点を根とした場合の DP 値を求めます。 |
| [`FixedRootTreeDP`](docs/treedp.ja.md#fixedroottreedp) | class | 根と構造が固定された木で、頂点や辺の値の更新に応じて DP 値を管理します。 |

### [`treequery.py`](docs/treequery.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`DSUOnTree`](docs/treequery.ja.md#dsuontree) | class | 根付き木の部分木クエリを繰り返し処理する実行クラス。 |
| [`VirtualTreeResult`](docs/treequery.ja.md#virtualtreeresult) | class | 仮想木の構築結果。 |
| [`VirtualTreeBuilder`](docs/treequery.ja.md#virtualtreebuilder) | class | 1 つの根付き木に対する部分集合クエリから仮想木を繰り返し構築します。 |
| [`TreePathQuery`](docs/treequery.ja.md#treepathquery) | class | 静的な根付き木のパス・部分木集約を扱います。 |
| [`RangeContourSum`](docs/treequery.ja.md#rangecontoursum) | class | 木上の一点加算と、距離の範囲で指定した頂点の集約。 |
| [`RangeContourAdd`](docs/treequery.ja.md#rangecontouradd) | class | 木上で距離の範囲を指定する加算と一点取得。 |

### [`treewidth.py`](docs/treewidth.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`TreeDecomposition`](docs/treewidth.ja.md#treedecomposition) | class | 消去順に頂点ごとに 1 個のバッグを持つ木分解です。 |
| [`tree_decomposition`](docs/treewidth.ja.md#tree_decomposition) | function | 残る隣接頂点間に辺を補いながら木分解を構築します。 |
| [`FrontierConnectivity`](docs/treewidth.ja.md#frontierconnectivity) | class | 境界上の使用中のスロットを連結成分ごとに分けて管理します。 |
| [`connected_grid_dp`](docs/treewidth.ja.md#connected_grid_dp) | function | 幅の狭い長方形グリッドで、空でない 4 近傍連結なマス集合を集約します。 |

### [`walk.py`](docs/walk.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`DepthFirstSearchResult`](docs/walk.ja.md#depthfirstsearchresult) | class | 深さ優先探索でできる森の発見・終了情報。 |
| [`depth_first_search`](docs/walk.ja.md#depth_first_search) | function | DFS を実行し、発見時刻と終了時刻を返します。 |
| [`CycleDetectionResult`](docs/walk.ja.md#cycledetectionresult) | class | 閉路検出の結果。 |
| [`cycle_detection`](docs/walk.ja.md#cycle_detection) | function | グラフ内の閉路を 1 つ検出します。 |
| [`EulerianTrailResult`](docs/walk.ja.md#euleriantrailresult) | class | オイラー路クエリの結果。 |
| [`eulerian_trail`](docs/walk.ja.md#eulerian_trail) | function | Hierholzer 法でオイラー路を 1 つ求めます。 |
| [`k_shortest_walk`](docs/walk.ja.md#k_shortest_walk) | function | ``source`` から ``target`` への歩道の長さを短い順に ``k`` 個返します。 |
