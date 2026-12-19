# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_g

from cplib.datastructure.segtree import SegmentTree
from cplib.mathematics import MaxPlusAutomaton
from cplib.tools.auto_dp import auto_dp
from cplib.tools.fastio import FastIO

Matrix = tuple[tuple[int | None, ...], ...]


def naive(plan: str) -> int | None:
    # The people receiving candy form one interval, possibly empty.
    return 0 if '0' not in plan.strip('0') else None


def leaf(x: int) -> Matrix:
    # The model stores negated costs. Inside the interval give x
    # candies if possible, otherwise one. Outside, give none.
    cost = int(x == 0)
    return tuple(
        tuple(-x if s is not None else -cost if t is not None else None for s, t in zip(u, v))
        for u, v in zip(skip, take)
    )


n, q = FastIO.read_ints(2)
a = FastIO.read_ints(n)

result = auto_dp(naive, '01', objective='min')
model = result.automaton
assert isinstance(model, MaxPlusAutomaton), result.report()
skip, take = model.matrices['0'], model.matrices['1']
# Each finite edge has zero weight and belongs to a single action.
assert all(
    (s, t) in ((None, None), (0, None), (None, 0))
    for u, v in zip(skip, take)
    for s, t in zip(u, v)
)

tree = SegmentTree[Matrix](n, model.compose, model.identity)
tree.build([leaf(x) for x in a])
for _ in range(q):
    pos, value = FastIO.read_ints(2)
    tree.set(pos - 1, leaf(value))
    best = model.evaluate_product(tree.all_prod())
    assert best is not None
    FastIO.writeln(str(-best))
