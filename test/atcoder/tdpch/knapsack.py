# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_knapsack

from cplib.optimization import KnapsackItem, knapsack


def solve(capacity: int, colors: int, items: list[tuple[int, int, int]]) -> int:
    answer = knapsack(
        [KnapsackItem(w, v) for w, v, _ in items],
        capacity,
        groups=[c for _, _, c in items],
        max_groups=colors,
    )
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    n, capacity, colors = map(int, input().split())
    items: list[tuple[int, int, int]] = []
    for _ in range(n):
        w, v, color = map(int, input().split())
        items.append((w, v, color))
    print(solve(capacity, colors, items))
