# verification-helper: PROBLEM https://atcoder.jp/contests/abc266/tasks/abc266_g

from cplib.mathematics import polynomial_matrix_product


MOD = 998244353


def factorial(n: int) -> int:
    # A(i) = [i+1]. The empty product also handles 0!.
    return polynomial_matrix_product([[[1, 1]]], n)[0][0]


def count_strings(r: int, g: int, b: int, k: int) -> int:
    # Collapse the k disjoint RG pairs to identical tokens. An extra RG
    # can only occur between two remaining single letters.
    x, y = r - k, g - k
    length = x + y + b + k

    # Inclusion-exclusion: mark i extra pairs as a second kind of token.
    # T_i = (-1)^i (length-i)! / (i! (x-i)! (y-i)! b! k!).
    # T_(i+1) / T_i = -(x-i)(y-i) / ((i+1)(length-i)) = p(i)/q(i).
    p = [-x * y, x + y, -1]
    q = [length, length - 1, -1]

    # For S_i = T_0 + ... + T_i, advance the column (S_i, T_i) by
    # [[q(i), p(i)], [0, p(i)]] / q(i). The product's top-left entry
    # accumulates the common denominator. Initially S_0 = T_0.
    product = polynomial_matrix_product([[q, p], [[0], p]], min(x, y))
    scale, extra = product[0]

    # Every i+1 and length-i lies in [1, length], and length < MOD.
    numerator = factorial(length) * (scale + extra) % MOD
    denominator = scale
    for count in (x, y, b, k):
        denominator = denominator * factorial(count) % MOD
    return numerator * pow(denominator, -1, MOD) % MOD


r, g, b, k = map(int, input().split())
print(count_strings(r, g, b, k))
