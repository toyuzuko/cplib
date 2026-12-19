# verification-helper: PROBLEM https://onlinejudge.u-aizu.ac.jp/courses/lesson/1/ALDS1/14/ALDS1_14_B

from cplib.string import KMPAutomaton
from cplib.tools.fastio import FastIO


text = FastIO.read()
pattern = FastIO.read()
ac = KMPAutomaton(pattern)
state = 0
for end, c in enumerate(text, 1):
    state = ac.transition(state, c)
    if state == len(pattern):
        FastIO.writeln(str(end - state))
