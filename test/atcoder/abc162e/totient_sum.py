# verification-helper: PROBLEM https://atcoder.jp/contests/abc162/tasks/abc162_e

from cplib.mathematics import Summatory, generate_quotient

mod = 10**9+7
n, k = map(int, input().split())
sums = Summatory(k)
# gcd(A) = sum(phi(d) for d dividing every entry of A).
answer = 0
for q, l, r in generate_quotient(k):
    answer += (sums.totient(r-1) - sums.totient(l-1))*pow(q, n, mod)
print(answer % mod)
