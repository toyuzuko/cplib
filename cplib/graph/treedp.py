"""All-roots tree DP and fixed-topology DP with vertex and edge updates."""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import Generic, TypeVar

from cplib.graph.base import EdgeNum, Node
from cplib.graph.core import Tree
from cplib.graph.treedecomp import HeavyLightDecomposition
from cplib.tools.type import ValueT, VertexValueT, EdgeValueT

__all__ = ['rerooting_dp', 'FixedRootTreeDP']


TransformT = TypeVar('TransformT')


def rerooting_dp(tree: Tree, ie: ValueT, merge: Callable[[ValueT, ValueT], ValueT], put_edge: Callable[[ValueT, EdgeNum], ValueT], put_vertex: Callable[[ValueT, Node], ValueT]) -> list[ValueT]:
    """Compute all-roots DP values with the rerooting technique.

    Args:
        tree: Built rooted tree on which to run rerooting.
        ie: Identity element for ``merge``.
        merge: Associative operation on neighbor contributions, folded in
            adjacency-list order. Commutativity is not required.
        put_edge: Maps one child DP value across an incident edge.
        put_vertex: Finalizes the merged contribution at one vertex.

    Returns:
        list[ValueT]: DP answer when each vertex is treated as the root,
        independent of the root used to build ``tree``.

    Notes:
        Each edge contributes once in each direction. Callbacks must not
        mutate their arguments because vertices may share intermediate values.

    Raises:
        ValueError: If ``tree`` has not been built yet.

    Time Complexity:
        - ``O(n)``, assuming each callback runs in ``O(1)``

    Space Complexity:
        - ``O(n)``

    Complexity Notation:
        ``n`` is the number of vertices.

    Examples:
        >>> tree = Tree(3)
        >>> tree.add_edge(0, 1)
        >>> tree.add_edge(1, 2)
        >>> tree.build(0)
        >>> rerooting_dp(tree, 0, max, lambda value, _edge: value + 1, lambda value, _vertex: value)
        [2, 1, 2]
    """
    if tree.root == -1:
        raise ValueError('This tree has not been built yet')
    dp = [ie] * tree.n
    adj, parents, edges = tree.tree, tree.par_v, tree.par_e
    # Tree.build appends siblings consecutively in adjacency order.
    # Prepend each contribution in reverse order, even for noncommutative merge.
    last_parent = -1
    for v in reversed(tree.ord):
        p = parents[v]
        if p == -1:
            break
        x = dp[v] = put_edge(put_vertex(dp[v], v), edges[v])
        dp[p] = merge(x, dp[p]) if p == last_parent else x
        last_parent = p

    # On entry, dp[v] holds the incoming contribution from the parent
    # (all children for the root). Each child slot still points toward v.
    for v in tree.ord:
        p, row = parents[v], adj[v]
        degree = len(row)
        if degree <= 1:
            if p == -1 and row:
                a, e = row[0]
                dp[a] = put_edge(put_vertex(ie, v), e)
            dp[v] = put_vertex(dp[v], v)
            continue
        if degree == 2:
            (a, e), (b, f) = row
            x = dp[v] if a == p else dp[a]
            y = dp[v] if b == p else dp[b]
            if a != p:
                dp[a] = put_edge(put_vertex(y, v), e)
            if b != p:
                dp[b] = put_edge(put_vertex(x, v), f)
            dp[v] = put_vertex(merge(x, y), v)
            continue

        # prefix[i] includes neighbor i. Save each incoming value before
        # replacing it with the outgoing value during the suffix scan.
        a = row[0][0]
        x = dp[v] if a == p else dp[a]
        prefix = [x] * (degree - 1)
        for i in range(1, degree - 1):
            a = row[i][0]
            x = prefix[i] = merge(x, dp[v] if a == p else dp[a])
        a, e = row[-1]
        suffix = dp[v] if a == p else dp[a]
        answer = put_vertex(merge(x, suffix), v)
        if a != p:
            dp[a] = put_edge(put_vertex(x, v), e)
        for i in range(degree - 2, 0, -1):
            a, e = row[i]
            x = dp[v] if a == p else dp[a]
            if a != p:
                dp[a] = put_edge(put_vertex(merge(prefix[i - 1], suffix), v), e)
            suffix = merge(x, suffix)
        a, e = row[0]
        if a != p:
            dp[a] = put_edge(put_vertex(suffix, v), e)
        dp[v] = answer
    return dp


