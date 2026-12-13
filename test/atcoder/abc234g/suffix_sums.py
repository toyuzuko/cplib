# verification-helper: PROBLEM https://atcoder.jp/contests/abc234/tasks/abc234_g

from cplib.sequence import SuffixMaxSum, SuffixMinSum
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
high = SuffixMaxSum()
low = SuffixMinSum()
dp = 1
for x in FastIO.read_ints(n):
    # Each suffix start is weighted by the ways to partition its prefix.
    dp = (high.push(x, dp) - low.push(x, dp)) % 998244353
FastIO.writeln(str(dp))
