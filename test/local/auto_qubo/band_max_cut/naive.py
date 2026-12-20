from itertools import product


def solve(inp: str) -> str:
    n, *weights = map(int, inp.split())
    edges = [(i, i+d, weights[3*i+d-1]) for i in range(n) for d in range(1, 4) if i+d < n]
    ans = max(sum(w for i, j, w in edges if bits[i] != bits[j]) for bits in product(range(2), repeat=n))
    return f'{ans}\n'
