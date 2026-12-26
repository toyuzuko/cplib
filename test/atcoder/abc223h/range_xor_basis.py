# verification-helper: PROBLEM https://atcoder.jp/contests/abc223/tasks/abc223_h

from cplib.sequence import OfflineStaticRangeXorBasisQuery
from cplib.tools.fastio import FastIO

N, Q = FastIO.read_ints(2)
solver = OfflineStaticRangeXorBasisQuery(FastIO.read_ints(N))
queries: list[tuple[int, int, int]] = []
for _ in range(Q):
    l, r, x = FastIO.read_ints(3)
    queries.append((l - 1, r, x))

# Targets are positive, so a successful subset is always nonempty.
for ok in solver.solve(queries):
    FastIO.writeln('Yes' if ok else 'No')
