from config import MOD


def solve(inp: str) -> str:
    n = int(inp)
    if n % 2:
        return '0\n'
    # Split at the first vertical cut crossed by no domino.
    # There are 3 indivisible blocks of width 2 and 2 of each larger even width.
    ways = [1]
    for _ in range(n // 2):
        ways.append((3 * ways[-1] + 2 * sum(ways[:-1])) % MOD)
    return f'{ways[-1]}\n'
