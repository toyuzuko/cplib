# verification-helper: PROBLEM https://atcoder.jp/contests/abc304/tasks/abc304_f

from cplib.mathematics import DivisorLattice

mod = 998244353
n = int(input())
s = input()
lattice = DivisorLattice(n)
required = [i for i, c in enumerate(s) if c == '.']
counts: list[int] = []
for d in lattice.divisors():
    # Each residue is free unless a required day forces it to be a workday.
    forced = len({i % d for i in required})
    counts.append(pow(2, d-forced, mod))

# Group by least period and exclude period n.
print(sum(lattice.mobius(counts, mod=mod)[:-1]) % mod)
