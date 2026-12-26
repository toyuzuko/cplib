# verification-helper: PROBLEM https://atcoder.jp/contests/abc200/tasks/abc200_f

from cplib.mathematics import LiftedMap, PolynomialMap


def step(bit: int) -> PolynomialMap:
    # The minimum cost is ceil(changes/2). Appending a bit adds one iff
    # the first and last bits agree and the new bit differs from both.
    def append(x: int, y: int, cost: int) -> tuple[int, int, int]:
        return x, bit, cost+(bit-x)*(bit-y)

    return PolynomialMap(3, append, 10**9+7)


s = input()
k = int(input())
zero, one = PolynomialMap.linearize_many([step(0), step(1)])
wildcard = LiftedMap.weighted_sum([zero, one])
letters = {'0': zero.matrix, '1': one.matrix, '?': wildcard.matrix}

# Only the first character of the first copy initializes the endpoints.
# For '?' add the two lifted states, including the constant coordinate.
v0 = zero.lift([0, 0, 0])
v1 = one.lift([1, 1, 0])
initial = {'0': v0, '1': v1, '?': [a+b for a, b in zip(v0, v1)]}
first = letters[s[0]]
tail = type(first).identity(len(zero.basis))
for c in s[1:]:
    tail = tail.then(letters[c])
after_one = tail.matvec(initial[s[0]])
print(first.then(tail).pow_vec(k-1, after_one)[2])
