# verification-helper: PROBLEM https://atcoder.jp/contests/abc471/tasks/abc471_e

from cplib.tools.auto_dp import DPSearchResult, auto_dp

MOD = 998244353


def fit(n: int, k: int) -> DPSearchResult:
    def score(selected: tuple[int, ...]) -> int:
        return sum(selected) ** 2

    # Each square and each pair have fixed multiplicities. The padded
    # score, prefix sum and constant 1 suffice even when k is large.
    return auto_dp(score, kind='subsets', size=n, choose=k, dimension_bound=3, degree_bound=2)


def solve(values: list[int], k: int) -> int:
    answer = fit(len(values), k).evaluate(values)
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    n, k = map(int, input().split())
    print(solve(list(map(int, input().split())), k))
