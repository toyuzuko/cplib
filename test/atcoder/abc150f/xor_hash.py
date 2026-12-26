# verification-helper: PROBLEM https://atcoder.jp/contests/abc150/tasks/abc150_f

from cplib.mathematics import BinaryField64
from cplib.string import RollingHashBinaryField64


n = int(input())
a = list(map(int, input().split()))
b = list(map(int, input().split()))

# Use the highest power first. XORing a constant x into every element
# adds x * (1 + base + ... + base^(n-1)) to the hash.
h = RollingHashBinaryField64(b)
ones = BinaryField64.divide(h.pow[n] ^ 1, h.base ^ 1)
target = h.get_reverse_hash(0, n) ^ BinaryField64.multiply(b[0], ones)
rotated = 0
for v in a:
    rotated = BinaryField64.multiply(h.base, rotated) ^ (v ^ a[0])

# Normalize each rotation by XORing its first value into every element.
# Its leading zero rotates to the end by multiplying by base. Then adjust
# the mask for the next rotation. Randomized hash comparisons may collide.
for k, v in enumerate(a):
    if rotated == target:
        print(k, v ^ b[0])
    delta = v ^ a[(k+1) % n]
    rotated = BinaryField64.multiply(h.base, rotated) ^ BinaryField64.multiply(ones, delta)
