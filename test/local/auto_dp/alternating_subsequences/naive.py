from itertools import combinations

from config import MOD


def solve(inp: str) -> str:
    word = inp.strip()
    total = 0
    for length in range(1, len(word) + 1):
        for chosen in combinations(word, length):
            sub = ''.join(chosen)
            if 'AA' not in sub and 'BB' not in sub:
                total += 1
    return f'{total % MOD}\n'
