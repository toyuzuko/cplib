# verification-helper: PROBLEM https://atcoder.jp/contests/abc251/tasks/abc251_e

from cplib.tools.auto_qubo import auto_qubo


n = int(input())
a = list(map(int, input().split()))
penalty = sum(a) + 1


def uncovered(x: int, y: int) -> int:
    return penalty if x == y == 0 else 0


# Bit i buys action i. Missing any animal costs more than buying every action.
result = auto_qubo(
    n, objective='min',
    unary=((i, lambda x, cost=cost: cost * x) for i, cost in enumerate(a)),
    pairwise=((i, (i + 1) % n, uncovered) for i in range(n)),
)
assert result.value is not None, result.report()
print(result.value)
