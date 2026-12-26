# verification-helper: PROBLEM https://atcoder.jp/contests/abc193/tasks/abc193_c

from cplib.mathematics import count_perfect_powers

n = int(input())
print(n - count_perfect_powers(n))
