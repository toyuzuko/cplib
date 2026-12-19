# verification-helper: PROBLEM https://atcoder.jp/contests/abc200/tasks/abc200_f

from itertools import product

from cplib.mathematics import find_weighted_automaton


def naive(word: str) -> int:
    # A flip removes at most two changes. Flip between two consecutive
    # changes, then a prefix if one change remains.
    total = 0
    for bits in product(*('01' if c == '?' else c for c in word)):
        changes = sum(x != y for x, y in zip(bits, bits[1:]))
        total += (changes + 1) // 2
    return total


# Count completions by last bit and parity of changes. Adding a change
# increases the cost exactly when the old parity is even. Together with
# the empty-word indicator and the total cost this gives six coordinates.
# Length 5 only gives rank 5. Length 7 reaches the proven upper bound.
machine = find_weighted_automaton(naive, '01?', 7, mod=10**9 + 7)
assert machine is not None and machine.dimension == 6
s = input()
k = int(input())
print(machine.evaluate_repeated(s, k))
