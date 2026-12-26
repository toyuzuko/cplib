# verification-helper: PROBLEM https://atcoder.jp/contests/abc278/tasks/abc278_h

from cplib.mathematics import ConvolutionMod, QFactorialMod, enumerate_stirling_number_first
from cplib.tools.fastio import FastIO

MOD = 998244353
N, B = FastIO.read_ints(2)
cards = pow(2, B, MOD)
table = QFactorialMod(N, 2, MOD)
inverse = [table.factorial_inv(i) for i in range(N + 1)]

# A new independent vector must avoid both the old span and its translate by 1.
basis = [1]
power = 1
ways = 1
for r in range(1, min(N, B - 1) + 1):
    power = 2 * power % MOD
    ways = ways * (cards - power) % MOD
    basis.append(ways * inverse[r] % MOD)

# bad[s] counts length-s sequences with repetition whose span excludes 1.
product = ConvolutionMod.convolution(basis, inverse)
bad = [product[s] * table.factorial(s) % MOD for s in range(N + 1)]
# Apply the signed Stirling transform to the first N-1 draws. In each
# term all previously used cards are bad choices for the final draw.
stirling = enumerate_stirling_number_first(N - 1, None)
answer = 0
for i, s in enumerate(stirling):
    answer += s * ((cards * bad[i] - bad[i + 1]) % MOD) % MOD
FastIO.writeln(str(answer % MOD))
