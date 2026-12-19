<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.algorithm.greedy

[English](greedy.md)

[パッケージガイド](../README.ja.md) · [ソース](../greedy.py)

[`maximum_profit`](#maximum_profit) · [`greedy_coin_count`](#greedy_coin_count) · [`max_non_overlapping_intervals`](#max_non_overlapping_intervals) · [`huffman_encoded_length`](#huffman_encoded_length)

## `maximum_profit`

[ソース](../greedy.py#L9) · [AOJ · ALDS1_1_D](../../../test/aoj/ALDS1_1_D.test.py)

``i < j`` の場合の最大差 ``prices[j] - prices[i]`` を返します。

```python
maximum_profit(prices: Sequence[int]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `prices` | `Sequence[int]` | 時系列順に並んだ観測値の列。 |

**戻り値** — 先に買い、後で売るときの最大利益。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 価格が 2 個未満の場合。 |

**時間計算量** — O(n)、ここで ``n = len(prices)``。

**空間計算量** — O(1)

**使用例**

```python
from cplib.algorithm import maximum_profit

maximum_profit([7, 1, 5, 3, 6])  # => 5
maximum_profit([9, 6, 4])  # A sale is required.  => -2
```

## `greedy_coin_count`

[ソース](../greedy.py#L48) · [AOJ · ALDS1_15_A](../../../test/aoj/ALDS1_15_A.test.py)

標準的な貪欲アルゴリズムによって選択された硬貨の数を返します。

``[25, 10, 5, 1]`` など、貪欲法が常に最適解を与える硬貨体系で使えます。一般の硬貨体系では ``minimum_coin_count`` を使ってください。

```python
greedy_coin_count(coins: Sequence[int], amount: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coins` | `Sequence[int]` | 使える硬貨の額面（正の値）。 |
| `amount` | `int` | 目標金額。 |

**戻り値**

選んだ硬貨の枚数。貪欲法で金額をちょうど作れない場合は ``-1``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``amount`` が負の値であるか、硬貨の値が正でない場合。 |

**時間計算量** — O(n log n)、ここで ``n = len(coins)``。

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import greedy_coin_count

greedy_coin_count([1, 3, 4], 6)  # Greedy takes 4 + 1 + 1.  => 3
```

## `max_non_overlapping_intervals`

[ソース](../greedy.py#L88) · [AOJ · ALDS1_15_C](../../../test/aoj/ALDS1_15_C.test.py)

互いに重ならないように選べる区間の最大数を返します。

```python
max_non_overlapping_intervals(
    intervals: Sequence[tuple[int, int]],
    *,
    allow_touch: bool = True,
) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `intervals` | `Sequence[tuple[int, int]]` | ``(start, end)`` の組。 |
| `allow_touch` | `bool` | True の場合は ``[a, b)`` と ``[b, c)`` を両方選べます。False の場合、次の区間の始点は直前の区間の終点よりも大きくなければなりません。 |

**戻り値** — 選択できる区間の最大数。

**時間計算量** — O(n log n)、ここで ``n = len(intervals)``。

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import max_non_overlapping_intervals

intervals = [(0, 2), (1, 3), (2, 4)]
max_non_overlapping_intervals(intervals)  # => 2
max_non_overlapping_intervals(intervals, allow_touch=False)  # => 1
```

## `huffman_encoded_length`

[ソース](../greedy.py#L123) · [AOJ · ALDS1_15_D](../../../test/aoj/ALDS1_15_D.test.py)

ハフマン符号化における最小の符号化長を返します。

```python
huffman_encoded_length(frequencies: Sequence[int]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `frequencies` | `Sequence[int]` | 各記号の出現頻度（負でない値）。頻度 0 の記号は無視します。 |

**戻り値**

最適なハフマン符号化におけるビット総数。単一のシンボルの場合、符号長は 1 として扱われます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの頻度が負の場合。 |

**時間計算量** — O(n log n)、ここで ``n = len(frequencies)``。

**空間計算量** — O(n)

**使用例**

```python
from cplib.algorithm import huffman_encoded_length

huffman_encoded_length([2, 3, 5])  # Merge 2 + 3, then 5 + 5.  => 15
```
