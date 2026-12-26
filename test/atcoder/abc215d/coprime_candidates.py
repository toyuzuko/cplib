# verification-helper: PROBLEM https://atcoder.jp/contests/abc215/tasks/abc215_d

from cplib.mathematics import PrimeFactor, coprime_candidates

n, m = map(int, input().split())
a = list(map(int, input().split()))
PrimeFactor.set_max_value(max(a))
ans = coprime_candidates(a, m)
print(len(ans))
print(*ans, sep="\n")
