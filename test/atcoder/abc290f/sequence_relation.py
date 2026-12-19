# verification-helper: PROBLEM https://atcoder.jp/contests/abc290/tasks/abc290_f

from itertools import combinations_with_replacement
import sys

from cplib.mathematics import FactorialMod, batch_inverse_mod, find_sequence_relation


MOD = 998244353


def diameter_relation() -> tuple[list[int], list[int]]:
    # For N = m+2, the excess degrees X_i-1 sum to m. Encode them by a
    # sorted list of m vertex labels with repetitions. All distinct labels
    # can be placed on one path with a leaf at each end. Attach any extra
    # leaves to fill the degrees. No path can have more internal vertices.
    counts: list[int] = []
    totals: list[int] = []
    for m in range(6):
        count = total = 0
        for labels in combinations_with_replacement(range(m + 2), m):
            count += 1
            total += 1 + len(set(labels))
        counts.append(count)
        totals.append(total)

    # Stars and bars gives C = binom(2m+1,m). A fixed label occurs in a
    # fraction m/(2m+1) of the lists, by removing one copy. Thus D/C has
    # numerator degree <= 2 and denominator degree 1. Clearing denominators
    # in P C + Q D = 0 gives degree <= 4, certified by the six samples.
    fit = find_sequence_relation([counts, totals], max_degree=2)
    assert fit is not None
    p, q = fit
    return p, q


def evaluate(poly: list[int], m: int) -> int:
    value = 0
    for c in reversed(poly):
        value = (value * m + c) % MOD
    return value


t = int(sys.stdin.buffer.readline())
queries = [int(sys.stdin.buffer.readline()) - 2 for _ in range(t)]
p, q = diameter_relation()
fact = FactorialMod(2 * max(queries) + 1)
# D = -P C / Q. The fitted Q = m + 1/2 is nonzero for all allowed m.
inverses = batch_inverse_mod([evaluate(q, m) for m in queries], MOD)
answers = [-evaluate(p, m) * fact.comb(2 * m + 1, m) % MOD * inv % MOD
           for m, inv in zip(queries, inverses)]
print('\n'.join(map(str, answers)))
