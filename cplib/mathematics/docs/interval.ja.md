<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.interval

[English](interval.md)

[パッケージガイド](../README.ja.md) · [ソース](../interval.py)

[`range_mod`](#range_mod) · [`interval_union`](#interval_union) · [`interval_intersection`](#interval_intersection)

## `range_mod`

[ソース](../interval.py#L7)

整数範囲 ``[l, r)`` を法で正規化した部分区間を生成します。

``[l, r)`` を mod による剰余類に分け、連続する剰余区間とそれぞれの完全周期数を表すタプルを生成します。

```python
range_mod(l: int, r: int, mod: int) -> Iterator[tuple[int, int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 範囲の左端（含む）。 |
| `r` | `int` | 範囲の右端（含まない）。 |
| `mod` | `int` | 範囲を正規化するための正の法。 |

**生成する値**

剰余の空でない区間 ``[left, right)`` とその重複度 count を表す三つ組 ``(left, right, count)``。区間同士が重なる場合があるため、各剰余の出現回数はその剰余を含む区間の count を合計して求めます。入力が空の場合は何も生成しません。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | l > r または mod <= 0 の場合（イテレータを消費した時点で発生）。 |

**使用例**

```python
from cplib.mathematics import range_mod

list(range_mod(2, 11, 3))  # => [(2, 3, 1), (0, 3, 2), (0, 2, 1)]
```

**時間計算量** — O(1)

**空間計算量** — O(1) の補助記憶領域

## `interval_union`

[ソース](../interval.py#L55)

半開区間のリストの和集合を計算します。

与えられた区間 ``[a_1, b_1), [a_2, b_2), ..., [a_n, b_n)`` に対して、この関数はこれらの区間の和集合を、互いに重ならない形でソートされたリストとして返します。

```python
interval_union(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `intervals` | `list[tuple[int, int]]` | 半開区間を表す組 ``(l, r)`` のリスト。 |

**戻り値**

和集合を表す空でない区間の昇順リスト。空区間は取り除き、端点が接する区間は結合します。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ある区間が ``l <= r`` を満たさない場合。 |

**時間計算量** — ``O(n log n)`` です。ここで ``n = len(intervals)`` です。

**空間計算量** — ``O(n)``

**使用例**

```python
from cplib.mathematics import interval_union

interval_union([(1, 4), (2, 5), (7, 9)])  # => [(1, 5), (7, 9)]
interval_union([(1, 3), (3, 5)])  # => [(1, 5)]
```

## `interval_intersection`

[ソース](../interval.py#L98)

整列済みで互いに素な区間リストの共通部分を求めます。

与えられた区間リスト ``S_1, S_2, ..., S_k`` において、各 ``S_i`` はソート済みで互いに素な半開区間の集合です。この関数は、ソート済みで互いに素な半開区間の集合として共通部分 ``S_1 ∩ S_2 ∩ ... ∩ S_k`` を返します。

```python
interval_intersection(interval_lists: list[list[tuple[int, int]]]) -> list[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `interval_lists` | `list[list[tuple[int, int]]]` | 内部が互いに素な整列済み区間リスト。隣接区間も許容します（previous_right <= next_left）。空区間も許容されますが、要素は含みません。 |

**戻り値**

すべての区間リストの共通部分を表す、整列済みで互いに素な区間。隣接する出力区間は統合されます。入力リストが 0 個またはいずれかが空なら、結果も空です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ある区間が ``l <= r`` を満たさない場合。 |
| `ValueError` | 区間リストのいずれかが整列済みかつ互いに素な区間から成っていない場合。 |

**時間計算量**

``O(T log k)``。``T`` は区間の総数、``k`` は区間リスト数です。

**空間計算量** — ``O(k + a)``。``a`` は出力区間数です。

**使用例**

```python
from cplib.mathematics import interval_intersection

interval_intersection([[(1, 5)], [(3, 7)]])  # => [(3, 5)]
```
