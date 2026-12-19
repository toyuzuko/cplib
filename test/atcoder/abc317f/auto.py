# verification-helper: PROBLEM https://atcoder.jp/contests/abc317/tasks/abc317_f

from collections.abc import Iterator

from cplib.tools.auto_dp import DPSearchOptions, auto_dp

State = tuple[int, int, int, int, int, int]


def naive(state: State) -> Iterator[State]:
    i, tight, seen, x, y, z = state
    if i == 0:
        return
    bit = n >> (i - 1) & 1
    # Exactly these three-bit columns have XOR zero. The masks track
    # which prefixes still equal N's prefix and which are positive.
    for column in (0, 3, 5, 6):
        if bit == 0 and tight & column:
            continue
        equal = column if bit else 7 ^ column
        yield (
            i - 1,
            tight & equal,
            seen | column,
            (2 * x + (column >> 2)) % a,
            (2 * y + (column >> 1 & 1)) % b,
            (2 * z + (column & 1)) % c,
        )


def accept(state: State) -> int:
    _, _, seen, x, y, z = state
    return int(seen == 7 and x == y == z == 0)


n, a, b, c = map(int, input().split())

# After each bit, a coordinate is zero, equal to N's prefix, or
# strictly between them with only its remainder needed.
bits = n.bit_length()
result = auto_dp(
    naive,
    kind='states',
    initial=(bits, 7, 0, 0, 0, 0),
    accept=accept,
    max_n=bits,
    options=DPSearchOptions(max_cases=1 + bits * (a + 2) * (b + 2) * (c + 2)),
)
assert result.status == 'PROVEN', result.report()
print(result.evaluate(bits))
