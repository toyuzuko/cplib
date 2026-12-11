# verification-helper: PROBLEM https://atcoder.jp/contests/abc193/tasks/abc193_f

from cplib.graph.base import Capacity, Node
from cplib.graph.flow import MaximumFlow
from cplib.tools.fastio import FastIO


n = FastIO.read_int()
edge_count = 2 * n * (n - 1)
source, sink = Node(n * n), Node(n * n + 1)
network = MaximumFlow(n * n + 2)
fixed = Capacity(edge_count + 1)


def connect(u: Node, v: Node) -> None:
    network.add_edge(u, v, Capacity(1))
    network.add_edge(v, u, Capacity(1))


for i in range(n):
    for j, color in enumerate(FastIO.read()):
        cell = Node(i * n + j)
        # Flip alternate cells. A cut edge now means an originally
        # monochromatic pair, and fixed colors pin cells to opposite sides.
        if color != '?':
            if (color == 'B') ^ bool((i + j) % 2):
                network.add_edge(source, cell, fixed)
            else:
                network.add_edge(cell, sink, fixed)
        if j:
            connect(Node(cell - 1), cell)
        if i:
            connect(Node(cell - n), cell)

FastIO.writeln(str(edge_count - network.solve(source, sink).flow))
