# verification-helper: PROBLEM https://atcoder.jp/contests/abc343/tasks/abc343_g

from cplib.string import shortest_common_superstring


words = [input() for _ in range(int(input()))]
print(len(shortest_common_superstring(words)))
