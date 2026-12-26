"""Translate rooted ordered trees at the boundaries of postfix inference."""

from collections.abc import Callable, Collection, Iterable, Iterator, Mapping
from operator import index
from typing import Any, Generic, Literal, TypeVar, cast

from cplib.mathematics._alphabet import Symbol, distinct_symbols

GraphFormat = Literal['adjacency', 'edges', 'parent']
TreeFormat = Literal['postfix', 'adjacency', 'edges', 'parent']
GraphTree = Iterable[int | Iterable[Any]]
_Value = TypeVar('_Value')


def tree_case_counts(vertices: int, edges: int, limit: int, cap: int) -> Iterator[tuple[int, int]]:
    """Yield edge count and cumulative number of trees for each affordable layer."""
    total = layer = vertices
    for n in range(1, limit+1):
        # Layer n has Catalan(n) * vertices**(n+1) * edges**n trees.
        layer = layer*(4*n-2)*vertices*edges//(n+1)
        total += layer
        if total > cap:
            break
        yield n, total


def check_tree_format(fmt: TreeFormat) -> None:
    if fmt not in ('postfix', 'adjacency', 'edges', 'parent'):
        raise ValueError('unknown tree_format')


def _rooted_graph(
    tree: GraphTree, fmt: GraphFormat, root: int | None, ops: Collection[Symbol],
) -> tuple[list[list[tuple[int, Symbol]]], int]:
    labelled = len(ops) > 1
    default = next(iter(ops))

    def neighbour(entry: Any) -> tuple[int, Symbol]:
        if not labelled:
            return index(entry), default
        v, label = entry
        if label not in ops:
            raise ValueError('unknown edge label')
        return index(v), label

    data: list[Any] = list(tree)
    n = len(data) + int(fmt == 'edges')
    if fmt == 'adjacency':
        graph = [[neighbour(entry) for entry in row] for row in data]
    else:
        graph: list[list[tuple[int, Symbol]]] = [[] for _ in range(n)]
        parent_root = None
        for i, item in enumerate(data):
            if fmt == 'parent':
                if labelled:
                    u, label = item
                else:
                    u, label = item, default
                a, b = index(u), i
                if a == -1:
                    if parent_root is not None or (labelled and label is not None):
                        raise ValueError('expected one root without an incoming edge')
                    parent_root = i
                    continue
            elif labelled:
                u, v, label = item
                a, b = index(u), index(v)
            else:
                u, v = item
                a, b, label = index(u), index(v), default
            if not (0 <= a < n and 0 <= b < n):
                raise ValueError('vertex outside the tree')
            if label not in ops:
                raise ValueError('unknown edge label')
            graph[a].append((b, label))
            graph[b].append((a, label))
        if fmt == 'parent':
            if parent_root is None:
                raise ValueError('expected exactly one root with parent -1')
            if root is not None and index(root) != parent_root:
                raise ValueError('root disagrees with parent array')
            root = parent_root
    return graph, 0 if root is None else index(root)


def graph_steps(
    tree: GraphTree, fmt: GraphFormat, leaves: Collection[Symbol], ops: Collection[Symbol],
    root: int | None = None, labels: Iterable[Symbol] | None = None,
) -> Iterator[tuple[bool, Symbol]]:
    """Yield (is_vertex, label) in postfix order, preserving the given child order."""
    for vertex, label in indexed_graph_steps(tree, fmt, leaves, ops, root, labels):
        yield vertex >= 0, label


