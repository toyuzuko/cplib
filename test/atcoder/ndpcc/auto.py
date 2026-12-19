# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_c

from collections.abc import Iterator
from string import ascii_lowercase

from cplib.tools.auto_dp import DPSearchOptions, auto_dp


def naive(state: tuple[int, int, int]) -> Iterator[tuple[int, int, int]]:
    # Track the longest matched prefix of each forbidden subsequence.
    # Equal targets from different letters count as separate transitions.
    i, j, k = state
    for ch in ascii_lowercase:
        x = i + (a[i] == ch)
        y = j + (b[j] == ch)
        z = k + (c[k] == ch)
        if x < len(a) and y < len(b) and z < len(c):
            yield x, y, z


n = int(input())
a, b, c = input().split()

result = auto_dp(
    naive,
    kind='states',
    initial=(0, 0, 0),
    max_n=n,
    mod=998244353,
    options=DPSearchOptions(max_terms=n + 1),
)
print(result.evaluate(n))
