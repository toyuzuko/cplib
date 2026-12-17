# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_fibonacci

from collections.abc import Iterator

from cplib.tools.auto_dp import auto_dp

MOD = 10**9 + 7


def solve(k: int, n: int) -> int:
    def terms() -> Iterator[int]:
        a = [1] * k
        yield from a
        while True:
            a.append(sum(a[-k:]) % MOD)
            yield a[-1]

    # Index zero denotes a_1. The given K-term rule certifies the bound.
    model = auto_dp(terms(), mod=MOD, order_bound=k, max_n=n - 1)
    answer = model.evaluate(n - 1)
    assert isinstance(answer, int)
    return answer


if __name__ == '__main__':
    print(solve(*map(int, input().split())))
