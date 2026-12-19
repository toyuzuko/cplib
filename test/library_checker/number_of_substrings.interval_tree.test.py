# verification-helper: PROBLEM https://judge.yosupo.jp/problem/number_of_substrings

from cplib.string import LCPIntervalTree, SuffixArray


tree = LCPIntervalTree(SuffixArray(input()))
print(sum(tree.depth[v] - tree.depth[tree.parent[v]] for v in range(1, len(tree))))
