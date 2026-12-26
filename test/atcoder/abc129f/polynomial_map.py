# verification-helper: PROBLEM https://atcoder.jp/contests/abc129/tasks/abc129_f

from cplib.mathematics import PolynomialMap

length, a, b, mod = map(int, input().split())


def step(x: int, y: int, base: int) -> tuple[int, int]:
    return x+b, base*y+x


# Append the current term x to y. Only the decimal place multiplier
# changes between blocks, so the same basis works for every digit count.
append = PolynomialMap(2, step, mod, parameters=1)
action = append.compile_action()
answer = 0
while length:
    base = 10**len(str(a))
    count = min(length, (base-a+b-1)//b)
    _, answer = action.bind([base]).pow_vec(count, [a, answer])
    # Digit boundaries depend on the exact term, even when mod is small.
    a += count*b
    length -= count
print(answer)
