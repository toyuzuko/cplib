# verification-helper: PROBLEM https://atcoder.jp/contests/abc407/tasks/abc407_f

from cplib.sequence import max_sums_by_length
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
answers = max_sums_by_length(FastIO.read_ints(n))
FastIO.writeln('\n'.join(map(str, answers)))
