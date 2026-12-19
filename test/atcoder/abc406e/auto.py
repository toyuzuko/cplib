# verification-helper: PROBLEM https://atcoder.jp/contests/abc406/tasks/abc406_e

from cplib.tools.auto_dp import DPSearchOptions, auto_dp
from cplib.tools.fastio import FastIO

BITS = 60


def naive(x: int) -> list[int]:
    # Short inputs reveal the smaller popcounts even when the query asks for 60.
    sums = [0] * (BITS + 1)
    k = x.bit_count()
    if k <= BITS:
        sums[k] = x
    return sums


t = FastIO.read_int()

# Appending b sends x to 2 * x + b. Keep sums for popcounts 1..60 and
# counts for 0..59. The sum at 0 is zero, and 60 cannot take another 1.
result = auto_dp(
    naive,
    kind='digits',
    base=2,
    output='vector',
    dimension_bound=2 * BITS,
    options=DPSearchOptions(max_length=2 * BITS + 1),
)
assert result.status == 'PROVEN', result.report()
for _ in range(t):
    n, k = FastIO.read_ints(2)
    sums = result.sum_ranges((1, n), inclusive=True)
    assert isinstance(sums, list)
    FastIO.writeln(str(sums[k]))
