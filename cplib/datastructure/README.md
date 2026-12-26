# cplib.datastructure

[日本語](README.ja.md)

Use `cplib.datastructure` to maintain aggregates, ordered collections and
connected components as data changes. Import a structure directly from the
package. The [API reference](#api-reference) groups all public names by
module and links to signatures, examples, method costs and judge solutions.

## Choosing a structure

For range queries, start with which updates you need. With a fixed array,
the algebra of the operation determines how much preprocessing is worthwhile.

| Workload | Start with | Why |
| --- | --- | --- |
| Static sums or XOR | [`Cumulative`](docs/cumulative.md#cumulative) | Build in O(n) and cancel one prefix from another in O(1). |
| Static minimum, maximum or GCD | [`SparseTable`](docs/sparsetable.md#sparsetable) | Idempotence allows overlapping blocks. Queries take O(1) after O(n log n) preprocessing. |
| Static products in order | [`DisjointSparseTable`](docs/sparsetable.md#disjointsparsetable) | O(1) queries with any associative operation after O(n log n) preprocessing. |
| Point additions and range sums | [`FenwickTree`](docs/fenwicktree.md#fenwicktree) | O(log n) updates and sums with O(n) storage. |
| Point assignments and range products | [`SegmentTree`](docs/segtree.md#segmenttree) | O(log n) updates and queries. Supply an associative operation and its identity. |
| Range updates and range products | [`LazySegmentTree`](docs/segtree.md#lazysegmenttree) | O(log n) per operation when updates can be composed and applied to aggregates in O(1). |
| Range assignments with old values | [`IntervalMap`](docs/intervalset.md#intervalmap) | Report overwritten runs and merge adjacent equal values. |
| Static range ranks or k-th smallest values | [`WaveletMatrix`](docs/wavelet.md#waveletmatrix) | Query in O(log V) for nonnegative integers in a universe of size V. |

These bounds assume fixed-size values and constant-time callbacks.

For sparse points, [CompressedFenwickMax2D](docs/range2d.md#compressedfenwickmax2d)
supports `chmax` and prefix maxima with strict or inclusive bounds. Register
all update points in advance. An empty prefix returns `None`.
[ABC266 Ex](../../test/atcoder/abc266ex/fenwick_max_2d.py) uses this structure
to optimize a DP over points ordered by three coordinates.

[ABC255 Ex](../../test/atcoder/abc255ex/interval_map.py) uses the runs
returned by `IntervalMap.assign` to recover previous values.
[ABC256 Ex](../../test/atcoder/abc256ex/interval_map.py) combines
`IntervalMap.apply` with a Fenwick tree for range division and range sums.

### Connectivity, ordered keys and rectangles

- **Connectivity.** [`DisjointSetUnion`](docs/dsu.md#disjointsetunion) handles
  merges and connectivity queries. Use [`UndoableDSU`](docs/dsu.md#undoabledsu)
  to undo merges in reverse order or [`FullyPersistentDSU`](docs/persistent.md#fullypersistentdsu)
  to branch from a historical version.
- **Ordered keys.** Use [`SortedMultisetBIT`](docs/fenwicktree.md#sortedmultisetbit)
  when you can list all possible keys in advance. [`TreapMultiset`](docs/treap.md#treapmultiset)
  accepts new keys online. Both count duplicates in order statistics.
- **Rectangles.** [`CumulativeSum2D`](docs/cumulative.md#cumulativesum2d) handles
  static grids. See [range2d](docs/range2d.md) for sparse points, rectangle
  updates and offline sweeps.

## Quick start

Suppose a score changes by a known amount. Build once, then add the change
at a zero-based index. The right endpoint of `range_sum(l, r)` is excluded.

```python
from cplib.datastructure import FenwickTree

scores = [4, 2, 7, 1]
tree = FenwickTree(len(scores))
tree.build(scores)
assert tree.range_sum(1, 3) == 9
tree.add(1, 3)
assert tree.range_sum(1, 3) == 12
assert tree.sum(3) == 16  # Prefix of length 3
```

For [`bisect_left`](docs/fenwicktree.md#fenwicktreebisect_left), keep every
score nonnegative so that prefix sums stay monotone. The result is a prefix
length. A target above the total gives `n + 1`.

For a minimum query, use the same interval convention with a segment tree.
Here `set` replaces the old score. Choose an identity at least as large as
any score that can occur.

```python
from cplib.datastructure import SegmentTree

tree = SegmentTree(4, min, 10**9)
tree.build([4, 2, 7, 1])
tree.set(1, 5)
assert tree.prod(1, 3) == 5
assert tree.prod(2, 2) == 10**9  # Empty range
```

Check the method's preconditions before querying an empty range.
For example, both sparse tables require `l < r`. For lazy updates, see the
[`LazySegmentTree` example](docs/segtree.md#lazysegmenttree) for how to
store a segment length alongside a sum.

<!-- Edit the guide above. Regenerate the index and docs/ from the repository root with
     python3 scripts/generate_readmes.py --package datastructure
     Append --check to check for outdated files without writing. -->
<!-- BEGIN GENERATED API -->

## API reference

### [`avltree.py`](docs/avltree.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`AVLTree`](docs/avltree.md#avltree) | class | AVL tree implementation for ordered set operations. |
| [`ImplicitAVLTree`](docs/avltree.md#implicitavltree) | class | Implicit AVL tree with lazy propagation for sequence operations. |
| [`PersistentImplicitAVLTree`](docs/avltree.md#persistentimplicitavltree) | class | Fully persistent implicit AVL tree with lazy propagation. |

### [`binarytrie.py`](docs/binarytrie.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`BinaryTrie`](docs/binarytrie.md#binarytrie) | class | Binary trie data structure for integer set operations. |
| [`MergeableBinaryTrie`](docs/binarytrie.md#mergeablebinarytrie) | class | Mergeable binary trie data structure supporting multiple tries with associative operations. |
| [`RangeSortRangeProd`](docs/binarytrie.md#rangesortrangeprod) | class | Range sorting and ordered products for sequences with distinct integer keys. |

### [`bst.py`](docs/bst.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`BinarySearchTree`](docs/bst.md#binarysearchtree) | class | Plain unbalanced binary search tree. |

### [`convex.py`](docs/convex.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`LiChaoTree`](docs/convex.md#lichaotree) | class | Li Chao tree for minimum queries on affine functions. |
| [`MonotoneConvexHullTrick`](docs/convex.md#monotoneconvexhulltrick) | class | Deque-based convex hull trick for monotone slopes and monotone queries. |

### [`cumulative.py`](docs/cumulative.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`Cumulative`](docs/cumulative.md#cumulative) | class | Prefix-aggregate structure for static range queries. |
| [`CumulativeSum2D`](docs/cumulative.md#cumulativesum2d) | class | 2D cumulative sums with constant-time ``rectangle_sum`` queries. |
| [`Imos1D`](docs/cumulative.md#imos1d) | class | 1D difference-array helper for offline range additions. |
| [`Imos2D`](docs/cumulative.md#imos2d) | class | 2D difference-array helper for offline rectangle additions. |

### [`dsu.py`](docs/dsu.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`DisjointSetUnion`](docs/dsu.md#disjointsetunion) | class | Disjoint Set Union (Union-Find) data structure. |
| [`WeightedDSU`](docs/dsu.md#weighteddsu) | class | Weighted Disjoint Set Union data structure. |
| [`DSUWithPotential`](docs/dsu.md#dsuwithpotential) | class | Disjoint Set Union with potential/weight for general group operations. |
| [`PartiallyPersistentDSU`](docs/dsu.md#partiallypersistentdsu) | class | Partially persistent disjoint-set union. |
| [`UndoableDSU`](docs/dsu.md#undoabledsu) | class | Disjoint-set union with rollback support. |
| [`RangeParallelDSU`](docs/dsu.md#rangeparalleldsu) | class | A DSU (Disjoint Set Union) structure that supports merging two equal-length intervals in parallel, while maintaining an accumulated “pair‐contribution” sum. |
| [`QueryDSU`](docs/dsu.md#querydsu) | class | Query-based Disjoint Set Union with path optimization based on a custom function. |
| [`DSUOnlyPathHalving`](docs/dsu.md#dsuonlypathhalving) | class | Disjoint Set Union with only path halving optimization and explicit parent-child relationships. |

### [`fenwicktree.py`](docs/fenwicktree.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`FenwickTree`](docs/fenwicktree.md#fenwicktree) | class | Fenwick Tree (Binary Indexed Tree) for efficient prefix sum queries. |
| [`GroupFenwickTree`](docs/fenwicktree.md#groupfenwicktree) | class | Fenwick tree over an abelian group. |
| [`RangeAddPointGet`](docs/fenwicktree.md#rangeaddpointget) | class | Range add and point get data structure using Fenwick Tree. |
| [`GroupRangeAddPointGet`](docs/fenwicktree.md#grouprangeaddpointget) | class | Range add and point get over an abelian group. |
| [`RangeSetBIT`](docs/fenwicktree.md#rangesetbit) | class | Range-based set data structure using Fenwick Tree for order statistics. |
| [`RangeMultisetBIT`](docs/fenwicktree.md#rangemultisetbit) | class | Range-based multiset data structure using Fenwick Tree. |
| [`SortedSetBIT`](docs/fenwicktree.md#sortedsetbit) | class | Sorted set data structure for arbitrary comparable elements using Fenwick Tree. |
| [`SortedMultisetBIT`](docs/fenwicktree.md#sortedmultisetbit) | class | Sorted multiset data structure for arbitrary comparable elements using Fenwick Tree. |

### [`hash.py`](docs/hash.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SafeIntegerDict`](docs/hash.md#safeintegerdict) | class | Dictionary with collision-resistant storage for integer keys. |
| [`SafeIntegerSet`](docs/hash.md#safeintegerset) | class | Set with collision-resistant storage for integer elements. |

### [`intervalset.py`](docs/intervalset.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`IntervalSet`](docs/intervalset.md#intervalset) | class | Disjoint interval set with add/remove and point queries. |
| [`IntervalMap`](docs/intervalset.md#intervalmap) | class | Store maximal constant runs on a fixed half-open integer interval. |

### [`linkedlist.py`](docs/linkedlist.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`DoublyLinkedList`](docs/linkedlist.md#doublylinkedlist) | class | Doubly linked list with O(1) end operations and node-handle operations. |
| [`SpliceableLinkedLists`](docs/linkedlist.md#spliceablelinkedlists) | class | Collection of singly linked lists with O(1) append and splice-to-back. |

### [`persistent.py`](docs/persistent.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`PartiallyPersistentArray`](docs/persistent.md#partiallypersistentarray) | class | Partially persistent array with efficient version management. |
| [`FullyPersistentArray`](docs/persistent.md#fullypersistentarray) | class | Fully persistent array supporting updates to any version. |
| [`FullyPersistentDSU`](docs/persistent.md#fullypersistentdsu) | class | Fully persistent disjoint set union (Union-Find) data structure. |
| [`FullyPersistentSegmentTree`](docs/persistent.md#fullypersistentsegmenttree) | class | Fully persistent segment tree without lazy propagation. |
| [`FullyPersistentLazySegmentTree`](docs/persistent.md#fullypersistentlazysegmenttree) | class | Fully persistent segment tree with lazy propagation. |

### [`queue.py`](docs/queue.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`heapify`](docs/queue.md#heapify) | function | Return a heapified copy of values. |
| [`worst_case_heap_for_heapsort`](docs/queue.md#worst_case_heap_for_heapsort) | function | Return a max-heap causing many swaps in the sort phase of heapsort. |
| [`PriorityQueue`](docs/queue.md#priorityqueue) | class | Priority queue implementation supporting both min-heap and max-heap. |
| [`RadixHeap`](docs/queue.md#radixheap) | class | Radix heap for monotone non-negative integer keys. |
| [`DoubleEndedPriorityQueue`](docs/queue.md#doubleendedpriorityqueue) | class | Double-ended priority queue supporting both min and max operations. |
| [`DoubleEndedQueue`](docs/queue.md#doubleendedqueue) | class | Double-ended queue (deque) with O(1) amortized operations at both ends. |
| [`DeletablePriorityQueue`](docs/queue.md#deletablepriorityqueue) | class | Priority queue with arbitrary-value removal via ``remove``. |
| [`OffsetPriorityQueue`](docs/queue.md#offsetpriorityqueue) | class | Priority queue with global offset support for all elements. |
| [`PersistentLeftistHeap`](docs/queue.md#persistentleftistheap) | class | Persistent meldable heap implemented as a leftist heap. |
| [`KeyedPriorityQueue`](docs/queue.md#keyedpriorityqueue) | class | Stable priority queue with a key computed once per insertion. |

### [`range2d.py`](docs/range2d.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`CompressedFenwickTree2D`](docs/range2d.md#compressedfenwicktree2d) | class | Offline 2D Fenwick tree on sparse integer coordinates. |
| [`CompressedFenwickMax2D`](docs/range2d.md#compressedfenwickmax2d) | class | Maintain prefix maxima under point chmax on sparse integer coordinates. |
| [`KDTree2D`](docs/range2d.md#kdtree2d) | class | Static 2D k-d tree with point updates, rectangle-sum queries, and rectangle point enumeration. |
| [`LazyKDTree2D`](docs/range2d.md#lazykdtree2d) | class | Static 2D k-d tree with lazy rectangle updates and rectangle queries. |
| [`PointAddRectangleSum`](docs/range2d.md#pointaddrectanglesum) | class | Sparse point-add rectangle-sum data structure. |
| [`RectangleAddPointGet`](docs/range2d.md#rectangleaddpointget) | class | Sparse rectangle-add point-get data structure. |
| [`static_rectangle_union_area`](docs/range2d.md#static_rectangle_union_area) | function | Return the area covered by at least one half-open rectangle. |
| [`static_rectangle_add_rectangle_sum`](docs/range2d.md#static_rectangle_add_rectangle_sum) | function | Solve static rectangle-add rectangle-sum queries offline. |

### [`segtree.py`](docs/segtree.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SegmentTree`](docs/segtree.md#segmenttree) | class | Segment tree for point updates and ordered range products. |
| [`RangeMinPointSet`](docs/segtree.md#rangeminpointset) | class | Segment tree specialized for point updates and range minima. |
| [`RangeLinearAddRangeMin`](docs/segtree.md#rangelinearaddrangemin) | class | Range linear-add and range-min structure by sqrt decomposition. |
| [`SegmentTreeBeats`](docs/segtree.md#segmenttreebeats) | class | Segment tree beats for ``chmin/chmax/add/update`` and range statistics. |
| [`SegmentTree2D`](docs/segtree.md#segmenttree2d) | class | Dense two-dimensional segment tree for point updates and rectangle products. |
| [`DualSegmentTree`](docs/segtree.md#dualsegmenttree) | class | Dual segment tree for range updates and point queries. |
| [`LazySegmentTree`](docs/segtree.md#lazysegmenttree) | class | Lazy segment tree for point/range updates and ordered range products. |
| [`RangeAffineRangeSum`](docs/segtree.md#rangeaffinerangesum) | class | Range affine updates and modular range sums over an initially zero array. |
| [`MergeSortTree`](docs/segtree.md#mergesorttree) | class | Static range counts and aggregates of values at most a threshold. |

### [`slopetrick.py`](docs/slopetrick.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SlopeTrick`](docs/slopetrick.md#slopetrick) | class | Maintain a convex piecewise-linear function by slope trick. |

### [`sparsetable.py`](docs/sparsetable.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SparseTable`](docs/sparsetable.md#sparsetable) | class | Sparse Table for efficient range queries with idempotent operations. |
| [`DisjointSparseTable`](docs/sparsetable.md#disjointsparsetable) | class | Disjoint sparse table for associative range queries. |

### [`swag.py`](docs/swag.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`SlidingWindowAggregation`](docs/swag.md#slidingwindowaggregation) | class | Double-ended sliding-window aggregation structure. |

### [`treap.py`](docs/treap.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ImplicitTreap`](docs/treap.md#implicittreap) | class | Implicit Treap with lazy propagation for sequence operations. |
| [`Treap`](docs/treap.md#treap) | class | Treap implementation for ordered set operations. |
| [`TreapMultiset`](docs/treap.md#treapmultiset) | class | Treap implementation for ordered multiset operations. |
| [`SegmentedImplicitTreap`](docs/treap.md#segmentedimplicittreap) | class | Implicit treap whose nodes represent constant segments. |

### [`wavelet.py`](docs/wavelet.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`FullyIndexableDictionary`](docs/wavelet.md#fullyindexabledictionary) | class | Bit vector packed in 32-bit blocks with rank and select support. |
| [`WaveletMatrix`](docs/wavelet.md#waveletmatrix) | class | Wavelet matrix for static integer sequences. |

### [`wbtree.py`](docs/wbtree.md)

| API | Kind | Purpose |
| --- | --- | --- |
| [`ImplicitWeightBalancedTree`](docs/wbtree.md#implicitweightbalancedtree) | class | Implicit weight-balanced tree with lazy propagation for sequence operations. |
| [`PersistentImplicitWeightBalancedTree`](docs/wbtree.md#persistentimplicitweightbalancedtree) | class | Fully persistent implicit weight-balanced tree with lazy propagation. |

<!-- END GENERATED API -->
