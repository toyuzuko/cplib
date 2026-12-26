#!/usr/bin/env python3

from __future__ import annotations

from collections.abc import Callable, Sequence
from operator import sub
from typing import Generic, Literal, TypeAlias, cast

from cplib.graph.eulertourtree import EulerTourTree
from cplib.tools.type import ValueT, AggregateT, ActionT, VertexValueT


QueryPayload: TypeAlias = object


class UndoableDSUWithComponentAggregate(Generic[ValueT]):
    """
    Undoable Disjoint Set Union with component aggregate support.

    This DSU maintains an aggregate for each connected component and supports
    undoing merge operations. The aggregate must form a commutative group so
    that merged components can be separated again after later vertex updates.

    Attributes:
        n: Number of elements.
        par_size: Parent and size array (negative values represent size for roots).
        his: History stack for undo operations.
        comp_agg: Aggregate value of each rooted component.

    Examples:
        >>> dsu = UndoableDSUWithComponentAggregate(5, lambda a, b: a + b, lambda x: -x, 0)
        >>> dsu.vertex_apply(0, 10)
        >>> dsu.vertex_apply(2, 20)
        >>> dsu.merge(0, 2)
        True
        >>> print(dsu.component_aggregate(0))  # 30
        30
        >>> dsu.undo()
        >>> print(dsu.component_aggregate(0))  # 10
        10

    Complexity Notation:
        n: Number of elements.
        h: Number of stored history entries.

    Space Complexity:
        O(n + h)

    """

    def __init__(self, n: int, op: Callable[[ValueT, ValueT], ValueT], inv: Callable[[ValueT], ValueT], e: ValueT) -> None:
        """Initialize DSU with n elements.

        Args:
            n: Number of elements (0-indexed).
            op: Binary operation on component aggregates.
            inv: Inverse operation for the component aggregate group.
            e: Identity element of the component aggregate group.

        Returns:
            ``None``.

        Time Complexity:
            ``O(n)``

        """
        self.n = n
        self.op = op
        self.inv = inv
        self.e = e
        self.par_size = [-1] * n
        self.his: list[tuple[int, int]] = []
        self.comp_agg = [e for _ in range(n)]

    def leader(self, a: int) -> int:
        """
        Find the leader (root) of element a.

        Args:
            a: Element to find leader for.

        Returns:
            Leader element of the component containing a.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``

        """
        assert 0 <= a < self.n
        x = a
        while self.par_size[x] >= 0:
            x = self.par_size[x]
        return x

    def same(self, a: int, b: int) -> bool:
        """
        same API.

        Args:
            a: First operand, coefficient, or endpoint depending on the method.
            b: Second operand, coefficient, or endpoint depending on the method.

        Returns:
            ``True`` if ``a`` and ``b`` are in the same component.

        Raises:
            AssertionError: If any of ``0 <= a < n``, ``0 <= b < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        assert 0 <= b < self.n
        return self.leader(a) == self.leader(b)

    def merge(self, a: int, b: int) -> bool:
        """
        Merge components containing elements a and b.

        Args:
            a: First element.
            b: Second element.

        Returns:
            True if components were merged, False if already in same component.

        Notes:
            Uses union by size heuristic. History is recorded for undo.

        Raises:
            AssertionError: If any of ``0 <= a < n``, ``0 <= b < n`` is false.

        Time Complexity:
            ``O(log n)``

        """
        assert 0 <= a < self.n
        assert 0 <= b < self.n
        x = self.leader(a)
        y = self.leader(b)
        if -self.par_size[x] < -self.par_size[y]:
            x, y = y, x
        self.his.append((x, self.par_size[x]))
        self.his.append((y, self.par_size[y]))
        if x == y:
            return False
        self.par_size[x] += self.par_size[y]
        self.par_size[y] = x
        self.comp_agg[x] = self.op(self.comp_agg[x], self.comp_agg[y])
        return True

    def size(self, a: int) -> int:
        """
        Return the size of the component containing ``a``.

        Args:
            a: First operand, coefficient, or endpoint depending on the method.

        Returns:
            Number of elements in the component containing ``a``.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        return -self.par_size[self.leader(a)]

    def undo(self) -> None:
        """
        Undo the last merge operation.

        Raises:
            ValueError: If no history to undo.

        Returns:
            ``None``.

        Notes:
            Each merge operation creates 2 history entries.

        Time Complexity:
            O(1)

        """
        if not self.his:
            raise ValueError('no history to undo')
        y, par_size_y = self.his.pop()
        x, par_size_x = self.his.pop()
        if self.par_size[x] != par_size_x:
            self.comp_agg[x] = self.op(self.comp_agg[x], self.inv(self.comp_agg[y]))
        self.par_size[x] = par_size_x
        self.par_size[y] = par_size_y

    def snapshot(self) -> int:
        """
        Take a snapshot of current state.

        Returns:
            Snapshot identifier for rollback.

        Time Complexity:
            O(1)
        """
        return len(self.his)

    def rollback(self, snap: int) -> None:
        """
        Rollback to a previous snapshot.

        Args:
            snap: Snapshot identifier from snapshot().

        Returns:
            ``None``.

        Raises:
            ValueError: If the snapshot number is odd or outside the current history range.

        Time Complexity:
            ``O(|history| - snap)``

        """
        if snap < 0 or snap > len(self.his) or snap & 1:
            raise ValueError('invalid snapshot number')
        while snap < len(self.his):
            self.undo()

    def component_aggregate(self, a: int) -> ValueT:
        """
        Return the aggregate of the component containing a.

        Args:
            a: First operand, coefficient, or endpoint depending on the method.

        Returns:
            Aggregate value of the component containing ``a``.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        return self.comp_agg[self.leader(a)]

    def vertex_apply(self, a: int, x: ValueT) -> None:
        """
        Apply a vertex contribution to the component aggregate.

        Args:
            a: Vertex to update.
            x: Contribution to add into the component aggregate group.

        Returns:
            ``None``.

        Notes:
            The contribution is applied to all ancestors up to the current root
            so that later undo operations keep component aggregates consistent.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``

        """
        assert 0 <= a < self.n
        while a >= 0:
            self.comp_agg[a] = self.op(self.comp_agg[a], x)
            a = self.par_size[a]


class UndoableDSUWithLazyAggregate(Generic[VertexValueT, AggregateT, ActionT]):
    """
    Undoable DSU supporting vertex updates and component lazy updates.

    This structure supports:

    - per-vertex updates on values of type `VertexValueT`
    - per-component lazy updates of type `ActionT`
    - per-component aggregates of type `AggregateT`

    To make `undo()` work after both `merge()` and later updates, the supplied
    operations must satisfy a few algebraic requirements.

    Requirements:
        `op` / `agg_inv` / `agg_e`:
            `AggregateT` must behave as a commutative group. `op` combines component
            aggregates, `agg_e` is its identity, and `agg_inv` removes a child
            component from a merged parent during `undo()`.
        `composition` / `difference` / `lazy_id`:
            Lazy tags of type `ActionT` must form a group under composition.
            `composition(f, g)` means "apply `g`, then apply `f`". `difference`
            must satisfy `composition(difference(f, g), g) == f`. Thus
            `difference(lazy_id, g)` gives the inverse of `g`. Composition
            need not be commutative.
        `mapping_value` / `mapping_aggregate`:
            They must describe the same update on a single value and on an
            aggregate. In particular, applying `f` to every vertex in a
            component of size `sz` must match `mapping_aggregate(f, agg, sz)`.
            Mapping must respect action composition and aggregation over disjoint
            components, using the sum of their sizes. Callbacks must not mutate
            their arguments.
        `value_to_aggregate`:
            Converts one vertex value into the corresponding singleton
            aggregate. A per-vertex update uses this to compute the aggregate
            delta that has to be pushed to ancestors.

    Notes:
        Undo and rollback reverse merges only. Vertex and component updates
        remain applied to every vertex they affected, even after a split.

    Complexity Notation:
        n: Number of vertices.
        h: Number of stored history entries.

    Space Complexity:
        O(n + h)

    Examples:
        >>> from operator import add, neg, sub
        >>> dsu = UndoableDSUWithLazyAggregate(
        ...     [1, 2], add, neg, 0, add, lambda d, s, n: s + d*n,
        ...     add, sub, 0, lambda value: value,
        ... )
        >>> dsu.merge(0, 1)
        True
        >>> dsu.component_apply(0, 3)
        >>> dsu.component_aggregate(1)
        9
        >>> dsu.undo()
        >>> dsu.same(0, 1), dsu.vertex_get(1)
        (False, 5)
    """

    def __init__(
        self,
        values: list[VertexValueT],
        op: Callable[[AggregateT, AggregateT], AggregateT],
        agg_inv: Callable[[AggregateT], AggregateT],
        agg_e: AggregateT,
        mapping_value: Callable[[ActionT, VertexValueT], VertexValueT],
        mapping_aggregate: Callable[[ActionT, AggregateT, int], AggregateT],
        composition: Callable[[ActionT, ActionT], ActionT],
        difference: Callable[[ActionT, ActionT], ActionT],
        lazy_id: ActionT,
        value_to_aggregate: Callable[[VertexValueT], AggregateT],
    ) -> None:
        """Initialize the DSU.

        Args:
            values: Initial vertex values.
            op: Binary operation on component aggregates. It should be
                commutative, because component order is irrelevant.
            agg_inv: Inverse operation for the aggregate group. This is used to
                subtract a child component from a merged parent during `undo()`.
            agg_e: Identity element of the aggregate group.
            mapping_value: Applies one lazy tag to one vertex value.
            mapping_aggregate: Applies one lazy tag to a whole component
                aggregate. The third argument is the component size, because
                many aggregates need it. For example, for integer sum with
                range-add, `mapping_aggregate(f, s, sz) = s + f * sz`.
            composition: Composes lazy actions as `f after g`.
            difference: Returns `d` satisfying `composition(d, g) == f`. This
                is needed to recover the part of a lazy tag that was added after
                a merge happened.
            lazy_id: Identity lazy action.
            value_to_aggregate: Lifts one vertex value into a singleton
                aggregate.

        Typical examples:
            Integer add / sum:
                `VertexValueT = AggregateT = ActionT = int`,
                `op = +`,
                `agg_inv(x) = -x`,
                `mapping_value(f, x) = x + f`,
                `mapping_aggregate(f, s, sz) = s + f * sz`.
            XOR update / XOR aggregate:
                `VertexValueT = AggregateT = ActionT = int`,
                `op = xor`,
                `agg_inv(x) = x`,
                `mapping_value(f, x) = x ^ f`,
                `mapping_aggregate(f, s, sz) = s ^ (f if sz & 1 else 0)`.

        Returns:
            ``None``.

        Time Complexity:
            ``O(n)``

        """
        self.n = len(values)
        self.op = op
        self.agg_inv = agg_inv
        self.agg_e = agg_e
        self.mapping_value = mapping_value
        self.mapping_aggregate = mapping_aggregate
        self.composition = composition
        self.difference = difference
        self.lazy_id = lazy_id
        self.value_to_aggregate = value_to_aggregate
        self.par_size = [-1] * self.n
        self.tag = [lazy_id] * self.n
        self.value = values[:]
        self.sub_agg = [value_to_aggregate(v) for v in values]
        # Each attempted merge records the child and its former negative size.
        self.his: list[int] = []

    def leader(self, a: int) -> int:
        """
        Find the leader (root) of element a.

        Args:
            a: Vertex index.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Returns:
            Leader of the component containing ``a``.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        x = a
        while self.par_size[x] >= 0:
            x = self.par_size[x]
        return x

    def same(self, a: int, b: int) -> bool:
        """
        Return whether a and b are in the same component.

        Args:
            a: Vertex index.
            b: Second vertex index.

        Returns:
            ``True`` if ``a`` and ``b`` are in the same component.

        Raises:
            AssertionError: If any of ``0 <= a < n``, ``0 <= b < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        assert 0 <= b < self.n
        return self.leader(a) == self.leader(b)

    def size(self, a: int) -> int:
        """
        Return the size of the component containing a.

        Args:
            a: Vertex index.

        Returns:
            Number of vertices in the component containing ``a``.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        return -self.par_size[self.leader(a)]

    def merge(self, a: int, b: int) -> bool:
        """
        Merge components containing a and b.

        Args:
            a: Vertex index.
            b: Second vertex index.

        Returns:
            ``True`` if two components were merged, otherwise ``False``.

        Raises:
            AssertionError: If any of ``0 <= a < n``, ``0 <= b < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        x = self.leader(a)
        y = self.leader(b)
        if x == y:
            self.his.append(-1)
            self.his.append(0)
            return False
        parent = self.par_size
        if parent[x] > parent[y]:
            x, y = y, x
        old_size = parent[y]
        self.his.append(y)
        self.his.append(old_size)
        parent[x] += old_size
        parent[y] = x
        self.sub_agg[x] = self.op(self.sub_agg[x], self.sub_agg[y])
        # Store the attached component in the parent tag's coordinate system.
        if self.tag[x] is not self.lazy_id:
            inverse = self.difference(self.lazy_id, self.tag[x])
            self.tag[y] = self.composition(inverse, self.tag[y])
            self.sub_agg[y] = self.mapping_aggregate(inverse, self.sub_agg[y], -old_size)
        return True

    def undo(self) -> None:
        """
        Undo the last merge operation.

        Raises:
            ValueError: If no history to undo.

        Returns:
            ``None``.

        Time Complexity:
            O(1)
        """
        if not self.his:
            raise ValueError('no history to undo')
        old_size = self.his.pop()
        y = self.his.pop()
        if y < 0:
            return
        # No path compression: once later merges are undone, y still points to x.
        x = self.par_size[y]
        self.par_size[x] -= old_size
        self.par_size[y] = old_size
        if self.tag[x] is not self.lazy_id:
            self.sub_agg[y] = self.mapping_aggregate(self.tag[x], self.sub_agg[y], -old_size)
            self.tag[y] = self.composition(self.tag[x], self.tag[y])
        self.sub_agg[x] = self.op(self.sub_agg[x], self.agg_inv(self.sub_agg[y]))

    def snapshot(self) -> int:
        """
        Take a snapshot of current state.

        Returns:
            Snapshot identifier for rollback.

        Time Complexity:
            O(1)
        """
        return len(self.his) // 2

    def rollback(self, snap: int) -> None:
        """
        Rollback to a previous snapshot.

        Args:
            snap: Snapshot identifier from ``snapshot()``.

        Raises:
            ValueError: If ``snap`` is outside the valid history range.

        Returns:
            ``None``.

        Time Complexity:
            ``O(|history| - snap)``
        """
        if snap < 0 or snap > len(self.his) // 2:
            raise ValueError('invalid snapshot number')
        while 2 * snap < len(self.his):
            self.undo()

    def vertex_apply(self, a: int, f: ActionT) -> None:
        """
        Apply a lazy action to a single vertex.

        Args:
            a: Vertex to update.
            f: Lazy action applied to the current value of ``a``.

        Returns:
            ``None``.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        tags, parent = self.tag, self.par_size
        tag = self.lazy_id
        v = a
        while v >= 0:
            if tags[v] is not self.lazy_id:
                tag = self.composition(tags[v], tag)
            v = parent[v]
        old = self.value[a]
        if tag is self.lazy_id:
            new = self.mapping_value(f, old)
        else:
            current = self.mapping_value(tag, old)
            updated = self.mapping_value(f, current)
            new = self.mapping_value(self.difference(self.lazy_id, tag), updated)
        self.value[a] = new
        # Walk up again without a temporary path. Each ancestor sees
        # the two values after applying the tags from the vertex up to it.
        v = a
        while v >= 0:
            old = self.mapping_value(tags[v], old)
            new = self.mapping_value(tags[v], new)
            delta = self.op(self.value_to_aggregate(new), self.agg_inv(self.value_to_aggregate(old)))
            self.sub_agg[v] = self.op(self.sub_agg[v], delta)
            v = parent[v]

    def component_apply(self, a: int, f: ActionT) -> None:
        """
        Apply a lazy action to the whole component containing a.

        Args:
            a: Vertex identifying the target component.
            f: Mapping function or lazy tag.

        Returns:
            ``None``.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        r = self.leader(a)
        self.tag[r] = self.composition(f, self.tag[r])
        self.sub_agg[r] = self.mapping_aggregate(f, self.sub_agg[r], -self.par_size[r])

    def vertex_get(self, a: int) -> VertexValueT:
        """
        Return the current value of vertex a.

        Args:
            a: Vertex to query.

        Returns:
            Current value stored at ``a`` after all pending component updates.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        value = self.value[a]
        while a >= 0:
            if self.tag[a] is not self.lazy_id:
                value = self.mapping_value(self.tag[a], value)
            a = self.par_size[a]
        return value

    def component_aggregate(self, a: int) -> AggregateT:
        """
        Return the aggregate of the component containing a.

        Args:
            a: Vertex identifying the target component.

        Returns:
            Aggregate of the connected component containing ``a``.

        Raises:
            AssertionError: If ``0 <= a < n`` is false.

        Time Complexity:
            ``O(log n)``
        """
        assert 0 <= a < self.n
        return self.sub_agg[self.leader(a)]


