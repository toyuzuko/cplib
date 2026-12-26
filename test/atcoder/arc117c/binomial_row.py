# verification-helper: PROBLEM https://atcoder.jp/contests/arc117/tasks/arc117_c

from cplib.mathematics import binomial_row_mod

n = int(input())
s = input()
# A new color equals the negative sum of its parents modulo three.
colors = "BWR"
row = binomial_row_mod(n - 1, 3)
total = sum(c * colors.index(x) for c, x in zip(row, s))
print(colors[(total if n % 2 else -total) % 3])