class FixedRootTreeDP(Generic[VertexValueT, EdgeValueT, ValueT, TransformT]):
    """
    Maintain a DP under vertex and edge updates on a fixed rooted tree.

    The tree topology and represented root are fixed after construction.
    ``merge`` must form a commutative group with ``value_identity`` and ``inv``;
    updates remove old contributions without preserving their positions.

    This structure is for tree DP problems where each vertex combines:

    1. its own vertex payload,
    2. the contributions of all light children merged into one value, and
    3. the contribution coming from the heavy child chain, represented as a transform.

    Each heavy path has its own binary tree of transforms. A vertex's weight
    counts itself and all vertices in its light subtrees. Balancing by this
    weight bounds the total number of compositions per update by ``O(log n)``.
    Light-edge contributions are cached. Keep the input tree fixed and use
    callbacks that do not mutate their arguments.

    The expected interpretation of the callbacks is:

    - ``put_vertex(vertex_value, vertex) -> ValueT``:
      converts the local value of one vertex into the base DP value at that vertex.
    - ``put_edge(child_value, edge_value, edge_id) -> ValueT``:
      converts a child subtree value into the contribution seen from its parent.
    - ``merge(left, right) -> ValueT``:
      combines contributions with a commutative group operation.
    - ``inv(value) -> ValueT``:
      removes an old contribution from a merged value.
    - ``make_transform(...) -> TransformT``:
      builds the heavy-path transition stored at one vertex.
    - ``compose`` and ``apply``:
      combine and evaluate heavy-path transitions.

    Typical use cases include fixed-root path-composite sums, affine DP on
    rooted trees, and any setting where one child can be treated specially and
    the remaining children can be merged independently.

    Space Complexity:
        - ``O(n)``

    Complexity Notation:
        ``n`` is the number of vertices. Each callback is assumed to run in
        ``O(1)``.

    Examples:
        >>> tree = Tree(3)
        >>> tree.add_edge(0, 1)
        >>> tree.add_edge(1, 2)
        >>> tree.build()
        >>> from operator import add, neg
        >>> dp = FixedRootTreeDP(
        ...     tree, [1, 2, 3], [4, 5], value_identity=0, merge=add, inv=neg,
        ...     put_vertex=lambda value, v: value, put_edge=lambda s, w, e: s + w,
        ...     transform_identity=0, compose=add, apply=add,
        ...     make_transform=lambda value, base, v, w, e: base + (w or 0),
        ... )
        >>> dp.set_vertex(2, 6)
        >>> dp.subtree_value(1), dp.tree_value()
        (13, 18)
    """

    def __init__(self, tree: Tree,
                 vertex_values: Sequence[VertexValueT],
                 edge_values: Sequence[EdgeValueT],
                 value_identity: ValueT,
                 merge: Callable[[ValueT, ValueT], ValueT],
                 inv: Callable[[ValueT], ValueT],
                 put_vertex: Callable[[VertexValueT, Node], ValueT],
                 put_edge: Callable[[ValueT, EdgeValueT, EdgeNum], ValueT],
                 transform_identity: TransformT,
                 compose: Callable[[TransformT, TransformT], TransformT],
                 apply: Callable[[TransformT, ValueT], ValueT],
                 make_transform: Callable[[VertexValueT, ValueT, Node, EdgeValueT | None, EdgeNum | None], TransformT]) -> None:
        """Preprocess one rooted tree for dynamic fixed-root DP queries.

        Args:
            tree: Built rooted tree. The root of ``tree`` is the fixed root of
                the maintained DP.
            vertex_values: Initial payload for each vertex in vertex index order.
            edge_values: Initial payload for each edge in edge index order.
            value_identity: Identity element of ``merge``.
            merge: Binary operation used to combine child contributions of type
                ``ValueT``. Must be associative and commutative, with identity
                ``value_identity`` and inverse ``inv``.
            inv: Inverse operation for ``merge`` used when one old contribution
                must be removed from an already-merged light-child aggregate.
            put_vertex: Converts one vertex payload into the base DP value of
                that vertex before child contributions are added.
            put_edge: Converts a child subtree value into the contribution that
                enters the parent through one edge.
            transform_identity: Identity element of ``compose``.
            compose: Associative composition of heavy-path transforms.
                ``compose(upper, lower)`` applies ``lower`` first, then ``upper``.
            apply: Evaluates a composed heavy-path transform on a ``ValueT`` value.
            make_transform: Builds the transform stored at one vertex. Its
                arguments are:
                1. the payload of the vertex itself,
                2. the vertex base from ``put_vertex`` merged with the
                   contributions of all light children,
                3. the vertex index,
                4. the payload of the heavy edge, or ``None`` if there is no
                   heavy child,
                5. the heavy edge index, or ``None`` if there is no heavy child.
                Applying the transform to a heavy-child DP value must merge
                its ``put_edge`` contribution with argument 2. With no heavy
                child, applying it to ``value_identity`` must yield argument 2.

        Raises:
            ValueError: If ``tree`` has not been built yet.
            ValueError: If ``vertex_values`` or ``edge_values`` has a wrong length.

        Returns:
            ``None``.

        Time Complexity:
            O(n)
        """
        if tree.root == -1:
            raise ValueError('tree must be built before constructing FixedRootTreeDP')
        if len(vertex_values) != tree.n:
            raise ValueError('vertex_values must contain exactly tree.n elements')
        if len(edge_values) != tree.m:
            raise ValueError('edge_values must contain exactly tree.m elements')

        self.tree = tree
        self.n = tree.n
        self.value_identity = value_identity
        self.merge = merge
        self.inv = inv
        self.put_vertex = put_vertex
        self.put_edge = put_edge
        self.transform_identity = transform_identity
        self.compose = compose
        self.apply = apply
        self.make_transform = make_transform

        self.vertex_values = list(vertex_values)
        self.edge_values = list(edge_values)

        self.hld = HeavyLightDecomposition(tree)
        self.parent = tree.par_v
        self.parent_edge = self.edge_to_child = tree.par_e
        self.heavy = self.hld.nxt
        self.top = self.hld.top
        self.position = self.hld.id
        self.edge_child = [child for _, child in tree.edges]

        self.vertex_base = [put_vertex(value, Node(v)) for v, value in enumerate(self.vertex_values)]
        self.light_value = self.vertex_base.copy()
        self.chain_value = [value_identity] * self.n
        self._contribution = [value_identity] * self.n

        # Vertices are leaves. Internal nodes are appended after both children.
        self._data = [transform_identity] * self.n
        self._up = [-1] * self.n
        self._left = [-1] * self.n
        self._right = [-1] * self.n

        # Every light subtree has already contributed when we build a path.
        for head in reversed(tree.ord):
            if self.top[head] != head:
                continue
            if self.heavy[head] == -1:
                result = self.light_value[head]
            else:
                root = self._build_chain(head)
                result = apply(self._data[root], value_identity)
            self.chain_value[head] = result
            parent = self.parent[head]
            if parent != -1:
                edge = self.parent_edge[head]
                contribution = put_edge(result, self.edge_values[edge], edge)
                self._contribution[head] = contribution
                self.light_value[parent] = merge(self.light_value[parent], contribution)

    def _build_transform(self, vertex: Node) -> TransformT:
        heavy = self.heavy[vertex]
        if heavy == -1:
            return self.make_transform(self.vertex_values[vertex], self.light_value[vertex], vertex, None, None)
        edge = self.parent_edge[heavy]
        return self.make_transform(self.vertex_values[vertex], self.light_value[vertex], vertex, self.edge_values[edge], edge)

    def _join(self, left: int, right: int) -> int:
        node = len(self._up)
        self._up[left] = self._up[right] = node
        self._up.append(-1)
        self._left.append(left)
        self._right.append(right)
        self._data.append(self.compose(self._data[left], self._data[right]))
        return node

    def _build_chain(self, head: Node) -> int:
        # The intervals [size[heavy], size[v]) partition [0, size[head]).
        # Build a radix tree of their doubled midpoints in path order.
        # A leaf of weight w has depth O(1 + log(size[head] / w)).
        # Across a light edge the next w includes this entire path's subtree,
        # so the logarithms telescope on the way to the root.
        size = self.tree.size
        stack: list[int] = []
        levels: list[int] = []
        v = head
        previous = 0
        while v != -1:
            self._data[v] = self._build_transform(v)
            heavy = self.heavy[v]
            midpoint = size[v] + (size[heavy] if heavy != -1 else 0)
            if stack:
                # Finish lower splits before starting a higher one.
                level = (previous ^ midpoint).bit_length()
                while levels and levels[-1] < level:
                    levels.pop()
                    right = stack.pop()
                    stack[-1] = self._join(stack[-1], right)
                levels.append(level)
            stack.append(v)
            previous = midpoint
            v = heavy
        while len(stack) > 1:
            right = stack.pop()
            stack[-1] = self._join(stack[-1], right)
        return stack[0]

    def _replace_light(self, head: Node) -> Node:
        edge = self.parent_edge[head]
        new = self.put_edge(self.chain_value[head], self.edge_values[edge], edge)
        old = self._contribution[head]
        if new == old:
            return Node(-1)
        self._contribution[head] = new
        parent = self.parent[head]
        self.light_value[parent] = self.merge(self.merge(self.light_value[parent], self.inv(old)), new)
        return parent

    def _propagate(self, vertex: Node) -> None:
        up, left, right = self._up, self._left, self._right
        data, compose = self._data, self.compose
        while vertex != -1:
            head = self.top[vertex]
            if self.heavy[head] == -1:
                new = self.light_value[head]
            else:
                data[vertex] = self._build_transform(vertex)
                node: int = vertex
                while up[node] != -1:
                    node = up[node]
                    data[node] = compose(data[left[node]], data[right[node]])
                new = self.apply(data[node], self.value_identity)
            if new == self.chain_value[head]:
                return
            self.chain_value[head] = new
            if head == self.tree.root:
                return
            vertex = self._replace_light(head)

    def set_vertex(self, vertex: int, value: VertexValueT) -> None:
        """
        Overwrite one vertex payload and refresh dependent DP values.

        Args:
            vertex: Vertex to update.
            value: New payload stored at that vertex.

        Returns:
            ``None``.

        Time Complexity:
            O(log n)
        """
        old_base = self.vertex_base[vertex]
        self.vertex_values[vertex] = value
        new_base = self.put_vertex(value, Node(vertex))
        self.vertex_base[vertex] = new_base
        self.light_value[vertex] = self.merge(self.merge(self.light_value[vertex], self.inv(old_base)), new_base)
        self._propagate(Node(vertex))

    def get_vertex(self, vertex: int) -> VertexValueT:
        """
        Return the currently stored payload of one vertex.

        Args:
            vertex: Vertex to query.

        Returns:
            VertexValueT: Payload currently associated with ``vertex``.

        Time Complexity:
            O(1)
        """
        return self.vertex_values[vertex]

    def set_edge(self, edge_id: int, value: EdgeValueT) -> None:
        """
        Overwrite one edge payload and refresh dependent DP values.

        Args:
            edge_id: Edge to update.
            value: New payload stored on that edge.

        Returns:
            ``None``.

        Time Complexity:
            O(log n)
        """
        child = self.edge_child[edge_id]
        self.edge_values[edge_id] = value
        if self.top[child] == child:
            self._propagate(self._replace_light(child))
        else:
            self._propagate(self.parent[child])

    def get_edge(self, edge_id: int) -> EdgeValueT:
        """
        Return the currently stored payload of one edge.

        Args:
            edge_id: Edge to query.

        Returns:
            EdgeValueT: Payload currently associated with ``edge_id``.

        Time Complexity:
            O(1)
        """
        return self.edge_values[edge_id]

    def subtree_value(self, vertex: int) -> ValueT:
        """
        Return the current DP value of the subtree rooted at ``vertex``.

        The root stays fixed. The incoming parent edge is excluded.
        At a heavy-path head the cached result is available in ``O(1)``.

        Args:
            vertex: Root of the queried subtree.

        Returns:
            ValueT: DP value currently assigned to the subtree of ``vertex``.

        Time Complexity:
            O(log n)
        """
        if self.top[vertex] == vertex:
            return self.chain_value[vertex]
        # Only right siblings belong to the suffix starting at vertex.
        up, left, right = self._up, self._left, self._right
        data, compose = self._data, self.compose
        result = data[vertex]
        while up[vertex] != -1:
            parent = up[vertex]
            if left[parent] == vertex:
                result = compose(result, data[right[parent]])
            vertex = parent
        return self.apply(result, self.value_identity)

    def tree_value(self) -> ValueT:
        """
        Return the current DP value of the whole tree.

        Returns:
            ValueT: DP value at the fixed root of ``tree``.

        Time Complexity:
            O(1)
        """
        return self.chain_value[self.tree.root]
