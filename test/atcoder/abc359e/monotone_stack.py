# verification-helper: PROBLEM https://atcoder.jp/contests/abc359/tasks/abc359_e

from cplib.sequence import previous_greater_indices
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
heights = FastIO.read_ints(n)
previous = previous_greater_indices(heights)
# For starts after the previous taller wall, the current height is the maximum.
time = [1] * (n + 1)
for i, j in enumerate(previous):
    time[i + 1] = time[j + 1] + (i - j) * heights[i]
FastIO.writeln(' '.join(map(str, time[1:])))
