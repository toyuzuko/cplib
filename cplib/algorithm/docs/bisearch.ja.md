<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.algorithm.bisearch

[English](bisearch.md)

[パッケージガイド](../README.ja.md) · [ソース](../bisearch.py)

[`binary_search`](#binary_search) · [`float_binary_search`](#float_binary_search) · [`bisect_left`](#bisect_left) · [`bisect_right`](#bisect_right) · [`ParallelBinarySearch`](#parallelbinarysearch)

## `binary_search`

[ソース](../bisearch.py#L28) · [AOJ · ALDS1_4_D](../../../test/aoj/ALDS1_4_D.test.py)

整数上の単調な判定関数が真偽を変える境界を求めます。

```python
binary_search(ng: int, ok: int, check: Callable[[int], bool]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ng` | `int` | 判定結果が偽と分かっている端点。 |
| `ok` | `int` | 判定結果が真と分かっている端点。 |
| `check` | `Callable[[int], bool]` | 単調な判定関数。``check(ok)`` は真、``check(ng)`` は偽である必要があります。 |

**戻り値**

条件を満たす値のうち ``ng`` に最も近いもの。単調増加の判定関数なら条件を満たす最小の添字です。単調減少の場合は ``ng > ok`` とします。

**時間計算量** — 判定関数を ``O(log(abs(ok - ng)))`` 回評価します。

**空間計算量** — ``O(1)``

**使用例**

```python
from cplib.algorithm import binary_search

is_valid = lambda x: x >= 10
# The smallest index where `is_valid` is true is 10.
binary_search(0, 20, is_valid)  # => 10
```

## `float_binary_search`

[ソース](../bisearch.py#L62)

実数上の単調な判定関数が真偽を変える境界の近似値を求めます。

```python
float_binary_search(
    ng: float,
    ok: float,
    check: Callable[[float], bool],
    iterations: int = 80,
) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ng` | `float` | 判定結果が偽と分かっている有限の境界値。 |
| `ok` | `float` | 判定結果が真と分かっている有限の境界値。 |
| `check` | `Callable[[float], bool]` | 単調判定関数。 |
| `iterations` | `int` | 二分探索の最大実行ステップ数（非負値） |

**戻り値**

最大 ``iterations`` 回の二分探索で得た、条件を満たす側の境界の近似値。丸めによって中点が端点と一致すると、その時点で終了します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 端点が有限でない場合、または ``iterations`` が負の場合。 |

**時間計算量** — 判定関数の評価回数は ``O(iterations)`` です。

**空間計算量** — ``O(1)``

**使用例**

```python
from cplib.algorithm import float_binary_search

is_valid = lambda x: x >= 10.5
float_binary_search(0.0, 20.0, is_valid)  # => 10.5
```

## `bisect_left`

[ソース](../bisearch.py#L104) · [AOJ · ALDS1_4_B](../../../test/aoj/ALDS1_4_B.test.py) · [AOJ · ITP2_6_A](../../../test/aoj/ITP2_6_A.test.py) · [AOJ · ITP2_6_C](../../../test/aoj/ITP2_6_C.test.py) · [AOJ · ITP2_6_D](../../../test/aoj/ITP2_6_D.test.py)

``arr[i] >= x`` を満たす最初の添字 ``i`` を返します。

```python
bisect_left(arr: Sequence[KeyT], x: KeyT) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[KeyT]` | ソート済みの列。 |
| `x` | `KeyT` | 目標値。 |

**戻り値** — 等しい要素の前の挿入位置。

**時間計算量** — ``O(log n)``

**空間計算量** — ``O(1)``

**使用例**

```python
from cplib.algorithm import bisect_left

arr = [1, 3, 3, 5, 7]
bisect_left(arr, 3)  # => 1
```

## `bisect_right`

[ソース](../bisearch.py#L136) · [AOJ · ITP2_6_D](../../../test/aoj/ITP2_6_D.test.py)

``arr[i] > x`` を満たす最初の添字 ``i`` を返します。

```python
bisect_right(arr: Sequence[KeyT], x: KeyT) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `Sequence[KeyT]` | ソート済みの列。 |
| `x` | `KeyT` | 目標値。 |

**戻り値** — 等しい要素の後の挿入位置。

**時間計算量** — ``O(log n)``

**空間計算量** — ``O(1)``

**使用例**

```python
from cplib.algorithm import bisect_right

arr = [1, 3, 3, 5, 7]
bisect_right(arr, 3)  # => 3
```

## `ParallelBinarySearch`

[メソッド](#parallelbinarysearch-メソッド) · [ソース](../bisearch.py#L168)

同じ更新列に対して、各クエリの条件を初めて満たす更新回数をまとめて求めます。

更新列の先頭から何回更新を適用したかを基準に、オフラインで二分探索を行います。

- 更新回数が ``0`` のときは、まだ何も更新していません。
- 更新回数が ``k`` のときは、``reset()`` の後に ``apply(0)`` から ``apply(k - 1)`` までを実行した状態です。
- クエリ ``i`` の答えは、``check(i)`` が真になる最小の更新回数です。
- 更新回数が ``0..steps`` の範囲で一度も条件を満たさなければ、答えは ``steps + 1`` です。

クエリを ``(ng, ok)`` の組で保存します。真となる最初の位置を探すときは、次の規約に従います。

- ``ng`` は条件を満たさないことが分かっている側の境界です。
- ``ok`` は条件を満たすことが分かっている側の境界です。そのような位置がまだ見つかっていない場合は、番兵 ``steps + 1`` を使います。

```python
ParallelBinarySearch(steps: int)
```

並列二分探索のスケジューラを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `steps` | `int` | 更新列に含まれる操作の総数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``steps`` が負の場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `steps` | 探索対象の更新列の長さ。 |
| `_queries` | 保存された ``(ng, ok)`` 境界ペア。 |

**空間計算量** — ``O(q)``

**使用例**

累積和が各しきい値以上になるまでに必要な要素数を求めます。

``values`` の要素を左から順に足し、各目標値について、累積和がその値以上になる最小の要素数を求めます。

```python
from cplib.algorithm import ParallelBinarySearch

values = [3, 1, 4, 1, 5]
targets = [0, 4, 8, 20]
pbs = ParallelBinarySearch(len(values))
for _ in targets:
    _ = pbs.add_query()
state = {'total': 0}
def reset() -> None:
    state['total'] = 0
def apply(i: int) -> None:
    state['total'] += values[i]
def check(i: int) -> bool:
    return state['total'] >= targets[i]
pbs.run(reset, apply, check)  # => [0, 2, 3, 6]
```

### `ParallelBinarySearch` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`queries`](#parallelbinarysearchqueries) | 保存された ``(ng, ok)`` 境界ペアの浅いコピーを返します。 | ``O(q)`` |
| [`add_query`](#parallelbinarysearchadd_query) | 条件を初めて満たす更新回数を求めるクエリを 1 件登録します。 | 償却 O(1)。 |
| [`run`](#parallelbinarysearchrun) | 登録されたすべてのクエリを並列二分探索で解きます。 | 登録クエリ数を ``q`` とすると、``apply`` と ``check`` の呼び出し回数は ``O((steps + q) log(steps + 2))`` です。空でないバケットのソートに最悪 ``O(q log(q + 1) log(steps + 2))`` の時間が加わります。 |
| [`__len__`](#parallelbinarysearch__len__) | 保存されたクエリの数を返します。 | — |

### `ParallelBinarySearch.queries`

[ParallelBinarySearch のメソッド](#parallelbinarysearch-メソッド) · [ソース](../bisearch.py#L243)

```python
queries: list[_QueryRange]
```

保存された ``(ng, ok)`` 境界ペアの浅いコピーを返します。

**戻り値** — 保存されたクエリの境界。

**時間計算量** — ``O(q)``

### `ParallelBinarySearch.add_query`

[ParallelBinarySearch のメソッド](#parallelbinarysearch-メソッド) · [ソース](../bisearch.py#L255)

```python
add_query(ng: int = -1, ok: int | None = None) -> int
```

条件を初めて満たす更新回数を求めるクエリを 1 件登録します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ng` | `int` | 条件を満たさない側の境界値。 |
| `ok` | `int \| None` | 条件を満たす側の境界値。番兵 ``steps + 1`` を使う場合は ``None`` を指定します。 |

**戻り値** — 挿入されたクエリに割り当てられた添字。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 境界が ``-1 <= ng < ok <= steps + 1`` を満たさない場合。 |

**時間計算量** — 償却 O(1)。

### `ParallelBinarySearch.run`

[ParallelBinarySearch のメソッド](#parallelbinarysearch-メソッド) · [ソース](../bisearch.py#L279)

```python
run(
    reset: Callable[[], None],
    apply: Callable[[int], None],
    check: Callable[[int], bool],
) -> list[int]
```

登録されたすべてのクエリを並列二分探索で解きます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `reset` | `Callable[[], None]` | データ構造を更新回数 ``0`` の初期状態に戻します。 |
| `apply` | `Callable[[int], None]` | 更新 `i` を適用し、更新回数を 1 増やします。 |
| `check` | `Callable[[int], bool]` | 現在の状態でクエリ ``i`` の条件を満たすかどうかを判定します。 |

**戻り値**

各クエリの条件を初めて満たす更新回数。一度も条件を満たさない場合は `steps + 1`。

**時間計算量**

登録クエリ数を ``q`` とすると、``apply`` と ``check`` の呼び出し回数は ``O((steps + q) log(steps + 2))`` です。空でないバケットのソートに最悪 ``O(q log(q + 1) log(steps + 2))`` の時間が加わります。

**空間計算量** — ``O(q)``

### `ParallelBinarySearch.__len__`

[ParallelBinarySearch のメソッド](#parallelbinarysearch-メソッド) · [ソース](../bisearch.py#L238)

```python
__len__() -> int
```

保存されたクエリの数を返します。
