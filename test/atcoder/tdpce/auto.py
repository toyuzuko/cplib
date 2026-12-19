# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_number

from cplib.tools.auto_dp import auto_dp


def naive(x: int) -> list[int]:
    counts = [0] * d
    counts[sum(map(int, str(x))) % d] = 1
    return counts


d = int(input())
k = input()

# Appending a digit updates the digit sum modulo d using only its
# current residue. The d possible residues give a dimension bound.
result = auto_dp(naive, kind='digits', base=10, mod=10**9 + 7, dimension_bound=d)
counts = result.sum_ranges((1, k), inclusive=True)
assert isinstance(counts, list)
print(counts[0])
