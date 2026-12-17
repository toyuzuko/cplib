# verification-helper: PROBLEM https://atcoder.jp/contests/abc224/tasks/abc224_f

from cplib.mathematics import find_polynomial_transition


def naive(digits: tuple[int, ...]) -> int:
    if not digits:
        return 0
    total = 0
    for cuts in range(1 << (len(digits) - 1)):
        last = digits[0]
        for i, digit in enumerate(digits[1:]):
            if cuts >> i & 1:
                total += last
                last = digit
            else:
                last = last * 10 + digit
        total += last
    return total


# Track count C, sum of last summands L and whole sum S. Appending x
# gives (2C, 10L+2Cx, 2S+9L+2Cx). Start with (1/2,0,0) to handle the
# first digit. Hence rank <= 3 and degree <= 1. Two digits suffice to
# interpolate the transition once the observed rank reaches three.
model = find_polynomial_transition(naive, 1, 5, nodes=[1, 2])
assert model is not None and model.dimension == 3
print(model.evaluate(map(int, input())))
