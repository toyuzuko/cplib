# verification-helper: PROBLEM https://atcoder.jp/contests/abc227/tasks/abc227_g

from cplib.mathematics import binomial_factorization

n, k = map(int, input().split())
answer = 1
for exponent in binomial_factorization(n, k).values():
    answer = answer*(exponent+1) % 998244353
print(answer)
