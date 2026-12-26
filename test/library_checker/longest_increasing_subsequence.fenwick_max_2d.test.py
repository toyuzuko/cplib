# verification-helper: PROBLEM https://judge.yosupo.jp/problem/longest_increasing_subsequence

from cplib.datastructure.range2d import CompressedFenwickMax2D
from cplib.tools.fastio import FastIO

N = FastIO.read_int()
A = FastIO.read_ints(N)
bit = CompressedFenwickMax2D(enumerate(A))
# Encode (length, last index + 1) in lexicographic order.
base = N + 1
prev = [-1] * N
best = 0
for i, x in enumerate(A):
    length, last = divmod(bit.prefix_max_lt(i, x) or 0, base)
    prev[i] = last - 1
    score = (length + 1) * base + i + 1
    bit.chmax(i, x, score)
    best = max(best, score)

path: list[int] = []
v = best % base - 1
while v >= 0:
    path.append(v)
    v = prev[v]
FastIO.writeln(str(len(path)))
FastIO.writeln(' '.join(map(str, reversed(path))))
