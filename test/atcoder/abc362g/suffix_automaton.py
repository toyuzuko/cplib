# verification-helper: PROBLEM https://atcoder.jp/contests/abc362/tasks/abc362_g

from cplib.string import SuffixAutomaton
from cplib.tools.fastio import FastIO


sam = SuffixAutomaton(FastIO.read())
for _ in range(FastIO.read_int()):
    FastIO.writeln(str(sam.count_occurrences(FastIO.read())))
