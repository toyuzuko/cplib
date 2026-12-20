# verification-helper: PROBLEM https://atcoder.jp/contests/abc351/tasks/abc351_f

from cplib.mathematics import pair_sum


n = int(input())
a = list(map(int, input().split()))
print(pair_sum(a, lambda x, y: max(0, y - x)))
