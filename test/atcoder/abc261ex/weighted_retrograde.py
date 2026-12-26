# verification-helper: PROBLEM https://atcoder.jp/contests/abc261/tasks/abc261_h

from cplib.graph import Graph, Node, Weight, weighted_retrograde_analysis
from cplib.tools.fastio import FastIO

N, M, V = FastIO.read_ints(3)
graph = Graph(N, is_directed=True)
for _ in range(M):
    a, b, cost = FastIO.read_ints(3)
    graph.add_edge(Node(a - 1), Node(b - 1), Weight(cost))
answer = weighted_retrograde_analysis(graph).min_cost[V - 1]
FastIO.writeln('INFINITY' if answer is None else str(answer))
