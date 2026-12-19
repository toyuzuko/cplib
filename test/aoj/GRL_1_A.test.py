# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/library/5/GRL/1/GRL_1_A

from cplib.graph import CSRGraph, Graph, Node, Weight, dijkstra
from cplib.tools.fastio import FastIO


V, E, r = FastIO.read_ints(3)
edges: list[tuple[Node, Node, Weight]] = []
for _ in range(E):
    s, t, d = FastIO.read_ints(3)
    edges.append((Node(s), Node(t), Weight(d)))

graph = CSRGraph(V, edges, is_directed=True)
dist = dijkstra(graph, Node(r))

for d in dist:
    FastIO.writeln('INF' if d == Graph.dst_inf else f'{d}')
