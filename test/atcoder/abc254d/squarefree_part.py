# verification-helper: PROBLEM https://atcoder.jp/contests/abc254/tasks/abc254_d

from collections import Counter

from cplib.mathematics import PrimeFactor, squarefree_part

n = int(input())
PrimeFactor.set_max_value(n)
# i*j is square exactly when the two square-free parts agree.
counts = Counter(squarefree_part(i) for i in range(1, n+1))
print(sum(c*c for c in counts.values()))
