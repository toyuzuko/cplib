# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_concatenation

from collections.abc import Iterator

from cplib.tools.auto_dp import DPSearchOptions, auto_dp
from cplib.tools.fastio import FastIO


def naive(state: tuple[int, int]) -> Iterator[tuple[int, int]]:
    # Bit i of cuts means the prefix ending i positions ago is valid.
    # There is one transition per bit, regardless of the number of parses.
    tail, cuts = state
    for b in (0, 1):
        x = tail * 2 + b
        new = (cuts * 2 & mask) | int(bool(cuts & suffixes[x]))
        if new:
            yield x & (mask >> 1), new


n, length = FastIO.read_ints(2)
words = [FastIO.read() for _ in range(n)]
width = max(map(len, words))
# A bit at i says the last i + 1 characters form a dictionary word.
suffixes = [0] * (1 << width)
for word in words:
    for x in range(int(word, 2), 1 << width, 1 << len(word)):
        suffixes[x] |= 1 << (len(word) - 1)
mask = (1 << width) - 1

# At most 7 tail bits and 8 cut bits.
result = auto_dp(
    naive,
    kind='states',
    initial=(0, 1),
    accept=lambda s: s[1] & 1,
    max_n=length,
    mod=10**9 + 7,
    options=DPSearchOptions(max_cases=1 << (2 * width - 1)),
)
FastIO.writeln(str(result.evaluate(length)))
