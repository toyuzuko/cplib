# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_g

import sys

from cplib.datastructure.segtree import SegmentTree
from cplib.mathematics import MaxPlusAutomaton
from cplib.tools.auto_dp import DPSearchResult, auto_dp

Matrix = tuple[tuple[int | None, ...], ...]


def naive(plan: str) -> int | None:
    # The people receiving candy form one interval, possibly empty.
    return 0 if '0' not in plan.strip('0') else None


def fit() -> DPSearchResult:
    return auto_dp(naive, '01', kind='min_plus')


def solve(a: list[int], queries: list[tuple[int, int]]) -> list[int]:
    rule = fit()
    model = rule.automaton
    assert isinstance(model, MaxPlusAutomaton), rule.report()
    skip, take = model.matrices['0'], model.matrices['1']
    # Each finite edge has zero weight and belongs to a single action.
    assert all(
        (s, t) in ((None, None), (0, None), (None, 0))
        for u, v in zip(skip, take)
        for s, t in zip(u, v)
    )

    def leaf(x: int) -> Matrix:
        # The model stores negated costs. Inside the interval give x
        # candies if possible, otherwise one. Outside, give none.
        cost = int(x == 0)
        return tuple(
            tuple(-x if s is not None else -cost if t is not None else None for s, t in zip(u, v))
            for u, v in zip(skip, take)
        )

    tree = SegmentTree[Matrix](len(a), model.compose, model.identity)
    tree.build([leaf(x) for x in a])
    answer: list[int] = []
    for pos, value in queries:
        tree.set(pos, leaf(value))
        best = model.evaluate_product(tree.all_prod())
        assert best is not None
        answer.append(-best)
    return answer


if __name__ == '__main__':
    n, q = map(int, input().split())
    a = list(map(int, input().split()))
    queries: list[tuple[int, int]] = []
    for _ in range(q):
        i, v = map(int, sys.stdin.readline().split())
        queries.append((i - 1, v))
    print(*solve(a, queries), sep='\n')
