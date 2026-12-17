# verification-helper: PROBLEM https://atcoder.jp/contests/tdpc/tasks/tdpc_string

from itertools import product
from math import comb, factorial, prod

from cplib.tools.auto_dp import DPSearchOptions, auto_dp

MOD = 10**9 + 7
INV = [pow(factorial(i), -1, MOD) for i in range(11)]


def naive(counts: tuple[int, ...]) -> list[int]:
    # Inclusion-exclusion on bonds between consecutive copies of a letter.
    # Gluing c - j bonds leaves j blocks. Divide each coefficient by the
    # factorial of its total block count before learning a product.
    result = [0] * (sum(counts) + 1)
    for blocks in product(*(range(1, c + 1) for c in counts)):
        result[sum(blocks)] += prod(
            (-1) ** (c - j) * comb(c - 1, j - 1) * INV[j] for c, j in zip(counts, blocks)
        )
    return [x % MOD for x in result]


def solve(counts: list[int]) -> int:
    alphabet = sorted(set(counts) - {0})
    result = auto_dp(
        naive,
        alphabet,
        kind='fps',
        mod=MOD,
        options=DPSearchOptions(max_length=2, max_dimension=1, max_degree=10),
    )
    assert result.fit is not None, result.report()
    # Check the recovered one-state factors against every possible letter.
    assert result.evaluate([]) == [1]
    assert all(result.evaluate([c]) == naive((c,)) for c in alphabet)
    coeff = result.evaluate([c for c in counts if c])
    assert isinstance(coeff, list)
    fact, answer = 1, 0
    for i, value in enumerate(coeff):
        if i:
            fact = fact * i % MOD
        answer += fact * value
    return answer % MOD


if __name__ == '__main__':
    print(solve(list(map(int, input().split()))))
