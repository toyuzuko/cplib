# verification-helper: PROBLEM https://atcoder.jp/contests/abc223/tasks/abc223_f

from cplib.tools.auto_dp import auto_range
from cplib.tools.fastio import FastIO
from cplib.tools.misc import yneos


def naive(a: tuple[int, ...]) -> int:
    balance = 0
    for x in a:
        balance += x
        if balance < 0:
            return 0
    return int(balance == 0)


n, q = FastIO.read_ints(2)
a = [1 if c == '(' else -1 for c in FastIO.read()]
result = auto_range(naive, update='swap')
# Exactly the prefix condition above and a zero final balance.
assert result.method == 'min_prefix_sign_zero_sum', result.report()
tree = result.segment_tree(a)
for _ in range(q):
    t, l, r = FastIO.read_ints(3)
    if t == 1:
        tree.swap(l - 1, r - 1)
    else:
        FastIO.writeln(yneos(bool(tree.evaluate(l - 1, r))))
