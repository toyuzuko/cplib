# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_dice

from math import gcd

from cplib.tools.auto_dp import auto_dp


def naive(rest: int) -> list[int]:
    # Remaining divisor after cancelling factors of all previous rolls.
    return [rest // gcd(rest, face) for face in range(1, 7)]


n, d = map(int, input().split())

# 6^100 < p. Proth's theorem certifies this prime, and p - 1 factors
# cheaply for the library's primitive-root setup.
p = (91 << 260) + 1
assert pow(3, (p - 1) // 2, p) == p - 1
result = auto_dp(naive, kind='states', initial=d, max_n=n, mod=p, accept=lambda rest: int(rest == 1))
answer = result.evaluate(n)
assert isinstance(answer, int)
print(f'{answer / 6**n:.9f}')
