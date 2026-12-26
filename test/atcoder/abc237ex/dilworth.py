# verification-helper: PROBLEM https://atcoder.jp/contests/abc237/tasks/abc237_h

from cplib.graph import Graph, Node, dilworth
from cplib.string import PalindromicTree
from cplib.tools.fastio import FastIO

tree = PalindromicTree(FastIO.read())
graph = Graph(len(tree) - 2, is_directed=True)
for v in range(2, len(tree)):
    # A proper subpalindrome is inside the inner substring or touches an
    # endpoint. In the latter case it is also a palindromic suffix.
    for u in (tree.parent[v], tree.link[v]):
        if u >= 2:
            graph.add_edge(Node(u - 2), Node(v - 2))
FastIO.writeln(str(dilworth(graph).width))
