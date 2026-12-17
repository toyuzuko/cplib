# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_house

from collections.abc import Iterator

from cplib.tools.auto_dp import auto_dp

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


def solve(h: int, graph: list[list[int]]) -> int:
    n = len(graph)
    matrix = one_floor(graph)

    def terms() -> Iterator[int]:
        counts = [1] + [0] * (n - 1)
        while True:
            yield counts[0]
            counts = [sum(a * b for a, b in zip(row, counts)) % MOD for row in matrix]

    # Matrix dimension bounds the recurrence order. Include both end floors.
    answer = auto_dp(terms(), mod=MOD, order_bound=n, max_n=h).evaluate(h)
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    h, r = map(int, input().split())
    print(solve(h, [list(map(int, input().split())) for _ in range(r)]))
