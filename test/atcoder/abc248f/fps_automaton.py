# verification-helper: PROBLEM https://atcoder.jp/contests/abc248/tasks/abc248_f

from itertools import combinations

from cplib.mathematics import find_fps_automaton


def naive(word: str) -> list[int]:
    # Each letter extends a ladder of width one by one column.
    n = len(word) + 1
    edges = [(i, i + 1) for i in range(0, 2 * n, 2)] + [(i, i + 2) for i in range(2 * n - 2)]
    counts = [0] * n
    for k in range(n):
        for removed in combinations(range(len(edges)), k):
            seen = 1
            while True:
                prev = seen
                for j, (u, v) in enumerate(edges):
                    if j not in removed and seen & ((1 << u) | (1 << v)):
                        seen |= (1 << u) | (1 << v)
                if seen == prev:
                    break
            counts[k] += seen == (1 << (2 * n)) - 1
    return counts


n, p = map(int, input().split())
machine = find_fps_automaton(naive, 'a', 3, max_degree=2, mod=p)
# Connected vs. separated endpoints give a 2-state matrix with trace
# 1+4x and determinant x+x². The recovered companion matrix therefore
# needs degree two even though each letter adds just one column.
assert machine is not None and machine.dimension == 2
ans = machine.evaluate_repeated('a', n - 1, precision=n)
print(*(ans + [0] * (n - len(ans)))[1:])
