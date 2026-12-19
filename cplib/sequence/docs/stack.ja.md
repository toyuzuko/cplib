<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.stack

[English](stack.md)

[パッケージガイド](../README.ja.md) · [ソース](../stack.py)

[`matched_interval_areas`](#matched_interval_areas) · [`cartesian_parents`](#cartesian_parents) · [`cartesian_tree`](#cartesian_tree) · [`largest_rectangle_area`](#largest_rectangle_area) · [`previous_smaller_indices`](#previous_smaller_indices) · [`previous_greater_indices`](#previous_greater_indices) · [`next_smaller_indices`](#next_smaller_indices) · [`next_greater_indices`](#next_greater_indices) · [`sum_subarray_minimums`](#sum_subarray_minimums) · [`sum_subarray_maximums`](#sum_subarray_maximums) · [`min_sums_by_length`](#min_sums_by_length) · [`max_sums_by_length`](#max_sums_by_length) · [`SuffixMinSum`](#suffixminsum) · [`SuffixMaxSum`](#suffixmaxsum)

## `matched_interval_areas`

[ソース](../stack.py#L10) · [AOJ · ALDS1_3_D](../../../test/aoj/ALDS1_3_D.test.py)

対応する文字が作る区間の面積を、入れ子の区間ごとにまとめて計算します。

各 ``close_char`` を、それより前にある未対応の ``open_char`` のうち最も近いものと対応付けます。新しくできた区間には、その中に含まれる区間を統合します。

```python
matched_interval_areas(
    text: str,
    open_char: str = '(',
    close_char: str = ')',
    area_func: Callable[[int, int], int] | None = None,
) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `text` | `str` | 入力文字列。 |
| `open_char` | `str` | 区間を開く文字。 |
| `close_char` | `str` | 区間を閉じる文字。 |
| `area_func` | `Callable[[int, int], int] \| None` | 対応する文字の添字 ``(left, right)`` を受け取り、区間の面積を返す関数。省略時は ``right - left`` を使います。 |

**戻り値** — 入れ子の区間をまとめた後の各区間の面積を、左から順に並べた列。

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import matched_interval_areas

matched_interval_areas('(())()')  # Nested spans contribute 3 + 1.  => [4, 1]
```

## `cartesian_parents`

[ソース](../stack.py#L52) · [Library Checker · cartesian_tree](../../../test/library_checker/cartesian_tree.test.py)

最小値を根とするデカルト木の各頂点の親の添字を返します。根の親は -1 とします。

最小値が等しい場合、最も左の添字が優先されます。空の列は [] を返します。

```python
cartesian_parents(arr: Sequence[KeyT]) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import cartesian_parents

cartesian_parents([3, 1, 1, 2])  # => [1, -1, 1, 2]
```

## `cartesian_tree`

[ソース](../stack.py#L81)

比較可能な要素の列からデカルト木を構築します。

```python
cartesian_tree(arr: Sequence[KeyT]) -> Tree
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[KeyT]` | 互いに比較可能な要素からなる空でない列。 |

**戻り値**

元の列の添字を頂点とし、最小値を根とするデカルト木。中順（in-order）で走査すると添字が元の順に並びます。最小値が複数ある場合は、最も左の添字を祖先にします。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``arr`` が空の場合。 |

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import cartesian_tree

tree = cartesian_tree([3, 1, 1, 2])
tree.root  # => 1
```

## `largest_rectangle_area`

[ソース](../stack.py#L122) · [AOJ · DPL_3_C](../../../test/aoj/DPL_3_C.test.py)

ヒストグラム内で最大の長方形の面積を求めます。

```python
largest_rectangle_area(histogram: Sequence[int]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `histogram` | `Sequence[int]` | 非負の棒の高さ。 |

**戻り値** — 最大の長方形の面積。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 高さが負の場合。 |

**時間計算量** — O(n)。ここで ``n`` は ``len(histogram)`` です。

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import largest_rectangle_area

largest_rectangle_area([2, 1, 5, 6, 2, 3])  # Two bars of height at least 5  => 10
```

## `previous_smaller_indices`

[ソース](../stack.py#L183)

各位置の左側で、その位置の値より小さい最も近い要素を探します。

該当する要素がなければ -1 を返します。strict=False では等しい値も対象にします。

```python
previous_smaller_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import previous_smaller_indices

previous_smaller_indices([2, 2, 1, 3])  # => [-1, -1, -1, 2]
previous_smaller_indices([2, 2, 1, 3], strict=False)  # => [-1, 0, -1, 2]
```

## `previous_greater_indices`

[ソース](../stack.py#L203)

各位置の左側で、その位置の値より大きい最も近い要素を探します。

該当する要素がなければ -1 を返します。strict=False では等しい値も対象にします。

```python
previous_greater_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import previous_greater_indices

previous_greater_indices([3, 1, 4, 2])  # => [-1, 0, -1, 2]
```

## `next_smaller_indices`

[ソース](../stack.py#L221)

各位置の右側で、その位置の値より小さい最も近い要素を探します。

該当する要素がなければ len(arr) を返します。strict=False では等しい値も対象にします。

```python
next_smaller_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import next_smaller_indices

next_smaller_indices([3, 1, 4, 2])  # => [1, 4, 3, 4]
```

## `next_greater_indices`

[ソース](../stack.py#L239)

各位置の右側で、その位置の値より大きい最も近い要素を探します。

該当する要素がなければ len(arr) を返します。strict=False では等しい値も対象にします。

```python
next_greater_indices(arr: Sequence[KeyT], *, strict: bool = True) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import next_greater_indices

next_greater_indices([3, 1, 4, 2])  # => [2, 2, 4, 4]
```

## `sum_subarray_minimums`

[ソース](../stack.py#L274)

空でないすべての連続部分配列について、最小値の総和を求めます。

```python
sum_subarray_minimums(arr: Sequence[int]) -> int
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import sum_subarray_minimums

sum_subarray_minimums([3, 1, 4])  # 3 + 1 + 4 + 1 + 1 + 1  => 11
```

## `sum_subarray_maximums`

[ソース](../stack.py#L290)

空でないすべての連続部分配列について、最大値の総和を求めます。

```python
sum_subarray_maximums(arr: Sequence[int]) -> int
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import sum_subarray_maximums

sum_subarray_maximums([3, 1, 4])  # 3 + 1 + 4 + 3 + 4 + 4  => 19
```

## `min_sums_by_length`

[ソース](../stack.py#L325)

長さ 1 から n までの順に、各長さの区間における最小値の総和を返します。

```python
min_sums_by_length(arr: Sequence[int]) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import min_sums_by_length

min_sums_by_length([3, 1, 4])  # Lengths 1, 2, 3  => [8, 2, 1]
```

## `max_sums_by_length`

[ソース](../stack.py#L341)

長さ 1 から n までの順に、各長さの区間における最大値の総和を返します。

```python
max_sums_by_length(arr: Sequence[int]) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import max_sums_by_length

max_sums_by_length([3, 1, 4])  # Lengths 1, 2, 3  => [8, 7, 4]
```

## `SuffixMinSum`

[メソッド](#suffixminsum-メソッド) · [ソース](../stack.py#L357)

空でないすべての接尾辞の最小値の重み付き和を維持します。

x[i] を重み w[i] で追加した後の和は `sum(w[j] * min(x[j:i+1]) for j in range(i+1))` です。重みは各接尾辞の開始位置に対応し、最小値が変わっても変化しません。

```python
SuffixMinSum()
```

**空間計算量** — n 回追加した時点で O(n)。

**使用例**

```python
from cplib.sequence import SuffixMinSum

sums = SuffixMinSum()
[sums.push(x) for x in [3, 1, 4]]  # => [3, 2, 6]
```

### `SuffixMinSum` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`push`](#suffixminsumpush) | x を末尾に追加し、接尾辞の最小値の更新後の重み付き和を返します。 | 償却 O(1) 時間 |

### `SuffixMinSum.push`

[SuffixMinSum のメソッド](#suffixminsum-メソッド) · [ソース](../stack.py#L377)

```python
push(x: int, weight: int = 1) -> int
```

x を末尾に追加し、接尾辞の最小値の更新後の重み付き和を返します。

**時間計算量** — 償却 O(1) 時間

**使用例**

```python
from cplib.sequence import SuffixMinSum

sums = SuffixMinSum()
sums.push(3, weight=2)  # => 6
sums.push(1, weight=5)  # 2 * min(3, 1) + 5 * 1  => 7
```

## `SuffixMaxSum`

[メソッド](#suffixmaxsum-メソッド) · [ソース](../stack.py#L400)

空でないすべての接尾辞の最大値の重み付き和を維持します。

x[i] を重み w[i] で追加した後の和は sum(w[j] * max(x[j:i+1]) for j in range(i+1)) です。

```python
SuffixMaxSum()
```

**空間計算量** — n 回追加した時点で O(n)。

**使用例**

```python
from cplib.sequence import SuffixMaxSum

sums = SuffixMaxSum()
[sums.push(x) for x in [3, 1, 4]]  # => [3, 4, 12]
```

### `SuffixMaxSum` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`push`](#suffixmaxsumpush) | x を末尾に追加し、接尾辞の最大値の更新後の重み付き和を返します。 | 償却 O(1) 時間 |

### `SuffixMaxSum.push`

[SuffixMaxSum のメソッド](#suffixmaxsum-メソッド) · [ソース](../stack.py#L418)

```python
push(x: int, weight: int = 1) -> int
```

x を末尾に追加し、接尾辞の最大値の更新後の重み付き和を返します。

**時間計算量** — 償却 O(1) 時間

**使用例**

```python
from cplib.sequence import SuffixMaxSum

sums = SuffixMaxSum()
sums.push(3, weight=2)  # => 6
sums.push(1, weight=5)  # 2 * max(3, 1) + 5 * 1  => 11
```
