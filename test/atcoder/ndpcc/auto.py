# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_c

from collections.abc import Iterator
from string import ascii_lowercase

from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp


def fit(n: int, a: str, b: str, c: str) -> DPSearchResult:
    # Track the longest matched prefix of each forbidden subsequence.
    # Equal targets from different letters count as separate transitions.
    def moves(state: tuple[int, int, int]) -> Iterator[tuple[int, int, int]]:
        i, j, k = state
        for ch in ascii_lowercase:
            x = i + (a[i] == ch)
            y = j + (b[j] == ch)
            z = k + (c[k] == ch)
            if x < len(a) and y < len(b) and z < len(c):
                yield x, y, z

    return auto_dp(
        moves,
        kind='states',
        initial=(0, 0, 0),
        max_n=n,
        mod=998244353,
        options=DPSearchOptions(max_terms=n + 1),
    )


if __name__ == '__main__':
    n = int(input())
    a, b, c = input().split()
    print(fit(n, a, b, c).evaluate(n))
