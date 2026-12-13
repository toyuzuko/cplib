# verification-helper: PROBLEM https://judge.yosupo.jp/problem/cartesian_tree

from cplib.sequence.stack import cartesian_parents


N = int(input())
A = list(map(int, input().split()))

par = cartesian_parents(A)
root = par.index(-1)
par[root] = root

print(' '.join(map(str, par)))
