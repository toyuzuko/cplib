<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure

[English](README.md)

`cplib.datastructure` を使うと、データの変化に応じて集約値、順序付き集合、連結成分を管理できます。各データ構造はパッケージから直接インポートします。[API リファレンス](#api-リファレンス)では、公開名をモジュールごとにまとめ、シグネチャ、使用例、メソッドの計算量、オンラインジャッジの解答例へのリンクを掲載しています。

## データ構造の選び方

区間クエリに使うデータ構造は、配列をどう更新するかで選びます。更新がない場合は、区間内の値をまとめる演算の性質に応じて、前処理の方法を選びます。

| 用途 | データ構造 | 選ぶ理由 |
| --- | --- | --- |
| 更新のない配列の区間和・区間 XOR | [`Cumulative`](docs/cumulative.ja.md#cumulative) | `O(n)` で構築できます。区間の両端に対応する累積値の差や XOR を取れば、`O(1)` で答えが求まります。 |
| 更新のない配列の区間最小値・最大値・最大公約数 | [`SparseTable`](docs/sparsetable.ja.md#sparsetable) | 演算が冪等なので、重なりのある 2 区間の結果を使えます。`O(n log n)` の前処理後、各クエリに `O(1)` で答えられます。 |
| 更新のない配列で要素の順序を保って区間積を求める | [`DisjointSparseTable`](docs/sparsetable.ja.md#disjointsparsetable) | 結合法則が成り立つ演算なら、`O(n log n)` の前処理後、各クエリに `O(1)` で答えられます。 |
| 1 点加算と区間和 | [`FenwickTree`](docs/fenwicktree.ja.md#fenwicktree) | `O(n)` の領域で、更新と和の計算を `O(log n)` で行えます。 |
| 1 点代入と区間積 | [`SegmentTree`](docs/segtree.ja.md#segmenttree) | 更新とクエリを `O(log n)` で行えます。結合的な演算と単位元を指定します。 |
| 区間更新と区間積 | [`LazySegmentTree`](docs/segtree.ja.md#lazysegmenttree) | 更新を合成し、集約値に `O(1)` で適用できる場合、各操作を `O(log n)` で行えます。 |
| 更新前の値を取得する区間代入 | [`IntervalMap`](docs/intervalset.ja.md#intervalmap) | 上書きした区間と旧値を返し、値の等しい隣接区間を併合します。 |
| 更新のない配列で区間内の順位や k 番目に小さい値を求める | [`WaveletMatrix`](docs/wavelet.ja.md#waveletmatrix) | 値域が `0` 以上 `V` 未満の整数なら、各クエリに `O(log V)` で答えられます。 |

これらの計算量は、値のサイズが固定で、コールバックの実行が定数時間であることを前提とします。

疎な点集合に対し、[CompressedFenwickMax2D](docs/range2d.ja.md#compressedfenwickmax2d) を使うと、各点の値を増やす更新（`chmax`）と累積最大値の取得ができます。問い合わせでは、両方の座標の上限を含めるか、どちらも含めないかを選べます。更新する点はあらかじめ登録します。範囲に更新済みの点がなければ `None` を返します。[ABC266 Ex](../../test/atcoder/abc266ex/fenwick_max_2d.py) では、3 座標の大小関係で遷移する DP をこの構造で高速化します。

[ABC255 Ex](../../test/atcoder/abc255ex/interval_map.py) では `IntervalMap.assign` が返す区間から更新前の値を取得します。[ABC256 Ex](../../test/atcoder/abc256ex/interval_map.py) では `IntervalMap.apply` と Fenwick 木を組み合わせ、区間の整数除算と区間和を処理します。

### 連結性・順序付き多重集合・長方形領域のクエリ

- **連結性**　集合の併合と連結性の判定には [`DisjointSetUnion`](docs/dsu.ja.md#disjointsetunion) を使います。併合を逆順に取り消す場合は [`UndoableDSU`](docs/dsu.ja.md#undoabledsu)、過去の状態から分岐する場合は [`FullyPersistentDSU`](docs/persistent.ja.md#fullypersistentdsu) が適しています。
- **順序付き多重集合**　キーの候補を事前に列挙できる場合は [`SortedMultisetBIT`](docs/fenwicktree.ja.md#sortedmultisetbit)、処理の途中で未知のキーを追加する場合は [`TreapMultiset`](docs/treap.ja.md#treapmultiset) を使います。どちらも重複を含めて順位や k 番目の値を求められます。
- **長方形領域**　更新のないグリッドで長方形領域の和を求めるには [`CumulativeSum2D`](docs/cumulative.ja.md#cumulativesum2d) を使います。疎な点集合を扱う場合や、長方形領域の一括更新、オフラインでの走査が必要な場合は [`range2d`](docs/range2d.ja.md) を参照してください。

## クイックスタート

各スコアの変化量が分かっているとします。最初に一度だけ構築し、その後は 0 始まりの添字で位置を指定して変化量を加えます。`range_sum(l, r)` の右端は区間に含みません。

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

[`bisect_left`](docs/fenwicktree.ja.md#fenwicktreebisect_left) を使う場合は、累積和が単調非減少になるよう、すべてのスコアを非負に保ってください。戻り値は接頭辞の長さです。目標値が総和を超えると `n + 1` が返ります。

最小値のクエリには、同じ半開区間の規約でセグメント木を使います。ここで `set` は古いスコアを置き換えます。取り得るどのスコアよりも小さくならない値を単位元に選んでください。

```python
from cplib.datastructure import SegmentTree

tree = SegmentTree(4, min, 10**9)
tree.build([4, 2, 7, 1])
tree.set(1, 5)
assert tree.prod(1, 3) == 5
assert tree.prod(2, 2) == 10**9  # Empty range
```

空区間を指定する前にメソッドの前提条件を確認してください。たとえば、2 種類のスパーステーブルはどちらも `l < r` が必要です。遅延更新で区間長を和と一緒に保持する方法は、[`LazySegmentTree` の使用例](docs/segtree.ja.md#lazysegmenttree)を参照してください。

## API リファレンス

### [`avltree.py`](docs/avltree.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`AVLTree`](docs/avltree.ja.md#avltree) | class | 順序付き集合演算のための AVL 木実装。 |
| [`ImplicitAVLTree`](docs/avltree.ja.md#implicitavltree) | class | 列操作用の遅延伝播付き暗黙的 AVL 木。 |
| [`PersistentImplicitAVLTree`](docs/avltree.ja.md#persistentimplicitavltree) | class | 遅延伝播付きの完全永続暗黙的 AVL 木。 |

### [`binarytrie.py`](docs/binarytrie.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`BinaryTrie`](docs/binarytrie.ja.md#binarytrie) | class | 整数集合操作用の二分トライ。 |
| [`MergeableBinaryTrie`](docs/binarytrie.ja.md#mergeablebinarytrie) | class | 結合的な演算に対応し、複数のトライを併合できる二分トライです。 |
| [`RangeSortRangeProd`](docs/binarytrie.ja.md#rangesortrangeprod) | class | 相異なる整数キーを持つ列の区間ソートと順序付き積。 |

### [`bst.py`](docs/bst.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`BinarySearchTree`](docs/bst.ja.md#binarysearchtree) | class | 非平衡二分探索木。 |

### [`convex.py`](docs/convex.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`LiChaoTree`](docs/convex.ja.md#lichaotree) | class | アフィン関数の最小値クエリ用 Li Chao 木。 |
| [`MonotoneConvexHullTrick`](docs/convex.ja.md#monotoneconvexhulltrick) | class | 傾きとクエリが単調な場合に使う、デックを用いた Convex Hull Trick。 |

### [`cumulative.py`](docs/cumulative.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Cumulative`](docs/cumulative.ja.md#cumulative) | class | 更新のない配列の区間クエリに使う累積集約。 |
| [`CumulativeSum2D`](docs/cumulative.ja.md#cumulativesum2d) | class | 2 次元累積和。``rectangle_sum`` クエリは O(1) 時間です。 |
| [`Imos1D`](docs/cumulative.ja.md#imos1d) | class | 区間加算をまとめて処理する 1 次元差分配列（いもす法）。 |
| [`Imos2D`](docs/cumulative.ja.md#imos2d) | class | 長方形領域への加算をまとめて処理する 2 次元差分配列（いもす法）。 |

### [`dsu.py`](docs/dsu.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`DisjointSetUnion`](docs/dsu.ja.md#disjointsetunion) | class | 素集合併合データ構造（Union-Find）。 |
| [`WeightedDSU`](docs/dsu.ja.md#weighteddsu) | class | 重み付き素集合併合データ構造。 |
| [`DSUWithPotential`](docs/dsu.ja.md#dsuwithpotential) | class | 群演算一般に対応するポテンシャル（重み）付き素集合データ構造。 |
| [`PartiallyPersistentDSU`](docs/dsu.ja.md#partiallypersistentdsu) | class | 部分永続 DSU。 |
| [`UndoableDSU`](docs/dsu.ja.md#undoabledsu) | class | ロールバック可能な素集合データ構造。 |
| [`RangeParallelDSU`](docs/dsu.ja.md#rangeparalleldsu) | class | 同じ長さの 2 区間で対応する位置の要素を一括で併合し、併合時に求める寄与の総和を管理する DSU。 |
| [`QueryDSU`](docs/dsu.ja.md#querydsu) | class | 指定した比較方法で根までの経路上の最適な要素を求める DSU。 |
| [`DSUOnlyPathHalving`](docs/dsu.ja.md#dsuonlypathhalving) | class | 経路半減法だけを用い、併合時に親子関係を明示的に指定する DSU。 |

### [`fenwicktree.py`](docs/fenwicktree.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FenwickTree`](docs/fenwicktree.ja.md#fenwicktree) | class | 累積和クエリを効率よく処理する Fenwick 木（Binary Indexed Tree）。 |
| [`GroupFenwickTree`](docs/fenwicktree.ja.md#groupfenwicktree) | class | アーベル群上の Fenwick 木。 |
| [`RangeAddPointGet`](docs/fenwicktree.ja.md#rangeaddpointget) | class | Fenwick 木による区間加算・一点取得のデータ構造。 |
| [`GroupRangeAddPointGet`](docs/fenwicktree.ja.md#grouprangeaddpointget) | class | アーベル群上の区間加算・一点取得。 |
| [`RangeSetBIT`](docs/fenwicktree.ja.md#rangesetbit) | class | 順序統計量を扱える、整数の値域を固定した Fenwick 木による集合。 |
| [`RangeMultisetBIT`](docs/fenwicktree.ja.md#rangemultisetbit) | class | Fenwick 木ベースの値域付き多重集合。 |
| [`SortedSetBIT`](docs/fenwicktree.ja.md#sortedsetbit) | class | Fenwick 木を用いた、比較可能な任意の要素向け順序付き集合。 |
| [`SortedMultisetBIT`](docs/fenwicktree.ja.md#sortedmultisetbit) | class | Fenwick 木を用いた、比較可能な任意の要素向け順序付き多重集合。 |

### [`hash.py`](docs/hash.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SafeIntegerDict`](docs/hash.ja.md#safeintegerdict) | class | 整数キーを衝突耐性のある方法で格納する辞書。 |
| [`SafeIntegerSet`](docs/hash.ja.md#safeintegerset) | class | 整数要素を衝突耐性のある方法で格納する集合。 |

### [`intervalset.py`](docs/intervalset.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`IntervalSet`](docs/intervalset.ja.md#intervalset) | class | 追加・削除と点クエリに対応する互いに素な区間集合。 |
| [`IntervalMap`](docs/intervalset.ja.md#intervalmap) | class | 固定の半開整数区間を、同じ値が続く極大区間に分けて管理します。 |

### [`linkedlist.py`](docs/linkedlist.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`DoublyLinkedList`](docs/linkedlist.ja.md#doublylinkedlist) | class | 両端の操作とノードハンドル操作が O(1) の双方向連結リスト。 |
| [`SpliceableLinkedLists`](docs/linkedlist.ja.md#spliceablelinkedlists) | class | O(1) の追加と末尾併合に対応する単方向連結リストの集合。 |

### [`persistent.py`](docs/persistent.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`PartiallyPersistentArray`](docs/persistent.ja.md#partiallypersistentarray) | class | 効率的なバージョン管理に対応した部分永続配列。 |
| [`FullyPersistentArray`](docs/persistent.ja.md#fullypersistentarray) | class | 任意のバージョンを更新できる完全永続配列。 |
| [`FullyPersistentDSU`](docs/persistent.ja.md#fullypersistentdsu) | class | 完全永続素集合データ構造（Union-Find）。 |
| [`FullyPersistentSegmentTree`](docs/persistent.ja.md#fullypersistentsegmenttree) | class | 遅延伝播なしの完全永続セグメント木。 |
| [`FullyPersistentLazySegmentTree`](docs/persistent.ja.md#fullypersistentlazysegmenttree) | class | 遅延伝播付きの完全永続セグメント木。 |

### [`queue.py`](docs/queue.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`heapify`](docs/queue.ja.md#heapify) | function | 値をコピーしてヒープを構築し、その結果を返します。 |
| [`worst_case_heap_for_heapsort`](docs/queue.ja.md#worst_case_heap_for_heapsort) | function | ヒープソートの整列段階で交換が多く発生する最大ヒープを返します。 |
| [`PriorityQueue`](docs/queue.ja.md#priorityqueue) | class | 最小ヒープと最大ヒープの両方に対応する優先度付きキュー。 |
| [`RadixHeap`](docs/queue.ja.md#radixheap) | class | 単調非減少な非負整数キー用の基数ヒープ。 |
| [`DoubleEndedPriorityQueue`](docs/queue.ja.md#doubleendedpriorityqueue) | class | 最小値と最大値の両方を扱う両端優先度付きキュー。 |
| [`DoubleEndedQueue`](docs/queue.ja.md#doubleendedqueue) | class | 両端の操作が償却 O(1) の両端キュー（deque）。 |
| [`DeletablePriorityQueue`](docs/queue.ja.md#deletablepriorityqueue) | class | ``remove`` で任意の値を削除できる優先度付きキュー。 |
| [`OffsetPriorityQueue`](docs/queue.ja.md#offsetpriorityqueue) | class | 全要素へのオフセット加算に対応した優先度付きキュー。 |
| [`PersistentLeftistHeap`](docs/queue.ja.md#persistentleftistheap) | class | 左傾ヒープ（Leftist Heap）で実装した併合可能な永続ヒープ。 |
| [`KeyedPriorityQueue`](docs/queue.ja.md#keyedpriorityqueue) | class | 挿入時にキーを 1 回計算し、同じキーの要素を挿入順に取り出せる優先度付きキューです。 |

### [`range2d.py`](docs/range2d.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`CompressedFenwickTree2D`](docs/range2d.ja.md#compressedfenwicktree2d) | class | 疎な整数座標系におけるオフライン 2 次元 Fenwick 木。 |
| [`CompressedFenwickMax2D`](docs/range2d.ja.md#compressedfenwickmax2d) | class | 疎な整数座標で点の chmax と累積最大値を扱います。 |
| [`KDTree2D`](docs/range2d.ja.md#kdtree2d) | class | 点更新、矩形和クエリ、矩形内の点列挙に対応する静的 2 次元 k-d 木。 |
| [`LazyKDTree2D`](docs/range2d.ja.md#lazykdtree2d) | class | 矩形遅延更新と矩形クエリに対応する静的 2 次元 k-d 木。 |
| [`PointAddRectangleSum`](docs/range2d.ja.md#pointaddrectanglesum) | class | 疎な点集合での一点加算・長方形領域和クエリ用のデータ構造。 |
| [`RectangleAddPointGet`](docs/range2d.ja.md#rectangleaddpointget) | class | 疎な座標での長方形領域への加算・一点取得用のデータ構造。 |
| [`static_rectangle_union_area`](docs/range2d.ja.md#static_rectangle_union_area) | function | 1 つ以上の半開長方形が覆う面積を返します。 |
| [`static_rectangle_add_rectangle_sum`](docs/range2d.ja.md#static_rectangle_add_rectangle_sum) | function | 静的な長方形加算・長方形和クエリをオフラインで処理します。 |

### [`segtree.py`](docs/segtree.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SegmentTree`](docs/segtree.ja.md#segmenttree) | class | 点更新と順序付き区間積に対応するセグメント木。 |
| [`RangeMinPointSet`](docs/segtree.ja.md#rangeminpointset) | class | 点更新と区間最小値に特化したセグメント木。 |
| [`RangeLinearAddRangeMin`](docs/segtree.ja.md#rangelinearaddrangemin) | class | 平方分割による区間一次式加算・区間最小値クエリ。 |
| [`SegmentTreeBeats`](docs/segtree.ja.md#segmenttreebeats) | class | ``chmin/chmax/add/update`` と区間統計に対応する Segment Tree Beats。 |
| [`SegmentTree2D`](docs/segtree.ja.md#segmenttree2d) | class | 点更新と矩形積計算に対応した高密度 2 次元セグメント木。 |
| [`DualSegmentTree`](docs/segtree.ja.md#dualsegmenttree) | class | 区間更新・一点クエリに対応する双対セグメント木。 |
| [`LazySegmentTree`](docs/segtree.ja.md#lazysegmenttree) | class | 点・区間更新と順序付き区間積に対応する遅延伝播セグメント木。 |
| [`RangeAffineRangeSum`](docs/segtree.ja.md#rangeaffinerangesum) | class | 初期値 0 の配列に対する区間アフィン更新と区間和（法演算）。 |
| [`MergeSortTree`](docs/segtree.ja.md#mergesorttree) | class | 更新のない配列で、区間内のしきい値以下の要素の個数と集約値を求めます。 |

### [`slopetrick.py`](docs/slopetrick.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SlopeTrick`](docs/slopetrick.ja.md#slopetrick) | class | Slope Trick で凸区分線形関数を管理します。 |

### [`sparsetable.py`](docs/sparsetable.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SparseTable`](docs/sparsetable.ja.md#sparsetable) | class | 冪等な演算を使う区間クエリ用のスパーステーブル。 |
| [`DisjointSparseTable`](docs/sparsetable.ja.md#disjointsparsetable) | class | 結合的な演算で区間クエリを処理する非重複スパーステーブル。 |

### [`swag.py`](docs/swag.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SlidingWindowAggregation`](docs/swag.ja.md#slidingwindowaggregation) | class | 両端から操作できるスライディングウィンドウ集約構造。 |

### [`treap.py`](docs/treap.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ImplicitTreap`](docs/treap.ja.md#implicittreap) | class | 列操作用の遅延伝播付き暗黙的 Treap。 |
| [`Treap`](docs/treap.ja.md#treap) | class | Treap を使った順序付き集合です。 |
| [`TreapMultiset`](docs/treap.ja.md#treapmultiset) | class | 順序付き多重集合操作用の Treap 実装。 |
| [`SegmentedImplicitTreap`](docs/treap.ja.md#segmentedimplicittreap) | class | 各ノードが同じ値の連続区間を表す暗黙的 Treap。 |

### [`wavelet.py`](docs/wavelet.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`FullyIndexableDictionary`](docs/wavelet.ja.md#fullyindexabledictionary) | class | rank/select に対応する、32 ビットブロックに詰めたビットベクトル。 |
| [`WaveletMatrix`](docs/wavelet.ja.md#waveletmatrix) | class | 静的整数列用のウェーブレット行列。 |

### [`wbtree.py`](docs/wbtree.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`ImplicitWeightBalancedTree`](docs/wbtree.ja.md#implicitweightbalancedtree) | class | 列操作用の遅延伝播付き暗黙的重み平衡木。 |
| [`PersistentImplicitWeightBalancedTree`](docs/wbtree.ja.md#persistentimplicitweightbalancedtree) | class | 遅延伝播付きの完全永続暗黙的重み平衡木。 |
