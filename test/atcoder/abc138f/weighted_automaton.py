# verification-helper: PROBLEM https://atcoder.jp/contests/abc138/tasks/abc138_f

from itertools import product

from cplib.mathematics import find_weighted_automaton


def naive(word: tuple[tuple[int, int], ...]) -> int:
    # Read paired bits of L and R. Extend the domain by counting only x > 0.
    left = right = 0
    for lo, hi in word:
        left = 2 * left + lo
        right = 2 * right + hi
    return sum(
        y % x == (y ^ x) for x in range(max(1, left), right + 1) for y in range(x, right + 1)
    )


# The highest set bits must agree (otherwise XOR >= x). Then y % x = y-x,
# so every set bit of x must occur in y. Once started, two tight flags give
# four states. Before the first shared 1, only the upper flag can be loose.
# The observed rank reaches this upper bound, certifying the fit.
machine = find_weighted_automaton(naive, product(range(2), range(2)), 5, mod=10**9 + 7)
assert machine is not None and machine.dimension == 6
l, r = map(int, input().split())
word = ((l >> i & 1, r >> i & 1) for i in reversed(range(r.bit_length())))
print(machine.evaluate(word))
