# verification-helper: PROBLEM https://atcoder.jp/contests/abc170/tasks/abc170_d

from cplib.mathematics import DivisibilityTable, divisor_sum

n = int(input())
a = list(map(int, input().split()))
counts = divisor_sum(DivisibilityTable(a).frequency)
print(sum(counts[x] == 1 for x in a))
