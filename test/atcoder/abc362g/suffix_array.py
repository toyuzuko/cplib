# verification-helper: PROBLEM https://atcoder.jp/contests/abc362/tasks/abc362_g

from cplib.string import SuffixArray
from cplib.tools.fastio import FastIO


sa = SuffixArray(FastIO.read())
for _ in range(FastIO.read_int()):
    l, r = sa.equal_range(FastIO.read())
    FastIO.writeln(str(r - l))
