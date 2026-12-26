# verification-helper: PROBLEM https://atcoder.jp/contests/abc297/tasks/abc297_e

from cplib.mathematics import NumericalSemigroup

n, k = map(int, input().split())
prices = list(map(int, input().split()))
print(NumericalSemigroup(prices).kth(k))
