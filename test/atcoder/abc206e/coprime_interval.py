# verification-helper: PROBLEM https://atcoder.jp/contests/abc206/tasks/abc206_e

from cplib.mathematics import count_coprime_pairs

l, r = map(int, input().split())
l = max(l, 2)
# Remove coprime pairs and those where one entry divides the other.
pairs = (r - l + 1)**2 - count_coprime_pairs(r, r, lo=l, other_lo=l)
strict = sum(r // x - 1 for x in range(l, r + 1))
print(pairs - 2 * strict - (r - l + 1))
