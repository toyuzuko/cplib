# verification-helper: PROBLEM https://judge.yosupo.jp/problem/shortest_path

from collections.abc import Iterator

from cplib.graph import CSRGraph, Node, Weight, shortest_path
from cplib.tools.fastio import FastIO


def read_edges(m: int) -> Iterator[tuple[Node, Node, Weight]]:
    for _ in range(m):
        u = Node(FastIO.read_int())
        v = Node(FastIO.read_int())
        w = Weight(FastIO.read_int())
        yield u, v, w


N, M, s, t = FastIO.read_ints(4)
graph = CSRGraph(N, read_edges(M), is_directed=True)
try:
    result = shortest_path(graph, Node(s), Node(t))
except ValueError:
    FastIO.writeln('-1')
else:
    FastIO.writeln(f'{result.distance} {len(result.path) - 1}')
    for u, v in zip(result.path, result.path[1:]):
        FastIO.writeln(f'{u} {v}')
