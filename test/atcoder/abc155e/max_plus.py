# verification-helper: PROBLEM https://atcoder.jp/contests/abc155/tasks/abc155_e

from cplib.mathematics import find_max_plus_automaton

# Try every payment below twice the next power of ten on short inputs.
# For a d-digit price, payment and change differ by less than 10**d.
# Clearing the high digits of the change leaves at most a leading 1
# in the payment and cannot increase the total digit sum.
coins = [sum(map(int, str(x))) for x in range(2000)]


def naive(word: str) -> int:
    n = int(word or '0')
    return -min(coins[x] + coins[x - n] for x in range(n, 2 * 10 ** len(word)))


machine = find_max_plus_automaton(naive, '0123456789', 3)
# For a prefix worth p, the two scores u,v encode the negative costs
# for p and p+1 as max(u, v-5) and max(u-1, v-4), respectively.
assert machine is not None and machine.dimension == 2
answer = machine.evaluate(input())
assert answer is not None
print(-answer)
