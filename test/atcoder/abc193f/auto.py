# verification-helper: PROBLEM https://atcoder.jp/contests/abc193/tasks/abc193_f

from collections.abc import Callable

from cplib.tools.auto_qubo import auto_qubo


def score(x: int, y: int) -> int:
    return int(x != y)


n = int(input())
fixed: dict[int, int] = {}
edges: list[tuple[int, int, Callable[[int, int], int]]] = []
for i in range(n):
    for j, color in enumerate(input()):
        v = i * n + j
        if color != '?':
            fixed[v] = int(color == 'B')
        if i:
            edges.append((v - n, v, score))
        if j:
            edges.append((v - 1, v, score))

result = auto_qubo(n * n, fixed=fixed, pairwise=edges)
assert result.value is not None, result.report()
print(result.value)
