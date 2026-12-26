<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.rangelis

[English](rangelis.md)

[パッケージガイド](../README.ja.md) · [ソース](../rangelis.py)

[`StaticRangeLISQuery`](#staticrangelisquery) · [`range_lis`](#range_lis)

## `StaticRangeLISQuery`

[メソッド](#staticrangelisquery-メソッド) · [ソース](../rangelis.py#L14) · [Library Checker · static_range_lis_query](../../../test/library_checker/static_range_lis_query.test.py)

順列に対する静的区間 LIS クエリ。

入力は ``0, 1, ..., n - 1`` の順列に限ります。半局所 LIS の seaweed 表現を構築し、ウェーブレット行列に格納します。

```python
StaticRangeLISQuery(p: Sequence[int])
```

静的区間 LIS クエリ用のデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `Sequence[int]` | ``0, 1, ..., n - 1`` の順列。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``p`` が順列でない場合。 |

**構築時間** — O(n log^2 n)

**空間計算量** — O(n log n)

**使用例**

```python
from cplib.sequence import StaticRangeLISQuery

solver = StaticRangeLISQuery([2, 0, 1])
solver.range_lis(0, 3)  # => 2
```

### `StaticRangeLISQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`range_lis`](#staticrangelisqueryrange_lis) | ``p[l:r]`` の LIS の長さを返します。 | O(log n) |

### `StaticRangeLISQuery.range_lis`

[StaticRangeLISQuery のメソッド](#staticrangelisquery-メソッド) · [ソース](../rangelis.py#L203)

```python
range_lis(l: int, r: int) -> int
```

``p[l:r]`` の LIS の長さを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |

**戻り値** — ``p[l:r]`` 内で最も長い増加部分列の長さ。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | クエリ区間が ``[0, n]`` の範囲外の場合、または ``l > r`` の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.sequence import StaticRangeLISQuery

StaticRangeLISQuery([2, 0, 1]).range_lis(0, 2)  # => 1
```

## `range_lis`

[ソース](../rangelis.py#L229)

順列に対する静的な区間 LIS クエリに答えます。

```python
range_lis(p: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `Sequence[int]` | ``0, 1, ..., n - 1`` の順列。 |
| `queries` | `Sequence[tuple[int, int]]` | ``p[l:r]`` を表すクエリ区間 ``(l, r)``。 |

**戻り値** — ``queries`` と同じ順に並べた LIS の長さ。

**時間計算量** — O(n log^2 n + q log n)

**空間計算量** — O(n log n + q)

**使用例**

```python
from cplib.sequence import range_lis

range_lis([2, 0, 1], [(0, 3), (0, 2)])  # => [2, 1]
```
