# verification-helper: PROBLEM https://atcoder.jp/contests/agc027/tasks/agc027_e

from cplib.mathematics import find_weighted_automaton


def naive(word: str) -> int:
    if not word:
        return 0
    seen = {word}
    stack = [word]
    while stack:
        s = stack.pop()
        for i in range(len(s) - 1):
            if s[i] == s[i + 1]:
                t = s[:i] + ('b' if s[i] == 'a' else 'a') + s[i + 2 :]
                if t not in seen:
                    seen.add(t)
                    stack.append(t)
    return len(seen)


# Empirical reconstruction. Checking all words through length 8 and
# reaching rank 12 does not by itself prove the dimension upper bound.
machine = find_weighted_automaton(naive, 'ab', 8, mod=10**9 + 7)
assert machine is not None and machine.dimension == 12
print(machine.evaluate(input()))
