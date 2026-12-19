import sys

from cplib.tools.auto_dp import auto_dp


def naive(word: str) -> int:
    return sum(a == b == '1' for a, b in zip(word, word[1:]))


def solve(inp: str) -> str:
    # For score t and last bit b (initially 0), appending x adds b * x.
    # The five quantities 1, t, t^2, b, t * b therefore update linearly.
    r = auto_dp(naive, '01', kind='word', moments=2, dimension_bound=5)
    assert r.status == 'PROVEN', r.report()
    sums = r.sum_choices(inp.strip(), choices={'?': '01'})
    assert isinstance(sums, list)
    return f'{sums[1]} {sums[2]}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
