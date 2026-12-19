# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_b

from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp


def naive(s: str) -> list[int]:
    # 0 skips a stone, 1 lands. Expose the age of the last landing
    # as a one-hot output. Invalid histories have the all-zero output.
    ages = [0] * k
    if '0' * k not in s:
        ages[len(s) - 1 - s.rfind('1')] = 1
    return ages


def solve(result: DPSearchResult, h: list[int], k: int) -> int:
    # The prefix of i skips represents age i. Read transitions from the
    # output for each possible next action, independently of the learned basis.
    edges: list[tuple[int, int, bool]] = []
    for i in range(k):
        for c in '01':
            row = result.evaluate('0' * i + c)
            assert isinstance(row, list) and sum(row) <= 1
            if 1 in row:
                edges.append((i, row.index(1), c == '1'))

    inf = 10**18
    dp = [0] + [inf] * (k - 1)
    for pos in range(1, len(h)):
        nxt = [inf] * k
        for i, j, land in edges:
            if dp[i] != inf:
                value = dp[i] + (abs(h[pos] - h[pos - 1 - i]) if land else 0)
                if value < nxt[j]:
                    nxt[j] = value
        dp = nxt
    return dp[0]


n, k = map(int, input().split())
h = list(map(int, input().split()))

result = auto_dp(
    naive,
    '01',
    output='vector',
    dimension_bound=k,
    options=DPSearchOptions(max_length=2 * k + 1),
)
assert result.status == 'PROVEN', result.report()
print(solve(result, h, k))
