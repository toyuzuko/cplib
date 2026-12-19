# verification-helper: PROBLEM https://atcoder.jp/contests/abc473/tasks/abc473_f

from functools import cache

from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO


@cache
def valid(s: str) -> bool:
    return not s or any(
        valid(s[:i] + s[i + len(t) :])
        for i in range(len(s))
        for t in ('A', 'AB')
        if s.startswith(t, i)
    )


def naive(s: str) -> int:
    # Minimum prefix padding equals the largest excess of B over A
    # in any prefix, including the empty prefix.
    return next(i for i in range(len(s) + 1) if valid('A' * i + s))


n = FastIO.read_int()
s = FastIO.read()
q = FastIO.read_int()

result = auto_dp(naive, 'AB', objective='max', checks=[('BBBBBB', 6), ('BAAABBBB', 2)])
tree = result.segment_tree(s)
for _ in range(q):
    op, i = FastIO.read_ints(2)
    if op == 1:
        tree.set(i - 1, FastIO.read())
    else:
        j = FastIO.read_int()
        FastIO.writeln('Yes' if tree.evaluate(i - 1, j) == 0 else 'No')
