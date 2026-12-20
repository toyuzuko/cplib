<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.queue

[English](queue.md)

[パッケージガイド](../README.ja.md) · [ソース](../queue.py)

[`heapify`](#heapify) · [`worst_case_heap_for_heapsort`](#worst_case_heap_for_heapsort) · [`PriorityQueue`](#priorityqueue) · [`RadixHeap`](#radixheap) · [`DoubleEndedPriorityQueue`](#doubleendedpriorityqueue) · [`DoubleEndedQueue`](#doubleendedqueue) · [`DeletablePriorityQueue`](#deletablepriorityqueue) · [`OffsetPriorityQueue`](#offsetpriorityqueue) · [`PersistentLeftistHeap`](#persistentleftistheap) · [`KeyedPriorityQueue`](#keyedpriorityqueue)

## `heapify`

[ソース](../queue.py#L9) · [AOJ · ALDS1_9_B](../../../test/aoj/ALDS1_9_B.test.py)

値をコピーしてヒープを構築し、その結果を返します。

```python
heapify(values: Sequence[KeyT], ascending: bool = True) -> list[KeyT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[KeyT]` | 入力値。 |
| `ascending` | `bool` | True なら最小ヒープ、False なら最大ヒープを構築します。 |

**戻り値** — ヒープ配列表現。

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.datastructure import heapify

values = [3, 1, 4, 2]
heapify(values)[0], heapify(values, ascending=False)[0]  # => (1, 4)
```

## `worst_case_heap_for_heapsort`

[ソース](../queue.py#L40) · [AOJ · ALDS1_9_D](../../../test/aoj/ALDS1_9_D.test.py)

ヒープソートの整列段階で交換が多く発生する最大ヒープを返します。

1 始まりの添字を使う標準的なヒープソートでの削除手順を逆にたどり、各段階で最も深い経路のうち一番右のものを選んで順列を構成します。厳密な最悪ケースの順列を求める場合は、すべて異なる値を指定してください。

```python
worst_case_heap_for_heapsort(values: Sequence[KeyT]) -> list[KeyT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[KeyT]` | 並べ替える値。 |

**戻り値** — 入力値を最大ヒープ条件を満たすように並べた配列。

**時間計算量** — O(n log n)、ここで ``n = len(values)``。

**空間計算量** — O(n)

**使用例**

```python
from cplib.datastructure import worst_case_heap_for_heapsort

worst_case_heap_for_heapsort([1, 2, 3, 4])  # => [4, 2, 3, 1]
```

## `PriorityQueue`

[メソッド](#priorityqueue-メソッド) · [ソース](../queue.py#L81) · [AOJ · ALDS1_9_C](../../../test/aoj/ALDS1_9_C.test.py) · [AOJ · ITP2_2_C](../../../test/aoj/ITP2_2_C.test.py)

最小ヒープと最大ヒープの両方に対応する優先度付きキュー。

``ascending=True`` なら最小ヒープ、``ascending=False`` なら最大ヒープとして動作する汎用優先度付きキューです。内部では Python の heapq を使います。

```python
PriorityQueue(ascending: bool = True)
```

優先度付きキューを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ascending` | `bool` | True の場合は最小ヒープ、False の場合は最大ヒープとして動作します。既定値は True です。 |

**構築時間** — O(1)

**時間計算量**

- `push` は `O(log n)`。
- `pop` は `O(log n)`。
- `build` は `O(n)`。

**空間計算量** — O(n)

| 属性 | 説明 |
| --- | --- |
| `_ascending` | True の場合、最小ヒープとして動作します。False の場合は最大ヒープとして動作します。 |
| `_heap` | 内部ヒープ配列。 |

**使用例**

```python
from cplib.datastructure import PriorityQueue

# Min-heap example
pq = PriorityQueue[int](ascending=True)
pq.push(3)
pq.push(1)
pq.push(4)
print(pq.pop())  # 1

# Max-heap example
pq = PriorityQueue[int](ascending=False)
pq.build([3, 1, 4, 1, 5])
print(pq.pop())  # 5
```

### `PriorityQueue` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`size`](#priorityqueuesize) | キュー内の要素数を返します。 | O(1) |
| [`build`](#priorityqueuebuild) | 配列からヒープを O(n) 時間で構築します。 | O(n) |
| [`push`](#priorityqueuepush) | ヒープに値をプッシュします。 | O(log n) |
| [`pop`](#priorityqueuepop) | ヒープから先頭要素を取り出して返します。 | O(log n) |
| [`top`](#priorityqueuetop) | 要素を削除せずに最上位の要素を取得します。 | O(1) |
| [`ascending`](#priorityqueueascending) | この優先度付きキューが最小ヒープであるかどうかを判定します。 | O(1) |
| [`__len__`](#priorityqueue__len__) | キュー内の要素数を返します。 | O(1) |

### `PriorityQueue.size`

[PriorityQueue のメソッド](#priorityqueue-メソッド) · [ソース](../queue.py#L146)

```python
size() -> int
```

キュー内の要素数を返します。

**戻り値** — 保存されている要素の数。

**時間計算量** — O(1)

### `PriorityQueue.build`

[PriorityQueue のメソッド](#priorityqueue-メソッド) · [ソース](../queue.py#L158)

```python
build(arr: list[KeyT]) -> None
```

配列からヒープを O(n) 時間で構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[KeyT]` | ヒープを構築する配列。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `PriorityQueue.push`

[PriorityQueue のメソッド](#priorityqueue-メソッド) · [ソース](../queue.py#L173)

```python
push(val: KeyT) -> None
```

ヒープに値をプッシュします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `val` | `KeyT` | プッシュする値。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `PriorityQueue.pop`

[PriorityQueue のメソッド](#priorityqueue-メソッド) · [ソース](../queue.py#L192)

```python
pop() -> KeyT
```

ヒープから先頭要素を取り出して返します。

**戻り値** — 先頭要素（昇順なら最小、降順なら最大）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ヒープが空の場合。 |

**時間計算量** — O(log n)

### `PriorityQueue.top`

[PriorityQueue のメソッド](#priorityqueue-メソッド) · [ソース](../queue.py#L212)

```python
top() -> KeyT
```

要素を削除せずに最上位の要素を取得します。

**戻り値** — 先頭要素（昇順なら最小、降順なら最大）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ヒープが空の場合。 |

**時間計算量** — O(1)

### `PriorityQueue.ascending`

[PriorityQueue のメソッド](#priorityqueue-メソッド) · [ソース](../queue.py#L230)

```python
ascending: bool
```

この優先度付きキューが最小ヒープであるかどうかを判定します。

**戻り値** — 小さい値が先に取り出される場合は True、それ以外の場合は False です。

**時間計算量** — O(1)

### `PriorityQueue.__len__`

[PriorityQueue のメソッド](#priorityqueue-メソッド) · [ソース](../queue.py#L134)

```python
__len__() -> int
```

キュー内の要素数を返します。

**戻り値** — 保存されている要素の数。

**時間計算量** — O(1)

## `RadixHeap`

[メソッド](#radixheap-メソッド) · [ソース](../queue.py#L243)

単調非減少な非負整数キー用の基数ヒープ。

``push(key, value)`` と ``pop()`` に対応する優先度付きキューです。取り出すキーは単調非減少で、非負整数の辺重みを持つグラフでのダイクストラ法に使えます。

```python
RadixHeap(last: int = 0)
```

空の基数ヒープを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `last` | `int` | キーの初期下限。追加するすべてのキーはこの値以上である必要があります。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``last`` が負の場合。 |

**構築時間** — O(1)

**空間計算量** — n を要素数、B をこれまでの最大キーのビット長として O(n + B)。

**使用例**

```python
from cplib.datastructure import RadixHeap

queue = RadixHeap()
queue.push(5, 'b')
queue.push(2, 'a')
queue.pop()  # => (2, 'a')
queue.push(queue.last() + 1, 'c')
queue.pop()  # => (3, 'c')
```

### `RadixHeap` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`size`](#radixheapsize) | 格納されている要素数を返します。 | O(1) |
| [`last`](#radixheaplast) | 最後に取り出したキーを返します。 | O(1) |
| [`push`](#radixheappush) | 単調性の条件を満たす整数キーと値の組を追加します。 | O(1) に加えて新規バケットの割り当てが発生します。ヒープの存続中に割り当てるバケットは最大 B 個（B はキーの最大ビット長）です。整数演算は定数時間として数えます。 |
| [`pop`](#radixheappop) | キーが最小の項目を取り出して返します。 | 最大キーのビット長を B として償却 O(B)。整数演算は定数時間として数えます。 |
| [`__len__`](#radixheap__len__) | 格納されている要素数を返します。 | O(1) |

### `RadixHeap.size`

[RadixHeap のメソッド](#radixheap-メソッド) · [ソース](../queue.py#L300)

```python
size() -> int
```

格納されている要素数を返します。

**戻り値** — 要素数。

**時間計算量** — O(1)

### `RadixHeap.last`

[RadixHeap のメソッド](#radixheap-メソッド) · [ソース](../queue.py#L312)

```python
last() -> int
```

最後に取り出したキーを返します。

**戻り値** — 最後に取り出したキー。まだ取り出していなければ初期下限。

**時間計算量** — O(1)

### `RadixHeap.push`

[RadixHeap のメソッド](#radixheap-メソッド) · [ソース](../queue.py#L324)

```python
push(key: int, value: T) -> None
```

単調性の条件を満たす整数キーと値の組を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `key` | `int` | 非負の整数キー。``last()`` 以上でなければなりません。 |
| `value` | `T` | 関連付けられた値。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``key`` が負の値か、``last()`` よりも小さい場合。 |

**戻り値** — なし。

**時間計算量**

O(1) に加えて新規バケットの割り当てが発生します。ヒープの存続中に割り当てるバケットは最大 B 個（B はキーの最大ビット長）です。整数演算は定数時間として数えます。

### `RadixHeap.pop`

[RadixHeap のメソッド](#radixheap-メソッド) · [ソース](../queue.py#L351)

```python
pop() -> tuple[int, T]
```

キーが最小の項目を取り出して返します。

**戻り値** — キーが最小の (key, value) ペア。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ヒープが空の場合。 |

**時間計算量**

最大キーのビット長を B として償却 O(B)。整数演算は定数時間として数えます。

### `RadixHeap.__len__`

[RadixHeap のメソッド](#radixheap-メソッド) · [ソース](../queue.py#L288)

```python
__len__() -> int
```

格納されている要素数を返します。

**戻り値** — 要素数。

**時間計算量** — O(1)

## `DoubleEndedPriorityQueue`

[メソッド](#doubleendedpriorityqueue-メソッド) · [ソース](../queue.py#L381) · [Library Checker · double_ended_priority_queue](../../../test/library_checker/double_ended_priority_queue.test.py)

最小値と最大値の両方を扱う両端優先度付きキュー。

内部的に最小ヒープと最大ヒープの両方を保持し、遅延削除方式を採用することで、最小値と最大値の要素への効率的なアクセスを実現しています。

値はハッシュ可能かつ比較可能である必要があります。遅延削除では一部の削除済み要素を保持します。計算量上の n は、直近の build に渡した値と、その後の push 値（削除済みも含む）の総数です。

```python
DoubleEndedPriorityQueue()
```

空の両端優先度付きキューを初期化します。

**構築時間** — O(1)

**時間計算量**

- `push` は `O(log n)`。
- `pop_min` は償却 `O(log n)`。
- `pop_max` は償却 `O(log n)`。
- `build` は `O(n)`。

**空間計算量** — O(n)

| 属性 | 説明 |
| --- | --- |
| `_max_heap` | 最大値取得用の最大ヒープ。 |
| `_min_heap` | 最小値取得用の最小ヒープ。 |
| `_max_deleted` | 最大ヒープから取り出され、最小ヒープからの削除待ちとなっている値。 |
| `_min_deleted` | 最小ヒープから取り出され、最大ヒープからの削除待ちとなっている値。 |
| `_size` | 現在の要素数。 |

**使用例**

```python
from cplib.datastructure import DoubleEndedPriorityQueue

depq = DoubleEndedPriorityQueue[int]()
depq.build([3, 1, 4, 1, 5, 9])
print(depq.pop_min())  # => 1
print(depq.pop_max())  # 9
depq.push(2)
print(depq.pop_min())  # => 1
```

### `DoubleEndedPriorityQueue` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`size`](#doubleendedpriorityqueuesize) | キュー内の要素数を返します。 | O(1) |
| [`build`](#doubleendedpriorityqueuebuild) | 配列で全ての内容を置き換え、保留中の削除処理をクリアします。 | O(n) |
| [`pop_min`](#doubleendedpriorityqueuepop_min) | 最小要素を取り出して返す。 | O(log n) の償却時間 |
| [`pop_max`](#doubleendedpriorityqueuepop_max) | 最大要素を取り出して返す。 | O(log n) の償却時間 |
| [`push`](#doubleendedpriorityqueuepush) | 両端優先度付きキューに値を追加します。 | O(log n) |
| [`__len__`](#doubleendedpriorityqueue__len__) | キュー内の要素数を返します。 | O(1) |

### `DoubleEndedPriorityQueue.size`

[DoubleEndedPriorityQueue のメソッド](#doubleendedpriorityqueue-メソッド) · [ソース](../queue.py#L448)

```python
size() -> int
```

キュー内の要素数を返します。

**戻り値** — 保存されている要素の数。

**時間計算量** — O(1)

### `DoubleEndedPriorityQueue.build`

[DoubleEndedPriorityQueue のメソッド](#doubleendedpriorityqueue-メソッド) · [ソース](../queue.py#L460)

```python
build(arr: list[KeyT]) -> None
```

配列で全ての内容を置き換え、保留中の削除処理をクリアします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[KeyT]` | 構築元の配列。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `DoubleEndedPriorityQueue.pop_min`

[DoubleEndedPriorityQueue のメソッド](#doubleendedpriorityqueue-メソッド) · [ソース](../queue.py#L479)

```python
pop_min() -> KeyT
```

最小要素を取り出して返す。

**戻り値** — キュー内の最小要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | キューが空の場合。 |

**注意点** — 最大ヒープから取り出された要素を遅延削除で処理します。

**時間計算量** — O(log n) の償却時間

### `DoubleEndedPriorityQueue.pop_max`

[DoubleEndedPriorityQueue のメソッド](#doubleendedpriorityqueue-メソッド) · [ソース](../queue.py#L506)

```python
pop_max() -> KeyT
```

最大要素を取り出して返す。

**戻り値** — キュー内の最大要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | キューが空の場合。 |

**注意点** — 最小ヒープから取り出された要素を遅延削除で処理します。

**時間計算量** — O(log n) の償却時間

### `DoubleEndedPriorityQueue.push`

[DoubleEndedPriorityQueue のメソッド](#doubleendedpriorityqueue-メソッド) · [ソース](../queue.py#L533)

```python
push(val: KeyT) -> None
```

両端優先度付きキューに値を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `val` | `KeyT` | プッシュする値。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `DoubleEndedPriorityQueue.__len__`

[DoubleEndedPriorityQueue のメソッド](#doubleendedpriorityqueue-メソッド) · [ソース](../queue.py#L436)

```python
__len__() -> int
```

キュー内の要素数を返します。

**戻り値** — 保存されている要素の数。

**時間計算量** — O(1)

## `DoubleEndedQueue`

[メソッド](#doubleendedqueue-メソッド) · [ソース](../queue.py#L550) · [AOJ · ALDS1_3_B](../../../test/aoj/ALDS1_3_B.test.py) · [Library Checker · deque](../../../test/library_checker/deque.test.py)

両端の操作が償却 O(1) の両端キュー（deque）。

2 つのスタック（リスト）で実装した両端キューです。両端での append/pop は償却 O(1) で、要素へのランダムアクセスも O(1) です。

collections.deque が使えない環境や、両端の操作に加えて O(1) のランダムアクセスが必要な場合に使えます。

```python
DoubleEndedQueue()
```

空の両端キューを初期化します。

両端キューの左側と右側を表す空のスタックを 1 つずつ作ります。

**構築時間** — O(1)

**時間計算量**

- `append` は `O(1)`。
- `appendleft` は `O(1)`。
- `pop` は償却 `O(1)`。
- `popleft` は償却 `O(1)`。
- `get` は `O(1)`。
- `len` は `O(1)`。

**空間計算量** — O(n)

| 属性 | 説明 |
| --- | --- |
| `lt` | 要素を逆順に保持する左側スタック。 |
| `rt` | 要素を通常順に保持する右側スタック。 |

**使用例**

```python
from cplib.datastructure import DoubleEndedQueue

dq = DoubleEndedQueue[int]()
dq.append(1)
dq.append(2)
dq.appendleft(0)
print(dq[0])  # => 0
print(dq[1])  # => 1
print(dq[2])  # => 2
print(dq.popleft())  # 0
print(dq.pop())  # 2

# Building a deque from both ends
dq = DoubleEndedQueue[str]()
for i in range(3):
    dq.append(f"right_{i}")
    dq.appendleft(f"left_{i}")
print(len(dq))  # 6
```

**注意点**

内部では 2 つのスタックを使います。pop 時に一方が空なら、もう一方から要素を移して、償却 O(1) を保ちます。

### `DoubleEndedQueue` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`append`](#doubleendedqueueappend) | 両端キューの右端に要素を追加します。 | 償却 O(1) 時間 |
| [`appendleft`](#doubleendedqueueappendleft) | 両端キューの左端に要素を追加します。 | 償却 O(1) 時間 |
| [`pop`](#doubleendedqueuepop) | 両端キューの右端から要素を取り出して返します。 | 償却 O(1) 時間 |
| [`popleft`](#doubleendedqueuepopleft) | 両端キューの左端から要素を取り出して返します。 | 償却 O(1) 時間 |
| [`__len__`](#doubleendedqueue__len__) | 両端キューの要素数を返します。 | O(1) |
| [`__getitem__`](#doubleendedqueue__getitem__) | 添字 i の要素を削除せずに取得します。 | O(1) |

### `DoubleEndedQueue.append`

[DoubleEndedQueue のメソッド](#doubleendedqueue-メソッド) · [ソース](../queue.py#L631)

```python
append(val: T) -> None
```

両端キューの右端に要素を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `val` | `T` | 右端に追加する値。 |

**戻り値** — なし。

**時間計算量** — 償却 O(1) 時間

### `DoubleEndedQueue.appendleft`

[DoubleEndedQueue のメソッド](#doubleendedqueue-メソッド) · [ソース](../queue.py#L646)

```python
appendleft(val: T) -> None
```

両端キューの左端に要素を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `val` | `T` | 左端に追加する値。 |

**戻り値** — なし。

**時間計算量** — 償却 O(1) 時間

### `DoubleEndedQueue.pop`

[DoubleEndedQueue のメソッド](#doubleendedqueue-メソッド) · [ソース](../queue.py#L661)

```python
pop() -> T
```

両端キューの右端から要素を取り出して返します。

**戻り値** — 最も右側の要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 両端キューが空の場合。 |

**注意点**

右スタックが空の場合、左スタックから要素を再分配してバランスを保ち、償却時間計算量を O(1) に維持します。

**時間計算量** — 償却 O(1) 時間

### `DoubleEndedQueue.popleft`

[DoubleEndedQueue のメソッド](#doubleendedqueue-メソッド) · [ソース](../queue.py#L686)

```python
popleft() -> T
```

両端キューの左端から要素を取り出して返します。

**戻り値** — 最も左側の要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 両端キューが空の場合。 |

**注意点**

左スタックが空の場合、右スタックから要素を再分配してバランスを保ち、償却時間計算量を O(1) に維持します。

**時間計算量** — 償却 O(1) 時間

### `DoubleEndedQueue.__len__`

[DoubleEndedQueue のメソッド](#doubleendedqueue-メソッド) · [ソース](../queue.py#L621)

```python
__len__() -> int
```

両端キューの要素数を返します。

**時間計算量** — O(1)

**戻り値** — 2 つのスタックに含まれる要素の合計数。

### `DoubleEndedQueue.__getitem__`

[DoubleEndedQueue のメソッド](#doubleendedqueue-メソッド) · [ソース](../queue.py#L711)

```python
__getitem__(i: int) -> T
```

添字 i の要素を削除せずに取得します。

**時間計算量** — O(1)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 取得する要素の添字（左端から 0 始まり） |

**戻り値** — 添字 i の要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 添字が範囲外の場合。 |

**注意点**

左スタックは逆順に要素を保持するため、正しく参照するには ~i（ビット単位 NOT）を使います。

## `DeletablePriorityQueue`

[メソッド](#deletablepriorityqueue-メソッド) · [ソース](../queue.py#L736)

``remove`` で任意の値を削除できる優先度付きキュー。

カウンタ辞書を使った遅延削除により、任意の要素を削除できる PriorityQueue のラッパーです。

値はハッシュ可能かつ比較可能である必要があります。遅延削除では一部の削除済み要素を保持します。計算量上の n は、直近の build に渡した値と、その後の push 値（削除済みも含む）の総数です。

```python
DeletablePriorityQueue(ascending: bool = True)
```

削除可能な優先度付きキューを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ascending` | `bool` | True の場合は最小ヒープ、False の場合は最大ヒープとして動作します。既定値は True です。 |

**構築時間** — O(1)

**時間計算量**

- `push` は `O(log n)`。
- `pop` は償却 `O(log n)`。
- `remove` は `O(1)`。
- `build` は `O(n)`。

| 属性 | 説明 |
| --- | --- |
| `_ascending` | True なら最小ヒープ、False なら最大ヒープ。 |
| `_heap` | 内部優先度キュー。 |
| `_cnt` | 各値の削除されていない個数。 |
| `_size` | 現在の要素数。 |

**使用例**

```python
from cplib.datastructure import DeletablePriorityQueue

dpq = DeletablePriorityQueue[int](ascending=True)
dpq.build([3, 1, 4, 1, 5])
dpq.remove(1)
print(dpq.pop())  # 1 (only one instance deleted)
dpq.remove(3)
print(dpq.pop())  # 4
```

**空間計算量** — O(n)

### `DeletablePriorityQueue` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`size`](#deletablepriorityqueuesize) | キュー内の有効な要素数を返します。 | O(1) |
| [`build`](#deletablepriorityqueuebuild) | 配列の内容で全要素と出現回数を置き換えます。 | O(n) |
| [`remove`](#deletablepriorityqueueremove) | ヒープから value を 1 つ削除します。 | O(1) |
| [`push`](#deletablepriorityqueuepush) | ヒープに値をプッシュします。 | O(log n) |
| [`pop`](#deletablepriorityqueuepop) | ヒープから先頭要素を取り出して返します。 | 償却 O(log n) |
| [`__len__`](#deletablepriorityqueue__len__) | キュー内の有効な要素数を返します。 | O(1) |

### `DeletablePriorityQueue.size`

[DeletablePriorityQueue のメソッド](#deletablepriorityqueue-メソッド) · [ソース](../queue.py#L804)

```python
size() -> int
```

キュー内の有効な要素数を返します。

**戻り値** — 有効な要素数。

**時間計算量** — O(1)

### `DeletablePriorityQueue.build`

[DeletablePriorityQueue のメソッド](#deletablepriorityqueue-メソッド) · [ソース](../queue.py#L816)

```python
build(arr: list[KeyT]) -> None
```

配列の内容で全要素と出現回数を置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[KeyT]` | ヒープを構築する配列。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `DeletablePriorityQueue.remove`

[DeletablePriorityQueue のメソッド](#deletablepriorityqueue-メソッド) · [ソース](../queue.py#L835)

```python
remove(val: KeyT) -> None
```

ヒープから value を 1 つ削除します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `val` | `KeyT` | 削除する値。 |

| 例外 | 説明 |
| --- | --- |
| `KeyError` | 値がキューに存在しない場合、内容は変更されません。 |

**注意点** — 遅延削除方式です。実際の削除は pop 時に行います。

**戻り値** — なし。

**時間計算量** — O(1)

### `DeletablePriorityQueue.push`

[DeletablePriorityQueue のメソッド](#deletablepriorityqueue-メソッド) · [ソース](../queue.py#L859)

```python
push(val: KeyT) -> None
```

ヒープに値をプッシュします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `val` | `KeyT` | プッシュする値。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `DeletablePriorityQueue.pop`

[DeletablePriorityQueue のメソッド](#deletablepriorityqueue-メソッド) · [ソース](../queue.py#L876)

```python
pop() -> KeyT
```

ヒープから先頭要素を取り出して返します。

**戻り値** — 先頭要素（昇順なら最小、降順なら最大）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ヒープが空の場合。 |

**注意点** — 遅延削除済みの要素を読み飛ばします。

**時間計算量** — 償却 O(log n)

### `DeletablePriorityQueue.__len__`

[DeletablePriorityQueue のメソッド](#deletablepriorityqueue-メソッド) · [ソース](../queue.py#L792)

```python
__len__() -> int
```

キュー内の有効な要素数を返します。

**戻り値** — 有効な要素数。

**時間計算量** — O(1)

## `OffsetPriorityQueue`

[メソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L903)

全要素へのオフセット加算に対応した優先度付きキュー。

全要素に一律のオフセットを適用する優先度付きキュー。全要素に定数を効率よく加減算する問題に便利です。

オフセットは遅延適用されます。格納値は変えず、pop() や top() で取得するときに加算します。

```python
OffsetPriorityQueue(ascending: bool = True)
```

オフセット優先度付きキューを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ascending` | `bool` | True の場合は最小ヒープ、False の場合は最大ヒープとして動作します。既定値は True です。 |

**構築時間** — O(1)

**時間計算量**

- `push` は `O(log n)`。
- `pop` は `O(log n)`。
- `top` は `O(1)`。
- `add_offset` は `O(1)`。
- `meld` は 1 回あたり `O(min(n, m) log(n + m))`。
- `build` は `O(n)`。

**注意点**

合計 N 要素の複数ヒープを併合する全体計算量は、併合を繰り返すため O(N (log N)²) です。

オフセット演算のため整数値のみを扱います。

| 属性 | 説明 |
| --- | --- |
| `_pq` | 実際の値を格納する内部優先度付きキュー。 |
| `_lazy` | 全要素に加えるグローバルオフセット。 |

**使用例**

```python
from cplib.datastructure import OffsetPriorityQueue

# Min-heap with offset
opq = OffsetPriorityQueue(ascending=True)
opq.push(5)
opq.push(3)
opq.add_offset(10)  # Add 10 to all elements
print(opq.pop())  # 13 (was 3, now 3+10)
print(opq.pop())  # 15 (was 5, now 5+10)

# Max-heap with offset
opq = OffsetPriorityQueue(ascending=False)
opq.build([1, 2, 3, 4, 5])
opq.add_offset(-2)  # Subtract 2 from all elements
print(opq.pop())  # 3 (was 5, now 5-2)
```

**空間計算量** — O(n)

### `OffsetPriorityQueue` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`size`](#offsetpriorityqueuesize) | キュー内の要素数を返します。 | O(1) |
| [`build`](#offsetpriorityqueuebuild) | 配列で全ての内容を置き換え、オフセットを 0 にリセットします。 | O(n) |
| [`push`](#offsetpriorityqueuepush) | 現在のオフセットを差し引いて値をヒープに追加します。 | O(log n) |
| [`pop`](#offsetpriorityqueuepop) | オフセットを加味した先頭要素を取り出して返します。 | O(log n) |
| [`top`](#offsetpriorityqueuetop) | オフセットを加味した先頭要素を、削除せずに返します。 | O(1) |
| [`add_offset`](#offsetpriorityqueueadd_offset) | キュー内の全要素にオフセットを加えます。 | O(1) |
| [`meld`](#offsetpriorityqueuemeld) | 別の OffsetPriorityQueue をこのキューに併合します。 | 他方のキューの要素数を m とすると、1 回の併合は O(min(n, m) * log(n + m))。 |
| [`__len__`](#offsetpriorityqueue__len__) | キュー内の要素数を返します。 | O(1) |

### `OffsetPriorityQueue.size`

[OffsetPriorityQueue のメソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L984)

```python
size() -> int
```

キュー内の要素数を返します。

**戻り値** — 保存されている要素の数。

**時間計算量** — O(1)

### `OffsetPriorityQueue.build`

[OffsetPriorityQueue のメソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L996)

```python
build(arr: list[int]) -> None
```

配列で全ての内容を置き換え、オフセットを 0 にリセットします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | ヒープを構築する整数配列。 |

**戻り値** — なし。

**時間計算量** — O(n)

### `OffsetPriorityQueue.push`

[OffsetPriorityQueue のメソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L1012)

```python
push(val: int) -> None
```

現在のオフセットを差し引いて値をヒープに追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `val` | `int` | 追加する値（内部でオフセットを差し引きます）。 |

**戻り値** — なし。

**時間計算量** — O(log n)

### `OffsetPriorityQueue.pop`

[OffsetPriorityQueue のメソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L1028)

```python
pop() -> int
```

オフセットを加味した先頭要素を取り出して返します。

**戻り値** — 現在のオフセットを加えた先頭要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | キューが空の場合。 |

**時間計算量** — O(log n)

### `OffsetPriorityQueue.top`

[OffsetPriorityQueue のメソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L1047)

```python
top() -> int
```

オフセットを加味した先頭要素を、削除せずに返します。

**戻り値** — 現在のオフセットを加えた先頭要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | キューが空の場合。 |

**時間計算量** — O(1)

### `OffsetPriorityQueue.add_offset`

[OffsetPriorityQueue のメソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L1066)

```python
add_offset(offset: int) -> None
```

キュー内の全要素にオフセットを加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `offset` | `int` | すべての要素に追加する値。 |

**戻り値** — なし。

**時間計算量** — O(1)

### `OffsetPriorityQueue.meld`

[OffsetPriorityQueue のメソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L1081)

```python
meld(other: 'OffsetPriorityQueue') -> None
```

別の OffsetPriorityQueue をこのキューに併合します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'OffsetPriorityQueue'` | 併合する別の OffsetPriorityQueue。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``other is self`` の場合、またはキューの順序が異なる場合。 |

**注意点**

この操作後、もう一方のキューは空になります。効率性のため、もう一方のキューが大きい場合は内部構造を入れ替えます。

**戻り値** — なし。

**時間計算量** — 他方のキューの要素数を m とすると、1 回の併合は O(min(n, m) * log(n + m))。

### `OffsetPriorityQueue.__len__`

[OffsetPriorityQueue のメソッド](#offsetpriorityqueue-メソッド) · [ソース](../queue.py#L972)

```python
__len__() -> int
```

キュー内の要素数を返します。

**戻り値** — 保存されている要素の数。

**時間計算量** — O(1)

## `PersistentLeftistHeap`

[メソッド](#persistentleftistheap-メソッド) · [ソース](../queue.py#L1112)

左傾ヒープ（Leftist Heap）で実装した併合可能な永続ヒープ。

ヒープは整数の根で表します。各更新は新しい根を返し、以前のバージョンも使えます。meld や pop を繰り返し、複数ヒープで構造を共有する場合に適しています。

```python
PersistentLeftistHeap()
```

永続ヒープ用の空のノードプールを初期化します。

**構築時間** — O(1)

**時間計算量**

- ``singleton`` / ``top`` / ``is_empty``: ``O(1)``
- ``meld`` / ``push`` / ``pop``: 償却 ``O(log n)``

**空間計算量**

- 作成したヒープノード数を m として ``O(m)``。

**使用例**

```python
from cplib.datastructure import PersistentLeftistHeap

heap = PersistentLeftistHeap()
first = heap.singleton(7)
both = heap.meld(first, heap.singleton(3))
value, rest = heap.pop(both)
value, heap.top(rest), heap.top(both)  # => (3, 7, 3)
```

### `PersistentLeftistHeap` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`empty`](#persistentleftistheapempty) | 空のヒープの根を返します。 | O(1) |
| [`is_empty`](#persistentleftistheapis_empty) | ``root`` が空ヒープかどうかを返します。 | O(1) |
| [`singleton`](#persistentleftistheapsingleton) | 1 要素からなるヒープを作成します。 | O(1) |
| [`meld`](#persistentleftistheapmeld) | 2 つのヒープを併合した結果を返します。 | O(log n) |
| [`push`](#persistentleftistheappush) | ``value`` を ``root`` に挿入して形成される新しいヒープを返します。 | O(log n) |
| [`top`](#persistentleftistheaptop) | ``root`` の最小要素を、削除せずに返します。 | O(1) |
| [`pop`](#persistentleftistheappop) | 最上位要素を削除した後、``(minimum, new_root)`` を返します。 | O(log n) |

### `PersistentLeftistHeap.empty`

[PersistentLeftistHeap のメソッド](#persistentleftistheap-メソッド) · [ソース](../queue.py#L1152)

```python
PersistentLeftistHeap.empty() -> int
```

空のヒープの根を返します。

**戻り値** — 空のヒープに対する根のハンドル。

**時間計算量** — O(1)

### `PersistentLeftistHeap.is_empty`

[PersistentLeftistHeap のメソッド](#persistentleftistheap-メソッド) · [ソース](../queue.py#L1165)

```python
PersistentLeftistHeap.is_empty(root: int) -> bool
```

``root`` が空ヒープかどうかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | このインスタンスが返すヒープの根。空なら -1。 |

**戻り値** — ``root`` が空ヒープなら True。

**時間計算量** — O(1)

### `PersistentLeftistHeap.singleton`

[PersistentLeftistHeap のメソッド](#persistentleftistheap-メソッド) · [ソース](../queue.py#L1180)

```python
singleton(value: KeyT) -> int
```

1 要素からなるヒープを作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `KeyT` | 保存された値または更新する値。 |

**戻り値** — 要素が 1 つのヒープの根のハンドル。

**時間計算量** — O(1)

### `PersistentLeftistHeap.meld`

[PersistentLeftistHeap のメソッド](#persistentleftistheap-メソッド) · [ソース](../queue.py#L1211)

```python
meld(a: int, b: int) -> int
```

2 つのヒープを併合した結果を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初のヒープの根。 |
| `b` | `int` | 2 番目のヒープの根。 |

**戻り値** — 併合されたヒープの根のハンドル。

**時間計算量** — O(log n)

### `PersistentLeftistHeap.push`

[PersistentLeftistHeap のメソッド](#persistentleftistheap-メソッド) · [ソース](../queue.py#L1238)

```python
push(root: int, value: KeyT) -> int
```

``value`` を ``root`` に挿入して形成される新しいヒープを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | このインスタンスが返すヒープの根。空なら -1。 |
| `value` | `KeyT` | 保存された値または更新する値。 |

**戻り値** — 新しいヒープの根のハンドル。

**時間計算量** — O(log n)

### `PersistentLeftistHeap.top`

[PersistentLeftistHeap のメソッド](#persistentleftistheap-メソッド) · [ソース](../queue.py#L1254)

```python
top(root: int) -> KeyT
```

``root`` の最小要素を、削除せずに返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | このインスタンスが返すヒープの根。空なら -1。 |

**戻り値** — ヒープの最小要素。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``root`` が空の場合。 |

**時間計算量** — O(1)

### `PersistentLeftistHeap.pop`

[PersistentLeftistHeap のメソッド](#persistentleftistheap-メソッド) · [ソース](../queue.py#L1274)

```python
pop(root: int) -> tuple[KeyT, int]
```

最上位要素を削除した後、``(minimum, new_root)`` を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `root` | `int` | このインスタンスが返すヒープの根。空なら -1。 |

**戻り値** — 取り出した最小要素と新しい根のハンドルの組。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ``root`` が空の場合。 |

**時間計算量** — O(log n)

## `KeyedPriorityQueue`

[メソッド](#keyedpriorityqueue-メソッド) · [ソース](../queue.py#L1295)

挿入時にキーを 1 回計算し、同じキーの要素を挿入順に取り出せる優先度付きキューです。

最小・最大のどちらを優先する場合も、同じキーの要素を挿入順に取り出します。キーは大小比較と等価判定が整合するものを使います。要素自体は比較できなくてもかまいません。格納済みの要素の優先度が変わる場合はキューを作り直してください。

```python
KeyedPriorityQueue(values: Iterable[T] = (), *, key: Callable[[T], Any], ascending: bool = True)
```

**時間計算量** — キーの計算が定数時間なら、n 個の要素からの構築に O(n)。

**空間計算量** — O(n).

**使用例**

```python
from cplib.datastructure import KeyedPriorityQueue

q = KeyedPriorityQueue(['cat', 'dog', 'a'], key=len, ascending=False)
q.pop(), q.pop(), q.top()  # => ('cat', 'dog', 'a')
```

### `KeyedPriorityQueue` メソッド

| メンバー | 概要 |
| --- | --- |
| [`push`](#keyedpriorityqueuepush) | キーの計算 1 回と O(log(n+1)) 時間で要素を挿入します。 |
| [`top`](#keyedpriorityqueuetop) | 次に取り出す要素を削除せずに O(1) 時間で返します。 |
| [`pop`](#keyedpriorityqueuepop) | 次の要素を O(log(n+1)) 時間で取り出して返します。 |
| [`__len__`](#keyedpriorityqueue__len__) | 格納されている要素数を O(1) 時間で返します。 |

### `KeyedPriorityQueue.push`

[KeyedPriorityQueue のメソッド](#keyedpriorityqueue-メソッド) · [ソース](../queue.py#L1330)

```python
push(value: T) -> None
```

キーの計算 1 回と O(log(n+1)) 時間で要素を挿入します。

### `KeyedPriorityQueue.top`

[KeyedPriorityQueue のメソッド](#keyedpriorityqueue-メソッド) · [ソース](../queue.py#L1334)

```python
top() -> T
```

次に取り出す要素を削除せずに O(1) 時間で返します。

### `KeyedPriorityQueue.pop`

[KeyedPriorityQueue のメソッド](#keyedpriorityqueue-メソッド) · [ソース](../queue.py#L1338)

```python
pop() -> T
```

次の要素を O(log(n+1)) 時間で取り出して返します。

### `KeyedPriorityQueue.__len__`

[KeyedPriorityQueue のメソッド](#keyedpriorityqueue-メソッド) · [ソース](../queue.py#L1326)

```python
__len__() -> int
```

格納されている要素数を O(1) 時間で返します。
