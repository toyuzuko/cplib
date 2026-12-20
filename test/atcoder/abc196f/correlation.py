# verification-helper: PROBLEM https://atcoder.jp/contests/abc196/tasks/abc196_f

from cplib.mathematics import cross_correlation


s = input()
t = input()
scores = cross_correlation(s, t, score=lambda x, y: int(x != y))
print(min(scores))
