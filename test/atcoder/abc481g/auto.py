# verification-helper: PROBLEM https://atcoder.jp/contests/abc481/tasks/abc481_g

from itertools import product

from cplib.tools.auto_dp import auto_guess_order_statistics
from cplib.tools.fastio import FastIO


def naive(rows: list[tuple[int, ...]]) -> list[int]:
    columns = zip(*(sorted(values) for values in product(*rows)))
    return [sum(column) % 998244353 for column in columns]


n = FastIO.read_int()
rows = [tuple(FastIO.read_ints(2)) for _ in range(n)]

sample = [(1000, 3000), (5000, 8000), (2000, 9000)]
result = auto_guess_order_statistics(naive, checks=[(sample, [14000, 36000, 62000])])
answer = result.evaluate(rows)
assert isinstance(answer, list)
FastIO.writeln('\n'.join(map(str, answer)))
