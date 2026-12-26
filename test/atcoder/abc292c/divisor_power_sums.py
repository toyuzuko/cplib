# verification-helper: PROBLEM https://atcoder.jp/contests/abc292/tasks/abc292_c

from cplib.mathematics import divisor_power_sums

n = int(input())
# A product k has exactly d(k) ordered factorizations into two positive integers.
d = divisor_power_sums(0, n)
print(sum(d[k]*d[n-k] for k in range(1, n)))
