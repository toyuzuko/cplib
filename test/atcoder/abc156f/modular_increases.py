# verification-helper: PROBLEM https://atcoder.jp/contests/abc156/tasks/abc156_f

from cplib.mathematics import count_mod_increases

k, q = map(int, input().split())
steps = list(map(int, input().split()))
for _ in range(q):
    n, x, m = map(int, input().split())
    print(count_mod_increases(n, m, x, steps))