class OfflineDynamicConnectivity(Generic[VertexValueT, AggregateT, ActionT]):
    """
    Offline dynamic connectivity with queries.

    Handles edge insertions/deletions and connectivity queries offline.
    Supports vertex and component updates together with connectivity queries.
    The time segment tree covers only timestamps with queries, including
    updates. The default integer mode uses additive tags and component sums.
    Custom operations use the generic undoable DSU.

    Attributes:
        n: Number of vertices.
        time_max: Number of allowed timestamps (constructor limit plus one).
        dsu: Undoable DSU structure.
        seg: Compressed time segment tree built by the last ``run()``. Empty nodes are ``None``.
        queries: List of queries at each time.

    Examples:
        >>> dc = OfflineDynamicConnectivity(4, 5)
        >>> dc.insert_edge(0, 1, 0)
        >>> dc.erase_edge(0, 1, 3)
        >>> dc.set_query_is_same(0, 1, 2)
        >>> dc.set_query_is_same(0, 1, 3)
        >>> dc.run()
        [1, 0]

    Space Complexity:
        O(n + time_max + q + k log(p + 2)), where ``q`` queries use ``p`` distinct timestamps and ``k`` counts edge-active intervals.

    """
    def __init__(
        self,
        n: int,
        time_max: int,
        values: list[VertexValueT] | None = None,
        op: Callable[[AggregateT, AggregateT], AggregateT] | None = None,
        agg_inv: Callable[[AggregateT], AggregateT] | None = None,
        agg_e: AggregateT | None = None,
        mapping_value: Callable[[ActionT, VertexValueT], VertexValueT] | None = None,
        mapping_aggregate: Callable[[ActionT, AggregateT, int], AggregateT] | None = None,
        composition: Callable[[ActionT, ActionT], ActionT] | None = None,
        difference: Callable[[ActionT, ActionT], ActionT] | None = None,
        lazy_id: ActionT | None = None,
        value_to_aggregate: Callable[[VertexValueT], AggregateT] | None = None,
        value_difference: Callable[[VertexValueT, VertexValueT], ActionT] | None = None,
    ) -> None:
        """Initialize offline dynamic connectivity.

        Args:
            n: Number of vertices (0-indexed).
            time_max: Last allowed timestamp, inclusive. Timestamps run from
                ``0`` through ``time_max``.
            values: Initial vertex values. In the default integer add/sum
                mode, omitted values are initialized to zero.
            op: Binary operation on component aggregates.
            agg_inv: Inverse operation for the aggregate group.
            agg_e: Identity element of the aggregate group.
            mapping_value: Applies a lazy action to a single vertex value.
            mapping_aggregate: Applies a lazy action to a component aggregate.
                It receives the component size as the third argument for the
                same reason as in `UndoableDSUWithLazyAggregate`.
            composition: Composes lazy actions as `f after g`.
            difference: Returns `d` satisfying `composition(d, g) == f`.
            lazy_id: Identity lazy action.
            value_to_aggregate: Lifts a vertex value to an aggregate.
            value_difference: Difference on vertex values used to implement
                `vertex_set`. When omitted, `vertex_set` is unavailable.

        Notes:
            These operations must satisfy the same requirements as
            `UndoableDSUWithLazyAggregate`, because this class internally builds
            that DSU.

        Returns:
            ``None``.

        Raises:
            ValueError: If ``n`` or ``time_max`` is negative, ``values`` has
                the wrong length, or generic initialization omits required
                callbacks or values.

        Time Complexity:
            ``O(n + time_max)``

        """
        if n < 0 or time_max < 0:
            raise ValueError('n and time_max must be non-negative')
        if values is not None and len(values) != n:
            raise ValueError('values length must match n')
        self.n = n
        self.time_max = time_max + 1
        self._integer_sum = op is None
        self.edges: list[tuple[int, int, int]] = []  # (l, r, edge)
        self.insert_times: dict[int, int] = {}
        self.unerased_edges: set[int] = set()
        self.value_difference: Callable[[VertexValueT, VertexValueT], ActionT] | None
        self.dsu: UndoableDSUWithLazyAggregate[VertexValueT, AggregateT, ActionT]
        if op is None: # default to add-sum instance
            self.dsu = cast(UndoableDSUWithLazyAggregate[VertexValueT, AggregateT, ActionT], UndoableDSUWithLazyAggregate(
                cast(list[int], values) if values is not None else [0] * n,
                lambda a, b: a + b, # op
                lambda x: -x, # agg_inv
                0, # agg_e
                lambda f, x: x + f, # mapping_value
                lambda f, s, sz: s + f * sz, # mapping_aggregate
                lambda f, g: f + g, # composition
                lambda f, g: f - g, # difference
                0, # lazy_id
                lambda x: x, # value_to_aggregate
            ))
            self.value_difference = cast(Callable[[VertexValueT, VertexValueT], ActionT], sub)
        else:
            if (
                values is None
                or agg_inv is None
                or agg_e is None
                or mapping_value is None
                or mapping_aggregate is None
                or composition is None
                or difference is None
                or lazy_id is None
                or value_to_aggregate is None
            ):
                raise ValueError('generic initialization requires all operations and initial values')
            self.dsu = UndoableDSUWithLazyAggregate(
                values,
                op,
                agg_inv,
                agg_e,
                mapping_value,
                mapping_aggregate,
                composition,
                difference,
                lazy_id,
                value_to_aggregate,
            )
            self.value_difference = value_difference
        self._initial_values = self.dsu.value[:]
        self.seg: list[list[int] | None] = []
        self.queries: list[list[
            tuple[Literal[0, 3], int, ActionT]
            | tuple[Literal[1], int, VertexValueT]
            | tuple[Literal[2, 4], int, None]
            | tuple[Literal[5], int, int]
        ]] = [[] for _ in range(self.time_max)]


    def insert_edge(self, u: int, v: int, t: int) -> None:
        """
        Insert an edge at time t.

        Args:
            u: First vertex.
            v: Second vertex.
            t: Time of insertion. Register changes to each edge in
                nondecreasing timestamp order.

        Returns:
            ``None``.

        Raises:
            AssertionError: If any of ``0 <= u < n``, ``0 <= v < n``, ``0 <= t < self.time_max`` is false.
            ValueError: If the edge is already active or its timestamp
                precedes the previous change to that edge.

        Time Complexity:
            O(1)
        """
        assert 0 <= u < self.n
        assert 0 <= v < self.n
        assert 0 <= t < self.time_max
        if u > v: u, v = v, u
        edge = u * self.n + v
        if edge in self.unerased_edges:
            raise ValueError('edge already exists')
        if t < self.insert_times.get(edge, 0):
            raise ValueError('edge changes must be registered in timestamp order')
        self.unerased_edges.add(edge)
        self.insert_times[edge] = t

    def erase_edge(self, u: int, v: int, t: int) -> None:
        """
        Erase an edge at time t.

        Args:
            u: First vertex.
            v: Second vertex.
            t: Time of erasure.

        Returns:
            ``None``.

        Notes:
            Edge must have been inserted before erasure.

        Raises:
            AssertionError: If any of ``0 <= u < n``, ``0 <= v < n``, ``0 <= t < self.time_max`` is false.
            ValueError: If the edge is not active or erasure precedes insertion.

        Time Complexity:
            O(1)
        """
        assert 0 <= u < self.n
        assert 0 <= v < self.n
        assert 0 <= t < self.time_max
        if u > v: u, v = v, u
        edge = u * self.n + v
        if edge not in self.unerased_edges:
            raise ValueError('edge does not exist')
        if t < self.insert_times[edge]:
            raise ValueError('erasure must not precede insertion')
        self.edges.append((self.insert_times[edge], t, edge))
        self.unerased_edges.remove(edge)
        self.insert_times[edge] = t

    def set_query_vertex_apply(self, v: int, f: ActionT, t: int) -> None:
        """
        Apply a lazy action to vertex v at time t.

        Args:
            v: Vertex to update.
            f: Mapping function or lazy tag.
            t: Query time.

        Returns:
            ``None``.

        Raises:
            AssertionError: If any of ``0 <= v < n``, ``0 <= t < self.time_max`` is false.

        Time Complexity:
            O(1)
        """
        assert 0 <= v < self.n
        assert 0 <= t < self.time_max
        self.queries[t].append((0, v, f))

    def set_query_vertex_add(self, v: int, x: ActionT, t: int) -> None:
        """
        Add value to vertex at time t.

        Args:
            v: Vertex to add value to.
            x: Value to add.
            t: Time of query.

        Returns:
            ``None``.

        Time Complexity:
            O(1)
        """
        self.set_query_vertex_apply(v, x, t)

    def set_query_vertex_set(self, v: int, x: VertexValueT, t: int) -> None:
        """
        Set the value of vertex v to x at time t.

        Args:
            v: Vertex to update.
            x: Target value of the vertex.
            t: Time of query.

        Returns:
            ``None``.

        Raises:
            AssertionError: If any of ``0 <= v < n``, ``0 <= t < self.time_max`` is false.

        Time Complexity:
            O(1)
        """
        assert 0 <= v < self.n
        assert 0 <= t < self.time_max
        self.queries[t].append((1, v, x))

    def set_query_vertex_get(self, v: int, t: int) -> None:
        """
        Query the current value of vertex v at time t.

        Args:
            v: Vertex to query.
            t: Time of query.

        Returns:
            ``None``.

        Raises:
            AssertionError: If any of ``0 <= v < n``, ``0 <= t < self.time_max`` is false.

        Time Complexity:
            O(1)
        """
        assert 0 <= v < self.n
        assert 0 <= t < self.time_max
        self.queries[t].append((2, v, None))

    def set_query_component_apply(self, v: int, f: ActionT, t: int) -> None:
        """
        Apply a lazy action to the whole component of v at time t.

        Args:
            v: Vertex identifying the target component.
            f: Mapping function or lazy tag.
            t: Query time.

        Returns:
            ``None``.

        Raises:
            AssertionError: If any of ``0 <= v < n``, ``0 <= t < self.time_max`` is false.

        Time Complexity:
            O(1)
        """
        assert 0 <= v < self.n
        assert 0 <= t < self.time_max
        self.queries[t].append((3, v, f))

    def set_query_component_add(self, v: int, x: ActionT, t: int) -> None:
        """
        Add x to every vertex in the component of v at time t.

        Args:
            v: Vertex identifying the component.
            x: Value to add.
            t: Time of query.

        Returns:
            ``None``.

        Time Complexity:
            O(1)
        """
        self.set_query_component_apply(v, x, t)

    def set_query_component_aggregate(self, v: int, t: int) -> None:
        """
        Query the aggregate of the component containing v at time t.

        Args:
            v: Vertex in the component.
            t: Time of query.

        Returns:
            ``None``.

        Notes:
            Result will be in the list returned by run().

        Raises:
            AssertionError: If any of ``0 <= v < n``, ``0 <= t < self.time_max`` is false.

        Time Complexity:
            O(1)
        """
        assert 0 <= v < self.n
        assert 0 <= t < self.time_max
        self.queries[t].append((4, v, None))

    def set_query_component_sum(self, v: int, t: int) -> None:
        """
        Alias of set_query_component_aggregate for the add-sum instance.

        Args:
            v: Vertex in the component.
            t: Query time.

        Returns:
            ``None``.

        Time Complexity:
            O(1)
        """
        self.set_query_component_aggregate(v, t)

    def set_query_is_same(self, u: int, v: int, t: int) -> None:
        """
        Query if two vertices are connected at time t.

        Args:
            u: First vertex.
            v: Second vertex.
            t: Time of query.

        Returns:
            ``None``.

        Notes:
            Result will be in the list returned by run().

        Raises:
            AssertionError: If any of ``0 <= u < n``, ``0 <= v < n``, ``0 <= t < self.time_max`` is false.

        Time Complexity:
            O(1)
        """
        assert 0 <= u < self.n
        assert 0 <= v < self.n
        assert 0 <= t < self.time_max
        self.queries[t].append((5, u, v))

    def run(self) -> list[VertexValueT | AggregateT | int]:
        """
        Execute all queries and return results.

        Returns:
            List of query results in timestamp order. Queries at the same
            timestamp are processed in registration order.
            Vertex queries return `VertexValueT`, component aggregate queries return `AggregateT`,
            and connectivity queries return `0` or `1`.

        Notes:
            Each call starts from the constructor's initial values and replays
            all currently registered events. More events may be registered
            between calls. Edge intervals include the insertion timestamp and
            exclude the erasure timestamp; connectivity at each timestamp is
            determined before processing that timestamp's queries.

        Time Complexity:
            ``O(n + time_max + (k log(p + 2) + q) log(n + 2))``, where ``q`` queries use ``p`` distinct timestamps and ``k`` counts edge-active intervals.
        """
        dsu = self.dsu
        dsu.par_size = [-1] * self.n
        dsu.tag = [dsu.lazy_id] * self.n
        dsu.value = self._initial_values[:]
        dsu.sub_agg = [dsu.value_to_aggregate(v) for v in dsu.value]
        dsu.his.clear()

        # rank[t] counts timestamps strictly before t with at least one query.
        # Include updates even when they do not themselves return a result.
        times: list[int] = []
        rank = [0] * (self.time_max + 1)
        for t, queries in enumerate(self.queries):
            rank[t] = len(times)
            if queries:
                times.append(t)
        count = len(times)
        rank[-1] = count
        if not count:
            self.seg = []
            return []
        size = 1 << (count - 1).bit_length()
        self.seg = [None] * (2 * size)
        seg = self.seg
        intervals = self.edges + [(self.insert_times[e], self.time_max, e) for e in self.unerased_edges]
        for start, end, edge in intervals:
            l, r = rank[start], rank[end]
            if l == r:
                continue
            l += size
            # No events in the padding. Cover it to coalesce trailing intervals.
            r = 2 * size if r == count else size + r
            while l < r:
                if l & 1:
                    bucket = seg[l]
                    if bucket is None:
                        seg[l] = [edge]
                    else:
                        bucket.append(edge)
                    l += 1
                if r & 1:
                    r -= 1
                    bucket = seg[r]
                    if bucket is None:
                        seg[r] = [edge]
                    else:
                        bucket.append(edge)
                l >>= 1
                r >>= 1
        del rank, intervals
        if self._integer_sum:
            result = cast(OfflineDynamicConnectivity[int, int, int], self)._dfs_sum(times)
            return cast(list[VertexValueT | AggregateT | int], result)
        return self._dfs(times)

    def _dfs(self, times: list[int]) -> list[VertexValueT | AggregateT | int]:
        dsu, seg = self.dsu, self.seg
        size = len(seg) // 2
        stack = [1]
        res: list[VertexValueT | AggregateT | int] = []
        while stack:
            k = stack.pop()
            if k < 0:
                dsu.rollback(~k)
                continue
            edges = seg[k]
            if edges:
                stack.append(~dsu.snapshot())
                for e in edges:
                    dsu.merge(e // self.n, e % self.n)
            if k < size:
                stack.append(k << 1 | 1)
                stack.append(k << 1)
                continue
            if k - size >= len(times):
                continue
            for query in self.queries[times[k - size]]:
                if query[0] == 0:
                    dsu.vertex_apply(query[1], query[2])
                elif query[0] == 1:
                    if self.value_difference is None:
                        raise ValueError('vertex_set requires value_difference')
                    cur = dsu.vertex_get(query[1])
                    dsu.vertex_apply(query[1], self.value_difference(query[2], cur))
                elif query[0] == 2:
                    res.append(dsu.vertex_get(query[1]))
                elif query[0] == 3:
                    dsu.component_apply(query[1], query[2])
                elif query[0] == 4:
                    res.append(dsu.component_aggregate(query[1]))
                elif query[0] == 5:
                    res.append(int(dsu.same(query[1], query[2])))
        return res

    def _dfs_sum(self: OfflineDynamicConnectivity[int, int, int], times: list[int]) -> list[int]:
        """Specialize the rollback DSU for additive tags and integer component sums."""
        dsu, seg, n = self.dsu, self.seg, self.n
        parent, tag, value, total = dsu.par_size, dsu.tag, dsu.value, dsu.sub_agg
        history: list[int] = []
        res: list[int] = []
        size = len(seg) // 2
        stack = [1]
        while stack:
            k = stack.pop()
            if k < 0:
                while len(history) > ~k:
                    old_size = history.pop()
                    y = history.pop()
                    x = parent[y]
                    parent[x] -= old_size
                    parent[y] = old_size
                    # Undo the link while retaining additions made since the merge.
                    tag[y] += tag[x]
                    total[y] -= tag[x] * old_size
                    total[x] -= total[y]
                continue

            edges = seg[k]
            if edges:
                snap = len(history)
                for e in edges:
                    x, y = divmod(e, n)
                    while parent[x] >= 0:
                        x = parent[x]
                    while parent[y] >= 0:
                        y = parent[y]
                    if x == y:
                        continue
                    if parent[x] > parent[y]:
                        x, y = y, x
                    history.append(y)
                    history.append(parent[y])
                    total[x] += total[y]
                    # The child must not inherit earlier additions to the parent.
                    tag[y] -= tag[x]
                    total[y] += tag[x] * parent[y]
                    parent[x] += parent[y]
                    parent[y] = x
                if len(history) > snap:
                    stack.append(~snap)
            if k < size:
                stack.append(k << 1 | 1)
                stack.append(k << 1)
                continue
            if k - size >= len(times):
                continue
            for kind, u, arg in self.queries[times[k - size]]:
                if kind == 1 or kind == 2:
                    current = value[u]
                    v = u
                    while v >= 0:
                        current += tag[v]
                        v = parent[v]
                    if kind == 2:
                        res.append(current)
                        continue
                    arg = cast(int, arg) - current
                if kind < 2:
                    delta = cast(int, arg)
                    value[u] += delta
                    while u >= 0:
                        total[u] += delta
                        u = parent[u]
                else:
                    while parent[u] >= 0:
                        u = parent[u]
                    if kind == 3:
                        delta = cast(int, arg)
                        tag[u] += delta
                        total[u] -= delta * parent[u]
                    elif kind == 4:
                        res.append(total[u])
                    else:
                        v = cast(int, arg)
                        while parent[v] >= 0:
                            v = parent[v]
                        res.append(int(u == v))
        return res


class SimpleOnlineDynamicConnectivity(Generic[ValueT]):
    """
    Simple online dynamic connectivity with component aggregates.

    This structure maintains one spanning forest with :class:`EulerTourTree`
    and keeps every non-tree edge in ordinary adjacency sets. After a tree
    edge is deleted, it skips the replacement search if no non-tree edges
    remain. Otherwise it scans the smaller side of the cut.

    The implementation is online and simple, but it is not the Holm-de
    Lichtenberg-Thorup polylogarithmic structure. Insertions and queries are
    fast, while deleting a tree edge costs time proportional to the smaller
    component and its non-tree boundary.

    Complexity Notation:
        n: Number of vertices.
        m: Number of currently stored edges.
        k: Size of the smaller side of a deleted tree edge cut.
        b: Number of non-tree incidences scanned while searching for a replacement.

    Space Complexity:
        O(n + m)

    Examples:
        >>> from operator import add
        >>> graph = SimpleOnlineDynamicConnectivity(3, 0, add, [1, 2, 3])
        >>> graph.insert_edge(0, 1)
        True
        >>> graph.component_aggregate(0), graph.same(0, 2)
        (3, False)
    """

    __slots__ = ('n', 'e', 'op', 'forest', 'edge_tree', 'non_tree_adj', 'mark', 'stamp')

    def __init__(self, n: int, e: ValueT, op: Callable[[ValueT, ValueT], ValueT], values: Sequence[ValueT] | None = None) -> None:
        """
        Initialize the connectivity structure.

        Args:
            n: Number of vertices.
            e: Identity element of ``op``.
            op: Commutative associative operation for component aggregates.
            values: Initial vertex values. When omitted, all vertices are initialized with ``e``.

        Returns:
            ``None``.

        Raises:
            ValueError: If ``values`` does not have length ``n``.

        Time Complexity:
            ``O(n)``

        """
        self.n = n
        self.e = e
        self.op = op
        base_values = list(values) if values is not None else [e] * n
        if len(base_values) != n:
            raise ValueError('values length must match n')
        self.forest = EulerTourTree(n, e, op)
        self.forest.build(base_values)
        self.edge_tree: dict[tuple[int, int], bool] = {}
        self.non_tree_adj: list[set[int]] = [set() for _ in range(n)]
        self.mark = [0] * n
        self.stamp = 1

    def _normalize(self, u: int, v: int) -> tuple[int, int]:
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError('vertex index out of range')
        if u == v:
            raise ValueError('self-loop is not supported')
        return (u, v) if u < v else (v, u)

    def _remove_non_tree_edge(self, u: int, v: int) -> None:
        self.non_tree_adj[u].remove(v)
        self.non_tree_adj[v].remove(u)

    def _find_replacement(self, u: int, v: int) -> bool:
        if self.forest.component_size(u) > self.forest.component_size(v):
            u, v = v, u
        vertices = self.forest.component_vertices(u)
        stamp = self.stamp
        self.stamp += 1
        for x in vertices:
            self.mark[x] = stamp
        for x in vertices:
            for y in tuple(self.non_tree_adj[x]):
                if self.mark[y] == stamp:
                    continue
                key = (x, y) if x < y else (y, x)
                self._remove_non_tree_edge(key[0], key[1])
                self.edge_tree[key] = True
                self.forest.link(key[0], key[1])
                return True
        return False

    def insert_edge(self, u: int, v: int) -> bool:
        """
        Insert edge ``(u, v)``.

        Args:
            u: First endpoint.
            v: Second endpoint.

        Returns:
            ``True`` if the inserted edge becomes a tree edge, otherwise ``False``.

        Raises:
            ValueError: If the edge already exists or is a self-loop.

        Time Complexity:
            ``O(log n)`` expected.

        """
        key = self._normalize(u, v)
        if key in self.edge_tree:
            raise ValueError('edge already exists')
        if self.forest.same(key[0], key[1]):
            self.edge_tree[key] = False
            self.non_tree_adj[key[0]].add(key[1])
            self.non_tree_adj[key[1]].add(key[0])
            return False
        self.edge_tree[key] = True
        self.forest.link(key[0], key[1])
        return True

    def erase_edge(self, u: int, v: int) -> bool:
        """
        Erase edge ``(u, v)``.

        Args:
            u: First endpoint.
            v: Second endpoint.

        Returns:
            ``True`` if the erased edge was a tree edge, otherwise ``False``.

        Raises:
            ValueError: If the edge does not exist or is a self-loop.

        Time Complexity:
            Non-tree edge deletion takes ``O(1)`` expected time. Tree edge deletion takes ``O(log n)`` expected time in a forest and ``O(log n + k + b)`` expected time in general.

        """
        key = self._normalize(u, v)
        is_tree = self.edge_tree.pop(key, None)
        if is_tree is None:
            raise ValueError('edge does not exist')
        if not is_tree:
            self._remove_non_tree_edge(key[0], key[1])
            return False
        self.forest.cut(key[0], key[1])
        if len(self.edge_tree) > len(self.forest.edge_node):
            self._find_replacement(key[0], key[1])
        return True

    def same(self, u: int, v: int) -> bool:
        """
        Return whether ``u`` and ``v`` are connected.

        Args:
            u: First vertex.
            v: Second vertex.

        Returns:
            ``True`` if the two vertices are in the same connected component, otherwise ``False``.

        Raises:
            ValueError: If either vertex index is out of range.

        Time Complexity:
            ``O(log n)`` expected.

        """
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError('vertex index out of range')
        if u == v:
            return True
        return self.forest.same(u, v)

    def set(self, v: int, value: ValueT) -> None:
        """
        Overwrite the payload of vertex ``v``.

        Args:
            v: Target vertex.
            value: New payload value.

        Returns:
            ``None``.

        Raises:
            ValueError: If ``v`` is out of range.

        Time Complexity:
            ``O(log n)`` expected.

        """
        if not (0 <= v < self.n):
            raise ValueError('vertex index out of range')
        self.forest.set(v, value)

    def get(self, v: int) -> ValueT:
        """
        Return the payload of vertex ``v``.

        Args:
            v: Target vertex.

        Returns:
            Current payload stored at ``v``.

        Raises:
            ValueError: If ``v`` is out of range.

        Time Complexity:
            ``O(1)``.

        """
        if not (0 <= v < self.n):
            raise ValueError('vertex index out of range')
        return self.forest.get(v)

    def component_aggregate(self, v: int) -> ValueT:
        """
        Return the aggregate of the component containing ``v``.

        Args:
            v: Any vertex in the target component.

        Returns:
            Aggregate of the connected component containing ``v``.

        Raises:
            ValueError: If ``v`` is out of range.

        Time Complexity:
            ``O(log n)`` expected.

        """
        if not (0 <= v < self.n):
            raise ValueError('vertex index out of range')
        return self.forest.component_aggregate(v)

    def component_size(self, v: int) -> int:
        """
        Return the size of the component containing ``v``.

        Args:
            v: Any vertex in the target component.

        Returns:
            Number of vertices in the connected component containing ``v``.

        Raises:
            ValueError: If ``v`` is out of range.

        Time Complexity:
            ``O(log n)`` expected.

        """
        if not (0 <= v < self.n):
            raise ValueError('vertex index out of range')
        return self.forest.component_size(v)


class HDLTOnlineDynamicConnectivity(SimpleOnlineDynamicConnectivity[ValueT]):
    """
    HDLT-style online dynamic connectivity with component aggregates.

    Forest ``F_i`` contains tree edges at levels ``i`` and above. Each edge
    has searchable incidences only at its own level. After cutting a tree
    edge, the smaller side promotes its tree edges before promoting any
    internal non-tree edges. A crossing edge reconnects the two sides.

    Only the base forest maintains vertex values. Upper forests are
    allocated on demand.

    Complexity Notation:
        n: Number of vertices.
        m: Maximum number of simultaneously active edges.
        L: Number of allocated levels, at most ``1 + floor(log n)`` for positive ``n``.

    Space Complexity:
        O(n L + m)

    Examples:
        >>> from operator import add
        >>> graph = HDLTOnlineDynamicConnectivity(3, 0, add)
        >>> graph.insert_edge(0, 1), graph.insert_edge(1, 2)
        (True, True)
        >>> graph.erase_edge(0, 1)
        True
        >>> graph.same(0, 2)
        False
    """

    __slots__ = ('_level', '_pos', '_tree', '_non_tree', '_unit')

    def __init__(self, n: int, e: ValueT, op: Callable[[ValueT, ValueT], ValueT], values: Sequence[ValueT] | None = None) -> None:
        """
        Initialize the HDLT connectivity structure.

        Args:
            n: Number of vertices.
            e: Identity element of ``op``.
            op: Commutative associative operation for component aggregates.
            values: Initial vertex values. When omitted, all vertices are initialized with ``e``.

        Returns:
            ``None``.

        Raises:
            ValueError: If ``values`` does not have length ``n``.

        Time Complexity:
            ``O(n)``

        """
        self.n = n
        self.e = e
        self.op = op
        if values is not None and len(values) != n:
            raise ValueError('values length must match n')
        self.forest = [EulerTourTree(n, e, op)]
        if values is not None:
            self.forest[0].build(values)

        # In F_i a tree edge of level j occurs iff i <= j. For searching
        # either kind of edge, keep its two incidences only at level j.
        self._level: dict[tuple[int, int], int] = {}
        # Dense adjacency lists let us take a candidate in O(1), even if
        # a high-degree vertex has since lost almost all its neighbors.
        self._pos: dict[int, int] = {}
        self._tree: list[dict[int, list[int]]] = [{}]
        self._non_tree: list[dict[int, list[int]]] = [{}]
        # Each counter sums at most n marked vertices, so the low (tree)
        # counter cannot carry into the high (non-tree) counter.
        self._unit = 1 << n.bit_length()

    def _mark(self, level: int, v: int, delta: int) -> None:
        forest = self.forest[level]
        node = forest.root_node[v]
        forest.mark_val[node] += delta
        while node:
            forest.mark_acc[node] += delta
            node = forest.par[node]

    def _marked_vertex(self, level: int, v: int, mask: int) -> int:
        """Find a vertex with an incidence of the requested kind in v's tree."""
        forest = self.forest[level]
        node = forest.root_node[v]
        while forest.par[node]:
            node = forest.par[node]
        if not forest.mark_acc[node] & mask:
            return -1
        while True:
            left = forest.ptr[node << 1]
            if forest.mark_acc[left] & mask:
                node = left
            elif forest.mark_val[node] & mask:
                return forest.vertex_id[node]
            else:
                node = forest.ptr[node << 1 | 1]

    def _add_edge(self, level: int, u: int, v: int, tree: bool) -> None:
        self._level[u, v] = level
        adj = self._tree[level] if tree else self._non_tree[level]
        for x, y in ((u, v), (v, u)):
            row = adj.get(x)
            if row is None:
                adj[x] = row = []
                self._mark(level, x, 1 if tree else self._unit)
            self._pos[x * self.n + y] = len(row)
            row.append(y)

    def _remove_edge(self, level: int, u: int, v: int | None, tree: bool) -> tuple[int, int]:
        """Unlink both incidences, moving the last neighbor into each vacated slot."""
        adj = self._tree[level] if tree else self._non_tree[level]
        if v is None:
            v = adj[u][-1]
        for x, y in ((u, v), (v, u)):
            row = adj[x]
            i = self._pos.pop(x * self.n + y)
            last = row.pop()
            if last != y:
                row[i] = last
                self._pos[x * self.n + last] = i
            if not row:
                del adj[x]
                self._mark(level, x, -1 if tree else -self._unit)
        return (u, v) if u < v else (v, u)

    def _promote_tree(self, level: int, u: int) -> None:
        # Connect the whole smaller side in F_(i+1) before promoting
        # any of its internal non-tree edges.
        while (x := self._marked_vertex(level, u, self._unit - 1)) >= 0:
            a, b = self._remove_edge(level, x, None, True)
            if level + 1 == len(self.forest):
                # Upper levels need only topology, sizes and marks.
                self.forest.append(EulerTourTree(self.n, self.e, lambda left, _: left))
                self._tree.append({})
                self._non_tree.append({})
            self.forest[level + 1].link(a, b)
            self._add_edge(level + 1, a, b, True)

    def _replace(self, max_level: int, u: int, v: int) -> None:
        probe_limit = 8
        for level in range(max_level, -1, -1):
            forest = self.forest[level]
            if forest.component_size(u) > forest.component_size(v):
                u, v = v, u

            # Probe a constant number of candidates before promoting a whole
            # tree. Keep internal edges out of the search until it finishes.
            deferred: list[tuple[int, int]] = []
            promoted = False
            while (x := self._marked_vertex(level, u, -self._unit)) >= 0:
                a, b = self._remove_edge(level, x, None, False)
                if not forest.same(a, b):
                    for s, t in deferred:
                        self._add_edge(level, s, t, False)
                    self._add_edge(level, a, b, True)
                    for i in range(level + 1):
                        self.forest[i].link(a, b)
                    return
                if promoted:
                    self._add_edge(level + 1, a, b, False)
                else:
                    deferred.append((a, b))
                    if len(deferred) == probe_limit:
                        self._promote_tree(level, u)
                        for s, t in deferred:
                            self._add_edge(level + 1, s, t, False)
                        deferred.clear()
                        promoted = True
            for s, t in deferred:
                self._add_edge(level, s, t, False)

    def insert_edge(self, u: int, v: int) -> bool:
        """
        Insert edge ``(u, v)``.

        Args:
            u: First endpoint.
            v: Second endpoint.

        Returns:
            ``True`` if the inserted edge becomes a tree edge, otherwise ``False``.

        Raises:
            ValueError: If the edge already exists or is a self-loop.

        Time Complexity:
            ``O(log n)`` expected.

        """
        u, v = self._normalize(u, v)
        if (u, v) in self._level:
            raise ValueError('edge already exists')
        forest = self.forest[0]
        tree = not forest.same(u, v)
        if tree:
            forest.link(u, v)
        self._add_edge(0, u, v, tree)
        return tree

    def erase_edge(self, u: int, v: int) -> bool:
        """
        Erase edge ``(u, v)``.

        Args:
            u: First endpoint.
            v: Second endpoint.

        Returns:
            ``True`` if the erased edge was a tree edge, otherwise ``False``.

        Raises:
            ValueError: If the edge does not exist or is a self-loop.

        Time Complexity:
            ``O(log^2 n)`` amortized expected time, plus a one-time ``O(n)`` allocation per new forest.

        """
        key = self._normalize(u, v)
        level = self._level.pop(key, None)
        if level is None:
            raise ValueError('edge does not exist')
        u, v = key
        tree = key in self.forest[0].edge_node
        self._remove_edge(level, u, v, tree)
        if not tree:
            return False
        for i in range(level + 1):
            self.forest[i].cut(u, v)
        if len(self._level) > len(self.forest[0].edge_node):
            self._replace(level, u, v)
        return True

    def same(self, u: int, v: int) -> bool:
        """
        Return whether ``u`` and ``v`` are connected.

        Args:
            u: First vertex.
            v: Second vertex.

        Returns:
            ``True`` if the two vertices are in the same connected component, otherwise ``False``.

        Raises:
            ValueError: If either vertex index is out of range.

        Time Complexity:
            ``O(log n)`` expected.

        """
        if not (0 <= u < self.n and 0 <= v < self.n):
            raise ValueError('vertex index out of range')
        if u == v:
            return True
        return self.forest[0].same(u, v)

    def set(self, v: int, value: ValueT) -> None:
        """
        Overwrite the payload of vertex ``v``.

        Args:
            v: Target vertex.
            value: New payload value.

        Returns:
            ``None``.

        Raises:
            ValueError: If ``v`` is out of range.

        Time Complexity:
            ``O(log n)`` expected.

        """
        if not (0 <= v < self.n):
            raise ValueError('vertex index out of range')
        self.forest[0].set(v, value)

    def get(self, v: int) -> ValueT:
        """
        Return the payload of vertex ``v``.

        Args:
            v: Target vertex.

        Returns:
            Current payload stored at ``v``.

        Raises:
            ValueError: If ``v`` is out of range.

        Time Complexity:
            ``O(1)``.

        """
        if not (0 <= v < self.n):
            raise ValueError('vertex index out of range')
        return self.forest[0].get(v)

    def component_aggregate(self, v: int) -> ValueT:
        """
        Return the aggregate of the component containing ``v``.

        Args:
            v: Any vertex in the target component.

        Returns:
            Aggregate of the connected component containing ``v``.

        Raises:
            ValueError: If ``v`` is out of range.

        Time Complexity:
            ``O(log n)`` expected.

        """
        if not (0 <= v < self.n):
            raise ValueError('vertex index out of range')
        return self.forest[0].component_aggregate(v)

    def component_size(self, v: int) -> int:
        """
        Return the size of the component containing ``v``.

        Args:
            v: Any vertex in the target component.

        Returns:
            Number of vertices in the connected component containing ``v``.

        Raises:
            ValueError: If ``v`` is out of range.

        Time Complexity:
            ``O(log n)`` expected.

        """
        if not (0 <= v < self.n):
            raise ValueError('vertex index out of range')
        return self.forest[0].component_size(v)


OnlineDynamicConnectivity = SimpleOnlineDynamicConnectivity
