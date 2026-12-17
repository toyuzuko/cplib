# verification-helper: PROBLEM https://atcoder.jp/contests/abc288/tasks/abc288_f

from cplib.tools.auto_dp import DPSearchResult, auto_dp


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


def fit() -> DPSearchResult:
    # Digits 1..9 are both a finite alphabet and interpolation nodes.
    # Given the current answer F and G = 1 + the sum of answers over
    # nonempty prefixes, appending x gives F' = 10F + xG, G' = G + F'.
    return auto_dp(
        naive, range(1, 10), mod=998244353, checks=[(tuple(map(int, '998244353')), 258280134)]
    )


if __name__ == '__main__':
    n = int(input())
    print(fit().evaluate(map(int, input())))
