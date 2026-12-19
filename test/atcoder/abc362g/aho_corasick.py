# verification-helper: PROBLEM https://atcoder.jp/contests/abc362/tasks/abc362_g

from cplib.string import AhoCorasick
from cplib.tools.fastio import FastIO


s = FastIO.read()
ac = AhoCorasick()
for _ in range(FastIO.read_int()):
    ac.insert(FastIO.read())
FastIO.writeln('\n'.join(map(str, ac.count_occurrences(s))))
