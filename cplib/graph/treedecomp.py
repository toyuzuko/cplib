"""Static tree preprocessing: heavy-light and centroid decompositions, and LCA."""

from __future__ import annotations

from collections.abc import Callable, Iterator

from cplib.datastructure.sparsetable import SparseTable
from cplib.graph.base import Node
from cplib.graph.core import Tree
from cplib.tools.type import T

__all__ = ['HeavyLightDecomposition', 'CentroidDecomposition', 'SparseTableLCA', 'LinearTimeLCA']


class HeavyLightDecomposition:
    """
    Heavy-light decomposition of a built rooted tree.

    This structure linearizes the vertices of a rooted tree so that:

    - every rooted subtree becomes one contiguous half-open interval, and
    - every simple path can be decomposed into ``O(log n)`` contiguous segments.

    It exposes the standard arrays used by competitive-programming HLD code:

    - ``id[v]``:
      position of vertex ``v`` in heavy-light order.
    - ``rev[i]``:
      inverse map from heavy-light order back to the original vertex.
    - ``top[v]``:
      head vertex of the heavy path containing ``v``.
    - ``nxt[v]``:
      heavy child of ``v``, or ``-1`` if none exists.

    These arrays are typically used together with a Fenwick tree or segment
    tree placed on heavy-light order. Vertex IDs use ``Node``; positions and
    interval endpoints in heavy-light order use ``int``. The tree's edges
    and root must remain unchanged while this decomposition is in use.

    Space Complexity:
        - ``O(n)``

    Complexity Notation:
        ``n`` is the number of vertices.

    Args:
        tree: Tree object used by the data structure or algorithm.

    Raises:
        ValueError: If tree has not been built.

    Examples:
        >>> tree = Tree(3)
        >>> tree.add_edge(Node(0), Node(1))
        >>> tree.add_edge(Node(1), Node(2))
        >>> tree.build(Node(2))
        >>> hld = HeavyLightDecomposition(tree)
        >>> hld.get_vertex(0)
        2
        >>> hld.lca(Node(0), Node(1))
        1
        >>> hld.convert_array(['a', 'b', 'c'])
        ['c', 'b', 'a']
        >>> hld.subtree_range(Node(1))
        (1, 3)
        >>> list(hld.path_ranges(Node(0), Node(2)))
        [(0, 3)]
        >>> list(hld.path_ranges(Node(0), Node(2), edge_query=True))
        [(1, 3)]
        >>> list(hld.path_ranges(Node(0), Node(0), edge_query=True))
        [(3, 3)]
    """

    def __init__(self, tree: Tree) -> None:
        """Build the heavy-light decomposition of one rooted tree.

        Args:
            tree: Built rooted tree.

        Returns:
            None.

        Raises:
            ValueError: If ``tree`` has not been built yet.

        Time Complexity:
            O(n)
        """
        if tree.root == -1:
            raise ValueError('This tree has not been built yet')
        self.tree = tree
        self.n = tree.n
        self.id = [-1] * self.n
        self.top = [Node(-1)] * self.n
        self.top[tree.root] = tree.root
        self.nxt = [Node(-1)] * self.n
        self.rev = [Node(-1)] * self.n
        self._id = self.id
        self._top = self.top
        self._nxt = self.nxt
        self._rev = self.rev
        order, par, size = tree.ord, tree.par_v, tree.size
        pos, rev, top, nxt = self.id, self.rev, self.top, self.nxt
        # Siblings occur in adjacency order. Keep the first largest child.
        for i in range(1, self.n):
            v = order[i]
            p = par[v]
            if nxt[p] == -1 or size[v] > size[nxt[p]]:
                nxt[p] = v

        # Each parent precedes its children. Place the heavy child first
        # and fill the remaining interval from the right, in stack order.
        pos[tree.root] = 0
        rev[0] = tree.root
        end = size.copy()
        for i in range(1, self.n):
            v = order[i]
            p = par[v]
            if v == nxt[p]:
                j = pos[p] + 1
                top[v] = top[p]
            else:
                end[p] -= size[v]
                j = end[p]
                top[v] = v
            pos[v] = j
            rev[j] = v
            end[v] += j

    def lca(self, u: Node, v: Node) -> Node:
        """
        Return the lowest common ancestor of two vertices.

        Args:
            u: First vertex.
            v: Second vertex.

        Returns:
            Node: Original vertex ID of the lowest common ancestor.

        Time Complexity:
            O(log n)
        """
        while True:
            if self.id[u] > self.id[v]:
                u, v = v, u
            if self.top[u] == self.top[v]:
                return u
            v = self.tree.par_v[self.top[v]]

    def path_ranges(self, u: Node, v: Node, edge_query: bool = False) -> Iterator[tuple[int, int]]:
        """
        Yield heavy-light intervals covering the path from ``u`` to ``v``.

        The intervals cover the simple path without overlap. Their emission
        order and the increasing positions within each interval do not
        necessarily follow ``u -> v``. Use them for commutative aggregation
        or updates whose result does not depend on traversal order. For a
        directional, non-commutative fold, use ``TreePathQuery.path_prod``.

        In edge-query mode, each edge is stored at its child vertex's position
        relative to the built root. The LCA's position is excluded. The final
        interval can be empty; in particular, ``u == v`` yields one empty
        interval in edge-query mode.

        Args:
            u: One endpoint of the path.
            v: The other endpoint of the path.
            edge_query: Whether to encode the path as vertex intervals or edge
                intervals.

        Yields:
            tuple[int, int]: Half-open interval ``[l, r)`` in heavy-light order.

        Time Complexity:
            O(log n) to consume all intervals.

        Space Complexity:
            O(1) auxiliary space; collecting the intervals uses O(log n).
        """
        while True:
            if self.id[u] > self.id[v]:
                u, v = v, u
            if self.top[u] == self.top[v]:
                yield self.id[u] + edge_query, self.id[v] + 1
                return
            yield self.id[self.top[v]], self.id[v] + 1
            v = self.tree.par_v[self.top[v]]

    def subtree_range(self, v: Node) -> tuple[int, int]:
        """
        Return the half-open interval corresponding to one rooted subtree.

        Args:
            v: Root of the queried subtree.

        Returns:
            tuple[int, int]: Interval ``[l, r)`` such that the subtree of ``v``
            is exactly the vertices whose heavy-light positions lie in that range.
            The root is the one used when building the original tree. For
            edges wholly inside this subtree, use ``[l + 1, r)`` with each
            edge stored at its child vertex's position.

        Time Complexity:
            O(1)
        """
        return self.id[v], self.id[v] + self.tree.size[v]

    def dist(self, u: Node, v: Node) -> int:
        """
        Return the weighted distance between two vertices.

        Args:
            u: First vertex.
            v: Second vertex.

        Returns:
            int: Sum of edge weights on the path from ``u`` to ``v``.

        Time Complexity:
            O(log n)
        """
        return self.tree.cost[u] + self.tree.cost[v] - 2 * self.tree.cost[self.lca(u, v)]

    def hops(self, u: Node, v: Node) -> int:
        """
        Return the number of edges on the path between two vertices.

        Args:
            u: First vertex.
            v: Second vertex.

        Returns:
            int: Number of edges on the path from ``u`` to ``v``.

        Time Complexity:
            O(log n)
        """
        return self.tree.dep[u] + self.tree.dep[v] - 2 * self.tree.dep[self.lca(u, v)]

    def kth_ancestor(self, v: Node, k: int) -> Node:
        """Move k edges from v toward the root, returning -1 past the root.

        Edge weights are ignored. At k = 0 the answer is v.

        Raises:
            IndexError: If a vertex is out of range.
            ValueError: If k is negative.

        Time Complexity:
            O(log n)

        Examples:
            >>> tree = Tree(3)
            >>> tree.add_edge(0, 1, 8)
            >>> tree.add_edge(1, 2, 5)
            >>> tree.build()
            >>> hld = HeavyLightDecomposition(tree)
            >>> [hld.kth_ancestor(2, k) for k in range(4)]
            [2, 1, 0, -1]
        """
        if not 0 <= v < self.n:
            raise IndexError('vertex out of range')
        if k < 0:
            raise ValueError('k must be non-negative')
        depth = self.tree.dep[v] - k
        if depth < 0:
            return Node(-1)
        while self.tree.dep[self.top[v]] > depth:
            v = self.tree.par_v[self.top[v]]
        return self.rev[self.id[v] - (self.tree.dep[v] - depth)]

    def jump(self, u: Node, v: Node, k: int) -> Node:
        """Move k edges from u toward v, returning -1 past v.

        Edge weights are ignored. At k = 0 the answer is u.

        Raises:
            IndexError: If a vertex is out of range.
            ValueError: If k is negative.

        Time Complexity:
            O(log n)

        Examples:
            >>> tree = Tree(3)
            >>> tree.add_edge(0, 1)
            >>> tree.add_edge(0, 2)
            >>> tree.build()
            >>> hld = HeavyLightDecomposition(tree)
            >>> [hld.jump(1, 2, k) for k in range(4)]
            [1, 0, 2, -1]
        """
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise IndexError('vertex out of range')
        dep = self.tree.dep
        ancestor = self.lca(u, v)
        up = dep[u] - dep[ancestor]
        if k <= up:
            return self.kth_ancestor(u, k)
        remaining = up + dep[v] - dep[ancestor] - k
        return self.kth_ancestor(v, remaining) if remaining >= 0 else Node(-1)

    def convert_array(self, arr: list[T]) -> list[T]:
        """
        Permute a vertex-indexed array into heavy-light order.

        Args:
            arr: Array indexed by original vertex id.

        Returns:
            list[T]: Array reordered so index ``i`` corresponds to ``rev[i]``.

        Time Complexity:
            O(n)
        """
        return [arr[v] for v in self.rev]

    def get_vertex(self, i: int) -> Node:
        """
        Return the original vertex stored at one heavy-light position.

        Args:
            i: Position in heavy-light order, in ``[0, n)``.

        Returns:
            Node: Original vertex ID stored at position ``i``.

        Time Complexity:
            O(1)
        """
        return self.rev[i]


