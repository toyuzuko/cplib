# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_d

from cplib.optimization import KnapsackItem, knapsack


def solve(capacity: int, items: list[tuple[int, int]]) -> int:
    answer = knapsack([KnapsackItem(w, v) for w, v in items], capacity)
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    n, capacity = map(int, input().split())
    items: list[tuple[int, int]] = []
    for _ in range(n):
        w, v = map(int, input().split())
        items.append((w, v))
    print(solve(capacity, items))
