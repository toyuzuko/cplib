# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_a

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def naive(n: int) -> int:
    # Bits 2 * j and 2 * j + 1 are the two cells of column j.
    pieces = [3 << (2 * j) for j in range(n)]
    for j in range(n - 1):
        pieces.extend(mask << (2 * j) for mask in (5, 10, 7, 11, 13, 14))

    def count(empty: int) -> int:
        if not empty:
            return 1
        first = empty & -empty
        return sum(count(empty ^ p) for p in pieces if p & first and p & empty == p)

    return count((1 << (2 * n)) - 1)


def fit() -> DPSearchResult:
    # Only the two cells of the next column can already be occupied.
    # Appending a vertical domino is injective, so the sample at 40
    # bounds every answer and the modulus never changes the result.
    return auto_dp(naive, kind='sequence', order_bound=4, mod=2**61 - 1)


if __name__ == '__main__':
    print(fit().evaluate(int(input())))
