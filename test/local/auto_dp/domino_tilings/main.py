import sys

from cplib.tools.auto_dp import auto_dp


def naive(n: int) -> int:
    # Number the cells down each column. Cover the first free cell.
    def count(free: int) -> int:
        if not free:
            return 1
        first = free & -free
        row = (first.bit_length() - 1) % 3
        ways = 0
        if row < 2 and free & (first << 1):
            ways += count(free ^ first ^ (first << 1))
        if free & (first << 3):
            ways += count(free ^ first ^ (first << 3))
        return ways

    return count((1 << (3 * n)) - 1)


def solve(inp: str) -> str:
    n = int(inp)
    # At a vertical cut only the three cells in the next column can be
    # occupied. The fixed transfer matrix therefore has at most 8 states.
    r = auto_dp(naive, kind='sequence', order_bound=8)
    assert r.status == 'PROVEN', r.report()
    return f'{r.evaluate(n)}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
