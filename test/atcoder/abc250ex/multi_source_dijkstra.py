# verification-helper: PROBLEM https://atcoder.jp/contests/abc250/tasks/abc250_h

from collections.abc import Iterator, Sequence

from cplib.graph import Graph, KruskalReconstructionTree, Node, Weight, boruvka, multi_source_dijkstra
from cplib.tools.fastio import FastIO

N, M, K = FastIO.read_ints(3)
roads = Graph(N)
for _ in range(M):
    a, b, c = FastIO.read_ints(3)
    roads.add_edge(Node(a - 1), Node(b - 1), Weight(c))

dist, owner, _prev = multi_source_dijkstra(roads, map(Node, range(K)))
# Every cheapest route leaving a component crosses a region boundary.
# Replacing the two subpaths by paths to the nearest houses cannot cost more.
routes: list[tuple[int, int, int]] = []
for (u, v), w in zip(roads.edges, roads.wt):
    if owner[u] != owner[v]:
        routes.append((owner[u], owner[v], dist[u] + w + dist[v]))


def candidates(component: Sequence[int]) -> Iterator[tuple[int, int, int]]:
    for a, b, cost in routes:
        if component[a] != component[b]:
            yield a, b, cost


houses = Graph(K)
for a, b, cost in boruvka(K, candidates):
    houses.add_edge(Node(a), Node(b), Weight(cost))
tree = KruskalReconstructionTree(houses)
for _ in range(FastIO.read_int()):
    x, y, t = FastIO.read_ints(3)
    node = tree.merge_node(x - 1, y - 1)
    assert node is not None
    limit = tree.weight[node]
    assert limit is not None
    FastIO.writeln('Yes' if limit <= t else 'No')
