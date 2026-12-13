# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/lesson/1/ALDS1/10/ALDS1_10_C

from cplib.sequence.alignment import lcs_length
from cplib.tools.fastio import FastIO


Q = FastIO.read_int()
for _ in range(Q):
    X = FastIO.read()
    Y = FastIO.read()
    FastIO.writeln(f'{lcs_length(X, Y)}')
