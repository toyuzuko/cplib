# verification-helper: PROBLEM https://atcoder.jp/contests/abc353/tasks/abc353_e

from cplib.string import Trie
from cplib.tools.fastio import FastIO


trie = Trie()
answer = 0
for _ in range(FastIO.read_int()):
    word = FastIO.read()
    answer += trie.lcp_sum(word)
    trie.insert(word)
FastIO.writeln(str(answer))