class CentroidDecomposition:
    """
    Centroid decomposition of a static tree.

    The decomposition recursively chooses one centroid for each remaining
    component and records the parent relation in the centroid tree. The fields
    exposed by this class are intended to support centroid-based data
    structures, especially those that need DFS order slices inside each
    decomposed component.

    Attributes:
        tree: Original tree.
        n: Number of vertices.
        root: First centroid selected, the root of the centroid tree.
        cdpar: Parent of each vertex in the centroid tree, or ``-1`` for the
            centroid-tree root.
        used: Whether a vertex has already been selected as a centroid.
        size: Temporary subtree sizes inside the current undecomposed component.
        par: Temporary parent array inside the current undecomposed component.
        dep: Temporary distance from the current component root.

    Space Complexity:
        - ``O(n)``

    Complexity Notation:
        ``n`` is the number of vertices.

    Args:
        tree: Tree object used by the data structure or algorithm.

    Examples:
        >>> tree = Tree(3)
        >>> tree.add_edge(0, 1)
        >>> tree.add_edge(1, 2)
        >>> tree.build()
        >>> cd = CentroidDecomposition(tree)
        >>> cd.cdpar
        [1, -1, 1]
        >>> cd.root, list(cd.ancestors(Node(2)))
        (1, [2, 1])
        >>> cd.centroid_lca(Node(0), Node(2))
        1
    """

    def __init__(self, tree: Tree) -> None:
        """Build the centroid decomposition of one rooted tree.

        Args:
            tree: Built rooted tree to decompose.

        Returns:
            None.

        Time Complexity:
            O(n log n)
        """
        self._build(tree)

    def _build(
        self,
        tree: Tree,
        process_centroid: Callable[[CentroidDecomposition, Node], None] | None = None,
        process_child: Callable[[CentroidDecomposition, Node, Node, int, int], None] | None = None,
    ) -> None:
        self.tree = tree
        self.n = n = tree.n
        self.cdpar = [Node(-1)] * n
        self.used = [False] * n
        self.dep = [0] * n
        # Starting at 0 fixes the choice when there are two centroids.
        # The decomposition overwrites its working arrays, so copy both.
        if tree.root == 0:
            self.size = tree.size.copy()
            self.par = tree.par_v.copy()
        else:
            self.size = [1] * n
            self.par = [Node(-1)] * n
            self._dfs(Node(0))
        self._used = self.used
        self._size = self.size
        self._par = self.par
        self._dep = self.dep
        self.root = self._get_centroid(Node(0))
        stack = [self.root]
        while stack:
            v = stack.pop()
            self.used[v] = True
            if self.size[v] == 1:
                self.par[v] = Node(-1)
                self.dep[v] = 0
                self.dfs_order = [v]
                self.subtree_idx = [1]
            else:
                self._dfs(v)
            if process_centroid is not None:
                process_centroid(self, v)
            order, starts = self.dfs_order, self.subtree_idx
            for i in range(len(starts) - 1):
                a = order[starts[i]]
                if process_child is not None:
                    process_child(self, v, a, starts[i], starts[i + 1])
                c = self._get_centroid(a)
                self.cdpar[c] = v
                stack.append(c)

    def _get_centroid(self, v: Node) -> Node:
        size, par, used, adj = self.size, self.par, self.used, self.tree.tree
        if size[v] <= 2:
            return v
        half = size[v] // 2
        while True:
            for a, _ in adj[v]:
                if a != par[v] and not used[a] and size[a] > half:
                    v = a
                    break
            else:
                return v

    def _dfs(self, r: Node) -> None:
        par, size, dep = self.par, self.size, self.dep
        used, adj = self.used, self.tree.tree
        par[r], size[r], dep[r] = Node(-1), 1, 0
        order: list[Node] = []
        starts: list[int] = []
        stack = [r]
        while stack:
            v = stack.pop()
            p = par[v]
            if p == r:
                starts.append(len(order))
            order.append(v)
            for a, _ in reversed(adj[v]):
                if a != p and not used[a]:
                    par[a], size[a], dep[a] = v, 1, dep[v] + 1
                    stack.append(a)
        starts.append(len(order))
        for i in range(len(order) - 1, 0, -1):
            v = order[i]
            size[par[v]] += size[v]
        self.dfs_order = order
        self.subtree_idx = starts

    @classmethod
    def build_with_callbacks(
        cls,
        tree: Tree,
        process_centroid: Callable[['CentroidDecomposition', Node], None] | None = None,
        process_child: Callable[['CentroidDecomposition', Node, Node, int, int], None] | None = None,
    ) -> 'CentroidDecomposition':
        """
        Build a centroid decomposition while invoking callbacks.

        Both callbacks are optional. For each centroid, ``process_centroid``
        runs first. Each consecutive pair of boundaries in ``cd.subtree_idx``
        gives a child interval ``[l, r)`` in ``cd.dfs_order``, with child root
        ``cd.dfs_order[l]``.

        The decomposition calls ``process_child`` in interval order, then
        records the centroid parent for that child component before moving
        to the next interval. The traversal arrays describe only the current
        component and are overwritten as the decomposition proceeds.

        Args:
            tree: Built rooted tree to decompose.
            process_centroid: Callback invoked once for every chosen centroid
                after the current component has been traversed. The arguments
                are the partially built decomposition object and the centroid
                vertex.
            process_child: Callback called as ``process_child(cd, centroid,
                child_root, l, r)`` for each child interval.

        Returns:
            CentroidDecomposition: Constructed decomposition object.

        Time Complexity:
            ``O(n log n)`` plus the total cost of all callback invocations.
        """
        cd = cls.__new__(cls)
        cd._build(tree, process_centroid, process_child)
        return cd

    def ancestors(self, v: Node) -> Iterator[Node]:
        """Yield the centroid-tree path from ``v`` to ``root``, including both endpoints.

        Args:
            v: Starting vertex.

        Yields:
            Each vertex on the path in upward order.

        Raises:
            IndexError: If ``v`` is outside ``[0, n)``.

        Time Complexity:
            O(log n)

        Space Complexity:
            O(1) auxiliary space.
        """
        if not 0 <= v < self.n:
            raise IndexError('vertex must be within [0, n)')
        while v != -1:
            yield v
            v = self.cdpar[v]

    def centroid_lca(self, u: Node, v: Node) -> Node:
        """Return the lowest common ancestor of two vertices in the centroid tree.

        This centroid lies on the original path between the two vertices.
        It may differ from their LCA in the original rooted tree.

        Args:
            u: First vertex.
            v: Second vertex.

        Returns:
            The first common vertex of the two centroid ancestor paths.

        Raises:
            IndexError: If either vertex is outside ``[0, n)``.

        Time Complexity:
            O(log n)

        Space Complexity:
            O(1) auxiliary space.
        """
        if not 0 <= u < self.n or not 0 <= v < self.n:
            raise IndexError('vertex must be within [0, n)')
        # Switching starting points after the root cancels the difference
        # in path lengths, so both walks meet at their first common ancestor.
        x, y = u, v
        while x != y:
            x = self.cdpar[x] if x != -1 else v
            y = self.cdpar[y] if y != -1 else u
        return x


