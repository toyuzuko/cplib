# verification-helper: PROBLEM https://atcoder.jp/contests/abc213/tasks/abc213_f

from cplib.string import SuffixArray
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
sa = SuffixArray(FastIO.read())
FastIO.writeln('\n'.join(map(str, sa.lcp_sums())))
