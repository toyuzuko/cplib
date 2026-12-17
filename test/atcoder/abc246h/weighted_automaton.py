# verification-helper: PROBLEM https://atcoder.jp/contests/abc246/tasks/abc246_h

import sys

from cplib.datastructure import SegmentTree
from cplib.mathematics import find_weighted_automaton


def naive(word: str) -> int:
    subsequences = {''}
    for c in word:
        subsequences |= {s + bit for s in subsequences for bit in ('01' if c == '?' else c)}
    return len(subsequences) - 1


# The constant 1 and the counts ending in each bit suffice. Appending
# a permitted bit replaces its count by 1 plus both previous counts.
machine = find_weighted_automaton(naive, '01?', 3)
assert machine is not None and machine.dimension == 3
n, q = map(int, input().split())
tree = SegmentTree(n, machine.compose, machine.identity)
tree.build([machine.matrices[c] for c in input()])
answers: list[str] = []
for _ in range(q):
    pos, char = sys.stdin.readline().split()
    tree.set(int(pos) - 1, machine.matrices[char])
    answers.append(str(machine.evaluate_product(tree.all_prod())))
print('\n'.join(answers))
