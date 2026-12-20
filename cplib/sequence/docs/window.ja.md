<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.window

[English](window.md)

[パッケージガイド](../README.ja.md) · [ソース](../window.py)

[`count_subarrays_with_sum`](#count_subarrays_with_sum) · [`count_sum_at_most`](#count_sum_at_most) · [`shortest_sum_at_least`](#shortest_sum_at_least) · [`min_cover_length`](#min_cover_length) · [`sliding_argmin`](#sliding_argmin) · [`sliding_argmax`](#sliding_argmax) · [`sliding_minimum`](#sliding_minimum) · [`sliding_maximum`](#sliding_maximum) · [`max_subarray_sum`](#max_subarray_sum) · [`max_circular_sum`](#max_circular_sum) · [`count_at_most_k_distinct`](#count_at_most_k_distinct) · [`longest_unique_window`](#longest_unique_window) · [`sum_distinct_counts`](#sum_distinct_counts) · [`SubarraySummary`](#subarraysummary)

## `count_subarrays_with_sum`

[ソース](../window.py#L14)

和が ``target`` に等しい空でない連続部分配列の個数を求めます。

```python
count_subarrays_with_sum(arr: Sequence[int], target: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 整数列。 |
| `target` | `int` | 部分配列の和の目標値。 |

**戻り値** — 和が ``target`` に等しい連続部分配列の個数。

**時間計算量** — O(n)。ここで ``n`` は ``len(arr)`` です。

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import count_subarrays_with_sum

count_subarrays_with_sum([1, -1, 1], 1)  # => 3
```

## `count_sum_at_most`

[ソース](../window.py#L46) · [AOJ · DSL_3_C](../../../test/aoj/DSL_3_C.test.py)

和が ``upper`` 以下の空でない連続部分配列の個数を求めます。

```python
count_sum_at_most(arr: Sequence[int], upper: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 非負整数の数列。 |
| `upper` | `int` | 部分配列の和の上限（この値を含む）。 |

**戻り値** — 和が ``upper`` 以下の連続部分配列の個数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``arr`` に負の値が含まれている場合。 |

**時間計算量** — O(n)。ここで ``n`` は ``len(arr)`` です。

**空間計算量** — O(1)

**使用例**

```python
from cplib.sequence import count_sum_at_most

count_sum_at_most([1, 2, 1], 3)  # => 5
```

## `shortest_sum_at_least`

[ソース](../window.py#L89) · [AOJ · DSL_3_A](../../../test/aoj/DSL_3_A.test.py)

和が lower 以上の空でない連続部分配列の最短の長さを返します。存在しない場合は 0 を返します。

負の値も扱えます。すべて非負ならスライディングウィンドウ法を使います。負の値がある場合は、累積和が増加するように両端キューで候補を管理します。

```python
shortest_sum_at_least(arr: Sequence[int], lower: int) -> int
```

**時間計算量** — O(n)

**空間計算量** — 非負の入力の場合は O(1)、それ以外の場合は O(n)

**使用例**

```python
from cplib.sequence import shortest_sum_at_least

shortest_sum_at_least([2, -1, 2], 3)  # => 3
shortest_sum_at_least([0], 0)  # => 1
shortest_sum_at_least([1, 2], 4)  # => 0
```

## `min_cover_length`

[ソース](../window.py#L135) · [AOJ · DSL_3_B](../../../test/aoj/DSL_3_B.test.py)

指定した多重集合の各値を必要な個数以上含む、最短の連続区間の長さを返します。

```python
min_cover_length(arr: Sequence[HashableT], required: Iterable[HashableT]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[HashableT]` | 検索する列。 |
| `required` | `Iterable[HashableT]` | 各値を必要な個数だけ含むイテラブル。 |

**戻り値**

``required`` の各値を必要な個数以上含む最短区間の長さ。条件を満たす区間がない場合や ``required`` が空の場合は ``0``。

**時間計算量**

``n`` を ``len(arr)``、``k`` を重複も含めた必要な要素数として O(n + k)。

**空間計算量** — O(d)、ここで ``d`` は必要な値の種類数を表します。

**使用例**

```python
from cplib.sequence import min_cover_length

min_cover_length('abaca', 'aac')  # 'aca' contains two copies of 'a'.  => 3
```

## `sliding_argmin`

[ソース](../window.py#L205)

長さ k の各区間について、最小値を取る最も左の要素の元の配列での添字を返します。

1 <= k <= len(arr) を満たさない場合は ValueError が発生します。

```python
sliding_argmin(arr: Sequence[KeyT], k: int) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — 出力を除いて O(k)

**使用例**

```python
from cplib.sequence import sliding_argmin

sliding_argmin([3, 1, 1, 4, 2], 3)  # => [1, 1, 2]
```

## `sliding_argmax`

[ソース](../window.py#L223)

長さ k の各区間について、最大値を取る最も左の要素の元の配列での添字を返します。

1 <= k <= len(arr) を満たさない場合は ValueError が発生します。

```python
sliding_argmax(arr: Sequence[KeyT], k: int) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — 出力を除いて O(k)

**使用例**

```python
from cplib.sequence import sliding_argmax

sliding_argmax([3, 1, 1, 4, 2], 3)  # => [0, 3, 3]
```

## `sliding_minimum`

[ソース](../window.py#L241) · [AOJ · DSL_3_D.sliding_minimum](../../../test/aoj/DSL_3_D.sliding_minimum.test.py)

長さ k の各区間の最小値を、区間の開始位置が左のものから順に返します。

1 <= k <= len(arr) を満たさない場合は ValueError が発生します。

```python
sliding_minimum(arr: Sequence[KeyT], k: int) -> list[KeyT]
```

**時間計算量** — O(n)

**空間計算量** — 出力を除いて O(k)

**使用例**

```python
from cplib.sequence import sliding_minimum

sliding_minimum([3, 1, 1, 4, 2], 3)  # => [1, 1, 1]
```

## `sliding_maximum`

[ソース](../window.py#L259)

長さ k の各区間の最大値を、区間の開始位置が左のものから順に返します。

1 <= k <= len(arr) を満たさない場合は ValueError が発生します。

```python
sliding_maximum(arr: Sequence[KeyT], k: int) -> list[KeyT]
```

**時間計算量** — O(n)

**空間計算量** — 出力を除いて O(k)

**使用例**

```python
from cplib.sequence import sliding_maximum

sliding_maximum([3, 1, 1, 4, 2], 3)  # => [3, 4, 4]
```

## `max_subarray_sum`

[ソース](../window.py#L277)

空でない連続部分配列の和の最大値を返します。

入力が空の場合は ValueError が発生します。Kadane の漸化式では、直前の位置までの接尾辞を 1 要素延ばす場合と、現在の要素だけで新しく始める場合を比べます。

```python
max_subarray_sum(arr: Sequence[int]) -> int
```

**時間計算量** — O(n)

**空間計算量** — O(1)

**使用例**

```python
from cplib.sequence import max_subarray_sum

max_subarray_sum([5, -3, 5])  # => 7
max_subarray_sum([-4, -1, -3])  # => -1
```

## `max_circular_sum`

[ソース](../window.py#L304)

末尾から先頭に回り込むことを許し、空でない連続部分配列の和の最大値を返します。

各位置を使えるのは高々 1 回です。入力が空の場合は ValueError が発生します。

```python
max_circular_sum(arr: Sequence[int]) -> int
```

**時間計算量** — O(n)

**空間計算量** — O(1)

**使用例**

```python
from cplib.sequence import max_circular_sum

max_circular_sum([5, -3, 5])  # Last and first positions  => 10
```

## `count_at_most_k_distinct`

[ソース](../window.py#L331)

含まれる値が k 種類以下の空でない連続部分配列の個数を求めます。

```python
count_at_most_k_distinct(arr: Sequence[HashableT], k: int) -> int
```

**時間計算量** — 期待 O(n)

**空間計算量** — 正の k の場合、O(min(n, k))

**使用例**

```python
from cplib.sequence import count_at_most_k_distinct

count_at_most_k_distinct('abac', 2)  # => 8
```

## `longest_unique_window`

[ソース](../window.py#L360)

同じ値が 2 回以上現れない、最長の連続部分配列の長さを返します。

```python
longest_unique_window(arr: Sequence[HashableT]) -> int
```

**時間計算量** — 期待 O(n)

**空間計算量** — 値の種類数を d として O(d)。

**使用例**

```python
from cplib.sequence import longest_unique_window

longest_unique_window('abaca')  # 'bac'  => 3
```

## `sum_distinct_counts`

[ソース](../window.py#L382)

空でないすべての連続部分配列について、含まれる値の種類数の総和を求めます。

```python
sum_distinct_counts(arr: Sequence[HashableT]) -> int
```

**時間計算量** — 期待 O(n)

**空間計算量** — 値の種類数を d として O(d)。

**使用例**

```python
from cplib.sequence import sum_distinct_counts

sum_distinct_counts('aba')  # 1 + 1 + 1 + 2 + 2 + 2  => 9
```

## `SubarraySummary`

[メソッド](#subarraysummary-メソッド) · [ソース](../window.py#L405)

区間和と、空でない接頭辞・接尾辞・連続部分列の和の最大値を保持します。

空区間には None を使います。最小値を求めるには、入力と出力の符号を反転します。

```python
SubarraySummary(total: int, prefix: int, suffix: int, best: int)
```

**空間計算量** — O(1)

**使用例**

```python
from cplib.sequence import SubarraySummary

SubarraySummary.merge(SubarraySummary.single(-3), SubarraySummary.single(2))  # => SubarraySummary(total=-1, prefix=-1, suffix=2, best=2)
```

### `SubarraySummary` メソッド

| メンバー | 概要 |
| --- | --- |
| [`single`](#subarraysummarysingle) | 1 要素の要約を O(1) 時間で作ります。 |
| [`merge`](#subarraysummarymerge) | 連結後の要約を O(1) 時間で求めます。 |
| [`merge_prefix`](#subarraysummarymerge_prefix) | 区間和と空でない接頭辞の最大和だけを O(1) 時間で結合します。 |

### `SubarraySummary.single`

[SubarraySummary のメソッド](#subarraysummary-メソッド) · [ソース](../window.py#L424)

```python
SubarraySummary.single(value: int) -> 'SubarraySummary'
```

1 要素の要約を O(1) 時間で作ります。

**使用例**

```python
from cplib.sequence import SubarraySummary

SubarraySummary.single(-2).best  # => -2
```

### `SubarraySummary.merge`

[SubarraySummary のメソッド](#subarraysummary-メソッド) · [ソース](../window.py#L434)

```python
SubarraySummary.merge(
    left: 'SubarraySummary | None',
    right: 'SubarraySummary | None',
) -> 'SubarraySummary | None'
```

連結後の要約を O(1) 時間で求めます。

**使用例**

```python
from cplib.sequence import SubarraySummary

left = SubarraySummary.single(3)
SubarraySummary.merge(left, SubarraySummary.single(2)).best  # => 5
```

### `SubarraySummary.merge_prefix`

[SubarraySummary のメソッド](#subarraysummary-メソッド) · [ソース](../window.py#L452)

```python
SubarraySummary.merge_prefix(
    left: tuple[int, int] | None,
    right: tuple[int, int] | None,
) -> tuple[int, int] | None
```

区間和と空でない接頭辞の最大和だけを O(1) 時間で結合します。

**使用例**

```python
from cplib.sequence import SubarraySummary

SubarraySummary.merge_prefix((2, 4), (1, 3))  # => (3, 5)
```
