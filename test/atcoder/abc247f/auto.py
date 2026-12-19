# verification-helper: PROBLEM https://atcoder.jp/contests/abc247/tasks/abc247_f

from collections import Counter

from cplib.datastructure.dsu import DisjointSetUnion
from cplib.tools.auto_dp import auto_dp

MOD = 998244353


def naive(i: int) -> int:
    # The sequence starts at a cycle of one card, including a self-loop.
    n = i + 1
    return sum(
        all(mask >> j & 1 or mask >> ((j + 1) % n) & 1 for j in range(n)) for mask in range(1 << n)
    )


n = int(input())
p = list(map(int, input().split()))
q = list(map(int, input().split()))

# Adjacent cards cannot both be omitted. Closing a cycle takes the
# trace of a power of a 2 by 2 transition, so order two suffices.
result = auto_dp(naive, order_bound=2)

# Each number appears on exactly two sides. The graph of numbers
# joined by cards is a disjoint union of cycles, possibly of size 1 or 2.
dsu = DisjointSetUnion(n)
for x, y in zip(p, q):
    dsu.merge(x - 1, y - 1)
ans = 1
for size, multiplicity in Counter(dsu.size(u) for u in dsu.roots()).items():
    ways = result.evaluate(size - 1)
    assert isinstance(ways, int)
    ans = ans * pow(ways, multiplicity, MOD) % MOD
print(ans)
