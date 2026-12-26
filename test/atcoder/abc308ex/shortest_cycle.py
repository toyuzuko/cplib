# verification-helper: PROBLEM https://atcoder.jp/contests/abc308/tasks/abc308_h

from cplib.graph import Graph, Node, Weight, shortest_cycle_through
from cplib.tools.fastio import FastIO

N, M = FastIO.read_ints(2)
graph = Graph(N)
for _ in range(M):
    a, b, c = FastIO.read_ints(3)
    graph.add_edge(Node(a - 1), Node(b - 1), Weight(c))

answer = Graph.dst_inf
for i in range(N):
    root = Node(i)
    if graph.deg[root] < 3:
        continue
    cycle = shortest_cycle_through(graph, root)
    if cycle is None:
        continue
    # A chord can also serve as a tail candidate. In that case we can
    # shorten the cycle along the chord and keep one edge of the removed arc.
    first, last = cycle.edges[0], cycle.edges[-1]
    tail = min(graph.wt[e] for _, e in graph.graph[root] if e != first and e != last)
    answer = min(answer, Weight(cycle.weight + tail))
    # Only the two edges already used at root can improve the tail cost.
    for e in (first, last):
        if cycle.weight + graph.wt[e] >= answer:
            continue
        other = shortest_cycle_through(graph, root, exclude_edge=e)
        if other is not None:
            answer = min(answer, Weight(other.weight + graph.wt[e]))
FastIO.writeln(str(answer if answer < Graph.dst_inf else -1))
