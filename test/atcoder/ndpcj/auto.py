# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_j

from itertools import product

from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp

MOD = 998244353


def naive(word: str) -> list[int]:
    # One completed run per item. Its length encodes the two contributions
    # of setting one binary digit of the corresponding variable.
    weights = [len(run) for run in word.split('|')[:-1]]
    counts = [0] * (sum(weights) + 1)
    for choice in product(*[(0, w) for w in weights]):
        counts[sum(choice)] += 1
    return counts


def fit() -> DPSearchResult:
    return auto_dp(
        naive, '.|', kind='fps', mod=MOD, options=DPSearchOptions(max_degree=1, max_length=6)
    )


def solve(a: list[int], s: int, t: int) -> int:
    # Encode (count, total) as count * stride + total. Adding one
    # column to a carry cannot overflow the low part.
    stride = 2 * (sum(a) + 1)
    word = ''.join('.' * (stride + x) + '|' for x in a)
    counts = fit().evaluate(word)
    assert isinstance(counts, list)

    def parity(i: int) -> int:
        return 2 * (i // stride % 2) + i % 2

    columns: list[list[tuple[int, int]]] = [[] for _ in range(4)]
    for i, count in enumerate(counts):
        if count:
            columns[parity(i)].append((i, count))

    dp = [1]
    while s or t:
        target = 2 * (s & 1) + (t & 1)
        remove = (s & 1) * stride + (t & 1)
        nxt = [0] * len(counts)
        for i, value in enumerate(dp):
            if value:
                for j, count in columns[parity(i) ^ target]:
                    nxt[(i + j - remove) // 2] += value * count
        dp = [x % MOD for x in nxt]
        s >>= 1
        t >>= 1
    return dp[0]


if __name__ == '__main__':
    n, s, t = map(int, input().split())
    print(solve(list(map(int, input().split())), s, t))
