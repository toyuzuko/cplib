# verification-helper: PROBLEM https://atcoder.jp/contests/abc371/tasks/abc371_e

from cplib.sequence import sum_distinct_counts
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
FastIO.writeln(str(sum_distinct_counts(FastIO.read_ints(n))))
