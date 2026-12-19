<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.permutation

[English](permutation.md)

[パッケージガイド](../README.ja.md) · [ソース](../permutation.py)

[`next_permutation`](#next_permutation) · [`prev_permutation`](#prev_permutation) · [`count_inversions`](#count_inversions) · [`is_permutation`](#is_permutation) · [`inverse_permutation`](#inverse_permutation) · [`compose_permutations`](#compose_permutations) · [`permutation_cycles`](#permutation_cycles) · [`permutation_power`](#permutation_power) · [`permutation_rank`](#permutation_rank) · [`permutation_unrank`](#permutation_unrank)

## `next_permutation`

[ソース](../permutation.py#L10) · [AOJ · ITP2_5_C](../../../test/aoj/ITP2_5_C.test.py) · [AOJ · ITP2_5_D](../../../test/aoj/ITP2_5_D.test.py)

辞書順で次の順列を求めます。

この関数は元の配列をその場で変更します。

```python
next_permutation(perm: list[int]) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `perm` | `list[int]` | 次の順列を求める対象の列。 |

**戻り値**

列を辞書順で次の順列に更新できた場合は True、すでに辞書順で最後の順列だった場合は False。

**注意点**

アルゴリズム:
1. perm[i-1] < perm[i] を満たす最大の i を見つける
2. perm[j] > perm[i-1] を満たす最大の j を見つける
3. perm[i-1] と perm[j] を入れ替える
4. perm[i:] を逆順にする

**使用例**

```python
from cplib.sequence import next_permutation

a = [1, 2, 3]
next_permutation(a)  # => True
a  # => [1, 3, 2]
next_permutation(a)  # => True
a  # => [2, 1, 3]
```

**時間計算量** — O(n)

**空間計算量** — O(1)

**計算量の記号** — ``n = len(perm)``.

## `prev_permutation`

[ソース](../permutation.py#L70) · [AOJ · ITP2_5_C](../../../test/aoj/ITP2_5_C.test.py)

辞書順で直前の順列を求めます。

この関数は元の配列をその場で変更します。

```python
prev_permutation(perm: list[int]) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `perm` | `list[int]` | 直前の順列を求める対象の列。 |

**戻り値**

列を辞書順で直前の順列に更新できた場合は True、すでに辞書順で最初の順列だった場合は False。

**注意点**

アルゴリズム:
1. perm[i-1] > perm[i] となる最大の i を見つける
2. perm[j] < perm[i-1] を満たす最大の j を見つける
3. perm[i-1] と perm[j] を入れ替える
4. perm[i:] を逆順にする

**使用例**

```python
from cplib.sequence import prev_permutation

a = [2, 1, 3]
prev_permutation(a)  # => True
a  # => [1, 3, 2]
prev_permutation(a)  # => True
a  # => [1, 2, 3]
```

**時間計算量** — O(n)

**空間計算量** — O(1)

**計算量の記号** — ``n = len(perm)``.

## `count_inversions`

[ソース](../permutation.py#L130) · [AOJ · ALDS1_5_D](../../../test/aoj/ALDS1_5_D.test.py)

列の転倒数を求めます。

```python
count_inversions(arr: Sequence[KeyT]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[KeyT]` | 入力列。要素は相互に比較可能である必要があります。 |

**戻り値** — ``i < j`` かつ ``arr[i] > arr[j]`` を満たすペア ``(i, j)`` の数。

**時間計算量** — O(n log n)、ここで ``n = len(arr)``。

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import count_inversions

count_inversions([3, 1, 1])  # Equal elements do not form an inversion.  => 2
```

## `is_permutation`

[ソース](../permutation.py#L166)

p が range(len(p)) の各整数をちょうど 1 回ずつ含むかどうかを判定します。

```python
is_permutation(p: Sequence[int]) -> bool
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import is_permutation

is_permutation([2, 0, 1])  # => True
is_permutation([1, 2, 3])  # => False
```

## `inverse_permutation`

[ソース](../permutation.py#L189)

result[p[i]] == i を満たす逆置換を返します。

p が range(len(p)) の順列でない場合、ValueError が発生します。

```python
inverse_permutation(p: Sequence[int]) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import inverse_permutation

inverse_permutation([2, 0, 1])  # => [1, 2, 0]
```

## `compose_permutations`

[ソース](../permutation.py#L212)

q を適用してから p を適用する合成置換を返します。result[i] は p[q[i]] です。

2 つの入力が同じ長さの 0 始まりの順列でない場合は ValueError が発生します。

```python
compose_permutations(p: Sequence[int], q: Sequence[int]) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import compose_permutations

compose_permutations([1, 0, 2], [0, 2, 1])  # => [1, 2, 0]
```

## `permutation_cycles`

[ソース](../permutation.py#L234)

置換を固定点も含めて巡回置換に分解します。

各巡回置換はその中で最小の添字から始め、i -> p[i] の順にたどります。巡回置換どうしは先頭の添字の昇順に並べます。入力が 0 始まりの順列でない場合は ValueError が発生します。

```python
permutation_cycles(p: Sequence[int]) -> list[list[int]]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import permutation_cycles

permutation_cycles([2, 1, 3, 0])  # => [[0, 2, 3], [1]]
```

## `permutation_power`

[ソース](../permutation.py#L268)

合成を演算としたときの置換の k 乗を返します。

指数が 0 なら恒等置換を返し、負なら逆置換を使います。p が range(len(p)) の順列でない場合は ValueError が発生します。

```python
permutation_power(p: Sequence[int], k: int) -> list[int]
```

**時間計算量** — 定数時間で剰余を計算できる場合、O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import permutation_power

permutation_power([1, 2, 0], -1)  # => [2, 0, 1]
permutation_power([1, 2, 0], 3)  # => [0, 1, 2]
```

## `permutation_rank`

[ソース](../permutation.py#L295)

`range(n)` の順列が辞書順で何番目かを 0 始まりで返します。

無効な順列が与えられた場合、ValueError を発生させます。

```python
permutation_rank(p: Sequence[int]) -> int
```

**時間計算量** — 多倍長整数の演算コストを除いて O(n log n)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import permutation_rank

permutation_rank([2, 0, 1])  # => 4
```

## `permutation_unrank`

[ソース](../permutation.py#L322)

range(n) の順列のうち、指定した辞書順の順位（0 始まり）に対応するものを返します。

`n` が負の場合、または順位が `[0, n!)` の範囲外の場合は `ValueError` が発生します。

```python
permutation_unrank(n: int, rank: int) -> list[int]
```

**時間計算量** — 多倍長整数の演算コストを除いて O(n log n)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.sequence import permutation_unrank

permutation_unrank(3, 4)  # => [2, 0, 1]
```
