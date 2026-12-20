<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.rangeoffline

[English](rangeoffline.md)

[パッケージガイド](../README.ja.md) · [ソース](../rangeoffline.py)

[`OfflineStaticRangeInversionsQuery`](#offlinestaticrangeinversionsquery) · [`range_inversions`](#range_inversions) · [`OfflineStaticRangeMexQuery`](#offlinestaticrangemexquery) · [`range_mex`](#range_mex) · [`range_frequency_sums`](#range_frequency_sums)

## `OfflineStaticRangeInversionsQuery`

[メソッド](#offlinestaticrangeinversionsquery-メソッド) · [ソース](../rangeoffline.py#L11) · [Library Checker · static_range_inversions_query.static_range_query](../../../test/library_checker/static_range_inversions_query.static_range_query.test.py)

静的な区間転倒数クエリのオフライン処理。

すべてのクエリは、Mo のアルゴリズムと座標圧縮された値に対する Fenwick 木を用いて処理されます。

```python
OfflineStaticRangeInversionsQuery(arr: Sequence[int], block_size: int | None = None)
```

静的な区間転倒数クエリをオフラインで解くソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 入力配列。 |
| `block_size` | `int \| None` | Mo のアルゴリズムで使うブロックの大きさ（省略可）。 |

**構築時間** — O(n log n)

**空間計算量** — O(n + q)

**使用例**

```python
from cplib.sequence import OfflineStaticRangeInversionsQuery

solver = OfflineStaticRangeInversionsQuery([3, 1, 2])
solver.solve([(0, 3), (1, 3)])  # => [2, 0]
```

### `OfflineStaticRangeInversionsQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`solve`](#offlinestaticrangeinversionsquerysolve) | 半開区間の転倒数クエリに答えます。 | 標準的な Mo 順序を使うと O((n + q) sqrt(n) log n)。 |

### `OfflineStaticRangeInversionsQuery.solve`

[OfflineStaticRangeInversionsQuery のメソッド](#offlinestaticrangeinversionsquery-メソッド) · [ソース](../rangeoffline.py#L53)

```python
solve(queries: Sequence[tuple[int, int]]) -> list[int]
```

半開区間の転倒数クエリに答えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `queries` | `Sequence[tuple[int, int]]` | ``arr[l:r]`` を表すクエリ区間 ``(l, r)``。 |

**戻り値** — ``queries`` と同じ順に並べた転倒数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | クエリ区間が ``[0, n]`` の範囲外、または ``l > r`` の場合。 |

**時間計算量** — 標準的な Mo 順序を使うと O((n + q) sqrt(n) log n)。

**空間計算量** — O(n + q)

**使用例**

```python
from cplib.sequence import OfflineStaticRangeInversionsQuery

OfflineStaticRangeInversionsQuery([2, 2, 1]).solve([(0, 2), (0, 3)])  # => [0, 2]
```

## `range_inversions`

[ソース](../rangeoffline.py#L117)

静的な区間転倒数クエリにオフラインで答えます。

```python
range_inversions(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 入力配列。 |
| `queries` | `Sequence[tuple[int, int]]` | ``arr[l:r]`` を表すクエリ区間 ``(l, r)``。 |

**戻り値** — ``queries`` と同じ順に並べた転倒数。

**時間計算量** — 標準的な Mo 順序を使うと O((n + q) sqrt(n) log n)。

**空間計算量** — O(n + q)

**使用例**

```python
from cplib.sequence import range_inversions

range_inversions([3, 1, 2], [(0, 3), (0, 2)])  # => [2, 1]
```

## `OfflineStaticRangeMexQuery`

[メソッド](#offlinestaticrangemexquery-メソッド) · [ソース](../rangeoffline.py#L141)

固定された整数配列に対する区間 mex クエリをオフラインで処理します。

すべてのクエリをオフラインで処理します。右端を動かしながら、``[0, n]`` の各値が最後に出現した位置を記録します。``arr[l:r]`` の mex は、最後の出現位置が ``l`` より小さい値のうち最小のものです。

```python
OfflineStaticRangeMexQuery(n: int, arr: Sequence[int])
```

区間 mex クエリをオフラインで処理するためのデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 配列の長さ。 |
| `arr` | `Sequence[int]` | 初期配列。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``len(arr) != n`` の場合。 |

**構築時間** — O(n)

**空間計算量** — O(n + q)

**使用例**

```python
from cplib.sequence import OfflineStaticRangeMexQuery

solver = OfflineStaticRangeMexQuery(3, [1, 0, 3])
solver.solve([(0, 3), (1, 3)])  # => [2, 1]
```

### `OfflineStaticRangeMexQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`solve`](#offlinestaticrangemexquerysolve) | 半開区間の mex クエリに答えます。 | O((n + q) log n) |

### `OfflineStaticRangeMexQuery.solve`

[OfflineStaticRangeMexQuery のメソッド](#offlinestaticrangemexquery-メソッド) · [ソース](../rangeoffline.py#L185)

```python
solve(queries: Sequence[tuple[int, int]]) -> list[int]
```

半開区間の mex クエリに答えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `queries` | `Sequence[tuple[int, int]]` | ``arr[l:r]`` を表すクエリ区間 ``(l, r)``。 |

**戻り値** — ``queries`` と同じ順に並べた mex の値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | クエリ区間が ``[0, n]`` の範囲外、または ``l > r`` の場合。 |

**時間計算量** — O((n + q) log n)

**空間計算量** — O(n + q)

**使用例**

```python
from cplib.sequence import OfflineStaticRangeMexQuery

OfflineStaticRangeMexQuery(2, [1, 0]).solve([(0, 1), (0, 2)])  # => [0, 2]
```

## `range_mex`

[ソース](../rangeoffline.py#L226)

固定された整数配列への区間 mex クエリをオフラインで処理します。

```python
range_mex(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 入力配列。 |
| `queries` | `Sequence[tuple[int, int]]` | ``arr[l:r]`` を表すクエリ区間 ``(l, r)``。 |

**戻り値** — ``queries`` と同じ順に並べた mex の値。

**時間計算量** — O((n + q) log n)

**空間計算量** — O(n + q)

**使用例**

```python
from cplib.sequence import range_mex

range_mex([1, 0, 3], [(0, 3), (1, 3), (0, 0)])  # => [2, 1, 0]
```

## `range_frequency_sums`

[ソース](../rangeoffline.py#L250)

Mo 法で各半開区間の値ごとの出現回数を求め、異なる値について f(出現回数) を合計します。

f(0) = 0 として、0 <= k < n で delta[k] = f(k+1) - f(k) を渡します。

```python
range_frequency_sums(
    values: Sequence[int],
    queries: Sequence[tuple[int, int]],
    delta: Sequence[int],
) -> list[int]
```

**時間計算量** — O(q log(q+1) + n sqrt(q+1) + q)

**空間計算量** — O(n+q)

**使用例**

```python
from cplib.sequence import range_frequency_sums

range_frequency_sums([1, 2, 1], [(0, 3), (1, 3)], [0, 1, 2])  # => [1, 0]
```
