from itertools import combinations_with_replacement


def solve(inp: str) -> str:
    n, *loads = map(int, inp.split())
    ans = min(sum((x + plan.count(i))**2 for i, x in enumerate(loads))
              for plan in combinations_with_replacement(range(n), n))
    return f'{ans}\n'
