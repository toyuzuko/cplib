# verification-helper: PROBLEM https://atcoder.jp/contests/abc298/tasks/abc298_h

from cplib.graph import HeavyLightDecomposition, Node, Tree
from cplib.tools.fastio import FastIO

N = FastIO.read_int()
tree = Tree(N)
for _ in range(N - 1):
    a, b = FastIO.read_ints(2)
    tree.add_edge(Node(a - 1), Node(b - 1))
tree.build()
hld = HeavyLightDecomposition(tree)

# total[v] is the sum of distances from v to the entire tree.
total = [0] * N
total[0] = sum(tree.dep)
for v in tree.ord[1:]:
    total[v] = total[tree.par_v[v]] + N - 2 * tree.size[v]

for _ in range(FastIO.read_int()):
    a, b = FastIO.read_ints(2)
    u, v = Node(a - 1), Node(b - 1)
    if u == v:
        FastIO.writeln(str(total[u]))
        continue
    if tree.dep[u] > tree.dep[v]:
        u, v = v, u
    d = hld.hops(u, v)
    k = (d - 1) // 2
    # Exactly the vertices in the subtree of m are closer to v.
    m = hld.kth_ancestor(v, k)
    size = tree.size[m]
    # For every vertex, the path to the farther endpoint passes through m.
    farther = total[m] + size * (d - k) + (N - size) * k
    FastIO.writeln(str(total[u] + total[v] - farther))
