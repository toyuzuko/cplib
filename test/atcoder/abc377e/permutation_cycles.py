# verification-helper: PROBLEM https://atcoder.jp/contests/abc377/tasks/abc377_e

from cplib.sequence import permutation_cycles
from cplib.tools.fastio import FastIO


n, k = FastIO.read_ints(2)
p = [x - 1 for x in FastIO.read_ints(n)]
answer = [0] * n
for cycle in permutation_cycles(p):
    # Repeated squaring raises p to 2**k. Only its residue is needed.
    size = len(cycle)
    shift = pow(2, k, size)
    for i, v in enumerate(cycle):
        answer[v] = cycle[(i + shift) % size] + 1
FastIO.writeln(' '.join(map(str, answer)))
