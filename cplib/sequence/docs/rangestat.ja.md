<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.rangestat

[English](rangestat.md)

[パッケージガイド](../README.ja.md) · [ソース](../rangestat.py)

[`StaticRangeOrderQuery`](#staticrangeorderquery) · [`StaticRangeCountDistinctQuery`](#staticrangecountdistinctquery) · [`range_distinct`](#range_distinct) · [`StaticRangeMajorityQuery`](#staticrangemajorityquery) · [`StaticRangeModeQuery`](#staticrangemodequery)

## `StaticRangeOrderQuery`

[メソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L13) · [Library Checker · range_kth_smallest.static_range_query](../../../test/library_checker/range_kth_smallest.static_range_query.test.py) · [Library Checker · static_range_frequency.static_range_query](../../../test/library_checker/static_range_frequency.static_range_query.test.py) · [Library Checker · static_range_sum_with_upper_bound.static_range_query](../../../test/library_checker/static_range_sum_with_upper_bound.static_range_query.test.py)

非負整数配列に対する静的な順序統計クエリ。

`WaveletMatrix` を区間クエリ向けに使いやすくしたデータ構造です。出現回数、順位や個数、分位数、しきい値で絞った和、小さい方または大きい方から k 個の要素の和を求められます。

```python
StaticRangeOrderQuery(arr: Sequence[int], log: int | None = None)
```

静的な区間順序統計クエリ用のデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 非負整数の入力配列。 |
| `log` | `int \| None` | 値のビット数（省略可）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 値が負の場合、または ``log`` ビットに収まらない場合。 |

**構築時間** — O(n log V)

**空間計算量** — O(n log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

order = StaticRangeOrderQuery([4, 1, 1, 3])
order.sum_k_largest(0, 4, 2)  # => 7
```

### `StaticRangeOrderQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`range_sum`](#staticrangeorderqueryrange_sum) | ``arr[l:r]`` の合計を返します。 | O(1) |
| [`freq`](#staticrangeorderqueryfreq) | ``arr[l:r]`` における ``x`` の出現回数を数えます。 | O(log V) |
| [`count_lt`](#staticrangeorderquerycount_lt) | ``arr[l:r]`` のうち ``x`` 未満の要素数を数えます。 | O(log V) |
| [`count_le`](#staticrangeorderquerycount_le) | ``arr[l:r]`` のうち ``x`` 以下の要素数を数えます。 | O(log V) |
| [`count_between`](#staticrangeorderquerycount_between) | ``arr[l:r]`` のうち、値が ``[lower, upper)`` に入る要素数を数えます。 | O(log V) |
| [`sum_lt`](#staticrangeorderquerysum_lt) | 配列 ``arr[l:r]`` の中で ``x`` より小さい値の合計を返します。 | O(log V) |
| [`sum_le`](#staticrangeorderquerysum_le) | ``arr[l:r]`` のうち ``x`` 以下の要素の和を返します。 | O(log V) |
| [`sum_between`](#staticrangeorderquerysum_between) | ``arr[l:r]`` のうち、値が ``[lower, upper)`` に入る要素の和を返します。 | O(log V) |
| [`kth_smallest`](#staticrangeorderquerykth_smallest) | ``arr[l:r]`` を昇順に並べたときの ``k`` 番目（0 始まり）の値を返します。 | O(log V) |
| [`sum_k_smallest`](#staticrangeorderquerysum_k_smallest) | ``arr[l:r]`` の要素を小さい方から重複も含めて k 個取り、その和を求めます。 | O(log V) |
| [`sum_k_largest`](#staticrangeorderquerysum_k_largest) | ``arr[l:r]`` の要素を大きい方から重複も含めて k 個取り、その和を求めます。 | O(log V) |
| [`quantile`](#staticrangeorderqueryquantile) | ``arr[l:r]`` を昇順に並べたときの ``k`` 番目（0 始まり）の値を返します。 | O(log V) |

### `StaticRangeOrderQuery.range_sum`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L76)

```python
range_sum(l: int, r: int) -> int
```

``arr[l:r]`` の合計を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |

**戻り値** — ``arr[l:r]`` 内の値の合計。

**時間計算量** — O(1)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).range_sum(1, 4)  # => 5
```

### `StaticRangeOrderQuery.freq`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L97)

```python
freq(l: int, r: int, x: int) -> int
```

``arr[l:r]`` における ``x`` の出現回数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `x` | `int` | 調べる値。 |

**戻り値** — 配列 ``arr[l:r]`` 内で ``x`` が出現する回数。

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).freq(0, 4, 1)  # => 2
```

### `StaticRangeOrderQuery.count_lt`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L121)

```python
count_lt(l: int, r: int, x: int) -> int
```

``arr[l:r]`` のうち ``x`` 未満の要素数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `x` | `int` | 上限（この値は含みません）。 |

**戻り値** — ``arr[l:r]`` に含まれる ``x`` 未満の要素の個数。

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).count_lt(0, 4, 3)  # => 2
```

### `StaticRangeOrderQuery.count_le`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L147)

```python
count_le(l: int, r: int, x: int) -> int
```

``arr[l:r]`` のうち ``x`` 以下の要素数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `x` | `int` | 上限（この値を含みます）。 |

**戻り値** — ``arr[l:r]`` に含まれる ``x`` 以下の要素の個数。

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).count_le(0, 4, 3)  # => 3
```

### `StaticRangeOrderQuery.count_between`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L168)

```python
count_between(l: int, r: int, lower: int, upper: int) -> int
```

``arr[l:r]`` のうち、値が ``[lower, upper)`` に入る要素数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `lower` | `int` | 下限（この値を含みます）。 |
| `upper` | `int` | 上限（この値は含みません）。 |

**戻り値** — ``lower <= x < upper`` を満たす値 ``x`` の個数。

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).count_between(0, 4, 1, 3)  # => 2
```

### `StaticRangeOrderQuery.sum_lt`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L193)

```python
sum_lt(l: int, r: int, x: int) -> int
```

配列 ``arr[l:r]`` の中で ``x`` より小さい値の合計を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `x` | `int` | 上限（この値は含みません）。 |

**戻り値** — ``arr[l:r]`` に含まれる ``x`` 未満の要素の和。

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).sum_lt(0, 4, 3)  # => 2
```

### `StaticRangeOrderQuery.sum_le`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L219)

```python
sum_le(l: int, r: int, x: int) -> int
```

``arr[l:r]`` のうち ``x`` 以下の要素の和を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `x` | `int` | 上限（この値を含みます）。 |

**戻り値** — ``arr[l:r]`` に含まれる ``x`` 以下の要素の和。

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).sum_le(0, 4, 3)  # => 5
```

### `StaticRangeOrderQuery.sum_between`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L240)

```python
sum_between(l: int, r: int, lower: int, upper: int) -> int
```

``arr[l:r]`` のうち、値が ``[lower, upper)`` に入る要素の和を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `lower` | `int` | 下限（この値を含みます）。 |
| `upper` | `int` | 上限（この値は含みません）。 |

**戻り値** — ``lower <= x < upper`` を満たす値 ``x`` の合計。

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).sum_between(0, 4, 1, 4)  # => 5
```

### `StaticRangeOrderQuery.kth_smallest`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L265)

```python
kth_smallest(l: int, r: int, k: int) -> int
```

``arr[l:r]`` を昇順に並べたときの ``k`` 番目（0 始まり）の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `k` | `int` | 0 始まりの順位。 |

**戻り値** — ``arr[l:r]`` を昇順に並べたときの ``k`` 番目（0 始まり）の値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``k`` が ``[0, r - l)`` の範囲外の場合。 |

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).kth_smallest(0, 4, 2)  # => 3
```

### `StaticRangeOrderQuery.sum_k_smallest`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L292)

```python
sum_k_smallest(l: int, r: int, k: int) -> int
```

``arr[l:r]`` の要素を小さい方から重複も含めて k 個取り、その和を求めます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が不正な場合、または k が ``[0, r - l]`` の範囲外の場合。 |

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).sum_k_smallest(0, 4, 2)  # => 2
```

### `StaticRangeOrderQuery.sum_k_largest`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L315)

```python
sum_k_largest(l: int, r: int, k: int) -> int
```

``arr[l:r]`` の要素を大きい方から重複も含めて k 個取り、その和を求めます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が不正な場合、または k が ``[0, r - l]`` の範囲外の場合。 |

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).sum_k_largest(0, 4, 2)  # => 7
```

### `StaticRangeOrderQuery.quantile`

[StaticRangeOrderQuery のメソッド](#staticrangeorderquery-メソッド) · [ソース](../rangestat.py#L330)

```python
quantile(l: int, r: int, k: int) -> int
```

``arr[l:r]`` を昇順に並べたときの ``k`` 番目（0 始まり）の値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `k` | `int` | 0 始まりの順位。 |

**戻り値** — ``arr[l:r]`` を昇順に並べたときの ``k`` 番目（0 始まり）の値。

**時間計算量** — O(log V)

**使用例**

```python
from cplib.sequence import StaticRangeOrderQuery

StaticRangeOrderQuery([4, 1, 1, 3]).quantile(0, 4, 0)  # => 1
```

## `StaticRangeCountDistinctQuery`

[メソッド](#staticrangecountdistinctquery-メソッド) · [ソース](../rangestat.py#L352) · [Library Checker · static_range_count_distinct.static_range_query](../../../test/library_checker/static_range_count_distinct.static_range_query.test.py)

更新のない配列で、指定した区間に何種類の値が現れるかを調べます。

各位置について、同じ値が直前に現れた位置をウェーブレット行列に格納します。``arr[l:r]`` に現れる値の種類数は、``[l, r)`` 内の位置 ``i`` のうち、直前の出現位置が ``l`` より小さいものの個数に等しくなります。

```python
StaticRangeCountDistinctQuery(arr: Sequence[int])
```

区間内の異なる値の個数を求めるためのデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 入力配列。 |

**構築時間** — O(n log n)

**空間計算量** — O(n log n)

**使用例**

```python
from cplib.sequence import StaticRangeCountDistinctQuery

counts = StaticRangeCountDistinctQuery([3, 3, 1])
counts.count_distinct(0, 3)  # => 2
```

### `StaticRangeCountDistinctQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`count_distinct`](#staticrangecountdistinctquerycount_distinct) | ``arr[l:r]`` に現れる異なる値の個数を返します。 | O(log n) |

### `StaticRangeCountDistinctQuery.count_distinct`

[StaticRangeCountDistinctQuery のメソッド](#staticrangecountdistinctquery-メソッド) · [ソース](../rangestat.py#L397)

```python
count_distinct(l: int, r: int) -> int
```

``arr[l:r]`` に現れる異なる値の個数を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |

**戻り値** — ``arr[l:r]`` に現れる異なる値の個数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | クエリ区間が ``[0, n]`` の範囲外の場合、または ``l > r`` の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.sequence import StaticRangeCountDistinctQuery

StaticRangeCountDistinctQuery([3, 3, 1]).count_distinct(0, 2)  # => 1
```

## `range_distinct`

[ソース](../rangestat.py#L422)

更新のない配列で、区間ごとに異なる値の個数を求めます。

```python
range_distinct(arr: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 入力配列。 |
| `queries` | `Sequence[tuple[int, int]]` | ``arr[l:r]`` を表すクエリ区間 ``(l, r)``。 |

**戻り値** — 各区間に現れる値の種類数を ``queries`` と同じ順序で並べたもの。

**時間計算量** — O(n log n + q log n)

**空間計算量** — O(n log n + q)

**使用例**

```python
from cplib.sequence import range_distinct

range_distinct([3, 3, 1], [(0, 3), (0, 2), (1, 1)])  # => [2, 1, 0]
```

## `StaticRangeMajorityQuery`

[メソッド](#staticrangemajorityquery-メソッド) · [ソース](../rangestat.py#L447)

静的な区間内で出現回数が過半数を占める値を調べます。

区間の長さの半分を超える回数だけ現れる値を求めます。まずセグメント木から Boyer–Moore 法の候補を取得し、その値が現れる位置を使って出現回数を確認します。

```python
StaticRangeMajorityQuery(arr: Sequence[int])
```

静的な区間過半数クエリ用のデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 入力配列。 |

**構築時間** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import StaticRangeMajorityQuery

majority = StaticRangeMajorityQuery([1, 2, 2])
majority.range_majority(0, 3)  # => 2
```

### `StaticRangeMajorityQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`range_majority`](#staticrangemajorityqueryrange_majority) | ``arr[l:r]`` で過半数を占める値があれば返します。 | O(log n) |
| [`majority_or`](#staticrangemajorityquerymajority_or) | ``arr[l:r]`` で過半数を占める値があればその値を、なければ ``default`` を返します。 | O(log n) |

### `StaticRangeMajorityQuery.range_majority`

[StaticRangeMajorityQuery のメソッド](#staticrangemajorityquery-メソッド) · [ソース](../rangestat.py#L508)

```python
range_majority(l: int, r: int) -> int | None
```

``arr[l:r]`` で過半数を占める値があれば返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |

**戻り値** — 過半数を占める値。なければ ``None``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が空の場合、または ``[0, n]`` の範囲外の場合。 |

**時間計算量** — O(log n)

**使用例**

```python
from cplib.sequence import StaticRangeMajorityQuery

StaticRangeMajorityQuery([1, 2]).range_majority(0, 2) is None  # => True
```

### `StaticRangeMajorityQuery.majority_or`

[StaticRangeMajorityQuery のメソッド](#staticrangemajorityquery-メソッド) · [ソース](../rangestat.py#L550)

```python
majority_or(l: int, r: int, default: int = -1) -> int
```

``arr[l:r]`` で過半数を占める値があればその値を、なければ ``default`` を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |
| `default` | `int` | 過半数を占める値がない場合に返す値。 |

**戻り値** — 過半数を占める値。なければ ``default``。

**時間計算量** — O(log n)

**使用例**

```python
from cplib.sequence import StaticRangeMajorityQuery

StaticRangeMajorityQuery([1, 2]).majority_or(0, 2, default=99)  # => 99
```

## `StaticRangeModeQuery`

[メソッド](#staticrangemodequery-メソッド) · [ソース](../rangestat.py#L572) · [Library Checker · static_range_mode_query](../../../test/library_checker/static_range_mode_query.test.py)

平方分割による静的な区間最頻値クエリ。

配列は生成後に変更できません。各クエリでは、半開区間 ``[l, r)`` 内で頻度が最大となる値とその頻度が返されます。

```python
StaticRangeModeQuery(n: int, arr: Sequence[int])
```

更新しない配列をもとにデータ構造を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 配列の長さ。 |
| `arr` | `Sequence[int]` | 初期配列。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``len(arr) != n`` の場合。 |

**構築時間** — O(num_blocks^2 * B)、ここで ``B`` はブロックサイズを表す

**空間計算量** — O(n + num_blocks^2)

**使用例**

```python
from cplib.sequence import StaticRangeModeQuery

rmq = StaticRangeModeQuery(5, [1, 2, 2, 3, 2])
rmq.range_mode(1, 5)  # => (2, 3)
```

### `StaticRangeModeQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`range_mode`](#staticrangemodequeryrange_mode) | ``arr[l:r]`` の最頻値を返します。 | 最悪時は O(B log n) となります。ここで ``B`` はブロックサイズを表します。 |

### `StaticRangeModeQuery.range_mode`

[StaticRangeModeQuery のメソッド](#staticrangemodequery-メソッド) · [ソース](../rangestat.py#L639)

```python
range_mode(l: int, r: int) -> tuple[int, int]
```

``arr[l:r]`` の最頻値を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | クエリ区間の左端点（含む）。 |
| `r` | `int` | クエリ区間の右端点（含まない）。 |

**戻り値**

区間内の最頻値 ``value`` とその出現回数 ``count`` の組 ``(value, count)``。最頻値が複数ある場合はそのうち任意の 1 つを返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 区間が空の場合、または ``[0, n]`` の範囲外の場合。 |

**時間計算量** — 最悪時は O(B log n) となります。ここで ``B`` はブロックサイズを表します。

**使用例**

```python
from cplib.sequence import StaticRangeModeQuery

StaticRangeModeQuery(4, [2, 1, 1, 3]).range_mode(0, 4)  # => (1, 2)
```
