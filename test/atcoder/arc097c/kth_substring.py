# verification-helper: PROBLEM https://atcoder.jp/contests/arc097/tasks/arc097_a

from cplib.string import SuffixArray


sa = SuffixArray(input())
k = int(input())
print(sa.kth_substring(k - 1))
