# verification-helper: PROBLEM https://atcoder.jp/contests/abc290/tasks/abc290_f

from itertools import combinations_with_replacement
import sys

from cplib.mathematics import FactorialMod, find_known_sequence_relation

# A multiset of m=N-2 labels describes the excess degrees. The distinct
# labels can all be internal vertices on one longest path.
samples = [
    sum(1 + len(set(labels)) for labels in combinations_with_replacement(range(m + 2), m))
    for m in range(6)
]
fit = find_known_sequence_relation(samples, 'catalan', 2)
assert fit is not None and fit.denominator == [1]
# Stars and bars gives (2m+1) C_m multisets, of which m C_m contain
# any particular label. Hence the answer divided by C_m is quadratic.
# The first three values already determine the fitted polynomial.
a, b, c = fit.numerator
t = int(sys.stdin.buffer.readline())
queries = [int(sys.stdin.buffer.readline()) - 2 for _ in range(t)]
fact = FactorialMod(2 * max(queries) + 1)
# Batch the Catalan evaluations for O(max N + T) time.
print(
    '\n'.join(
        str((a + m * (b + m * c)) * fact.comb(2 * m, m) * fact.inv(m + 1) % 998244353)
        for m in queries
    )
)
