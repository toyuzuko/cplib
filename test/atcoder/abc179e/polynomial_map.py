# verification-helper: PROBLEM https://atcoder.jp/contests/abc179/tasks/abc179_e

from cplib.mathematics import PolynomialMap


def square_residue(t: int) -> int:
    return t*t


n, x, m = map(int, input().split())
if m == 1:
    print(0)
else:
    # There are at most m residues. Sum their integer representatives.
    square = PolynomialMap(1, square_residue, m)
    print(square.orbit([x], max_states=m).sum_vec(n)[0])
