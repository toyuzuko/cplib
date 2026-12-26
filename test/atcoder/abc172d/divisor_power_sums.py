# verification-helper: PROBLEM https://atcoder.jp/contests/abc172/tasks/abc172_d

from cplib.mathematics import divisor_power_sums

n = int(input())
d = divisor_power_sums(0, n+1)
print(sum(k*count for k, count in enumerate(d)))
