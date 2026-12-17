# verification-helper: PROBLEM https://atcoder.jp/contests/abc473/tasks/abc473_g

from itertools import product

from cplib.mathematics import FPSAutomaton
from cplib.tools.auto_dp import DPSearchOptions, DPSearchResult, auto_dp

MOD = 998244353


def naive(word: tuple[tuple[str, int], ...]) -> list[int]:
    # Eat a known target immediately. Otherwise, among the k unseen
    # cards only choice 0 hits the target. Every miss adds one flip.
    counts = [0] * (len(word) + 1)
    for choices in product(*(range(k) for _, k in word)):
        counts[sum(c != 0 for c in choices)] += 1
    return counts


def fit() -> DPSearchResult:
    # The expected factor for a single stage is 1 + (k - 1)x.
    return auto_dp(
        naive,
        'C',
        weights=range(1, 6),
        options=DPSearchOptions(max_length=3),
        checks=[([('C', 4), ('C', 7)], [1, 9, 18])],
    )


def solve(result: DPSearchResult, n: int, k: int) -> int:
    extra = k - n
    if not 0 <= extra < n:
        return 0
    # Each unseen count occurs once, giving n! equiprobable outcomes.
    model = result.automaton
    assert isinstance(model, FPSAutomaton), result.report()
    coef = model.evaluate([('C', i) for i in range(1, n + 1)], precision=extra + 1)
    if extra >= len(coef):  # FPS evaluation trims trailing zero coefficients.
        return 0
    fact = 1
    for i in range(1, n + 1):
        fact = fact * i % MOD
    return coef[extra] * pow(fact, -1, MOD) % MOD


if __name__ == '__main__':
    n, k = map(int, input().split())
    print(solve(fit(), n, k))
