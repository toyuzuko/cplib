# verification-helper: PROBLEM https://atcoder.jp/contests/highrate2025-parallel/tasks/highrate2025_b

from cplib.mathematics import PlaneCubic

m = int(input())
if m == 1:
    print(0)
else:
    # X³ = YZ². Only Z = 1 gives a root X of the residue Y.
    curve = PlaneCubic(a=1, i=-1)
    roots = [-1]*m
    for root, residue, _ in curve.points_mod(m, affine_only=True):
        roots[residue] = root
    print('\n'.join(map(str, roots)))
