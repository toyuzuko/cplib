# verification-helper: PROBLEM https://atcoder.jp/contests/abc235/tasks/abc235_h

from cplib.graph import Graph, KruskalReconstructionTree, Node, Weight
from cplib.tools.fastio import FastIO

MOD = 998244353
N, M, K = FastIO.read_ints(3)
graph = Graph(N)
for _ in range(M):
    a, b, c = FastIO.read_ints(3)
    graph.add_edge(Node(a - 1), Node(b - 1), Weight(c))
tree = KruskalReconstructionTree(graph)


def product(children: list[int], dp: list[list[int]]) -> list[int]:
    result = [1]
    for child in children:
        other = dp[child]
        dp[child] = []
        if len(result) > len(other):
            result, other = other, result
        merged = [0] * min(K + 1, len(result) + len(other) - 1)
        for i, x in enumerate(result):
            for j in range(min(len(other), K + 1 - i)):
                merged[i + j] = (merged[i + j] + x * other[j]) % MOD
        result = merged
    return result


# Degree counts the minimum number of operations for a coloring.
polys = [[1, 1] for _ in range(N)]
for node in range(N, len(tree.children)):
    group = tree.children[node]
    poly = product(group, polys)
    # All red costs one operation instead of one per previous component.
    poly[1] = (poly[1] + 1) % MOD
    if len(group) <= K:
        poly[len(group)] = (poly[len(group)] - 1) % MOD
    polys.append(poly)
FastIO.writeln(str(sum(product(tree.roots, polys)) % MOD))
