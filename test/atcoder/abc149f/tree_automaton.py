# verification-helper: PROBLEM https://atcoder.jp/contests/abc149/tasks/abc149_f

import sys

from cplib.mathematics import find_tree_automaton

MOD = 10**9 + 7


def naive(graph: list[list[int]]) -> int:
    adj = [sum(1 << v for v in row) for row in graph]
    # Count white vertices after repeatedly deleting white leaves.
    n = len(adj)
    total = 0
    for black in range(1 << n):
        alive = (1 << n) - 1
        while True:
            for i, mask in enumerate(adj):
                if (alive ^ black) >> i & 1 and (mask & alive).bit_count() <= 1:
                    alive ^= 1 << i
                    break
            else:
                break
        total += (alive ^ black).bit_count()
    return total


# Four statistics suffice. Count all colorings and all-white colorings,
# then sum white vertices in the span with and without an extra black
# parent. When joining, the other side acts as an extra black vertex
# exactly when it contains black. These updates are bilinear.
machine = find_tree_automaton(naive, tree_format="adjacency", max_nodes=7, mod=MOD)
assert machine is not None and machine.dimension == 4
n = int(input())
graph: list[list[int]] = [[] for _ in range(n)]
for _ in range(n - 1):
    u, v = map(int, sys.stdin.readline().split())
    graph[u - 1].append(v - 1)
    graph[v - 1].append(u - 1)
print(machine.evaluate(graph) * pow(2, -n, MOD) % MOD)
