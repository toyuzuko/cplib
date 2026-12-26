# verification-helper: PROBLEM https://atcoder.jp/contests/abc342/tasks/abc342_d

from collections import Counter

from cplib.mathematics import PrimeFactor, squarefree_part

n = int(input())
a = list(map(int, input().split()))
PrimeFactor.set_max_value(max(a))
zeros = a.count(0)
counts = Counter(squarefree_part(x) for x in a if x)
# Every pair containing a zero works, including pairs of two zeros.
print(zeros*(2*n-zeros-1)//2 + sum(c*(c-1)//2 for c in counts.values()))
