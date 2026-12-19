# verification-helper: PROBLEM https://atcoder.jp/contests/abc354/tasks/abc354_f

from cplib.sequence import lis_membership
from cplib.tools.fastio import FastIO


for _ in range(FastIO.read_int()):
    n = FastIO.read_int()
    used = lis_membership(FastIO.read_ints(n))
    indices = [str(i) for i, ok in enumerate(used, 1) if ok]
    FastIO.writeln(str(len(indices)))
    FastIO.writeln(' '.join(indices))
