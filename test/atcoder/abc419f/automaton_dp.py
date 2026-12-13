# verification-helper: PROBLEM https://atcoder.jp/contests/abc419/tasks/abc419_f

from cplib.string import AhoCorasick, AutomatonDP


n, length = map(int, input().split())
ac = AhoCorasick()
for _ in range(n):
    ac.insert(input())
ac.build()

# Record every pattern ending at the state, including suffix matches.
hits = [sum(1 << j for j in ac.match_ids(v)) for v in range(len(ac.trie))]
print(AutomatonDP(ac.trie).count_covering(length, hits, n))
