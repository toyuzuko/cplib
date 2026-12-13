# verification-helper: PROBLEM https://atcoder.jp/contests/abc213/tasks/abc213_f

from cplib.string import LCPIntervalTree, SuffixArray
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
tree = LCPIntervalTree(SuffixArray(FastIO.read()))
total = [0] * len(tree)
# Each character on the incoming edge is shared by all leaves below it.
for v in reversed(tree.postorder):
    if v:
        p = tree.parent[v]
        total[v] = total[p] + (tree.depth[v] - tree.depth[p]) * (tree.right[v] - tree.left[v])
FastIO.writeln('\n'.join(str(total[v]) for v in tree.leaf))
