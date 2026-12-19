# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_eel

from cplib.mathematics import TreeAutomaton
from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp
from cplib.tools.fastio import FastIO

MOD = 10**9 + 7


def naive(edges: list[tuple[int, int]], labels: str) -> int:
    # Count edge sets of maximum degree two. Endpoints require a '+'.
    ans = 0
    for mask in range(1 << len(edges)):
        degree = [0] * len(labels)
        for i, (u, v) in enumerate(edges):
            if mask >> i & 1:
                degree[u] += 1
                degree[v] += 1
        ans += all(d <= 2 and (d != 1 or c == '+') for d, c in zip(degree, labels))
    return ans


def solve(result: DPSearchResult, n: int, k: int, edges: list[tuple[int, int]]) -> int:
    m = result.automaton
    assert isinstance(m, TreeAutomaton), result.report()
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

    # Substitute leaf('-') + x * (leaf('+') - leaf('-')). By multilinearity
    # each endpoint contributes one x. A nonempty path has two endpoints.
    a, b = m.leaves['-'], m.leaves['+']
    leaf = [a, tuple((y - x) % MOD for x, y in zip(a, b))]
    dp = [leaf] * n
    for v in reversed(order[1:]):
        u = parent[v]
        left, right = dp[u], dp[v]
        size = min(2 * k + 1, len(left) + len(right) - 1)
        out = [[0] * 3 for _ in range(size)]
        for i, row in enumerate(left):
            for j in range(min(len(right), size - i)):
                values = m.combine(row, right[j])
                for t in range(3):
                    out[i + j][t] += values[t]
        dp[u] = [tuple(x % MOD for x in row) for row in out]
    return m.output(dp[0][2 * k])


n, k = FastIO.read_ints(2)
edges = [(FastIO.read_int() - 1, FastIO.read_int() - 1) for _ in range(n - 1)]

if 2 * k > n:
    FastIO.writeln('0')
else:
    # A root can be queried with 0, 1 or 2 extra incident edges.
    # Attaching a child either adds no edge or uses one at both roots.
    result = auto_dp(
        naive,
        '-+',
        tree_format='edges',
        mod=MOD,
        dimension_bound=3,
        options=DPSearchOptions(max_cases=22000),
    )
    FastIO.writeln(str(solve(result, n, k, edges)))
