# verification-helper: PROBLEM https://atcoder.jp/contests/dp/tasks/dp_s

from cplib.tools.auto_dp import DPSearchResult, auto_dp


def fit(d: int) -> DPSearchResult:
    def naive(x: int) -> list[int]:
        result = [0] * d
        result[sum(map(int, str(x))) % d] = 1
        return result

    # Appending a digit updates the digit sum modulo d using only its
    # current residue. The d possible residues give a dimension bound.
    return auto_dp(naive, kind='digits', base=10, mod=10**9 + 7, dimension_bound=d)


if __name__ == '__main__':
    k = input().strip()
    d = int(input())
    counts = fit(d).sum_ranges((1, k), inclusive=True)
    assert isinstance(counts, list)
    print(counts[0])
