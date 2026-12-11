# verification-helper: PROBLEM https://atcoder.jp/contests/abc216/tasks/abc216_g

from cplib.optimization.difference_constraints import DifferenceConstraints
from cplib.tools.fastio import FastIO


n, m = FastIO.read_ints(2)
model = DifferenceConstraints(n + 1)
# z[i] counts zeros in the first i positions. Maximizing z[n] minimizes ones.
for i in range(1, n + 1):
    model.add_leq(i, i - 1, 1)
    model.add_geq(i, i - 1, 0)
for _ in range(m):
    left, right, ones = FastIO.read_ints(3)
    model.add_leq(right, left - 1, right - left + 1 - ones)

bounds = model.upper_bounds(0)
digits: list[str] = []
for i in range(n):
    before, after = bounds[i], bounds[i + 1]
    assert before is not None and after is not None
    digits.append(str(1 - (after - before)))
FastIO.writeln(' '.join(digits))
