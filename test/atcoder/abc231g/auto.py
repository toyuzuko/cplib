# verification-helper: PROBLEM https://atcoder.jp/contests/abc231/tasks/abc231_g

from itertools import product
from math import prod

from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp

MOD = 998244353


def naive(word: tuple[tuple[str, int], ...]) -> list[int]:
    # Enumerate all throws for t = 0..n. Recover coefficients in the
    # falling-factorial basis scaled by n**(-j) via forward differences.
    n = len(word)
    values: list[int] = []
    for t in range(n + 1):
        total = sum(
            prod(a + throws.count(i) for i, (_, a) in enumerate(word))
            for throws in product(range(n), repeat=t)
        )
        values.append(total * pow(n, -t, MOD) % MOD)
    coefficients: list[int] = []
    scale = 1
    for j in range(n + 1):
        coefficients.append(values[0] * scale % MOD)
        values = [(b - a) % MOD for a, b in zip(values, values[1:])]
        scale = scale * n * pow(j + 1, -1, MOD) % MOD
    return coefficients


def fit() -> DPSearchResult:
    # A term using j distinct boxes needs j distinct throws, with
    # expectation (K)_j / n**j. The remaining boxes contribute A_i.
    # Hence the recovered factors should be A_i + x.
    return auto_dp(
        naive,
        'B',
        weights=range(5),
        options=DPSearchOptions(max_length=3),
        checks=[([('B', 2), ('B', 7)], [14, 9, 1])],
    )


def solve(result: DPSearchResult, balls: list[int], k: int) -> int:
    coef = result.evaluate(('B', a) for a in balls)
    assert isinstance(coef, list)
    inv = pow(len(balls), -1, MOD)
    ans, term = 0, 1
    for j, c in enumerate(coef):
        ans = (ans + c * term) % MOD
        term = term * (k - j) * inv % MOD
    return ans


if __name__ == '__main__':
    n, k = map(int, input().split())
    print(solve(fit(), list(map(int, input().split())), k))
