# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_x

from cplib.optimization import KnapsackItem, knapsack


def solve(blocks: list[tuple[int, int, int]]) -> int:
    # Top to bottom, each prefix ending at i must weigh at most w_i + s_i.
    # Swapping adjacent inverted deadlines preserves all prefix constraints.
    ordered = sorted(blocks, key=lambda block: block[0] + block[1])
    items = [KnapsackItem(w, v) for w, _, v in ordered]
    capacity = max(w + s for w, s, _ in ordered)
    answer = knapsack(items, capacity, limits=[s for _, s, _ in ordered])
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    n = int(input())
    blocks: list[tuple[int, int, int]] = []
    for _ in range(n):
        w, s, v = map(int, input().split())
        blocks.append((w, s, v))
    print(solve(blocks))
