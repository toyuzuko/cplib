<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.rangeoffline

[English](rangeoffline.md)

[パッケージガイド](../README.ja.md) · [ソース](../rangeoffline.py)

[`OfflineStaticRangeInversionsQuery`](#offlinestaticrangeinversionsquery) · [`range_inversions`](#range_inversions) · [`OfflineStaticRangeMexQuery`](#offlinestaticrangemexquery) · [`range_mex`](#range_mex) · [`OfflineStaticRangeXorBasisQuery`](#offlinestaticrangexorbasisquery) · [`range_frequency_sums`](#range_frequency_sums)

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

## `OfflineStaticRangeXorBasisQuery`

[メソッド](#offlinestaticrangexorbasisquery-メソッド) · [ソース](../rangeoffline.py#L250)

固定配列の半開区間について、部分集合の XOR に関するクエリに答えます。

クエリを右端の位置でまとめ、配列を左から右へ 1 回走査します。各基底ベクトルに対応する位置をできるだけ右に保つと、クエリの左端より前の基底ベクトルを無視できます。空集合の XOR は 0 です。B は入力値の最大ビット幅で、最小値を 1 とします。

```python
OfflineStaticRangeXorBasisQuery(arr: Sequence[int])
```

入力された非負整数列をコピーします。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 負の値が含まれる場合。 |

**構築時間** — O(n)

**空間計算量** — O(n + q + B)

**使用例**

```python
from cplib.sequence import OfflineStaticRangeXorBasisQuery

solver = OfflineStaticRangeXorBasisQuery([3, 5, 6])
solver.solve([(0, 2, 6), (1, 2, 6)])  # => [True, False]
```

### `OfflineStaticRangeXorBasisQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`solve`](#offlinestaticrangexorbasisquerysolve) | 各 (l, r, x) について、arr[l:r] の要素を選んで XOR を x にできるかを判定します。 | O((n + q) B) |
| [`max_xor`](#offlinestaticrangexorbasisquerymax_xor) | 各半開区間 [l, r) で作れる部分集合 XOR の最大値をクエリ順に返します。 | O((n + q) B) |
| [`rank`](#offlinestaticrangexorbasisqueryrank) | 各半開区間 [l, r) の要素をビット列とみなし、2 元体上の階数をクエリ順に返します。 | O((n + q) B) |

### `OfflineStaticRangeXorBasisQuery.solve`

[OfflineStaticRangeXorBasisQuery のメソッド](#offlinestaticrangexorbasisquery-メソッド) · [ソース](../rangeoffline.py#L311)

```python
solve(queries: Sequence[tuple[int, int, int]]) -> list[bool]
```

各 (l, r, x) について、arr[l:r] の要素を選んで XOR を x にできるかを判定します。

**戻り値** — 指定された XOR を作れるかを表す真偽値の列。クエリ順に並びます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が不正、または目標値が負の場合。 |

**時間計算量** — O((n + q) B)

**使用例**

```python
from cplib.sequence import OfflineStaticRangeXorBasisQuery

OfflineStaticRangeXorBasisQuery([2, 3]).solve([(0, 2, 1), (1, 1, 0)])  # => [True, True]
```

### `OfflineStaticRangeXorBasisQuery.max_xor`

[OfflineStaticRangeXorBasisQuery のメソッド](#offlinestaticrangexorbasisquery-メソッド) · [ソース](../rangeoffline.py#L340)

```python
max_xor(queries: Sequence[tuple[int, int]]) -> list[int]
```

各半開区間 [l, r) で作れる部分集合 XOR の最大値をクエリ順に返します。

**時間計算量** — O((n + q) B)

**使用例**

```python
from cplib.sequence import OfflineStaticRangeXorBasisQuery

OfflineStaticRangeXorBasisQuery([1, 2, 4]).max_xor([(0, 3), (1, 1)])  # => [7, 0]
```

### `OfflineStaticRangeXorBasisQuery.rank`

[OfflineStaticRangeXorBasisQuery のメソッド](#offlinestaticrangexorbasisquery-メソッド) · [ソース](../rangeoffline.py#L359)

```python
rank(queries: Sequence[tuple[int, int]]) -> list[int]
```

各半開区間 [l, r) の要素をビット列とみなし、2 元体上の階数をクエリ順に返します。

**時間計算量** — O((n + q) B)

**使用例**

```python
from cplib.sequence import OfflineStaticRangeXorBasisQuery

OfflineStaticRangeXorBasisQuery([3, 5, 6]).rank([(0, 3), (1, 2)])  # => [2, 1]
```

## `range_frequency_sums`

[ソース](../rangeoffline.py#L375)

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
