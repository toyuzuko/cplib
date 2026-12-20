import sys

from cplib.tools.auto_qubo import auto_qubo


def solve(inp: str) -> str:
    n, *weights = map(int, inp.split())
    edges = ((i, i+d, lambda x, y, w=w: w * (x != y))
             for i in range(n) for d, w in enumerate(weights[3*i:3*i+3], 1) if i+d < n)
    # Consecutive groups of four form the bags. Triangles prevent a minimum cut.
    result = auto_qubo(n, pairwise=edges, max_width=3, max_sat_variables=0)
    assert (result.method, result.width) == ('treewidth_dp', 3), result.report()
    return f'{result.value}\n'


if __name__ == '__main__':
    sys.stdout.write(solve(sys.stdin.read()))
