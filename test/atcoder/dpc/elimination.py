# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_c

from cplib.optimization import variable_elimination
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
days = [FastIO.read_ints(3) for _ in range(n)]

# One ternary variable per day. Repeating an activity loses more than all rewards.
penalty = sum(map(max, days)) + 1
transition = [-penalty if x == y else 0 for x in range(3) for y in range(3)]
factors: list[tuple[tuple[int, ...], list[int]]] = [((i,), day) for i, day in enumerate(days)]
factors.extend(((i, i+1), transition) for i in range(n-1))
result = variable_elimination([3] * n, factors, objective='max', max_width=1)
assert result is not None
FastIO.writeln(str(result.value))
