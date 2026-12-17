# verification-helper: PROBLEM https://atcoder.jp/contests/abc481/tasks/abc481_g

from itertools import product
import sys

from cplib.mathematics import find_weighted_fps_automaton, order_statistic_terms


def naive(word: tuple[tuple[str, int], ...]) -> list[int]:
    # Weight w counts how many of this pancake's two choices precede
    # the fixed candidate. Count assignments by its zero-based rank.
    counts = [0] * (len(word)+1)
    for choices in product(range(2), repeat=len(word)):
        counts[sum(bit < w for bit, (_, w) in zip(choices, word))] += 1
    return counts


def solve(pairs: list[tuple[int, int]]) -> list[int]:
    # Each choice independently adds zero or one to the rank, so the
    # transition has one state and is affine in w. Check w=2 off-grid.
    model = find_weighted_fps_automaton(naive, 'P', max_length=2, max_dimension=1,
                                       checks=[([('P', 2)], [0, 2])])
    assert model is not None
    symbols = [('P', w) for w in range(3)]
    ans = model.sum_products(symbols, order_statistic_terms(pairs))
    return ans + [0]*(len(pairs)-len(ans))


if __name__ == '__main__':
    n = int(input())
    pairs: list[tuple[int, int]] = []
    for _ in range(n):
        a, b = map(int, sys.stdin.readline().split())
        pairs.append((a, b))
    print(*solve(pairs), sep='\n')
