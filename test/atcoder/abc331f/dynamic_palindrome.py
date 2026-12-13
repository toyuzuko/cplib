# verification-helper: PROBLEM https://atcoder.jp/contests/abc331/tasks/abc331_f

from cplib.string import DynamicRollingHashMersenneMod
from cplib.tools.fastio import FastIO


n, q = FastIO.read_ints(2)
rh = DynamicRollingHashMersenneMod(FastIO.read())
for _ in range(q):
    kind, i = FastIO.read_ints(2)
    if kind == 1:
        rh.set_char(i - 1, FastIO.read())
    else:
        r = FastIO.read_int()
        FastIO.writeln('Yes' if rh.is_palindrome(i - 1, r) else 'No')