class SparseTableLCA:
    """
    Lowest common ancestor by DFS preorder and sparse table.

    For each non-root vertex in DFS preorder, the sparse table stores its
    parent's preorder number. For two distinct vertices, the minimum parent
    number after the earlier vertex through the later one identifies their
    lowest common ancestor. ``first[v]`` gives the first occurrence of ``v``
    in the full Euler tour.

    Compared with :class:`HeavyLightDecomposition`, preprocessing is
    ``O(n log n)`` instead of ``O(n)``, but each LCA query is ``O(1)``. In
    Python this is often still practical when the tree is static and the number
    of LCA queries is large.

    Space Complexity:
        - ``O(n log n)``

    Complexity Notation:
        ``n`` is the number of vertices.

    Args:
        tree: Tree object used by the data structure or algorithm.

    Raises:
        ValueError: If tree has not been built.

    Examples:
        >>> tree = Tree(3)
        >>> tree.add_edge(0, 1, 2)
        >>> tree.add_edge(0, 2, 3)
        >>> tree.build()
        >>> query = SparseTableLCA(tree)
        >>> query.lca(1, 2), query.dist(1, 2)
        (0, 5)
    """

    def __init__(self, tree: Tree) -> None:
        """Build a sparse table of parent preorder numbers for one rooted tree.

        Args:
            tree: Built rooted tree.

        Returns:
            None.

        Raises:
            ValueError: If ``tree`` has not been built yet.

        Time Complexity:
            O(n log n)
        """
        if tree.root == -1:
            raise ValueError('This tree has not been built yet')
        self.tree = tree
        self.n = n = tree.n
        order, par, size, dep = tree.ord, tree.par_v, tree.size, tree.dep
        self._pre = pre = [0] * n
        self._rev = rev = [tree.root] * n
        ranks = [0] * (n - 1)
        # Tree.ord visits parents first and preserves sibling order. Reserve
        # each child's whole subtree to obtain a contiguous DFS preorder.
        cursor = [1] * n
        for i in range(1, n):
            v = order[i]
            p = par[v]
            j = cursor[p]
            cursor[p] += size[v]
            cursor[v] = j + 1
            pre[v] = j
            rev[j] = v
            ranks[j - 1] = pre[p]
        del cursor
        # At first visit there have been pre[v] descents and pre[v] - dep[v] returns.
        self.first = [2 * pre[v] - dep[v] for v in range(n)]
        self._st = SparseTable(ranks, min)

    def lca(self, u: Node, v: Node) -> int:
        """
        Return the lowest common ancestor of two vertices.

        Args:
            u: First vertex or endpoint index.
            v: Second vertex or endpoint index.

        Returns:
            Index of the lowest common ancestor with respect to the tree root.

        Time Complexity:
            O(1)
        """
        left = self._pre[u]
        right = self._pre[v]
        if left == right:
            return self._rev[left]
        if left > right:
            left, right = right, left
        # Preorder (left, right] enters a child of the LCA and never
        # leaves its subtree. Its smallest parent rank is the LCA's rank.
        return self._rev[self._st.prod(left, right)]

    def dist(self, u: Node, v: Node) -> int:
        """
        Return the weighted distance between two vertices.

        Args:
            u: First vertex or endpoint index.
            v: Second vertex or endpoint index.

        Returns:
            Sum of edge weights on the unique path between u and v.

        Time Complexity:
            O(1)
        """
        return self.tree.cost[u] + self.tree.cost[v] - 2 * self.tree.cost[self.lca(u, v)]

    def hops(self, u: Node, v: Node) -> int:
        """
        Return the number of edges on the path between two vertices.

        Args:
            u: First vertex or endpoint index.
            v: Second vertex or endpoint index.

        Returns:
            Number of edges on the unique path between u and v.

        Time Complexity:
            O(1)
        """
        return self.tree.dep[u] + self.tree.dep[v] - 2 * self.tree.dep[self.lca(u, v)]


