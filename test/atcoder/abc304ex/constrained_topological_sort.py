# verification-helper: PROBLEM https://atcoder.jp/contests/abc304/tasks/abc304_h

from cplib.graph import Graph, Node, constrained_topological_sort
from cplib.tools.fastio import FastIO

N, M = FastIO.read_ints(2)
graph = Graph(N, is_directed=True)
for _ in range(M):
    s, t = FastIO.read_ints(2)
    graph.add_edge(Node(s - 1), Node(t - 1))
lower, upper = [0] * N, [0] * N
for i in range(N):
    left, right = FastIO.read_ints(2)
    lower[i], upper[i] = left - 1, right - 1

order = constrained_topological_sort(graph, lower, upper)
if order is None:
    FastIO.writeln('No')
else:
    position = [0] * N
    for i, v in enumerate(order, 1):
        position[v] = i
    FastIO.writeln('Yes')
    FastIO.writeln(' '.join(map(str, position)))
