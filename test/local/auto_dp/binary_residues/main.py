import sys

from cplib.tools.auto_dp import auto_dp


def naive(x: int) -> list[int]:
    counts = [0, 0, 0]
    if '11' not in bin(x):
        counts[x.bit_count() % 3] = 1
    return counts


def solve(inp: str) -> str:
    # Valid prefixes need only the last bit and the residue. An invalid
    # prefix contributes the zero vector for every continuation.
    r = auto_dp(naive, kind='digits', base=2, output='vector', dimension_bound=6)
    assert r.status == 'PROVEN', r.report()
    lines = iter(inp.splitlines())
    answers: list[str] = []
    for _ in range(int(next(lines))):
        left, right, k = map(int, next(lines).split())
        counts = r.sum_ranges((left, right), inclusive=True)
        assert isinstance(counts, list)
        answers.append(str(counts[k]))
    return '\n'.join(answers) + '\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
