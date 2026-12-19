# verification-helper: PROBLEM https://atcoder.jp/contests/abc305/tasks/abc305_g

from collections.abc import Iterator

from cplib.mathematics import extrapolate_linear_recurrence


def counts(patterns: tuple[str, ...], length: int) -> Iterator[int]:
    dp = {'': 1}
    while True:
        yield sum(dp.values()) % 998244353
        nxt: dict[str, int] = {}
        for suffix, ways in dp.items():
            for c in 'ab':
                word = suffix + c
                if not word.endswith(patterns):
                    key = word[1:] if len(word) == length else word
                    nxt[key] = (nxt.get(key, 0) + ways) % 998244353
        dp = nxt


n, m = map(int, input().split())
banned = tuple(input() for _ in range(m))
length = max(map(len, banned))
# All binary suffixes of length 0 through length-1, including the initial transient.
print(extrapolate_linear_recurrence(counts(banned, length), n, order_bound=(1 << length) - 1))
