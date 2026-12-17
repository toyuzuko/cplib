# verification-helper: PROBLEM https://atcoder.jp/contests/ndpc/tasks/ndpc2026_m

from cplib.mathematics import TreeAutomaton
from cplib.tools.auto_dp import DPSearchResult, auto_dp

MOD = 998244353


def naive(tree: str) -> int:
    # In a postfix concatenation tree, the leaves are in reading order.
    return int(tree.replace('*', '')) % MOD


def fit() -> DPSearchResult:
    # The value, 10 ** length and a constant combine bilinearly.
    return auto_dp(naive, '01', kind='tree', dimension_bound=3, mod=MOD)


def solve(n: int, s: str) -> int:
    rule = fit()
    model = rule.automaton
    assert isinstance(model, TreeAutomaton), rule.report()
    # At fixed length, states are affine in the block value. Probe all
    # four pairs of 0 and 1 to specialize each join to p * left + right.
    zero, one = list(model.leaves['0']), list(model.leaves['1'])
    scale: list[int] = []
    for _ in range(n):
        p = model.output(model.combine(one, zero))
        assert model.output(model.combine(one, one)) == (p + 1) % MOD
        zero, one = model.combine(zero, zero), model.combine(zero, one)
        assert (model.output(zero), model.output(one)) == (0, 1)
        scale.append(p)

    # Process low bits first. In each pair, all submasks of the left
    # half precede those of the right half. The two lengths agree.
    values = list(map(int, s))
    for k in range(n):
        bit = 1 << k
        factors = [scale[i.bit_count()] for i in range(bit)]
        for start in range(0, 1 << n, 2 * bit):
            for i in range(bit):
                j = start + i
                values[j + bit] = (values[j] * factors[i] + values[j + bit]) % MOD
    return sum(x ^ i for i, x in enumerate(values))


if __name__ == '__main__':
    print(solve(int(input()), input().strip()))
