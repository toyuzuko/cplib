# verification-helper: PROBLEM https://atcoder.jp/contests/abc412/tasks/abc412_e

from cplib.mathematics import enumerate_prime_powers

l, r = map(int, input().split())
# lcm(1,...,n) changes precisely at prime powers.
print(1 + len(enumerate_prime_powers(l + 1, r + 1)))
