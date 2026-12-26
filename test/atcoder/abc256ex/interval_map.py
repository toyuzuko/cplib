# verification-helper: PROBLEM https://atcoder.jp/contests/abc256/tasks/abc256_h

from cplib.datastructure import FenwickTree, IntervalMap
from cplib.tools.fastio import FastIO

N, Q = FastIO.read_ints(2)
A = FastIO.read_ints(N)
runs = IntervalMap(0, N, 0)
runs.build(A)
# Store i * (A[i] - A[i-1]) so a prefix sum needs only one point lookup.
bit = FenwickTree(N)
bit.build([0] + [i * (A[i] - A[i - 1]) for i in range(1, N)])


def prefix(r: int) -> int:
    return r * runs.get(r - 1) - bit.sum(r) if r else 0


for _ in range(Q):
    t, l, r = FastIO.read_ints(3)
    l -= 1
    if t == 3:
        FastIO.writeln(str(prefix(r) - prefix(l)))
        continue
    x = FastIO.read_int()
    if t == 1:
        old = runs.apply(l, r, lambda value: value // x)
    else:
        old = runs.assign(l, r, x)
    # Changes to the difference array occur only at old run boundaries and r.
    prev = 0
    for a, _, value in old:
        delta = (value // x if t == 1 else x) - value
        if delta != prev:
            bit.add(a, a * (delta - prev))
        prev = delta
    if r < N and prev:
        bit.add(r, -r * prev)
