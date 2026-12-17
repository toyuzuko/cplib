# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_r

from cplib.tools.auto_dp import auto_dp


def solve(graph: list[list[int]], k: int) -> int:
    # One extra step chooses the initial vertex. The last vertex is free.
    n = len(graph)
    edges = [[v for v, flag in enumerate(row) if flag] for row in graph]
    edges.append(list(range(n)))
    result = auto_dp(edges.__getitem__, kind='states', initial=n, mod=10**9 + 7)
    answer = result.evaluate(k + 1)
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    n, k = map(int, input().split())
    print(solve([list(map(int, input().split())) for _ in range(n)], k))
