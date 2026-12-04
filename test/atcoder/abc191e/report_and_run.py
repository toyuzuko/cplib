# verification-helper: PROBLEM https://atcoder.jp/contests/abc191/tasks/abc191_e

from cplib.graph import Graph, Node, Weight, report_and_run
from cplib.tools.fastio import FastIO


N, M = FastIO.read_ints(2)
graph = Graph(N, is_directed=True)
for _ in range(M):
    a, b, c = FastIO.read_ints(3)
    graph.add_edge(Node(a - 1), Node(b - 1), Weight(c))

dist = report_and_run(graph)
for s in range(N):
    best = Graph.dst_inf
    for v, edge in graph.graph[s]:
        best = min(best, graph.wt[edge] + dist[v][s])
    FastIO.writeln(f'{-1 if best == Graph.dst_inf else best}')
