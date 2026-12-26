# verification-helper: PROBLEM https://judge.yosupo.jp/problem/bipartitematching

from cplib.graph import Graph, Node, dilworth
from cplib.tools.fastio import FastIO

L, R, M = FastIO.read_ints(3)
graph = Graph(L + R, is_directed=True)
for _ in range(M):
    u, v = FastIO.read_ints(2)
    graph.add_edge(Node(u), Node(L + v))

# In a two-level order, every nonsingleton chain is one matched pair.
result = dilworth(graph, require_transitive=True)
FastIO.writeln(str(L + R - len(result.antichain)))
for chain in result.chains:
    if len(chain) == 2:
        FastIO.writeln(f'{chain[0]} {chain[1] - L}')
