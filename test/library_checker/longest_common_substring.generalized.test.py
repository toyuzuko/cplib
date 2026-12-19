# verification-helper: PROBLEM https://judge.yosupo.jp/problem/longest_common_substring

from cplib.string import GeneralizedSuffixArray


s = input()
t = input()
word = GeneralizedSuffixArray([s, t]).longest_common_substring()
i, j = s.find(word), t.find(word)
print(i, i + len(word), j, j + len(word))
