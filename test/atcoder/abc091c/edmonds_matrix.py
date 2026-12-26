# verification-helper: PROBLEM https://atcoder.jp/contests/abc091/tasks/arc092_a

from random import SystemRandom

from cplib.mathematics import MatrixBinaryField64


n = int(input())
red = [tuple(map(int, input().split())) for _ in range(n)]
blue = [tuple(map(int, input().split())) for _ in range(n)]

# In the Edmonds matrix, each matching contributes a distinct monomial
# to a minor. Independent random edge weights preserve the maximum rank
# except with probability at most n / 2^64. Plain 0/1 entries can cancel.
rng = SystemRandom()
matrix = MatrixBinaryField64(n, n)
for i, (x, y) in enumerate(red):
    for j, (u, v) in enumerate(blue):
        if x < u and y < v:
            matrix[i, j] = rng.getrandbits(64)
print(matrix.rank())
