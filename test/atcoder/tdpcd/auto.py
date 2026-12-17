# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_dice

from math import gcd

from cplib.tools.auto_dp import auto_dp


def solve(n: int, d: int) -> float:
    # Remaining divisor after cancelling factors of all previous rolls.
    def moves(rest: int) -> list[int]:
        return [rest // gcd(rest, face) for face in range(1, 7)]

    # 6^100 < p. Proth's theorem certifies this prime, and p - 1 factors
    # cheaply for the library's primitive-root setup.
    p = (91 << 260) + 1
    assert pow(3, (p - 1) // 2, p) == p - 1
    r = auto_dp(moves, kind='states', initial=d, max_n=n, mod=p, accept=lambda rest: int(rest == 1))
    answer = r.evaluate(n)
    assert isinstance(answer, int)
    return answer / 6**n


if __name__ == '__main__':
    print(f'{solve(*map(int, input().split())):.9f}')
