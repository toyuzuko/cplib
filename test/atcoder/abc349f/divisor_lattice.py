# verification-helper: PROBLEM https://atcoder.jp/contests/abc349/tasks/abc349_f

from cplib.mathematics import DivisorLattice

mod = 998244353
n, m = map(int, input().split())
lattice = DivisorLattice(m)
freq = [0]*len(lattice.divisors())
for a in map(int, input().split()):
    if m % a == 0:
        freq[lattice.index(a)] += 1

# For each d | m count nonempty subsequences whose LCM divides d.
counts = [pow(2, c, mod) - 1 for c in lattice.zeta(freq)]
print(lattice.mobius(counts, mod=mod)[-1])
