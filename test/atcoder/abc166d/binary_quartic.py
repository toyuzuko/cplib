# verification-helper: PROBLEM https://atcoder.jp/contests/abc166/tasks/abc166_d

from math import isqrt

from cplib.mathematics import BinaryQuartic


def solve(x: int) -> tuple[int, int]:
    # d = A-B > 0. Expanding 16x = d⁵ + 10d³(A+B)² + 5d(A+B)⁴ bounds d.
    d = 1
    while d**5 <= 16*x:
        if x % d == 0:
            # F(A,B) = A⁴ + A³B + A²B² + AB³ + B⁴ = x/d = k.
            # Write (A,B) = t(u,v) in lowest terms. Then w² = k F(u,v)
            # with w = k/t². The point at infinity covers B = 0.
            k = x//d
            curve = BinaryQuartic(k, k, k, k, k)
            # 2k >= max(|A|, |B|)⁴ even when A and B have opposite signs.
            for u, w, v in curve.rational_points(isqrt(isqrt(2*k))):
                if w <= 0 or u == v:
                    continue
                t, remainder = divmod(d, u-v)
                if not remainder and t*t*w == k:
                    return t*u, t*v
        d += 1
    raise ValueError('the input guarantees a solution')


print(*solve(int(input())))
