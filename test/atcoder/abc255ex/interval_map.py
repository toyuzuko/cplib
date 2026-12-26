# verification-helper: PROBLEM https://atcoder.jp/contests/abc255/tasks/abc255_h

from cplib.datastructure import IntervalMap
from cplib.tools.fastio import FastIO

N, Q = FastIO.read_ints(2)
last = IntervalMap(1, N + 1, initial=0)
for _ in range(Q):
    day, l, r = FastIO.read_ints(3)
    total = 0
    for a, b, prev in last.assign(l, r + 1, day):
        total += (day - prev) * ((a + b - 1) * (b - a) // 2)
    FastIO.writeln(str(total % 998244353))
