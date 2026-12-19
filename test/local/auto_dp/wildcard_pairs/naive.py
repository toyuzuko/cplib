from itertools import product

from config import MOD


def solve(inp: str) -> str:
    choices = ['01' if c == '?' else c for c in inp.strip()]
    total = squares = 0
    for bits in product(*choices):
        # A run of k ones contributes k - 1 overlapping pairs.
        runs = ''.join(bits).split('0')
        score = sum(len(run) - 1 for run in runs if run)
        total += score
        squares += score * score
    return f'{total % MOD} {squares % MOD}\n'
