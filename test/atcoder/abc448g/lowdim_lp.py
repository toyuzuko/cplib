# verification-helper: PROBLEM https://atcoder.jp/contests/abc448/tasks/abc448_g
# verification-helper: ERROR 1e-6

from cplib.mathematics.rational import Rational
from cplib.optimization.linear import LPNumber
from cplib.optimization.lowdim import linear_programming_2d, linear_programming_3d
from cplib.tools.fastio import FastIO


def post_ban_values(lines: list[tuple[int, int]]) -> list[Rational]:
    """For each removed line, minimize the upper envelope on [0, 1]."""
    def minimum(skip: int | None = None) -> tuple[Rational, Rational]:
        rows = [(slope, -1, -intercept) for i, (slope, intercept) in enumerate(lines) if i != skip]
        rows.extend([(-1, 0, 0), (1, 0, 1)])
        optimum = linear_programming_2d(rows, (0, 1), minimize=True).solution
        assert optimum is not None
        x, y = optimum
        assert isinstance(x, Rational) and isinstance(y, Rational)
        return x, y

    x, y = minimum()
    # The extreme slopes among lines tight at x support the minimum,
    # including when x is an endpoint. Removing any other line preserves y.
    # Compare integer numerators in the O(N) scan.
    x_num, x_den = x.as_integer_ratio()
    scaled_y, den = (y * x_den).as_integer_ratio()
    assert den == 1
    tight = [(slope, i) for i, (slope, intercept) in enumerate(lines)
             if slope * x_num + intercept * x_den == scaled_y]
    values = [y] * len(lines)
    for i in {min(tight)[1], max(tight)[1]}:
        _, values[i] = minimum(i)
    return values


def win_rate(payoffs: list[list[int]]) -> float:
    values: list[list[Rational]] = []
    for first, second in ((1, 2), (2, 0), (0, 1)):
        # With these two opposing decks remaining, x is the probability
        # of the first deck. Each of our decks yields a linear payoff in x.
        lines = [(row[first] - row[second], row[second]) for row in payoffs]
        values.append(post_ban_values(lines))

    # We ban the three opposing decks with probabilities u, v, 1-u-v.
    # For every opposing ban, require t <= a*u + b*v + c*(1-u-v).
    rows: list[tuple[LPNumber, LPNumber, LPNumber, LPNumber]] = [
        (-1, 0, 0, 0), (0, -1, 0, 0), (1, 1, 0, 1)
    ]
    for a, b, c in set(zip(*values)):
        rows.append((c - a, c - b, 1, c))
    optimum = linear_programming_3d(rows, (0, 0, 1)).value
    assert optimum is not None
    return float(optimum / 10**6)


for _ in range(FastIO.read_int()):
    n = FastIO.read_int()
    payoffs = [FastIO.read_ints(3) for _ in range(n)]
    FastIO.writeln(str(win_rate(payoffs)))
