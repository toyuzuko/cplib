# verification-helper: PROBLEM https://atcoder.jp/contests/abc138/tasks/abc138_e

from cplib.string import SubsequenceAutomaton


s = input()
t = input()
ac = SubsequenceAutomaton(s)
offset = state = 0
for c in t:
    state = ac.transition(state, c)
    if state == -1:
        offset += len(s)
        state = ac.transition(0, c)
        if state == -1:
            break
print(offset + state if state >= 0 else -1)
