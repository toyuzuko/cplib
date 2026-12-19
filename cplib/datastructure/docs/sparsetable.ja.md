<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.sparsetable

[English](sparsetable.md)

[パッケージガイド](../README.ja.md) · [ソース](../sparsetable.py)

[`SparseTable`](#sparsetable) · [`DisjointSparseTable`](#disjointsparsetable)

## `SparseTable`

[メソッド](#sparsetable-メソッド) · [ソース](../sparsetable.py#L8) · [Library Checker · staticrmq.sparse](../../../test/library_checker/staticrmq.sparse.test.py)

冪等な演算を使う区間クエリ用のスパーステーブル。

配列を前処理して区間クエリを O(1) で答えるデータ構造。min、max、gcd などの冪等演算（op(x, x) = x）に対応します。

```python
SparseTable(arr: Sequence[ValueT], op: Callable[[ValueT, ValueT], ValueT])
```

指定された配列と演算を使用してスパーステーブルを初期化します。

**構築時間** — O(n log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | 構築時にコピーする入力列。要素自体はディープコピーしません。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 結合的かつ冪等な二項演算。 |

**時間計算量**

- 構築は `O(n log(n + 1))`。
- `prod`（区間クエリ）は `O(1)`。

**使用例**

```python
from cplib.datastructure import SparseTable

# Range minimum query
st = SparseTable([4, 2, 3, 7, 1, 5], min)
print(st.prod(1, 4))  # min of [2, 3, 7] = 2

# Range maximum query
st = SparseTable([4, 2, 3, 7, 1, 5], max)
print(st.prod(2, 5))  # max of [3, 7, 1] = 7

# Range GCD query
import math
st = SparseTable([12, 18, 24, 6], math.gcd)
print(st.prod(0, 4))  # gcd of [12, 18, 24, 6] = 6
```

**注意点**

op は結合的かつ冪等でなければなりません（op(x, x) = x）。可換性は不要です。コールバックは入力を変更してはなりません。計算量は O(1) のコールバックと固定サイズの値を前提とします。冪等性により、クエリ時に区間を重ねて扱えます。冪等でない演算にはセグメント木を使ってください。

**空間計算量** — 事前計算した表の各階層の格納に O(n log(n + 1))。

### `SparseTable` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`prod`](#sparsetableprod) | 範囲 [l, r) 内の要素に対して演算を適用した結果を計算します。 | O(1) |

### `SparseTable.prod`

[SparseTable のメソッド](#sparsetable-メソッド) · [ソース](../sparsetable.py#L74)

```python
prod(l: int, r: int) -> ValueT
```

範囲 [l, r) 内の要素に対して演算を適用した結果を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端点。 |
| `r` | `int` | 区間の右端点。 |

**戻り値** — ValueT: 範囲 [l, r) の要素に演算を適用した結果。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l < r <= n が成立しない場合。 |

**時間計算量** — O(1)

## `DisjointSparseTable`

[メソッド](#disjointsparsetable-メソッド) · [ソース](../sparsetable.py#L97) · [Library Checker · staticrmq.disjoint](../../../test/library_checker/staticrmq.disjoint.test.py)

結合的な演算で区間クエリを処理する非重複スパーステーブル。

結合性だけを使って配列を前処理し、区間クエリを ``O(1)`` で答えます。`SparseTable` と異なり、演算に冪等性は不要です。

```python
DisjointSparseTable(arr: Sequence[ValueT], op: Callable[[ValueT, ValueT], ValueT])
```

指定された配列と演算で非重複スパーステーブルを初期化します。

**構築時間** — O(n log n)

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[ValueT]` | 構築時にコピーする入力列。要素自体はディープコピーしません。 |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 結合的な二項演算 |

**時間計算量**

- 構築は `O(n log(n + 1))`。
- `prod`（区間クエリ）は `O(1)`。

処理入力または格納データのサイズに対して O(n log n)。

**使用例**

```python
from cplib.datastructure import DisjointSparseTable

dst = DisjointSparseTable([1, 2, 3, 4], lambda x, y: x + y)
dst.prod(1, 4)  # => 9

dst = DisjointSparseTable(['a', 'b', 'c'], lambda x, y: x + y)
dst.prod(0, 3)  # => 'abc'
```

**注意点**

この演算は結合的であれば十分です。``min`` や ``max`` のような冪等演算には、通常 `SparseTable` の方が簡潔です。可換性は不要です。コールバックは入力を変更してはなりません。計算量は O(1) のコールバックと固定サイズの値を前提とします。

**空間計算量** — 事前計算した表の各階層の格納に O(n log(n + 1))。

### `DisjointSparseTable` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`prod`](#disjointsparsetableprod) | 範囲 [l, r) 内の要素に対して演算を適用した結果を計算します。 | O(1) |

### `DisjointSparseTable.prod`

[DisjointSparseTable のメソッド](#disjointsparsetable-メソッド) · [ソース](../sparsetable.py#L168)

```python
prod(l: int, r: int) -> ValueT
```

範囲 [l, r) 内の要素に対して演算を適用した結果を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 区間の左端点。 |
| `r` | `int` | 区間の右端点。 |

**戻り値** — ValueT: 範囲 [l, r) の要素に演算を適用した結果。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 0 <= l < r <= n が成立しない場合。 |

**時間計算量** — O(1)
