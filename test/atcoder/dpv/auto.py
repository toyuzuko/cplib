# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_v

import sys

from cplib.mathematics import TreeAutomaton
from cplib.tools.auto_dp import DPSearchOptions, auto_dp


def naive(edges: list[tuple[int, int]], labels: str) -> int:
    # An induced nonempty forest is connected iff it has |V|-1 edges.
    required = sum(1 << i for i, c in enumerate(labels) if c == '+')
    return sum(
        sum(mask >> u & mask >> v & 1 for u, v in edges) == mask.bit_count() - 1
        for mask in range(1, 1 << len(labels))
        if mask & required == required
    )


def solve(n: int, mod: int, edges: list[tuple[int, int]]) -> list[int]:
    # Three states: empty, connected through the root, connected below it.
    # The basis trees '.', '+', '..*' have vectors (1,1,0), (0,1,0),
    # (1,2,1), determinant 1. Thus their coordinates are integral.
    prime = 10**9 + 7
    r = auto_dp(
        naive,
        '.+',
        tree_format='edges',
        mod=prime,
        dimension_bound=3,
        options=DPSearchOptions(max_cases=22000),
    )
    m = r.automaton
    assert isinstance(m, TreeAutomaton), r.report()
    assert m.final == (1, 1, 3)
    # Each basis product contains <= 4 vertices, so the signed lift is
    # unambiguous and can be evaluated even modulo a composite number.
    terms = [
        (i, j, k, x if x <= prime // 2 else x - prime)
        for i, row in enumerate(m.tensors['*'])
        for j, col in enumerate(row)
        for k, x in enumerate(col)
        if x
    ]
    graph: list[list[int]] = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)
    parent = [-1] * n
    order = [0]
    for u in order:
        for v in graph[u]:
            if v != parent[u]:
                parent[v] = u
                order.append(v)

    dp = [m.leaves['.']] * n
    saved = [m.leaves['.']] * n
    for v in reversed(order[1:]):
        u = parent[v]
        saved[v] = dp[u]
        out = [0] * 3
        for i, j, k, x in terms:
            out[k] += x * dp[u][i] * dp[v][j]
        dp[u] = tuple(t % mod for t in out)

    # Push the final linear functional backwards through each contraction.
    # Its value on leaf '+' now counts sets containing that vertex.
    context = [m.final] * n
    for v in order[1:]:
        u = parent[v]
        left, right = [0] * 3, [0] * 3
        for i, j, k, x in terms:
            factor = x * context[u][k]
            left[i] += factor * dp[v][j]
            right[j] += factor * saved[v][i]
        context[u] = tuple(t % mod for t in left)
        context[v] = tuple(t % mod for t in right)
    return [sum(x * y for x, y in zip(row, m.leaves['+'])) % mod for row in context]


if __name__ == '__main__':
    n, mod = map(int, input().split())
    edges: list[tuple[int, int]] = []
    for line in sys.stdin:
        u, v = map(int, line.split())
        edges.append((u - 1, v - 1))
    print(*solve(n, mod, edges), sep='\n')
