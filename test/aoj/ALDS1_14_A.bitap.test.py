# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/lesson/1/ALDS1/14/ALDS1_14_A

from cplib.string import bitap
from cplib.tools.fastio import FastIO


text = FastIO.read()
pattern = FastIO.read()
for i in bitap(text, pattern):
    FastIO.writeln(str(i))
