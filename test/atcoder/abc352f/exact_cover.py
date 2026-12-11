# verification-helper: PROBLEM https://atcoder.jp/contests/abc352/tasks/abc352_f

from cplib.optimization.exactcover import ExactCover
from cplib.tools.fastio import FastIO


n, m = FastIO.read_ints(2)
graph: list[list[tuple[int, int]]] = [[] for _ in range(n)]
for _ in range(m):
    a, b, delta = FastIO.read_ints(3)
    graph[b - 1].append((a - 1, delta))
    graph[a - 1].append((b - 1, -delta))

groups: list[dict[int, int]] = []
seen: set[int] = set()
for person in range(n):
    if person in seen:
        continue
    offsets = {person: 0}
    stack = [person]
    while stack:
        u = stack.pop()
        for v, delta in graph[u]:
            if v not in offsets:
                offsets[v] = offsets[u] + delta
                stack.append(v)
    seen.update(offsets)
    groups.append(offsets)

# Two or more isolated people can exchange ranks. Leave their slots empty
# during the search and fill them arbitrarily afterwards.
if sum(len(group) == 1 for group in groups) >= 2:
    groups = [group for group in groups if len(group) > 1]

placements: list[tuple[int, int, list[int]]] = []
for group_id, group in enumerate(groups):
    for shift in range(-min(group.values()), n - max(group.values())):
        slots = [len(groups) + shift + offset for offset in group.values()]
        placements.append((group_id, shift, [group_id, *slots]))


def find_cover(forbidden: int | None = None) -> list[int] | None:
    # Choose one placement per group. A rank can be occupied at most once.
    cover = ExactCover(len(groups), secondary=n)
    row_ids: list[int] = []
    for index, (_, _, columns) in enumerate(placements):
        if index != forbidden:
            cover.add_row(columns)
            row_ids.append(index)
    chosen = cover.solve()
    return None if chosen is None else [row_ids[row] for row in chosen]


answer = [-1] * n
first = find_cover()
assert first is not None  # The problem guarantees a consistent ranking.
for index in first:
    if find_cover(index) is None:
        # This placement occurs in every solution, fixing the entire group.
        group_id, shift, _ = placements[index]
        for person, offset in groups[group_id].items():
            answer[person] = 1 + shift + offset
FastIO.writeln(' '.join(map(str, answer)))
