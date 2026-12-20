from itertools import combinations


def solve(inp: str) -> str:
    n, *a = map(int, inp.split())
    ans = sum((y - x) ** 2 for x, y in combinations(a, 2) if x < y)
    return f'{ans}\n'
