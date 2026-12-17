# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_number

from cplib.tools.auto_dp import auto_dp


def solve(d: int, upper: str) -> int:
    # The one-hot output exposes all d residues to the learner.
    def naive(x: int) -> list[int]:
        result = [0] * d
        result[sum(map(int, str(x))) % d] = 1
        return result

    model = auto_dp(naive, kind='digits', base=10, dimension_bound=d, mod=10**9 + 7)
    counts = model.sum_ranges((1, upper), inclusive=True)
    assert isinstance(counts, list)
    return counts[0]


if __name__ == '__main__':
    print(solve(int(input()), input().strip()))
