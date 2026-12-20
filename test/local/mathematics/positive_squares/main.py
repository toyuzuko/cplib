import sys

from cplib.mathematics import compile_pair_sum


def solve(inp: str) -> str:
    n, *a = map(int, inp.split())
    plan = compile_pair_sum(lambda x, y: max(0, y - x) ** 2)
    # On x < y the score is y^2 - 2xy + x^2.
    assert plan.powers == (0, 1, 2), plan.report()
    return f'{plan.evaluate(a)}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
