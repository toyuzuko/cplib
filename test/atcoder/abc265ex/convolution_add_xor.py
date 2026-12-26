# verification-helper: PROBLEM https://atcoder.jp/contests/abc265/tasks/abc265_h

from cplib.mathematics import ConvolutionMod
from cplib.tools.fastio import FastIO

MOD = 998244353
H, W = FastIO.read_ints(2)
offset = W - 2
width = 1 << offset.bit_length()
row = [[0] * width for _ in range(2 * offset + 1)]
for first in range(W):
    for second in range(W):
        if first > second:
            row[offset][first - second - 1] += 1
        elif first < second:
            row[offset + first - (W - 1 - second)][0] += 1

# The sign of the score is symmetric. At score zero the first player
# wins exactly when the XOR of the gaps is nonzero.
ties = ConvolutionMod.power_add_xor_coefficient(row, H, offset * H)
total = pow(W * (W - 1), H, MOD)
answer = (total + sum(ties) - 2 * ties[0]) * pow(2, -1, MOD) % MOD
FastIO.writeln(str(answer))
