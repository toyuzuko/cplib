# verification-helper: PROBLEM https://atcoder.jp/contests/arc231/tasks/arc231_e

from itertools import combinations, product

from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO

MOD = 998244353


def naive(bounds: tuple[int, ...]) -> int:
    return sum(
        (-1) ** sum(x > y for x, y in combinations(word, 2))
        for word in product(*(range(a) for a in bounds))
    )


t = FastIO.read_int()

# X = even - odd. For the last two entries, unequal pairs within
# the previous bound b cancel by swapping. Equal pairs contribute
# b * X_prev. Thus X' = a * X + Y, Y' = a * (X - X'), where Y = b * (X_prev - X).
result = auto_dp(naive, kind='weights', domain='nondecreasing', dimension_bound=2, degree_bound=2)
for _ in range(t):
    n = FastIO.read_int()
    bounds = FastIO.read_ints(n)
    total = 1
    for a in bounds:
        total = total * a % MOD
    signed = result.evaluate(bounds)
    assert isinstance(signed, int)
    FastIO.writeln(str((total - signed) * ((MOD + 1) // 2) % MOD))
