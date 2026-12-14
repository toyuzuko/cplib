# verification-helper: PROBLEM https://atcoder.jp/contests/abc358/tasks/abc358_g

from collections.abc import Iterator

from cplib.mathematics import find_affine_cycle


def scores(a: list[int], w: int, start: int) -> Iterator[list[int]]:
    # A finite penalty keeps the entire transition translation invariant.
    # Even K rewards cannot make a path from a wrong start competitive.
    size = len(a)
    dp = [-10**18] * size
    dp[start] = 0
    while True:
        yield dp
        nxt = [0] * size
        for i in range(size):
            best = dp[i]
            if i >= w:
                best = max(best, dp[i - w])
            if i + w < size:
                best = max(best, dp[i + w])
            if i % w:
                best = max(best, dp[i - 1])
            if (i + 1) % w:
                best = max(best, dp[i + 1])
            nxt[i] = best + a[i]
        dp = nxt


def max_score(a: list[int], w: int, start: int, k: int) -> int:
    # Check consecutive states only, keeping memory linear. If every cell
    # gains the same amount in one turn, it keeps doing so forever.
    steps = min(k, len(a) - 1)
    states = scores(a, w, start)
    dp = next(states)
    for turn in range(steps):
        pair = (dp, next(states))
        cycle = find_affine_cycle(pair)
        if cycle is not None:
            index, gain = cycle.reduce(k - turn)
            return max(pair[index]) + gain
        dp = pair[1]

    # An optimal walk can take a simple path to its highest-reward cell
    # and stay there: replacing loops and the suffix by stays cannot hurt.
    # Thus after H*W-1 moves only stays are needed.
    return max(value + (k - steps) * reward for value, reward in zip(dp, a))


h, w, k = map(int, input().split())
r, c = map(int, input().split())
a = [x for _ in range(h) for x in map(int, input().split())]
print(max_score(a, w, (r - 1) * w + c - 1, k))
