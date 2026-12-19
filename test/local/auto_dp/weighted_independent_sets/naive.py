from config import MOD


def solve(inp: str) -> str:
    _, *values = map(int, inp.split())
    # Split the subsets according to whether they contain the last position.
    previous, total = 1, 1
    for x in values:
        previous, total = total, (total + x * previous) % MOD
    return f'{total}\n'
