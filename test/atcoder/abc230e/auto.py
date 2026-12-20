# verification-helper: PROBLEM https://atcoder.jp/contests/abc230/tasks/abc230_e

from cplib.tools.auto_dp import auto_sequence


def naive(n: int) -> int:
    return sum(n // i for i in range(1, n + 1))


n = int(input())
result = auto_sequence(naive, checks=[(300, naive(300))])
# Each quotient q contributes q for every index in its block.
assert result.method == 'floor_quotients', result.report()
print(result.evaluate(n))
