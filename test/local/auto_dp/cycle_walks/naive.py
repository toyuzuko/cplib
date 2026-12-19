from math import comb

from config import MOD


def solve(inp: str) -> str:
    n, steps, target = map(int, inp.split())
    total = 0
    for rests in range((steps + 1) // 2 + 1):
        moves = steps - rests
        # At most one rest fits in each gap before, between or after moves.
        gaps = comb(moves + 1, rests)
        for right in range(moves + 1):
            if (2 * right - moves) % n == target:
                total += gaps * comb(moves, right)
    return f'{total % MOD}\n'
