# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_semiexp

from cplib.tools.auto_dp import DPSearchOptions, auto_dp

MOD = 10**9 + 7


def solve(n: int, k: int) -> int:
    # 512 is an empirical cap on the cost of generating and fitting 2 * k terms.
    if k <= 512:
        # Start at station one with a stop. The last station must also
        # be a stop, so at least one consecutive stop must remain.
        def moves(run: int) -> list[int]:
            return [0, run + 1] if run + 1 < k else [0]

        r = auto_dp(
            moves,
            kind='states',
            initial=1,
            accept=lambda run: int(run > 0),
            mod=MOD,
            max_n=n - 1,
            options=DPSearchOptions(max_terms=2 * k),
        )
        answer = r.evaluate(n - 1)
        assert isinstance(answer, int)
        return answer

    # For large k even generating 2 * k terms of the state graph costs
    # O(k^2). Use a rolling sum. Let a[i] count valid prefixes starting
    # with a stop. The last non-stop lies among the last k positions.
    # a[0] = 0 excludes a non-stop at station one. The all-stop prefix is
    # an extra possibility exactly for 1 <= i < k.
    a = [0, 1]
    window = 1
    for i in range(2, n + 1):
        a.append((window + (i < k)) % MOD)
        window += a[i]
        if i >= k:
            window -= a[i - k]
    return (a[n] - a[n - 1]) % MOD


if __name__ == '__main__':
    print(solve(*map(int, input().split())))
