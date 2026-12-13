# verification-helper: PROBLEM https://atcoder.jp/contests/abc196/tasks/abc196_f

from cplib.string import hamming_distances


s = input()
t = input()
print(min(hamming_distances(s, t)))
