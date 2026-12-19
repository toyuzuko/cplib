# verification-helper: PROBLEM https://atcoder.jp/contests/abc305/tasks/abc305_g

from cplib.string import count_avoiding


n, m = map(int, input().split())
patterns = [input() for _ in range(m)]
print(count_avoiding(n, patterns, 'ab', power=True))
