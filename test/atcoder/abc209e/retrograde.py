# verification-helper: PROBLEM https://atcoder.jp/contests/abc209/tasks/abc209_e

from cplib.graph import CSRGraph, Node, retrograde_analysis


ids: dict[str, Node] = {}
edges: list[tuple[Node, Node]] = []
for _ in range(int(input())):
    word = input()
    start = ids.setdefault(word[:3], Node(len(ids)))
    end = ids.setdefault(word[-3:], Node(len(ids)))
    edges.append((start, end))

game = CSRGraph(len(ids), edges, is_directed=True)
result = retrograde_analysis(game)
# The suffix after Takahashi's first word is Aoki's turn.
names = ('Takahashi', 'Draw', 'Aoki')
for _, target in edges:
    print(names[result.outcome[target] + 1])
