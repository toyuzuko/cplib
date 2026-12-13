# verification-helper: PROBLEM https://atcoder.jp/contests/abc257/tasks/abc257_g

from cplib.string import prefix_match_lengths


s = input()
t = input()
matches = prefix_match_lengths(t, s)
# Truncating a valid decomposition never increases its part count.
# Thus the longest possible last part leaves an optimal shorter prefix.
end = len(t)
parts = 0
while end and matches[end - 1]:
    end -= matches[end - 1]
    parts += 1
print(-1 if end else parts)
