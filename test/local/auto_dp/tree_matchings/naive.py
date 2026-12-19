from functools import cache

from config import MOD


def solve(inp: str) -> str:
    lines = iter(inp.splitlines())
    n = int(next(lines))
    neighbors = [0] * n
    for line in lines:
        a, b = map(int, line.split())
        neighbors[a - 1] |= 1 << (b - 1)
        neighbors[b - 1] |= 1 << (a - 1)

    @cache
    def count(remaining: int) -> int:
        if not remaining:
            return 1
        # Leave vertex v unmatched or choose one of its neighbors.
        v = remaining.bit_length() - 1
        rest = remaining ^ (1 << v)
        total = count(rest)
        choices = rest & neighbors[v]
        while choices:
            bit = choices & -choices
            total += count(rest ^ bit)
            choices ^= bit
        return total % MOD

    return f'{count((1 << n) - 1)}\n'
