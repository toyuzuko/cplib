import sys

from cplib.tools.auto_dp import auto_dp


def naive(edges: list[tuple[int, int]]) -> int:
    total = 0
    for mask in range(1 << len(edges)):
        used: set[int] = set()
        for i, (u, v) in enumerate(edges):
            if mask >> i & 1:
                if u in used or v in used:
                    break
                used.update((u, v))
        else:
            total += 1
    return total


def solve(inp: str) -> str:
    lines = iter(inp.splitlines())
    n = int(next(lines))
    edges: list[tuple[int, int]] = []
    for _ in range(n - 1):
        u, v = map(int, next(lines).split())
        edges.append((u - 1, v - 1))

    # Track matchings with the root free or matched. Joining two trees
    # may use the connecting edge only when both roots are free.
    r = auto_dp(naive, kind='tree', tree_format='edges', dimension_bound=2)
    assert r.status == 'PROVEN', r.report()
    return f'{r.evaluate(edges)}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
