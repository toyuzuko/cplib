# verification-helper: PROBLEM https://atcoder.jp/contests/typical90/tasks/typical90_be

from cplib.mathematics import BinaryExtensionField, MatrixBinaryField


n, m = map(int, input().split())
# A column records which panels one switch flips. Each free variable
# doubles the number of solutions over GF(2).
switches = MatrixBinaryField(m, n, field=BinaryExtensionField(1, 0b11))
for j in range(n):
    t = int(input())
    for panel in map(int, input().split()):
        switches[panel-1, j] = 1
target = list(map(int, input().split()))
try:
    solutions = switches.linear_equations(target)
except ValueError:
    print(0)
else:
    print(pow(2, solutions.dimension, 998244353))
