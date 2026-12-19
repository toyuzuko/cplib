# verification-helper: PROBLEM https://atcoder.jp/contests/abc288/tasks/abc288_f

from cplib.tools.auto_dp import auto_dp


def naive(digits: tuple[int, ...]) -> int:
    if not digits:
        return 0
    total = 0
    for cuts in range(1 << (len(digits) - 1)):
        value, last = 1, digits[0]
        for j, digit in enumerate(digits[1:]):
            if cuts >> j & 1:
                value *= last
                last = digit
            else:
                last = 10 * last + digit
        total += value * last
    return total


n = int(input())
digits = input()

# Given the current answer F and G = 1 + the sum of answers over
# nonempty prefixes, appending x gives F' = 10F + xG, G' = G + F'.
result = auto_dp(naive, dimension_bound=2, degree_bound=1)
print(result.evaluate(map(int, digits)))
