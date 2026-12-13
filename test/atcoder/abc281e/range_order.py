# verification-helper: PROBLEM https://atcoder.jp/contests/abc281/tasks/abc281_e

from cplib.sequence import StaticRangeOrderQuery
from cplib.tools.fastio import FastIO


n, m, k = FastIO.read_ints(3)
order = StaticRangeOrderQuery(FastIO.read_ints(n))
FastIO.writeln(' '.join(str(order.sum_k_smallest(i, i + m, k)) for i in range(n - m + 1)))
