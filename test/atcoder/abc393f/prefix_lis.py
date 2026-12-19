# verification-helper: PROBLEM https://atcoder.jp/contests/abc393/tasks/abc393_f

from cplib.sequence import offline_prefix_lis
from cplib.tools.fastio import FastIO


n, q = FastIO.read_ints(2)
a = FastIO.read_ints(n)
queries = [(FastIO.read_int(), FastIO.read_int()) for _ in range(q)]
FastIO.writeln('\n'.join(map(str, offline_prefix_lis(a, queries))))
