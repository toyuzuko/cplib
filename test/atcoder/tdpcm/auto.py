# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_house

from collections.abc import Iterator

from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO

MOD = 10**9 + 7


def one_floor(graph: list[list[int]]) -> list[list[int]]:
    n = len(graph)
    adj = [sum(x << j for j, x in enumerate(row)) for row in graph]
    matrix = [[0] * n for _ in range(n)]
    for start in range(n - 1):
        # Count simple paths by the visited rooms and the current room.
        # The first room is fixed and omitted from the mask. Reverse
        # paths have the same counts, so only save endpoints > start.
        row = matrix[start]
        dp = [0] * ((1 << n) * n)
        dp[start] = 1
        for mask in range(1 << n):
            if mask >> start & 1:
                continue
            ends = mask or (1 << start)
            while ends:
                bit = ends & -ends
                ends ^= bit
                u = bit.bit_length() - 1
                ways = dp[mask * n + u] % MOD
                if not ways:
                    continue
                if u > start:
                    row[u] += ways
                choices = adj[u] & ~(mask | (1 << start))
                while choices:
                    b = choices & -choices
                    choices ^= b
                    dp[(mask | b) * n + b.bit_length() - 1] += ways
        for v in range(start + 1, n):
            matrix[v][start] = row[v] = row[v] % MOD
    for i in range(n):
        matrix[i][i] = 1
    return matrix


def naive(matrix: list[list[int]]) -> Iterator[int]:
    counts = [1] + [0] * (len(matrix) - 1)
    while True:
        yield counts[0]
        counts = [sum(a * b for a, b in zip(row, counts)) % MOD for row in matrix]


h, r = FastIO.read_ints(2)
graph = [FastIO.read_ints(r) for _ in range(r)]
matrix = one_floor(graph)

# Matrix dimension bounds the recurrence order. Include both end floors.
result = auto_dp(naive(matrix), mod=MOD, order_bound=r, max_n=h)
FastIO.writeln(str(result.evaluate(h)))
