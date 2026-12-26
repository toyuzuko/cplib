# verification-helper: PROBLEM https://atcoder.jp/contests/abc287/tasks/abc287_h

from cplib.graph import earliest_reachability
from cplib.tools.fastio import FastIO

N, M = FastIO.read_ints(2)
rows = [0] * N
bit = [1 << i for i in range(N)]
for _ in range(M):
    a = FastIO.read_int() - 1
    b = FastIO.read_int() - 1
    rows[a] |= bit[b]

queries = [(FastIO.read_int() - 1, FastIO.read_int() - 1) for _ in range(FastIO.read_int())]
for answer in earliest_reachability(rows, queries):
    FastIO.writeln(str(answer))
