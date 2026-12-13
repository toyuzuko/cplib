# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_lexicographical

from cplib.string import SubsequenceAutomaton


ac = SubsequenceAutomaton(input())
k = int(input())
print(ac.kth_subsequence(k - 1) if ac.count_distinct_subsequences(k) >= k else 'Eel')
