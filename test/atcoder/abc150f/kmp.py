# verification-helper: PROBLEM https://atcoder.jp/contests/abc150/tasks/abc150_f

from cplib.string import knuth_morris_pratt
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
a = FastIO.read_ints(n)
b = FastIO.read_ints(n)
# Adjacent XORs cancel the common mask. Each shift fixes that mask.
da = [a[i - 1] ^ a[i] for i in range(n)]
db = [b[i - 1] ^ b[i] for i in range(n)]
for k in knuth_morris_pratt(da + da[:-1], db):
    FastIO.writeln(f'{k} {a[k] ^ b[0]}')
