# verification-helper: PROBLEM https://atcoder.jp/contests/abc198/tasks/abc198_f

from cplib.mathematics import find_quasipolynomial


s = int(input()) - 6  # Subtract one from every face.
# Burnside: multiplicity and face-cycle lengths of each type of rotation.
rotations = [
    (1, [1, 1, 1, 1, 1, 1]),
    (6, [1, 1, 4]),
    (3, [1, 1, 2, 2]),
    (8, [3, 3]),
    (6, [2, 2, 2]),
]

# Each coin DP has generating function 1 / prod(1-x**length).
# The denominator divides (1-x**12)**6, so the sequence is a
# quasipolynomial of period 12 and degree <= 5 from index zero.
# Both the fit and the true sequence have order <= 72: 144 terms suffice.
samples = [0] * 144
for count, lengths in rotations:
    dp = [1] + [0] * (len(samples) - 1)
    for length in lengths:
        for i in range(length, len(dp)):
            dp[i] += dp[i - length]
    for i, ways in enumerate(dp):
        samples[i] += count * ways

fit = find_quasipolynomial([x // 24 for x in samples], max_period=12, max_degree=5)
assert fit is not None
print(fit.evaluate(s))
