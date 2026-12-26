# verification-helper: PROBLEM https://atcoder.jp/contests/abc267/tasks/abc267_f

from cplib.graph import HeavyLightDecomposition, Node, Tree, tree_diameter
from cplib.tools.fastio import FastIO

N = FastIO.read_int()
tree = Tree(N)
for _ in range(N - 1):
    a, b = FastIO.read_ints(2)
    tree.add_edge(Node(a - 1), Node(b - 1))
tree.build()
hld = HeavyLightDecomposition(tree)
diameter = tree_diameter(tree)

# A farthest vertex from u is one of these two endpoints.
for _ in range(FastIO.read_int()):
    u, k = FastIO.read_ints(2)
    v = hld.jump(Node(u - 1), diameter.start, k)
    if v == -1:
        v = hld.jump(Node(u - 1), diameter.end, k)
    FastIO.writeln(str(v + 1 if v != -1 else -1))