def indexed_graph_steps(
    tree: GraphTree, fmt: GraphFormat, leaves: Collection[Symbol], ops: Collection[Symbol],
    root: int | None = None, labels: Iterable[Symbol] | None = None,
) -> Iterator[tuple[int, Symbol]]:
    """Keep the original vertex number for each leaf. A join has index -1."""
    try:
        if labels is None and len(leaves) > 1:
            tree, labels = cast(tuple[GraphTree, Iterable[Symbol]], tree)
        graph, r = _rooted_graph(tree, fmt, root, ops)
        n = len(graph)
        values = [next(iter(leaves))]*n if labels is None else list(labels)
        if len(values) != n or any(c not in leaves for c in values):
            raise ValueError('expected one known label per vertex')
    except (TypeError, ValueError) as exc:
        raise ValueError(f'invalid {fmt} tree: {exc}') from exc
    if not 0 <= r < n:
        raise ValueError('invalid tree root')
    parent = [-2] * n
    parent[r] = -1
    incoming = [next(iter(ops))]*n
    stack = [r]
    while stack:
        u = stack.pop()
        if u < 0:
            yield -1, incoming[~u]
            continue
        yield u, values[u]
        back = 0
        for v, label in reversed(graph[u]):
            if not 0 <= v < n:
                raise ValueError('vertex outside the tree')
            if v == parent[u]:
                if label != incoming[u]:
                    raise ValueError('edge labels disagree between directions')
                back += 1
            elif parent[v] != -2:
                raise ValueError('cycle or repeated edge')
            else:
                parent[v] = u
                incoming[v] = label
                # Join this child before starting its next sibling.
                stack.extend((~v, v))
        if back != int(u != r):
            raise ValueError('expected each edge once in each direction')
    if -2 in parent:
        raise ValueError('disconnected tree')


class GraphCodec(Generic[Symbol]):
    """Give vertices and edges disjoint internal IDs even when their labels overlap."""

    def __init__(self, fmt: GraphFormat, leaves: Iterable[Symbol], ops: Iterable[Symbol]) -> None:
        check_tree_format(fmt)
        self.fmt: GraphFormat = fmt
        self.text = isinstance(leaves, str)
        self.leaves = distinct_symbols(leaves)
        self.ops = distinct_symbols(ops)
        self.vertices = {v: i for i, v in enumerate(self.leaves)}
        self.edges = {e: ~i for i, e in enumerate(self.ops)}

    def default_nodes(self, limit: int, cap: int) -> int:
        if len(self.leaves) == len(self.ops) == 1:
            return limit
        counts = tree_case_counts(len(self.leaves), len(self.ops), limit, cap)
        return max((n for n, _ in counts), default=0)

    def restore(self, values: Mapping[int, _Value]) -> dict[Symbol, _Value]:
        """Restore public keys after fitting the vertex vectors or edge tensors."""
        return {(self.leaves[i] if i >= 0 else self.ops[~i]): v for i, v in values.items()}

    def encode(self, tree: GraphTree) -> tuple[int, ...]:
        return tuple((self.vertices if vertex else self.edges)[label]
                     for vertex, label in graph_steps(tree, self.fmt, self.vertices, self.edges))

    def oracle(self, naive: Callable[..., _Value]) -> Callable[[tuple[int, ...]], _Value]:
        def solve(word: tuple[int, ...]) -> _Value:
            # Leaves occur in preorder. A join attaches the right root to the left root.
            labels: list[Symbol] = []
            parent: list[int] = []
            incoming: list[Symbol | None] = []
            stack: list[int] = []
            for token in word:
                if token >= 0:
                    stack.append(len(parent))
                    labels.append(self.leaves[token])
                    parent.append(-1)
                    incoming.append(None)
                else:
                    child = stack.pop()
                    parent[child] = stack[-1]
                    incoming[child] = self.ops[~token]
            weighted = len(self.ops) > 1
            tree: GraphTree
            if self.fmt == 'parent':
                tree = list(zip(parent, incoming)) if weighted else parent
            elif self.fmt == 'edges':
                tree = [(parent[v], v, incoming[v]) if weighted else (parent[v], v)
                        for v in range(1, len(parent))]
            else:
                graph: list[list[Any]] = [[] for _ in parent]
                for v in range(1, len(parent)):
                    u = parent[v]
                    graph[u].append((v, incoming[v]) if weighted else v)
                    graph[v].append((u, incoming[v]) if weighted else u)
                tree = graph
            if len(self.leaves) == 1:
                return naive(tree)
            return naive(tree, ''.join(cast(list[str], labels)) if self.text else tuple(labels))
        return solve
