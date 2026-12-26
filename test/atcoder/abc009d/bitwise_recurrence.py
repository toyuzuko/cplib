# verification-helper: PROBLEM https://atcoder.jp/contests/abc009/tasks/abc009_4

from cplib.mathematics import BinaryExtensionField, evaluate_linear_recurrence_binary


k, m = map(int, input().split())
a = list(map(int, input().split()))
c = list(map(int, input().split()))

# AND and XOR are multiplication and addition in each independent bit.
# The coefficients are already ordered from the most recent term backwards.
gf2 = BinaryExtensionField(1, 0b11)
answer = 0
for bit in range(32):
    init = [(x >> bit) & 1 for x in a]
    coef = [(x >> bit) & 1 for x in c]
    value = evaluate_linear_recurrence_binary(coef, init, m-1, field=gf2)
    answer |= value << bit
print(answer)
