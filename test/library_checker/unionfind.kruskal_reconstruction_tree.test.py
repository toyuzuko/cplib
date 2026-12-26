# verification-helper: PROBLEM https://judge.yosupo.jp/problem/unionfind

from cplib.graph import Graph, KruskalReconstructionTree, Node, Weight
from cplib.tools.fastio import FastIO

N, Q = FastIO.read_ints(2)
graph = Graph(N)
queries: list[tuple[int, int, int]] = []
# Edge insertion times are the thresholds in the merge forest.
for time in range(Q):
    t, u, v = FastIO.read_ints(3)
    if t == 0:
        graph.add_edge(Node(u), Node(v), Weight(time))
    else:
        queries.append((time, u, v))

tree = KruskalReconstructionTree(graph)
for time, u, v in queries:
    FastIO.writeln(str(int(tree.component(u, time) == tree.component(v, time))))
