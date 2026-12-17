# verification-helper: PROBLEM https://atcoder.jp/contests/arc116/tasks/arc116_b

from itertools import combinations

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(values: tuple[int, ...]) -> int:
    # The search also asks about unsorted words. First times last
    # extends min times max from sorted words to this larger domain.
    return sum(
        sub[0] * sub[-1] for k in range(1, len(values) + 1) for sub in combinations(values, k)
    )


def fit() -> DPSearchResult:
    # Track 1, the sum F of first entries, and the answer S.
    # Appending x gives F' = 2F + x and S' = S + xF + x².
    return auto_dp(naive, kind='weights', degree_bound=2, dimension_bound=3)


if __name__ == '__main__':
    n = int(input())
    print(fit().evaluate(sorted(map(int, input().split()))))
