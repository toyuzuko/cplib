<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.algorithm.dp

[English](dp.md)

[パッケージガイド](../README.ja.md) · [ソース](../dp.py)

[`fibonacci_number`](#fibonacci_number) · [`minimum_coin_count`](#minimum_coin_count) · [`matrix_chain_multiplication_cost`](#matrix_chain_multiplication_cost) · [`optimal_binary_search_tree_cost`](#optimal_binary_search_tree_cost)

## `fibonacci_number`

[ソース](../dp.py#L8) · [AOJ · ALDS1_10_A](../../../test/aoj/ALDS1_10_A.test.py)

フィボナッチ型数列の第 n 項を返します。

初期値を ``F(0) = f0``、``F(1) = f1`` とし、以降の項を ``F(n + 2) = F(n + 1) + F(n)`` で定めます。

```python
fibonacci_number(n: int, f0: int = 0, f1: int = 1) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 項の添字。 |
| `f0` | `int` | 初期値 ``F(0)``。 |
| `f1` | `int` | 初期値 ``F(1)``。 |

**戻り値** — 値 ``F(n)``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が負の場合。 |

**時間計算量**

O(log(n + 1)) 回の算術演算。ただし、大きな項を扱う場合の整数演算は一定時間ではありません。

**空間計算量** — O(1) 個の整数を保持します。各整数のビット長は考慮しません。

**使用例**

```python
from cplib.algorithm import fibonacci_number

fibonacci_number(10)  # => 55
fibonacci_number(5, f0=2, f1=1)  # Lucas numbers  => 11
```

## `minimum_coin_count`

[ソース](../dp.py#L53) · [AOJ · DPL_1_A](../../../test/aoj/DPL_1_A.test.py)

各種類の硬貨を何枚でも使えるとき、金額 ``amount`` を作るのに必要な最小枚数を返します。

```python
minimum_coin_count(coins: Sequence[int], amount: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coins` | `Sequence[int]` | 使える硬貨の額面。各額面は正で、枚数に制限はありません。 |
| `amount` | `int` | 目標総額。 |

**戻り値** — 必要な硬貨の最小枚数。``amount`` を作れない場合は ``-1``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``amount`` が負の値であるか、硬貨の値が正でない場合。 |

**時間計算量** — ``n`` を ``len(coins)`` として O(amount * n)。

**空間計算量** — O(amount)

**使用例**

```python
from cplib.algorithm import minimum_coin_count

minimum_coin_count([1, 3, 4], 6)  # 3 + 3  => 2
minimum_coin_count([3, 4], 5)  # => -1
```

## `matrix_chain_multiplication_cost`

[ソース](../dp.py#L95) · [AOJ · ALDS1_10_B](../../../test/aoj/ALDS1_10_B.test.py)

連鎖行列積に必要なスカラー乗算の最小回数を返します。

```python
matrix_chain_multiplication_cost(dimensions: Sequence[tuple[int, int]]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `dimensions` | `Sequence[tuple[int, int]]` | 掛ける順に並べた各行列のサイズ (rows, columns)。隣り合う行列では、左の列数と右の行数が一致する必要があります。 |

**戻り値** — 最小スカラー乗算回数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行数または列数が正でない行列がある場合や、隣り合う行列で左の列数と右の行数が一致しない場合。 |

**時間計算量** — O(n^3)、ここで ``n = len(dimensions)``。

**空間計算量** — O(n^2)

**使用例**

```python
from cplib.algorithm import matrix_chain_multiplication_cost

matrix_chain_multiplication_cost([(10, 30), (30, 5), (5, 60)])  # => 4500
```

## `optimal_binary_search_tree_cost`

[ソース](../dp.py#L147) · [AOJ · ALDS1_10_D](../../../test/aoj/ALDS1_10_D.test.py)

最適な二分探索木における最小期待検索コストを返します。

```python
optimal_binary_search_tree_cost(p: Sequence[float], q: Sequence[float]) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `p` | `Sequence[float]` | ソート済みの各キーを見つける探索が発生する確率。 |
| `q` | `Sequence[float]` | キーとキーの間や両端の外側に対応する、探索が失敗する確率の列。長さは ``len(p) + 1`` でなければなりません。 |

**戻り値** — 最小期待検索コスト。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``len(q) != len(p) + 1`` の場合。 |

**時間計算量** — O(n^2)、ここで ``n = len(p)``。

**空間計算量** — O(n^2)

**使用例**

```python
from cplib.algorithm import optimal_binary_search_tree_cost

optimal_binary_search_tree_cost([0.5], [0.25, 0.25])  # => 1.5
```
