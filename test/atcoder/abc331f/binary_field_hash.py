# verification-helper: PROBLEM https://atcoder.jp/contests/abc331/tasks/abc331_f

import sys
from random import SystemRandom

from cplib.datastructure import GroupFenwickTree
from cplib.mathematics import BinaryField64 as F


read = sys.stdin.buffer.readline
n, q = map(int, read().split())
s = bytearray(read().strip())
base = SystemRandom().randrange(2, 1 << 64)

# Each block stores its forward and reverse polynomial hashes, weighted
# by its position. Cache every possible contribution within a block.
width = 32
blocks = (n+width-1)//width
s.extend(b'a' * (blocks*width-n))
small = [F.pow(base, i) for i in range(width)]
local = [[F.multiply(c, p) for p in small] for c in range(26)]
step = F.pow(base, width)
power = [1]
for _ in range(blocks):
    power.append(F.multiply(power[-1], step))


def weight(i: int) -> int:
    return F.multiply(power[i//width], small[i % width])


def partial(start: int, end: int) -> tuple[int, int]:
    # This interval lies inside a single block. Use absolute exponents
    # i and len(s)-1-i, so disjoint intervals combine with plain XOR.
    a = b = 0
    for i in range(start, end):
        row = local[s[i]-97]
        a ^= row[i % width]
        b ^= row[width-1-(i % width)]
    j = start//width
    return F.multiply(a, power[j]), F.multiply(b, power[blocks-1-j])


forward = GroupFenwickTree[int](blocks, lambda x, y: x ^ y, lambda x: x, 0)
reverse = GroupFenwickTree[int](blocks, lambda x, y: x ^ y, lambda x: x, 0)
pairs = [partial(i, i+width) for i in range(0, len(s), width)]
forward.build([x for x, _ in pairs])
reverse.build([y for _, y in pairs])


def palindrome(l: int, r: int) -> bool:
    left, right = l//width, (r-1)//width
    if left == right:
        return s[l:r] == s[l:r][::-1]
    a, b = partial(l, (left+1)*width)
    c, d = partial(right*width, r)
    f = a ^ c ^ forward.prod(left+1, right)
    g = b ^ d ^ reverse.prod(left+1, right)
    # Align the lowest exponents l and len(s)-r. As with any rolling
    # hash, different strings can collide at the sampled base.
    return F.multiply(f, weight(len(s)-r)) == F.multiply(g, weight(l))


answers: list[str] = []
for _ in range(q):
    kind, i, arg = read().split()
    l = int(i)-1
    if kind == b'1':
        delta = s[l] ^ arg[0]
        s[l] = arg[0]
        forward.add(l//width, F.multiply(delta, weight(l)))
        reverse.add(l//width, F.multiply(delta, weight(len(s)-1-l)))
    else:
        answers.append('Yes' if palindrome(l, int(arg)) else 'No')
sys.stdout.write('\n'.join(answers))
