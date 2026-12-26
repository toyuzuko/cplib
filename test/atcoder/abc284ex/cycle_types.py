# verification-helper: PROBLEM https://atcoder.jp/contests/abc284/tasks/abc284_h

from math import factorial, gcd

from cplib.mathematics import enumerate_cycle_types
from cplib.tools.fastio import FastIO

N, K, P = FastIO.read_ints(3)
# Count ways to use all K colors on c distinguishable cycles.
colors = [1] + [0] * K
onto = [0]
for c in range(1, N + 1):
    for k in range(min(c, K), 0, -1):
        colors[k] = k * (colors[k] + colors[k - 1]) % P
    colors[0] = 0
    onto.append(colors[K])

answer = 0
for cycles, count in enumerate_cycle_types(N):
    if len(cycles) < K:
        continue
    # Within a cycle, edge orbits are classified by circular distance.
    # Between cycles of lengths a and b there are gcd(a, b) orbits.
    orbits = 0
    for i, a in enumerate(cycles):
        orbits += a // 2
        for j in range(i):
            orbits += gcd(a, cycles[j])
    answer += count % P * onto[len(cycles)] % P * pow(2, orbits, P) % P
FastIO.writeln(str(answer * pow(factorial(N), -1, P) % P))
