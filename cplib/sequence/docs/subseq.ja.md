<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.subseq

[English](subseq.md)

[パッケージガイド](../README.ja.md) · [ソース](../subseq.py)

[`lis_length`](#lis_length) · [`lis_lengths_ending_at`](#lis_lengths_ending_at) · [`lis_lengths_starting_at`](#lis_lengths_starting_at) · [`lis_membership`](#lis_membership) · [`offline_prefix_lis`](#offline_prefix_lis) · [`lis`](#lis) · [`number_of_subsequences`](#number_of_subsequences) · [`bitonic_length`](#bitonic_length) · [`minimum_non_adjacent_sums`](#minimum_non_adjacent_sums) · [`maximum_non_adjacent_sums`](#maximum_non_adjacent_sums)

## `lis_length`

[ソース](../subseq.py#L18)

最長増加部分列の長さを返します。strict=False であれば最長非減少部分列の長さを返します。

```python
lis_length(arr: Sequence[int], *, strict: bool = True) -> int
```

**時間計算量** — O(n log n)

**空間計算量** — LIS の長さを L として O(L)。

**使用例**

```python
from cplib.sequence import lis_length

lis_length([1, 1, 3])  # => 2
lis_length([1, 1, 3], strict=False)  # => 3
```

## `lis_lengths_ending_at`

[ソース](../subseq.py#L39)

各添字で終わる最長増加部分列の長さを返します。

各部分列には、その添字の要素を含めます。strict=False では同じ値が続くことを許します。

```python
lis_lengths_ending_at(arr: Sequence[int], *, strict: bool = True) -> list[int]
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import lis_lengths_ending_at

lis_lengths_ending_at([1, 4, 2, 3])  # => [1, 2, 2, 3]
```

## `lis_lengths_starting_at`

[ソース](../subseq.py#L58)

各添字から始まる最長増加部分列の長さを返します。

各部分列には、その添字の要素を含めます。strict=False では同じ値が続くことを許します。

```python
lis_lengths_starting_at(arr: Sequence[int], *, strict: bool = True) -> list[int]
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import lis_lengths_starting_at

lis_lengths_starting_at([1, 4, 2, 3])  # => [3, 1, 2, 1]
```

## `lis_membership`

[ソース](../subseq.py#L79)

配列全体の LIS のうち、少なくとも 1 つに含まれる添字に印を付けます。

最長非減少部分列を対象とするには strict=False を指定します。

```python
lis_membership(arr: Sequence[int], *, strict: bool = True) -> list[bool]
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import lis_membership

lis_membership([1, 4, 2, 2, 3])  # => [True, False, True, True, True]
```

## `offline_prefix_lis`

[ソース](../subseq.py#L100)

接頭辞のうち指定した上限以下の値を使って作れる LIS の長さを求めます。

クエリ (r, x) では arr[:r] のうち x 以下の値だけを使います。答えは入力順に返します。strict=False では選んだ部分列で同じ値が連続しても構いません。

```python
offline_prefix_lis(
    arr: Sequence[int],
    queries: Sequence[tuple[int, int]],
    *,
    strict: bool = True,
) -> list[int]
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | r が [0, len(arr)] の範囲外にある場合。 |

**時間計算量** — O((n + q) log(n + 2))

**空間計算量** — O(n + q)

**使用例**

```python
from cplib.sequence import offline_prefix_lis

offline_prefix_lis([2, 4, 1, 3], [(2, 4), (4, 2), (0, 3)])  # => [2, 1, 0]
```

## `lis`

[ソース](../subseq.py#L135) · [AOJ · DPL_1_D](../../../test/aoj/DPL_1_D.test.py) · [Library Checker · longest_increasing_subsequence](../../../test/library_checker/longest_increasing_subsequence.test.py)

最長増加部分列を 1 つ返します。

二分探索を組み合わせた標準的なパティエンスソート型の動的計画法で、最長増加部分列を 1 つ復元します。

```python
lis(arr: Sequence[int], return_idx: bool = False, *, strict: bool = True) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[int]` | 入力配列。 |
| `return_idx` | `bool` | True を指定すると、値の代わりに添字を返します。 |
| `strict` | `bool` | 最長非減少部分列を求める場合は False に設定します。 |

**戻り値**

最長増加部分列を 1 つ。``return_idx=True`` を指定すると、その部分列の添字を昇順に並べて返します。

**時間計算量** — ``O(n log n)``

**空間計算量** — ``O(n)``

**使用例**

```python
from cplib.sequence import lis

lis([10, 9, 2, 5, 3, 7, 101, 18])  # => [2, 3, 7, 18]
lis([10, 9, 2, 5, 3, 7, 101, 18], return_idx=True)  # => [2, 4, 5, 7]
```

## `number_of_subsequences`

[ソース](../subseq.py#L174) · [Library Checker · number_of_subsequences](../../../test/library_checker/number_of_subsequences.test.py)

異なる部分列の個数を ``mod`` で割った余りを求めます。

空の部分列も数えます。同じ値が複数回現れる場合は、その値が直前に現れた位置を使う標準的な DP の漸化式で重複を除きます。

```python
number_of_subsequences(arr: list[int], mod: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | 入力配列。 |
| `mod` | `int` | 結果に適用する法（正の整数）。 |

**戻り値**

空の部分列を含む異なる部分列の個数を ``mod`` で割った余り。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``mod`` が正の数でない場合。 |

**時間計算量** — ``O(n)``

**空間計算量** — 値の種類数を ``k`` として ``O(k)``。

**使用例**

```python
from cplib.sequence import number_of_subsequences

# The distinct subsequences are: [], [1], [2], [1, 2], [2, 1], [1, 1], [1, 2, 1]. So the answer is 7.
number_of_subsequences([1, 2, 1], 100)  # => 7
```

## `bitonic_length`

[ソース](../subseq.py#L213)

増加してから減少する最長の部分列の長さを返します。

ピークの左右はそれぞれ空でも構いません。strict=False では両側とも等しい値を許します。入力が空の場合は 0 を返します。

```python
bitonic_length(arr: Sequence[int], *, strict: bool = True) -> int
```

**時間計算量** — O(n log n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import bitonic_length

bitonic_length([1, 4, 2, 3, 1])  # One choice is 1, 2, 3, 1.  => 4
```

## `minimum_non_adjacent_sums`

[ソース](../subseq.py#L234)

隣接する要素を選ばない条件で、選べる個数ごとに和の最小値を求めます。

```python
minimum_non_adjacent_sums(values: Sequence[int]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | パス上の整数の重み。負数も指定できます。 |

**戻り値**

隣接しない ``k`` 要素の和の最小値を添字 ``k`` に格納したリスト。長さは ``(len(values) + 1) // 2 + 1`` で先頭は 0 です。入力は変更しません。

**使用例**

```python
from cplib.sequence import minimum_non_adjacent_sums

minimum_non_adjacent_sums([3, 1, 4, 1, 5])  # => [0, 1, 2, 12]
minimum_non_adjacent_sums([-5, -8, -5])  # => [0, -8, -10]
minimum_non_adjacent_sums([])  # => [0]
```

**時間計算量** — ``n`` を ``len(values)`` として O(n log(n + 1))。

**空間計算量** — O(n)

## `maximum_non_adjacent_sums`

[ソース](../subseq.py#L306)

隣接する要素を選ばない条件で、選べる個数ごとに和の最大値を求めます。

```python
maximum_non_adjacent_sums(values: Sequence[int]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | パス上の整数の重み。負数も指定できます。 |

**戻り値**

隣接しない ``k`` 要素の和の最大値を添字 ``k`` に格納したリスト。長さは ``(len(values) + 1) // 2 + 1`` で先頭は 0 です。入力は変更しません。

**使用例**

```python
from cplib.sequence import maximum_non_adjacent_sums

maximum_non_adjacent_sums([3, 1, 4, 1, 5])  # => [0, 5, 9, 12]
maximum_non_adjacent_sums([-5, -8, -5])  # => [0, -5, -10]
maximum_non_adjacent_sums([])  # => [0]
```

**時間計算量** — ``n`` を ``len(values)`` として O(n log(n + 1))。

**空間計算量** — O(n)
