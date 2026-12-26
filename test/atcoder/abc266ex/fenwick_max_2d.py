# verification-helper: PROBLEM https://atcoder.jp/contests/abc266/tasks/abc266_h

from cplib.datastructure import CompressedFenwickMax2D
from cplib.tools.fastio import FastIO

N = FastIO.read_int()
events: list[tuple[int, int, int, int]] = []
for _ in range(N):
    t, x, y, size = FastIO.read_ints(4)
    a, b = t - x - y, t + x - y
    if a >= 0 and b >= 0:
        events.append((y, a, b, size))

# A predecessor has no larger y, a or b. Sorting by all three also
# respects the order of reachable events on the same horizontal line.
events.sort()
bit = CompressedFenwickMax2D((a, b) for _, a, b, _ in events)
answer = 0
for _, a, b, size in events:
    score = (bit.prefix_max_leq(a, b) or 0) + size
    bit.chmax(a, b, score)
    answer = max(answer, score)
FastIO.writeln(str(answer))
