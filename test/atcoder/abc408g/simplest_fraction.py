# verification-helper: PROBLEM https://atcoder.jp/contests/abc408/tasks/abc408_g

import sys

from cplib.mathematics import Rational, simplest_fraction

read = sys.stdin.buffer.readline
for _ in range(int(read())):
    a, b, c, d = map(int, read().split())
    print(simplest_fraction(Rational(a, b), Rational(c, d)).den)
