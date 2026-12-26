# verification-helper: PROBLEM https://atcoder.jp/contests/abc213/tasks/abc213_h

from cplib.mathematics import SemiRelaxedConvolutionMod
from cplib.tools.fastio import FastIO

MOD = 998244353
N, M, T = FastIO.read_ints(3)
edges: list[tuple[int, int, SemiRelaxedConvolutionMod, SemiRelaxedConvolutionMod]] = []
for _ in range(M):
    a, b = FastIO.read_ints(2)
    ab = SemiRelaxedConvolutionMod(FastIO.read_ints(T))
    edges.append((a - 1, b - 1, ab, ab.new_stream()))

dp = [1] + [0] * (N - 1)
for _ in range(T):
    nxt = [0] * N
    # kernel[0] counts roads of length 1, so input dp[t] gives dp[t+1].
    for a, b, ab, ba in edges:
        nxt[b] += ab.append(dp[a])
        nxt[a] += ba.append(dp[b])
    dp = [x % MOD for x in nxt]
FastIO.writeln(str(dp[0]))
