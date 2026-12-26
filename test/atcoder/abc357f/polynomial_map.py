# verification-helper: PROBLEM https://atcoder.jp/contests/abc357/tasks/abc357_f

import sys

from cplib.mathematics import PolynomialMap


def translate(a: int, b: int, u: int, v: int) -> tuple[int, int]:
    return a+u, b+v


def product(a: int, b: int) -> int:
    return a*b


read = sys.stdin.buffer.readline
n, q = map(int, read().split())
a = list(map(int, read().split()))
b = list(map(int, read().split()))

# The output a*b closes on a*b, a, b and 1. The constant sums to the
# interval length. Pending translations compose by adding their offsets.
update = PolynomialMap(2, translate, parameters=2)
action = update.compile_action(outputs=product, outputs_only=True)
tree = action.segment_tree(list(zip(a, b)), composition=lambda f, g: (f[0]+g[0], f[1]+g[1]))
answers: list[str] = []
for _ in range(q):
    t, l, r, *arg = map(int, read().split())
    if t == 3:
        answers.append(str(tree.prod(l-1, r)[0]))
    else:
        tree.range_apply(l-1, r, (arg[0], 0) if t == 1 else (0, arg[0]))
print('\n'.join(answers))