class LinearTimeLCA:
    """
    Lowest common ancestor by ``±1`` RMQ in linear preprocessing time.

    This is a Farach-Colton and Bender style implementation. It performs an
    Euler tour of the tree, splits the depth sequence into small blocks, solves
    intra-block RMQ by lookup tables on block patterns, and solves inter-block
    RMQ with a sparse table on block minima.

    The preprocessing runs in ``O(n)`` time by choosing the block size around
    ``log n / 2``. Queries are answered in ``O(1)`` time.

    Space Complexity:
        - ``O(n)``

    Complexity Notation:
        ``n`` is the number of vertices.

    Args:
        tree: Tree object used by the data structure or algorithm.

    Raises:
        ValueError: If tree has not been built.

    Examples:
        >>> tree = Tree(3)
        >>> tree.add_edge(0, 1)
        >>> tree.add_edge(1, 2)
        >>> tree.build()
        >>> query = LinearTimeLCA(tree)
        >>> query.lca(1, 2), query.hops(0, 2)
        (1, 2)
    """

    _lookup_cache: dict[int, list[list[int]]] = {}

    def __init__(self, tree: Tree) -> None:
        """Build a linear-time LCA structure for one rooted tree.

        Args:
            tree: Built rooted tree.

        Returns:
            None.

        Raises:
            ValueError: If ``tree`` has not been built yet.

        Time Complexity:
            O(n)
        """
        if tree.root == -1:
            raise ValueError('This tree has not been built yet')
        self.tree = tree
        self.n = n = tree.n
        order, par, size, dep = tree.ord, tree.par_v, tree.size, tree.dep
        self.first = first = [0] * n
        m = 2 * n - 1
        self.euler = euler = [int(tree.root)] * m
        # Each child occupies 2 * size[v] entries, including the return
        # to its parent. Assign both endpoints before visiting its children.
        cursor = [1] * n
        for i in range(1, n):
            v = order[i]
            p = par[v]
            start = cursor[p]
            stop = start + 2 * size[v] - 1
            first[v] = start
            cursor[v] = start + 1
            cursor[p] = stop + 1
            euler[start], euler[stop] = v, p
        del cursor
        self.depths = depths = [dep[v] for v in euler]

        self.block_size = max(1, m.bit_length() // 2)
        block_size = self.block_size
        block_cnt = (m + block_size - 1) // block_size
        self.block_pattern = [0] * block_cnt
        self.block_min_index = [0] * block_cnt
        self._lookup = self._get_lookup(block_size)
        # Pack (depth, position) in lexicographic order for inter-block RMQ.
        bits = m.bit_length()
        self._index_mask = (1 << bits) - 1
        block_mins = [0] * block_cnt
        for block in range(block_cnt):
            start = block * block_size
            length = min(block_size, m - start)
            # Encode missing steps of the last block as +1 in the pattern.
            pattern = (1 << (block_size - 1)) - (1 << (length - 1))
            best = start
            for i in range(start + 1, start + length):
                if depths[i] > depths[i - 1]:
                    pattern |= 1 << (i - start - 1)
                elif depths[i] < depths[best]:
                    best = i
            self.block_pattern[block] = pattern
            self.block_min_index[block] = best
            block_mins[block] = (depths[best] << bits) | best
        self._block_st = SparseTable(block_mins, min)

    @classmethod
    def _get_lookup(cls, block_size: int) -> list[list[int]]:
        cached = cls._lookup_cache.get(block_size)
        if cached is not None:
            return cached
        patterns = 1 << max(0, block_size - 1)
        lookup = [[0] * (block_size * block_size) for _ in range(patterns)]
        for pattern in range(patterns):
            rel_depth = [0] * block_size
            for i in range(block_size - 1):
                rel_depth[i + 1] = rel_depth[i] + (1 if (pattern >> i) & 1 else -1)
            table = lookup[pattern]
            for l in range(block_size):
                best = l
                base = l * block_size
                table[base + l] = l
                for r in range(l + 1, block_size):
                    if rel_depth[r] < rel_depth[best]:
                        best = r
                    table[base + r] = best
        cls._lookup_cache[block_size] = lookup
        return lookup

    def _block_argmin(self, block: int, left: int, right: int) -> int:
        pattern = self.block_pattern[block]
        return block * self.block_size + self._lookup[pattern][left * self.block_size + right]

    def _rmq_index(self, left: int, right: int) -> int:
        block_size = self.block_size
        bl = left // block_size
        br = right // block_size
        if bl == br:
            return self._block_argmin(bl, left % block_size, right % block_size)
        depths = self.depths
        best = self._block_argmin(bl, left % block_size, block_size - 1)
        other = self._block_argmin(br, 0, right % block_size)
        if depths[other] < depths[best]:
            best = other
        if bl + 1 < br:
            mid = self._block_st.prod(bl + 1, br) & self._index_mask
            if depths[mid] < depths[best]:
                best = mid
        return best

    def lca(self, u: Node, v: Node) -> int:
        """
        Return the lowest common ancestor of two vertices.

        Args:
            u: First vertex or endpoint index.
            v: Second vertex or endpoint index.

        Returns:
            Index of the lowest common ancestor with respect to the tree root.

        Time Complexity:
            O(1)
        """
        left = self.first[u]
        right = self.first[v]
        if left > right:
            left, right = right, left
        return self.euler[self._rmq_index(left, right)]

    def dist(self, u: Node, v: Node) -> int:
        """
        Return the weighted distance between two vertices.

        Args:
            u: First vertex or endpoint index.
            v: Second vertex or endpoint index.

        Returns:
            Sum of edge weights on the unique path between u and v.

        Time Complexity:
            O(1)
        """
        return self.tree.cost[u] + self.tree.cost[v] - 2 * self.tree.cost[self.lca(u, v)]

    def hops(self, u: Node, v: Node) -> int:
        """
        Return the number of edges on the path between two vertices.

        Args:
            u: First vertex or endpoint index.
            v: Second vertex or endpoint index.

        Returns:
            Number of edges on the unique path between u and v.

        Time Complexity:
            O(1)
        """
        return self.tree.dep[u] + self.tree.dep[v] - 2 * self.tree.dep[self.lca(u, v)]
