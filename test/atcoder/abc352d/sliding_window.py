# verification-helper: PROBLEM https://atcoder.jp/contests/abc352/tasks/abc352_d

from cplib.sequence import inverse_permutation, sliding_maximum, sliding_minimum
from cplib.tools.fastio import FastIO


n, k = FastIO.read_ints(2)
positions = inverse_permutation([x - 1 for x in FastIO.read_ints(n)])
low = sliding_minimum(positions, k)
high = sliding_maximum(positions, k)
FastIO.writeln(str(min(r - l for l, r in zip(low, high))))
