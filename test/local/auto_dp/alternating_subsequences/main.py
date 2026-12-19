import sys

from cplib.tools.auto_dp import auto_dp


def naive(word: str) -> int:
    return int(bool(word) and all(a != b for a, b in zip(word, word[1:])))


def solve(inp: str) -> str:
    # The alphabet selects a word model. Valid prefixes are empty, end in
    # A or end in B. An invalid prefix contributes zero for every suffix.
    r = auto_dp(naive, 'AB', kind='auto', dimension_bound=3)
    assert (r.method, r.status) == ('word', 'PROVEN'), r.report()
    return f'{r.sum_subsequences(inp.strip())}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
