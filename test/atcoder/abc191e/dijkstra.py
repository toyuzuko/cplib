# verification-helper: PROBLEM https://atcoder.jp/contests/abc191/tasks/abc191_e

from cplib.graph import Graph, Node, Weight, dijkstra
from cplib.tools.fastio import FastIO


N, M = FastIO.read_ints(2)
graph = Graph(N, is_directed=True)
incoming: list[list[tuple[int, int]]] = [[] for _ in range(N)]
for _ in range(M):
    a, b, c = FastIO.read_ints(3)
    graph.add_edge(Node(a - 1), Node(b - 1), Weight(c))
    incoming[b - 1].append((a - 1, c))

for s in range(N):
    dist = dijkstra(graph, Node(s))
    best = Graph.dst_inf
    for v, cost in incoming[s]:
        best = min(best, dist[v] + cost)
    FastIO.writeln(f'{-1 if best == Graph.dst_inf else best}')
