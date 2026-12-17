# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_p

import sys

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(edges: list[tuple[int, int]]) -> int:
    n = len(edges) + 1
    return sum(all(not (mask >> u & mask >> v & 1) for u, v in edges) for mask in range(1 << n))


def fit() -> DPSearchResult:
    # Counts conditioned on the root color combine bilinearly when
    # attaching a child. The two colors give the dimension bound.
    return auto_dp(naive, tree_format='edges', mod=10**9 + 7, dimension_bound=2)


if __name__ == '__main__':
    n = int(input())
    edges: list[tuple[int, int]] = []
    for _ in range(n - 1):
        x, y = map(int, sys.stdin.readline().split())
        edges.append((x - 1, y - 1))
    print(fit().evaluate(edges))
