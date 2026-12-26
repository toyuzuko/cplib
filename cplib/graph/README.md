# cplib.graph

[日本語](README.ja.md)

`cplib.graph` contains graph and tree algorithms.

Use `cplib.graph` as the common import entry point for graph and tree APIs. Direct imports from individual modules are also supported.

See the [API reference](#api-reference) for signatures, examples and operation costs.

## Quick start

[`Graph`](docs/core.md#graph) uses zero-based vertices. For nonnegative
edge weights, [`dijkstra_with_prev`](docs/shortest.md#dijkstra_with_prev)
returns both distances and predecessors. Here the best route from 0 to 2
passes through vertex 1.

```python
from cplib.graph import Graph, dijkstra_with_prev

graph = Graph(3)
graph.add_edge(0, 2, 9)
graph.add_edge(0, 1, 4)
graph.add_edge(1, 2, 2)
distance, previous = dijkstra_with_prev(graph, 0)
assert distance[2] == 6 and previous[2] == 1
```

For unweighted distances use [`bfs`](docs/shortest.md#bfs). With negative
edges, see [`bellman_ford`](docs/shortest.md#bellman_ford). Keep finite
path sums strictly between `-Graph.dst_inf` and `Graph.dst_inf`.
The [base module](base.py) defines the shared vertex, edge and weight types.

## Choosing a graph algorithm

- `core`: graph and tree containers; `base`: shared types.
- `walk`: DFS, cycles, and walks; `reachability`: SCC, DAG order, reachability, and dominators.
- `lowlink`: undirected decompositions and compressed forests.
- `planarity`: planarity tests, clockwise embeddings, face boundaries, and weighted dual graphs.
- `tree`: static tree algorithms; `treedecomp`: decompositions and LCA; `treequery`: queries; `treedp`: rerooting and fixed-root tree DP.
- `linkcut` and `eulertourtree`: dynamic forests; `toptree`: static and dynamic top-tree DP; `connectivity`: dynamic graph connectivity.

[tree_decomposition](docs/treewidth.md#tree_decomposition) builds a tree of
bags for an undirected graph. It repeatedly eliminates a vertex of minimum
degree and joins all its remaining neighbors. Supply `order` for a specific
permutation. With `max_width` the automatic search also tries vertex order
if the first attempt exceeds the limit. A result gives an upper bound on
treewidth. A return value of `None` leaves the true treewidth undecided.

```python
from cplib.graph import tree_decomposition

edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
tree = tree_decomposition(4, edges, max_width=2)
assert tree is not None and tree.width == 2
assert tree.bags[0] == (0, 1, 3) and tree.parent[0] == 1
```

`Namori` and its alias `Pseudotree` require a connected undirected graph with exactly one cycle. `Pseudoforest` also accepts disconnected graphs and tree components; it is the former `Pseudotree` class.

`planar_embedding(graph)` returns a snapshot or `None` for a nonplanar graph. Pass the result to `planar_faces` or `planar_dual`. Half-edge `2*e` follows the original edge endpoints; `2*e+1` reverses them. Face zero is the chosen outer face, shared by disconnected components. Face boundaries can therefore have multiple walks. Dual edges retain original edge IDs and weights. All four planarity operations, including `is_planar`, take `O(n + m)` time and space.

`TopTree` supports dynamic tree DP with a commutative rake monoid, without inverses. `RerootingLinkCutTree` is an alternative when inverses are available. All top-tree variants live in `toptree`:

| Payloads | Fixed topology and root | Dynamic forest |
| --- | --- | --- |
| Vertices | `StaticTopTree` | `TopTree` |
| Vertices and edges | `StaticTopTreeWithEdges` | `TopTreeWithEdges` |

The vertex variants share `point_identity`, `add_vertex(point, value)`, `add_edge(path)`, `rake`, `compress`, and `set`/`get`. The edge variants instead share `vertex_cluster(point, vertex_value)`, `edge_cluster(point, edge_value)`, and `set_vertex`/`get_vertex`/`set_edge`/`get_edge`. Both static constructors take a built `Tree`; the dynamic edge constructor takes endpoint pairs in edge-ID order. Dynamic edge slots are detached with `cut_edge(edge_id)` and reused with `link_edge(edge_id, child, parent)`.

Static `tree_value()` uses the fixed root; dynamic `tree_value(vertex)` changes the represented root. Subtree results exclude the incoming parent edge. Dynamic `path_cluster_value(u, v)` includes off-path branches. Callbacks must define a consistent DP across decompositions; only the static versions permit noncommutative rake with fixed light-child order.

```python
from cplib.graph import EulerTourTree, HeavyLightDecomposition, LinkCutTree, StaticTopTree, TopTree
```

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package graph
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`connectivity.py`](docs/connectivity.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`UndoableDSUWithComponentAggregate`](docs/connectivity.md#undoabledsuwithcomponentaggregate) | class | Undoable Disjoint Set Union with component aggregate support. |
| [`UndoableDSUWithLazyAggregate`](docs/connectivity.md#undoabledsuwithlazyaggregate) | class | Undoable DSU supporting vertex updates and component lazy updates. |
| [`OfflineDynamicConnectivity`](docs/connectivity.md#offlinedynamicconnectivity) | class | Offline dynamic connectivity with queries. |
| [`SimpleOnlineDynamicConnectivity`](docs/connectivity.md#simpleonlinedynamicconnectivity) | class | Simple online dynamic connectivity with component aggregates. |
| [`HDLTOnlineDynamicConnectivity`](docs/connectivity.md#hdltonlinedynamicconnectivity) | class | HDLT-style online dynamic connectivity with component aggregates. |

### [`core.py`](docs/core.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Graph`](docs/core.md#graph) | class | Graph data structure for competitive programming. |
| [`CSRGraph`](docs/core.md#csrgraph) | class | Static graph representation using Compressed Sparse Row layout. |
| [`Tree`](docs/core.md#tree) | class | Rooted tree container with parent, depth, and subtree metadata. |

### [`counting.py`](docs/counting.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`chromatic_number`](docs/counting.md#chromatic_number) | function | Return the chromatic number of a simple undirected graph. |
| [`chromatic_polynomial`](docs/counting.md#chromatic_polynomial) | function | Return the chromatic polynomial coefficients modulo ``mod``. |
| [`count_spanning_trees`](docs/counting.md#count_spanning_trees) | function | Alias for `kirchhoff_theorem` to count spanning trees in an undirected graph. |
| [`count_rooted_arborescences`](docs/counting.md#count_rooted_arborescences) | function | Alias for `kirchhoff_theorem` to count rooted arborescences in a directed graph. |
| [`kirchhoff_theorem`](docs/counting.md#kirchhoff_theorem) | function | Count spanning trees using Kirchhoff's matrix-tree theorem. |
| [`induced_subgraph`](docs/counting.md#induced_subgraph) | function | Return the subgraph induced by a subset of vertices. |
| [`count_eulerian_circuits`](docs/counting.md#count_eulerian_circuits) | function | Alias for `best_theorem` to count Eulerian circuits in a directed graph. |
| [`best_theorem`](docs/counting.md#best_theorem) | function | Count Eulerian circuits in a directed graph using the BEST theorem. |

### [`eulertourtree.py`](docs/eulertourtree.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`EulerTourTree`](docs/eulertourtree.md#eulertourtree) | class | Euler Tour Tree for dynamic forests with component aggregates. |

### [`families.py`](docs/families.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`FunctionalGraph`](docs/families.md#functionalgraph) | class | Functional graph with cycle decomposition and optional walk aggregation. |
| [`Namori`](docs/families.md#namori) | class | Connected undirected graph with exactly one simple cycle. |
| [`Pseudoforest`](docs/families.md#pseudoforest) | class | Undirected graph whose every connected component has at most one cycle. |
| [`CactusGraph`](docs/families.md#cactusgraph) | class | Undirected cactus graph decomposition. |

### [`flow.py`](docs/flow.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`MaximumFlowEdge`](docs/flow.md#maximumflowedge) | class | Edge information in maximum flow result. |
| [`MaximumFlowResult`](docs/flow.md#maximumflowresult) | class | Result of maximum flow computation. |
| [`MinimumCostBFlowEdge`](docs/flow.md#minimumcostbflowedge) | class | Edge information in minimum cost b-flow result. |
| [`MinimumCostBFlowResult`](docs/flow.md#minimumcostbflowresult) | class | Result of minimum cost b-flow computation. |
| [`MaximumFlow`](docs/flow.md#maximumflow) | class | Maximum flow solver using Dinic's algorithm with current-edge optimization. |
| [`BipartiteMatching`](docs/flow.md#bipartitematching) | class | Bipartite matching solver using maximum flow. |
| [`MinimumCostBFlow`](docs/flow.md#minimumcostbflow) | class | Minimum cost b-flow solver using cost-scaling algorithm. |

### [`grid.py`](docs/grid.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`GridComponentsResult`](docs/grid.md#gridcomponentsresult) | class | Connected components of passable cells in a grid. |
| [`grid_index`](docs/grid.md#grid_index) | function | Convert a grid coordinate to a flat index. |
| [`grid_position`](docs/grid.md#grid_position) | function | Convert a flat index to a grid coordinate. |
| [`grid_neighbors4`](docs/grid.md#grid_neighbors4) | function | Iterate over 4-neighbor cells inside the grid. |
| [`grid_neighbors8`](docs/grid.md#grid_neighbors8) | function | Iterate over 8-neighbor cells inside the grid. |
| [`grid_bfs`](docs/grid.md#grid_bfs) | function | Return unweighted shortest distances on an implicit grid graph. |
| [`grid_connected_components`](docs/grid.md#grid_connected_components) | function | Compute connected components of passable cells in an implicit grid graph. |

### [`linkcut.py`](docs/linkcut.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`LinkCutTree`](docs/linkcut.md#linkcuttree) | class | Link-cut tree for dynamic forests with orientation-insensitive path folds. |
| [`BidirectionalLinkCutTree`](docs/linkcut.md#bidirectionallinkcuttree) | class | Link-cut tree for dynamic forests with orientation-aware path folds. |
| [`LazyPathLinkCutTree`](docs/linkcut.md#lazypathlinkcuttree) | class | Link-cut tree with lazy path updates and path queries. |
| [`LazySubtreeLinkCutTree`](docs/linkcut.md#lazysubtreelinkcuttree) | class | Link-cut tree with lazy subtree updates and commutative aggregates. |
| [`DynamicTreeAddTreeSum`](docs/linkcut.md#dynamictreeaddtreesum) | class | Dynamic tree for subtree-add and subtree-sum queries. |
| [`RerootingLinkCutTree`](docs/linkcut.md#rerootinglinkcuttree) | class | Link-cut tree for dynamic rerooting-style tree aggregation. |
| [`RerootingLinkCutTreeWithEdges`](docs/linkcut.md#rerootinglinkcuttreewithedges) | class | Rerooting link-cut forest with values on vertices and edges. |

### [`lowlink.py`](docs/lowlink.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`LowLinkResult`](docs/lowlink.md#lowlinkresult) | class | Result of lowlink analysis on an undirected graph. |
| [`LowLinkAnalysisResult`](docs/lowlink.md#lowlinkanalysisresult) | class | Lowlink analysis including vertex-biconnected components. |
| [`analyze_lowlink`](docs/lowlink.md#analyze_lowlink) | function | Run lowlink analysis, including vertex-biconnected components. |
| [`lowlink`](docs/lowlink.md#lowlink) | function | Compute lowlink information for an undirected graph. |
| [`BlockCutTreeResult`](docs/lowlink.md#blockcuttreeresult) | class | Result of block-cut forest construction. |
| [`BridgeTreeResult`](docs/lowlink.md#bridgetreeresult) | class | Result of bridge-forest construction. |
| [`biconnected_components`](docs/lowlink.md#biconnected_components) | function | Enumerate biconnected components as vertex sets. |
| [`block_cut_tree`](docs/lowlink.md#block_cut_tree) | function | Build the block-cut forest of an undirected graph. |
| [`two_edge_connected_components`](docs/lowlink.md#two_edge_connected_components) | function | Enumerate two-edge-connected components. |
| [`bridge_tree`](docs/lowlink.md#bridge_tree) | function | Build the bridge forest of an undirected graph. |

### [`matching.py`](docs/matching.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`MatchingSuccess`](docs/matching.md#matchingsuccess) | class | Successful matching result. |
| [`MatchingFailure`](docs/matching.md#matchingfailure) | class | Failed matching result. |
| [`MaximumMatching`](docs/matching.md#maximummatching) | class | Maximum-cardinality matching in a general undirected graph. |
| [`MaximumWeightMatching`](docs/matching.md#maximumweightmatching) | class | General weighted matching algorithm for undirected graphs. |
| [`MinimumWeightPerfectMatching`](docs/matching.md#minimumweightperfectmatching) | class | Minimum‑weight **perfect** matching for general (non‑bipartite) graphs. |
| [`BipartiteMaximumMatching`](docs/matching.md#bipartitemaximummatching) | class | Maximum-cardinality bipartite matching using greedy initialization, DFS and Hopcroft-Karp. |
| [`linear_sum_assignment`](docs/matching.md#linear_sum_assignment) | function | Find an optimal assignment for a complete rectangular integer matrix. |
| [`BipartiteMinimumWeightMaximumMatching`](docs/matching.md#bipartiteminimumweightmaximummatching) | class | Minimize total weight among maximum-cardinality bipartite matchings. |
| [`EdgeCoverResult`](docs/matching.md#edgecoverresult) | class | A minimum-weight edge cover. |
| [`minimum_weight_bipartite_edge_cover`](docs/matching.md#minimum_weight_bipartite_edge_cover) | function | Choose minimum-cost edges incident to every vertex of a bipartite graph. |
| [`BipartiteMaximumWeightMatching`](docs/matching.md#bipartitemaximumweightmatching) | class | Maximize total weight among maximum-cardinality bipartite matchings. |

### [`optimization.py`](docs/optimization.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`maximum_independent_set`](docs/optimization.md#maximum_independent_set) | function | Find one maximum independent set of a simple undirected graph. |
| [`maximum_clique`](docs/optimization.md#maximum_clique) | function | Find one maximum clique of a simple undirected graph. |
| [`minimum_vertex_cover`](docs/optimization.md#minimum_vertex_cover) | function | Find one minimum vertex cover of a simple undirected graph. |
| [`bounded_vertex_cover`](docs/optimization.md#bounded_vertex_cover) | function | Find a vertex cover of size at most ``k`` by bounded search tree. |
| [`MinimumSteinerTreeResult`](docs/optimization.md#minimumsteinertreeresult) | class | Result of a minimum Steiner tree query. |
| [`minimum_steiner_tree`](docs/optimization.md#minimum_steiner_tree) | function | Find the minimum Steiner tree connecting all terminal vertices. |
| [`undirected_chinese_postman_problem`](docs/optimization.md#undirected_chinese_postman_problem) | function | Return the shortest closed walk length that traverses every edge. |
| [`bitonic_tsp`](docs/optimization.md#bitonic_tsp) | function | Return the length of a shortest bitonic tour through planar points. |
| [`TravelingSalesmanResult`](docs/optimization.md#travelingsalesmanresult) | class | Result of one traveling salesman query. |
| [`traveling_salesman_problem`](docs/optimization.md#traveling_salesman_problem) | function | Solve the traveling salesman problem starting and ending at vertex ``0``. |

### [`planarity.py`](docs/planarity.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`PlanarEmbeddingResult`](docs/planarity.md#planarembeddingresult) | class | Snapshot of a planar embedding with original edge IDs. |
| [`PlanarFacesResult`](docs/planarity.md#planarfacesresult) | class | Face boundaries and half-edge-to-face mapping of a planar embedding. |
| [`is_planar`](docs/planarity.md#is_planar) | function | Return whether an undirected graph admits a planar embedding. |
| [`planar_embedding`](docs/planarity.md#planar_embedding) | function | Construct a planar embedding of an undirected graph, if one exists. |
| [`planar_faces`](docs/planarity.md#planar_faces) | function | Enumerate all faces, merging component exteriors into outer face zero. |
| [`planar_dual`](docs/planarity.md#planar_dual) | function | Build the weighted planar dual, preserving original edge IDs. |

### [`reachability.py`](docs/reachability.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`NodeGroupingResult`](docs/reachability.md#nodegroupingresult) | class | Partition of vertices into groups. |
| [`strongly_connected_components`](docs/reachability.md#strongly_connected_components) | function | Compute strongly connected components of a directed graph. |
| [`strongly_connected_components_raw_csr`](docs/reachability.md#strongly_connected_components_raw_csr) | function | Compute strongly connected components from raw CSR arrays. |
| [`strongly_connected_components_csr`](docs/reachability.md#strongly_connected_components_csr) | function | Compute strongly connected components of a directed CSR graph. |
| [`topological_sort`](docs/reachability.md#topological_sort) | function | Return one topological order of a directed acyclic graph. |
| [`OfflineDagReachability`](docs/reachability.md#offlinedagreachability) | class | Offline reachability queries on a DAG. |
| [`offline_reachability`](docs/reachability.md#offline_reachability) | function | Offline reachability queries on a directed graph. |
| [`earliest_reachability`](docs/reachability.md#earliest_reachability) | function | Find the shortest vertex prefix that permits each path, including both endpoints. |
| [`dominator_tree`](docs/reachability.md#dominator_tree) | function | Compute immediate dominators from one root. |
| [`complement_connected_components`](docs/reachability.md#complement_connected_components) | function | Compute connected components of the complement of an undirected graph. |
| [`DilworthResult`](docs/reachability.md#dilworthresult) | class | A minimum chain partition and a maximum antichain of the same size. |
| [`dilworth`](docs/reachability.md#dilworth) | function | Find a minimum chain partition and a maximum antichain by DAG reachability. |

### [`scheduling.py`](docs/scheduling.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`constrained_topological_sort`](docs/scheduling.md#constrained_topological_sort) | function | Find a topological order with inclusive position bounds for each vertex. |
| [`optimal_scheduling_on_tree`](docs/scheduling.md#optimal_scheduling_on_tree) | function | Find an optimal scheduling order for jobs whose precedence constraints form a rooted tree. |
| [`optimal_scheduling_on_dag`](docs/scheduling.md#optimal_scheduling_on_dag) | function | Finds the optimal scheduling order for jobs on a DAG with precedence constraints. |

### [`shortest.py`](docs/shortest.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`dijkstra_with_prev`](docs/shortest.md#dijkstra_with_prev) | function | Run Dijkstra's algorithm and keep predecessor information. |
| [`multi_source_dijkstra`](docs/shortest.md#multi_source_dijkstra) | function | Find the distance, nearest source and predecessor of each vertex. |
| [`radix_dijkstra_with_prev`](docs/shortest.md#radix_dijkstra_with_prev) | function | Run Dijkstra's algorithm with a radix heap. |
| [`zero_one_bfs_with_prev`](docs/shortest.md#zero_one_bfs_with_prev) | function | Find shortest paths for edge weights zero or one, with predecessors. |
| [`zero_one_bfs`](docs/shortest.md#zero_one_bfs) | function | Return distances for a graph whose edge weights are zero or one. |
| [`simplify_graph`](docs/shortest.md#simplify_graph) | function | Remove self-loops and merge parallel edges by minimum weight. |
| [`dijkstra`](docs/shortest.md#dijkstra) | function | Return shortest distances from ``source`` using Dijkstra's algorithm. |
| [`radix_dijkstra`](docs/shortest.md#radix_dijkstra) | function | Return shortest distances from ``source`` using radix-heap Dijkstra. |
| [`bfs`](docs/shortest.md#bfs) | function | Return shortest distances from ``source`` in an unweighted graph. |
| [`bellman_ford`](docs/shortest.md#bellman_ford) | function | Return shortest distances from ``source`` using Bellman-Ford. |
| [`ShortestCycleResult`](docs/shortest.md#shortestcycleresult) | class | One minimum-weight cycle through the requested vertex. |
| [`shortest_cycle_through`](docs/shortest.md#shortest_cycle_through) | function | Find a minimum-weight simple cycle through root in an undirected graph. |
| [`ShortestPathResult`](docs/shortest.md#shortestpathresult) | class | Result of shortest path computation. |
| [`shortest_path`](docs/shortest.md#shortest_path) | function | Return one shortest path from ``source`` to ``target``. |
| [`warshall_floyd`](docs/shortest.md#warshall_floyd) | function | Return all-pairs shortest-path distances. |
| [`report_and_run`](docs/shortest.md#report_and_run) | function | Return all-pairs shortest distances using blocked Report-and-Run. |
| [`update_dist_matrix`](docs/shortest.md#update_dist_matrix) | function | Update an all-pairs distance matrix after inserting one edge. |

### [`spanning.py`](docs/spanning.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`MinimumSpanningTreeResult`](docs/spanning.md#minimumspanningtreeresult) | class | Result of minimum spanning tree computation. |
| [`minimum_spanning_tree`](docs/spanning.md#minimum_spanning_tree) | function | Find the minimum spanning tree using Kruskal's algorithm. |
| [`boruvka`](docs/spanning.md#boruvka) | function | Build a minimum spanning forest of an implicit undirected graph. |
| [`directed_minimum_spanning_tree`](docs/spanning.md#directed_minimum_spanning_tree) | function | Find the minimum spanning tree in a directed graph (minimum arborescence). |
| [`MinimumDiameterSpanningTreeResult`](docs/spanning.md#minimumdiameterspanningtreeresult) | class | Result of a minimum-diameter spanning tree query. |
| [`minimum_diameter_spanning_tree`](docs/spanning.md#minimum_diameter_spanning_tree) | function | Find a spanning tree with minimum possible diameter. |
| [`KruskalReconstructionTree`](docs/spanning.md#kruskalreconstructiontree) | class | Record how components merge as the edge weight limit increases. |

### [`toptree.py`](docs/toptree.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`TopTree`](docs/toptree.md#toptree) | class | Maintain tree DP on a forest under links, cuts, and point updates. |
| [`StaticTopTree`](docs/toptree.md#statictoptree) | class | Maintain tree DP under vertex updates on a fixed rooted tree. |
| [`StaticTopTreeWithEdges`](docs/toptree.md#statictoptreewithedges) | class | Manage fixed-root tree DP with separate vertex and edge payloads. |
| [`TopTreeWithEdges`](docs/toptree.md#toptreewithedges) | class | Manage dynamic tree DP with separate vertex and edge payloads. |

### [`tree.py`](docs/tree.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`TreeDiameterResult`](docs/tree.md#treediameterresult) | class | Result of one tree-diameter query. |
| [`tree_diameter`](docs/tree.md#tree_diameter) | function | Compute the diameter of a tree with non-negative edge weights. |
| [`tree_distance_frequency_table`](docs/tree.md#tree_distance_frequency_table) | function | Count unordered vertex pairs by unweighted tree distance. |
| [`TreeHashContext`](docs/tree.md#treehashcontext) | class | Collision-free canonical IDs for rooted and unrooted unlabeled trees. |
| [`BinaryTreeInfo`](docs/tree.md#binarytreeinfo) | class | Metadata for a binary tree represented by child arrays. |
| [`BinaryTreeTraversal`](docs/tree.md#binarytreetraversal) | class | Traversal orders of a binary tree. |
| [`binary_tree_info`](docs/tree.md#binary_tree_info) | function | Compute metadata for a binary tree represented by child arrays. |
| [`binary_tree_traversals`](docs/tree.md#binary_tree_traversals) | function | Return preorder, inorder, and postorder traversals of a binary tree. |
| [`reconstruct_postorder_from_preorder_inorder`](docs/tree.md#reconstruct_postorder_from_preorder_inorder) | function | Reconstruct postorder traversal from preorder and inorder traversals. |

### [`treedecomp.py`](docs/treedecomp.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`HeavyLightDecomposition`](docs/treedecomp.md#heavylightdecomposition) | class | Heavy-light decomposition of a built rooted tree. |
| [`CentroidDecomposition`](docs/treedecomp.md#centroiddecomposition) | class | Centroid decomposition of a static tree. |
| [`SparseTableLCA`](docs/treedecomp.md#sparsetablelca) | class | Lowest common ancestor by DFS preorder and sparse table. |
| [`LinearTimeLCA`](docs/treedecomp.md#lineartimelca) | class | Lowest common ancestor by ``±1`` RMQ in linear preprocessing time. |

### [`treedp.py`](docs/treedp.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`rerooting_dp`](docs/treedp.md#rerooting_dp) | function | Compute all-roots DP values with the rerooting technique. |
| [`FixedRootTreeDP`](docs/treedp.md#fixedroottreedp) | class | Maintain a DP under vertex and edge updates on a fixed rooted tree. |

### [`treequery.py`](docs/treequery.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`DSUOnTree`](docs/treequery.md#dsuontree) | class | Reusable executor for subtree queries on a rooted tree. |
| [`VirtualTreeResult`](docs/treequery.md#virtualtreeresult) | class | Result of one virtual-tree construction. |
| [`VirtualTreeBuilder`](docs/treequery.md#virtualtreebuilder) | class | Build virtual trees from repeated subset queries on one rooted tree. |
| [`TreePathQuery`](docs/treequery.md#treepathquery) | class | Support path and subtree folds on a static rooted tree. |
| [`RangeContourSum`](docs/treequery.md#rangecontoursum) | class | Point-add, range-contour aggregation on a tree. |
| [`RangeContourAdd`](docs/treequery.md#rangecontouradd) | class | Range-contour add and point get on a tree. |

### [`treewidth.py`](docs/treewidth.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`TreeDecomposition`](docs/treewidth.md#treedecomposition) | class | A tree of bags in elimination order, one bag per vertex. |
| [`tree_decomposition`](docs/treewidth.md#tree_decomposition) | function | Build a tree decomposition by filling in edges among surviving neighbors. |
| [`FrontierConnectivity`](docs/treewidth.md#frontierconnectivity) | class | Track the partition of active frontier slots into connected components. |
| [`connected_grid_dp`](docs/treewidth.md#connected_grid_dp) | function | Aggregate nonempty 4-connected cell sets on a narrow rectangular grid. |

### [`walk.py`](docs/walk.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`DepthFirstSearchResult`](docs/walk.md#depthfirstsearchresult) | class | Discovery and finish metadata of a depth-first search forest. |
| [`depth_first_search`](docs/walk.md#depth_first_search) | function | Run DFS and return discovery and finish times. |
| [`CycleDetectionResult`](docs/walk.md#cycledetectionresult) | class | Result of cycle detection. |
| [`cycle_detection`](docs/walk.md#cycle_detection) | function | Detect one cycle in a graph. |
| [`EulerianTrailResult`](docs/walk.md#euleriantrailresult) | class | Result of an Eulerian trail query. |
| [`eulerian_trail`](docs/walk.md#eulerian_trail) | function | Find one Eulerian trail using Hierholzer's algorithm. |
| [`k_shortest_walk`](docs/walk.md#k_shortest_walk) | function | Return the first ``k`` shortest walk lengths from ``source`` to ``target``. |

<!-- END GENERATED API -->
