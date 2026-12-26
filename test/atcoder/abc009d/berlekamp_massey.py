# verification-helper: PROBLEM https://atcoder.jp/contests/abc009/tasks/abc009_4

from cplib.mathematics import BinaryExtensionField, extrapolate_linear_recurrence_binary


k, m = map(int, input().split())
prefix = list(map(int, input().split()))
c = list(map(int, input().split()))

# One word operation advances all 32 bit sequences together. Each has
# order at most k over GF(2), so 2k terms suffice even if the shortest
# recurrence differs from the given one.
for i in range(k, min(m, 2*k)):
    value = 0
    for j, mask in enumerate(c, 1):
        value ^= prefix[i-j] & mask
    prefix.append(value)

gf2 = BinaryExtensionField(1, 0b11)
answer = 0
for bit in range(32):
    terms = [(x >> bit) & 1 for x in prefix]
    value = extrapolate_linear_recurrence_binary(terms, m-1, order_bound=k, field=gf2)
    answer |= value << bit
print(answer)
