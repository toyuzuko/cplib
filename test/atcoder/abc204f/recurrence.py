# verification-helper: PROBLEM https://atcoder.jp/contests/abc204/tasks/abc204_f

from collections.abc import Iterator

from cplib.mathematics import extrapolate_linear_recurrence


def tilings(height: int) -> Iterator[int]:
    # Scan down each column. The low bit describes the current cell.
    states = 1 << height
    dp = [1] + [0] * (states - 1)
    while True:
        yield dp[0]
        for row in range(height):
            nxt = [0] * states
            for mask, ways in enumerate(dp):
                rest = mask >> 1
                nxt[rest] += ways  # already occupied or use a square
                if not mask & 1:
                    nxt[rest | (states >> 1)] += ways  # horizontal
                    if row + 1 < height and not mask & 2:
                        nxt[rest | 1] += ways  # vertical
            dp = [x % 998244353 for x in nxt]


h, w = map(int, input().split())
# One whole column is a fixed linear map on 2**h boundary masks.
print(extrapolate_linear_recurrence(tilings(h), w, order_bound=1 << h))
