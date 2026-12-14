<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.algorithm.sort

[English](sort.md)

[パッケージガイド](../README.ja.md) · [ソース](../sort.py)

[`insertion_sort`](#insertion_sort) · [`bubble_sort`](#bubble_sort) · [`selection_sort`](#selection_sort) · [`shell_sort`](#shell_sort) · [`merge_sort`](#merge_sort) · [`intro_sort`](#intro_sort) · [`includes_sorted`](#includes_sorted) · [`sorted_set_union`](#sorted_set_union) · [`sorted_set_intersection`](#sorted_set_intersection) · [`sorted_set_difference`](#sorted_set_difference) · [`sorted_set_symmetric_difference`](#sorted_set_symmetric_difference) · [`counting_sort`](#counting_sort) · [`partition`](#partition) · [`quick_sort`](#quick_sort) · [`minimum_cost_sort`](#minimum_cost_sort)

## `insertion_sort`

[ソース](../sort.py#L18)

指定した間隔で取り出した各部分列を挿入ソートしたコピーを返します。

```python
insertion_sort(
    values: Sequence[T],
    key: Callable[[T], KeyT] | None = None,
    gap: int = 1,
) -> list[T]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[T]` | 入力列。 |
| `key` | `Callable[[T], KeyT] \| None` | 比較キーを抽出するための関数。指定しない場合、値は直接比較されます。 |
| `gap` | `int` | 挿入ソートで部分列を取り出す間隔。 |

**戻り値**

各部分列 ``result[offset::gap]`` をソートしたコピー。``gap == 1`` のときは全体がソートされます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``gap`` が正でない場合。 |

**時間計算量** — 入力のコピーを含め、最悪 O(n + n^2 / gap)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import insertion_sort

insertion_sort(['cat', 'a', 'bb'], key=len)  # => ['a', 'bb', 'cat']
```

## `bubble_sort`

[ソース](../sort.py#L59) · [AOJ · ALDS1_2_C](../../../test/aoj/ALDS1_2_C.test.py)

バブルソートを使用して安定なソート済みコピーを返します。

```python
bubble_sort(values: Sequence[T], key: Callable[[T], KeyT] | None = None) -> list[T]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[T]` | 入力列。 |
| `key` | `Callable[[T], KeyT] \| None` | 比較キーを抽出するための関数。指定しない場合、値は直接比較されます。 |

**戻り値** — 並べ替えたコピー。

**時間計算量** — O(n^2)

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import bubble_sort

bubble_sort([4, 1, 4, 2])  # => [1, 2, 4, 4]
```

## `selection_sort`

[ソース](../sort.py#L92) · [AOJ · ALDS1_2_C](../../../test/aoj/ALDS1_2_C.test.py)

選択ソートを使用してソートされたコピーを返します。

```python
selection_sort(values: Sequence[T], key: Callable[[T], KeyT] | None = None) -> list[T]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[T]` | 入力列。 |
| `key` | `Callable[[T], KeyT] \| None` | 比較キーを抽出するための関数。指定しない場合、値は直接比較されます。 |

**戻り値** — 並べ替えたコピー。

**時間計算量** — O(n^2)

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import selection_sort

selection_sort([2, -3, 1], key=abs)  # => [1, 2, -3]
```

## `shell_sort`

[ソース](../sort.py#L125)

シェルソートを使用してソートされたコピーを返します。

```python
shell_sort(
    values: Sequence[T],
    key: Callable[[T], KeyT] | None = None,
    gaps: Sequence[int] | None = None,
) -> list[T]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[T]` | 入力列。 |
| `key` | `Callable[[T], KeyT] \| None` | 比較キーを抽出するための関数。指定しない場合、値は直接比較されます。 |
| `gaps` | `Sequence[int] \| None` | 処理順に並べたギャップの列。省略時は Knuth のギャップ列を使います。末尾が 1 でなければ、最後にギャップ 1 の処理を追加します。 |

**戻り値** — 並べ替えたコピー。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ギャップが正でない場合。 |

**時間計算量**

既定のギャップ列では O(n^2)。ギャップ列を指定した場合の一般的な上界は、最後のギャップ 1 の処理を含めて O(sum(n + n^2 / gap)) です。

**空間計算量** — O(n + g)、ここで g はギャップの数です。

**使用例**

```python
from cplib.algorithm import shell_sort

shell_sort([5, 2, 4, 1, 3], gaps=[3, 1])  # => [1, 2, 3, 4, 5]
```

## `merge_sort`

[ソース](../sort.py#L172)

指定された比較関数を使用して、配列 ``arr`` の安定ソートされたコピーを返します。

ボトムアップのマージソートを使い、``threshold`` で指定した段数までの小さなブロックは挿入ソートで処理します。

```python
merge_sort(arr: list[T], cmp: Callable[[T, T], bool], threshold: int = 3) -> list[T]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[T]` | 入力リスト。 |
| `cmp` | `Callable[[T, T], bool]` | 1 つ目の引数を 2 つ目の引数より前に置く場合に真を返す比較関数。 |
| `threshold` | `int` | マージに移る前に挿入ソートで処理する段数。0 以上でなければなりません。 |

**戻り値** — ``arr`` のソート済みコピー。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``threshold`` が負の場合。 |

**時間計算量**

固定されたしきい値の場合、``O(n log n)`` となります。一般的に、``O(n log n + n * min(n, 2**threshold))`` となります。

**空間計算量** — ``O(n)``

**使用例**

```python
from cplib.algorithm import merge_sort

merge_sort([3, 1, 4, 1, 5, 9, 2, 6], lambda x, y: x < y)  # => [1, 1, 2, 3, 4, 5, 6, 9]
# Sorted by string length.
merge_sort(['banana', 'apple', 'cherry'], lambda x, y: len(x) < len(y))  # => ['apple', 'banana', 'cherry']
```

## `intro_sort`

[ソース](../sort.py#L252)

指定された比較関数を使用して、introsort アルゴリズムでソートされたコピーを返します。

この実装では、3 要素中央値法を用いた Hoare クイックソートを採用しており、範囲が小さい場合には挿入ソートを、最悪時対策としてヒープソートを併用しています。なお、本アルゴリズムは安定ソートではありません。

```python
intro_sort(values: Sequence[T], cmp: Callable[[T, T], bool], threshold: int = 16) -> list[T]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[T]` | 入力列。 |
| `cmp` | `Callable[[T, T], bool]` | 1 つ目の引数を 2 つ目の引数より前に置く場合に真を返す比較関数。 |
| `threshold` | `int` | このサイズ以下の区間は挿入ソートで処理します。 |

**戻り値** — ``values`` のソート済みコピー。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``threshold`` が正でない場合。 |

**時間計算量**

``n = len(values)`` として、しきい値が固定なら O(n log n)、一般には O(n log n + n * min(n, threshold)) です。

**空間計算量** — O(n + log n).

**使用例**

```python
from cplib.algorithm import intro_sort

intro_sort([2, 4, 1, 3], lambda a, b: a > b)  # => [4, 3, 2, 1]
```

## `includes_sorted`

[ソース](../sort.py#L370) · [AOJ · ITP2_6_B](../../../test/aoj/ITP2_6_B.test.py)

ソート済みの ``values`` がソート済みの ``targets`` をすべて含むかを判定します。

ソート済みの列の包含判定では、同じ値が複数回現れる場合にその個数も考慮します。

```python
includes_sorted(values: Sequence[KeyT], targets: Sequence[KeyT]) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[KeyT]` | ソート済みの候補の列。 |
| `targets` | `Sequence[KeyT]` | 検索する値のソート済みリスト。 |

**戻り値** — 指定したすべての値に順に対応する要素があれば True、なければ False を返します。

**時間計算量** — O(n + m)、ここで ``n = len(values)`` および ``m = len(targets)`` です。

**空間計算量** — O(1)

**使用例**

```python
from cplib.algorithm import includes_sorted

includes_sorted([1, 2, 2, 3], [2, 2])  # => True
includes_sorted([1, 2, 3], [2, 2])  # => False
```

## `sorted_set_union`

[ソース](../sort.py#L407) · [AOJ · ITP2_9_A](../../../test/aoj/ITP2_9_A.test.py)

ソート済みで重複のない 2 列の和集合を返します。

```python
sorted_set_union(a: Sequence[KeyT], b: Sequence[KeyT]) -> list[KeyT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `Sequence[KeyT]` | 重複のない最初のソート済み列。 |
| `b` | `Sequence[KeyT]` | 重複を除いた 2 番目のソート済み列。 |

**戻り値** — 少なくとも 1 つの列に現れる要素を含むソート済みリスト。

**時間計算量** — O(n + m)、ここで ``n = len(a)`` および ``m = len(b)`` です。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.algorithm import sorted_set_union

sorted_set_union([1, 3, 5], [2, 3])  # => [1, 2, 3, 5]
```

## `sorted_set_intersection`

[ソース](../sort.py#L448) · [AOJ · ITP2_9_B](../../../test/aoj/ITP2_9_B.test.py)

2 つのソート済みで重複のない列の共通部分を求めます。

```python
sorted_set_intersection(a: Sequence[KeyT], b: Sequence[KeyT]) -> list[KeyT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `Sequence[KeyT]` | 重複のない最初のソート済み列。 |
| `b` | `Sequence[KeyT]` | 重複を除いた 2 番目のソート済み列。 |

**戻り値** — 両方の列に出現する要素を含むソート済みリスト。

**時間計算量** — O(n + m)、ここで ``n = len(a)`` および ``m = len(b)`` です。

**空間計算量** — O(min(n, m))

**使用例**

```python
from cplib.algorithm import sorted_set_intersection

sorted_set_intersection([1, 3, 5], [2, 3])  # => [3]
```

## `sorted_set_difference`

[ソース](../sort.py#L485) · [AOJ · ITP2_9_C](../../../test/aoj/ITP2_9_C.test.py)

ソート済みセットの差集合 ``a - b`` を返します。

```python
sorted_set_difference(a: Sequence[KeyT], b: Sequence[KeyT]) -> list[KeyT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `Sequence[KeyT]` | 重複のない最初のソート済み列。 |
| `b` | `Sequence[KeyT]` | 重複を除いた 2 番目のソート済み列。 |

**戻り値** — ``a`` には含まれるが ``b`` には含まれない要素を含むソート済みリスト。

**時間計算量** — O(n + m)、ここで ``n = len(a)`` および ``m = len(b)`` です。

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import sorted_set_difference

sorted_set_difference([1, 3, 5], [2, 3])  # => [1, 5]
```

## `sorted_set_symmetric_difference`

[ソース](../sort.py#L523) · [AOJ · ITP2_9_D](../../../test/aoj/ITP2_9_D.test.py)

ソート済みで重複のない 2 列の対称差を返します。

```python
sorted_set_symmetric_difference(a: Sequence[KeyT], b: Sequence[KeyT]) -> list[KeyT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `Sequence[KeyT]` | 重複のない最初のソート済み列。 |
| `b` | `Sequence[KeyT]` | 重複を除いた 2 番目のソート済み列。 |

**戻り値** — 正確に 1 つの列にのみ出現する要素を含むソート済みリスト。

**時間計算量** — O(n + m)、ここで ``n = len(a)`` および ``m = len(b)`` です。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.algorithm import sorted_set_symmetric_difference

sorted_set_symmetric_difference([1, 3, 5], [2, 3])  # => [1, 2, 5]
```

## `counting_sort`

[ソース](../sort.py#L563) · [AOJ · ALDS1_6_A](../../../test/aoj/ALDS1_6_A.test.py)

計数ソートで値を昇順に並べて返します。

```python
counting_sort(
    values: Sequence[int],
    max_value: int | None = None,
    min_value: int = 0,
) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | 入力する整数値。 |
| `max_value` | `int \| None` | 入力値の上限。省略時は ``values`` から求めます。 |
| `min_value` | `int` | 入力値の下限。 |

**戻り値** — ソート済みリスト。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``min_value > max_value`` の場合、または値が設定された範囲外の場合。 |

**時間計算量** — O(n + U)、ここで ``U = max_value - min_value + 1``。

**空間計算量** — O(n + U)

**使用例**

```python
from cplib.algorithm import counting_sort

counting_sort([2, -1, 0, -1], min_value=-1)  # => [-1, -1, 0, 2]
```

## `partition`

[ソース](../sort.py#L610) · [AOJ · ALDS1_6_B](../../../test/aoj/ALDS1_6_B.test.py)

最後の要素をピボットとして分割したコピーを返します。

Lomuto 方式で半開区間 ``[left, right)`` を分割します。キーがピボットのキー以下の要素をピボットの前に移します。区間外の要素はそのままです。

```python
partition(
    values: Sequence[T],
    key: Callable[[T], KeyT] | None = None,
    left: int = 0,
    right: int | None = None,
) -> tuple[list[T], int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[T]` | 入力列。 |
| `key` | `Callable[[T], KeyT] \| None` | 比較キーを抽出するための関数。指定しない場合、値は直接比較されます。 |
| `left` | `int` | パーティション範囲の左境界（含む）。 |
| `right` | `int \| None` | パーティション範囲の右境界（含まない）。省略された場合は ``len(values)`` が使用されます。 |

**戻り値** — 分割されたコピーと最終的なピボット添字。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 対象の区間が空であるか、配列の範囲をはみ出す場合。 |

**時間計算量** — O(len(values))、完全な入力データのコピー作成を含む。

**空間計算量** — O(len(values))

**使用例**

```python
from cplib.algorithm import partition

partition([4, 1, 3, 2])  # Pivot 2 ends up at index 1.  => ([1, 2, 3, 4], 1)
```

## `quick_sort`

[ソース](../sort.py#L657) · [AOJ · ALDS1_6_C](../../../test/aoj/ALDS1_6_C.test.py)

反復版 Lomuto クイックソートを使用してソート済みのコピーを返します。

これは教育目的のクイックソート実装であり、ピボットとして常に現在の範囲の最後の要素が使用されます。この実装は安定ソートではありません。

```python
quick_sort(values: Sequence[T], key: Callable[[T], KeyT] | None = None) -> list[T]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[T]` | 入力列。 |
| `key` | `Callable[[T], KeyT] \| None` | 比較キーを抽出するための関数。指定しない場合、値は直接比較されます。 |

**戻り値** — 並べ替えたコピー。

**時間計算量** — 平均ケース：O(n log n)、最悪時：O(n^2)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import quick_sort

quick_sort([(1, 5), (2, 3)], key=lambda pair: pair[1])  # => [(2, 3), (1, 5)]
```

## `minimum_cost_sort`

[ソース](../sort.py#L701) · [AOJ · ALDS1_6_D](../../../test/aoj/ALDS1_6_D.test.py)

昇順に並べ替えるために必要な交換コストの最小値を返します。

値 ``x`` と ``y`` を持つ 2 つの要素を入れ替える操作のコストは ``x + y`` です。この関数では、すべての値が一意かつ非負であると仮定しています。

```python
minimum_cost_sort(values: Sequence[int]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | ソートする入力値。 |

**戻り値** — 交換コストの合計の最小値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が負の場合、または値が一意でない場合。 |

**時間計算量** — O(n log n)、ここで ``n = len(values)``。

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import minimum_cost_sort

minimum_cost_sort([3, 2, 1])  # Swap 3 and 1 for a cost of 4.  => 4
```
