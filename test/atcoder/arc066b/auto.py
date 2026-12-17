# verification-helper: PROBLEM https://atcoder.jp/contests/arc066/tasks/arc066_b

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(n: int) -> int:
    return len({(a ^ b, a + b) for a in range(n + 1) for b in range(n - a + 1)})


def fit() -> DPSearchResult:
    # Distinct pairs are determined by u = a XOR b and c = a AND b.
    # They satisfy u & c = 0 and u + 2 * c <= n. Reading binary digits
    # gives a regular sequence. Let the search discover the base and rank.
    return auto_dp(
        naive,
        kind='sequence',
        mod=10**9 + 7,
        max_n=10**18,
        checks=[(1422, 52277), (10**18, 787014179)],
    )


if __name__ == '__main__':
    print(fit().evaluate(int(input())))
