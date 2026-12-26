# verification-helper: PROBLEM https://atcoder.jp/contests/arc156/tasks/arc156_d

from cplib.mathematics import AdditiveFFT, BinaryField16


n, k = map(int, input().split())
a = list(map(int, input().split()))
# The parity generating polynomial P satisfies P(X)^2 = P(X^2).
# Each set bit of k therefore introduces one independent choice from a.
freq = [0] * (max(a)+1)
for x in a:
    freq[x] ^= 1

# Before each bit, carry[c] is the parity of the number of ways to carry c.
# All sums fit below 2*max(a)+1. The FFT embeds GF(2) in a larger field.
fft = AdditiveFFT(1 << (2*max(a)).bit_length(), field=BinaryField16)
carry = [1]
answer = 0
bit = 0
while k:
    if k & 1:
        carry = fft.convolution(carry, freq)
    k >>= 1
    # Each remaining choice repeats this bit n times in the final XOR.
    if not k or n & 1:
        answer |= (sum(carry[1::2]) & 1) << bit
    carry.append(0)
    carry = [x ^ y for x, y in zip(carry[::2], carry[1::2])]
    bit += 1

for x, odd in enumerate(carry):
    if odd:
        answer ^= x << bit
print(answer)
