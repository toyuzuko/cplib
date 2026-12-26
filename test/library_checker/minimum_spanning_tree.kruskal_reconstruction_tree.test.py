# verification-helper: PROBLEM https://judge.yosupo.jp/problem/minimum_spanning_tree

from cplib.graph import Graph, KruskalReconstructionTree, Node, Weight
from cplib.tools.fastio import FastIO

N, M = FastIO.read_ints(2)
graph = Graph(N)
for _ in range(M):
    u, v, w = FastIO.read_ints(3)
    graph.add_edge(Node(u), Node(v), Weight(w))

tree = KruskalReconstructionTree(graph)
total = 0
for node in range(N, len(tree.children)):
    weight = tree.weight[node]
    assert weight is not None
    total += weight * (len(tree.children[node]) - 1)
FastIO.writeln(str(total))
FastIO.writeln(' '.join(map(str, tree.edges)))
