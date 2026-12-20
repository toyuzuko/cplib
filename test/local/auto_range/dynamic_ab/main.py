import sys

from cplib.tools.auto_dp import auto_range


def naive(s: str) -> int:
    return sum(x == 'a' and y == 'b' for x, y in zip(s, s[1:]))


def solve(inp: str) -> str:
    word, _, *queries = inp.splitlines()
    # A constant, the last-letter indicator and the running count suffice.
    result = auto_range(naive, 'ab', update='set', dimension_bound=3)
    assert result.status == 'PROVEN', result.report()
    tree = result.segment_tree(word)
    answers: list[str] = []
    for line in queries:
        t, i, x = line.split()
        if t == '1':
            tree.set(int(i), x)
        else:
            answers.append(str(tree.evaluate(int(i), int(x))))
    return '\n'.join(answers) + '\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
