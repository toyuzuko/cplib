<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.knapsack

[English](knapsack.md)

[パッケージガイド](../README.ja.md) · [ソース](../knapsack.py)

[`SubsetSumResult`](#subsetsumresult) · [`subset_sum_meet_in_the_middle`](#subset_sum_meet_in_the_middle) · [`maximum_subset_sum_at_most_meet_in_the_middle`](#maximum_subset_sum_at_most_meet_in_the_middle) · [`KnapsackItem`](#knapsackitem) · [`KnapsackResult`](#knapsackresult) · [`bounded_knapsack_small_values`](#bounded_knapsack_small_values) · [`knapsack`](#knapsack) · [`fractional_knapsack`](#fractional_knapsack) · [`subset_sum_bitset`](#subset_sum_bitset)

## `SubsetSumResult`

[ソース](../knapsack.py#L13)

半分全列挙で部分和問題を解いた結果。

```python
SubsetSumResult(total: int, indices: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `total` | 選択された値の合計。 |
| `indices` | 選んだ値の添字を昇順に並べた列。 |

**空間計算量** — O(k)、ここで ``k`` は選択された値の数を表します。

**使用例**

```python
from cplib.optimization import subset_sum_meet_in_the_middle

values = [2, 4, 7]
result = subset_sum_meet_in_the_middle(values, 9)
[values[i] for i in result.indices]  # => [2, 7]
```

## `subset_sum_meet_in_the_middle`

[ソース](../knapsack.py#L47)

和がちょうど ``target`` となる部分集合を 1 つ求めます。

```python
subset_sum_meet_in_the_middle(values: Sequence[int], target: int) -> SubsetSumResult | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | 入力値。負の値も許容されます。 |
| `target` | `int` | 目標とする和。 |

**戻り値**

和が ``target`` となる部分集合を 1 つ表す ``SubsetSumResult``。存在しなければ ``None``。

**時間計算量** — O(n 2^(n/2))

**空間計算量** — O(2^(n/2))

**使用例**

```python
from cplib.optimization import subset_sum_meet_in_the_middle

subset_sum_meet_in_the_middle([8, -3, 2], target=5)  # => SubsetSumResult(total=5, indices=[0, 1])
subset_sum_meet_in_the_middle([2, 4], target=3) is None  # => True
```

## `maximum_subset_sum_at_most_meet_in_the_middle`

[ソース](../knapsack.py#L86)

和が ``limit`` 以下の部分集合のうち、和が最大のものを求めます。

```python
maximum_subset_sum_at_most_meet_in_the_middle(
    values: Sequence[int],
    limit: int,
) -> SubsetSumResult | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | 入力値。負の値も許容されます。 |
| `limit` | `int` | 選んだ値の和の上限。 |

**戻り値**

最適な部分集合を 1 つ表す ``SubsetSumResult``。どの部分集合の和も ``limit`` を超える場合は ``None``。

**時間計算量** — O(n 2^(n/2))

**空間計算量** — O(2^(n/2))

**使用例**

```python
from cplib.optimization import maximum_subset_sum_at_most_meet_in_the_middle

maximum_subset_sum_at_most_meet_in_the_middle([3, 5, 9], limit=11)  # => SubsetSumResult(total=9, indices=[2])
```

## `KnapsackItem`

[ソース](../knapsack.py#L129)

ナップサック問題の各形式に共通する品物の情報。

```python
KnapsackItem(weight: int, value: int, count: int = 1)
```

<details><summary>問題の解答例 (6)</summary>

- [AOJ · DPL_1_B](../../../test/aoj/DPL_1_B.test.py)
- [AOJ · DPL_1_C](../../../test/aoj/DPL_1_C.test.py)
- [AOJ · DPL_1_F](../../../test/aoj/DPL_1_F.test.py)
- [AOJ · DPL_1_G](../../../test/aoj/DPL_1_G.test.py)
- [AOJ · DPL_1_H](../../../test/aoj/DPL_1_H.test.py)
- [AOJ · DPL_1_I](../../../test/aoj/DPL_1_I.test.py)

</details>

| 属性 | 説明 |
| --- | --- |
| `weight` | 品物の重さ（0 以上）。 |
| `value` | 品物の価値。 |
| `count` | 品物を選べる個数。0/1 ナップサックでは ``1``、個数制限付きでは整数（``>= 0``）、個数制限なしでは ``-1`` を指定します。 |

**空間計算量** — ``O(1)``

**使用例**

```python
from cplib.optimization import KnapsackItem, knapsack

item = KnapsackItem(weight=2, value=3, count=-1)
knapsack([item], capacity=7)  # => 9
```

## `KnapsackResult`

[ソース](../knapsack.py#L154)

選んだ品物の個数も復元するナップサック問題の結果。

```python
KnapsackResult(value: int, chosen: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `value` | 達成可能な価値の合計の最大値。 |
| `chosen` | 元の各品物を選んだ個数。 |

**空間計算量** — ``O(n)`` となります。ここで ``n`` は元の品物数を表します。

**使用例**

```python
from cplib.optimization import KnapsackItem, knapsack

items = [KnapsackItem(2, 5, count=2), KnapsackItem(3, 6)]
result = knapsack(items, capacity=4, restore=True)
result.value, result.chosen  # => (10, [2, 0])
```

## `bounded_knapsack_small_values`

[ソース](../knapsack.py#L175) · [AOJ · DPL_1_I](../../../test/aoj/DPL_1_I.test.py)

各品物の価値が小さい場合に、個数制限付きナップサック問題の最適値を返します。

各品物の重さや個数は非常に大きくても、1 個あたりの価値は小さい場合を想定しています。単位重量あたりの価値が高い順に品物を選んで貪欲解を求め、貪欲解との価値の差を状態とする DP でその周辺の限られた範囲を探索します。

```python
bounded_knapsack_small_values(
    items: Sequence[KnapsackItem],
    capacity: int,
    *,
    window: int | None = None,
) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `items` | `Sequence[KnapsackItem]` | 個数制限付きの品物。各 ``count`` は 0 以上。 |
| `capacity` | `int` | 重さの合計の上限（0 以上）。 |
| `window` | `int \| None` | 貪欲解との価値の差の絶対値に設ける上限。省略時は、重さと価値がともに正で 1 個なら容量内に収まる品物について ``4 * sum(item.value)`` を使います。これより小さい値を指定すると、探索範囲から最適解が外れることがあります。 |

**戻り値**

既定の探索範囲では、達成可能な価値の合計の最大値。範囲を指定した場合は、その範囲内で見つかった最良の値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``capacity``、品物の重さ、個数、``window`` のいずれかが負の場合。 |

**時間計算量**

残した品物について、``n`` を ``len(items)`` とすると O(n log n + n * (window + 1) + sum(item.value))。整数演算は O(1) とします。

**空間計算量** — O(n + window)

**使用例**

```python
from cplib.optimization import KnapsackItem, bounded_knapsack_small_values

items = [KnapsackItem(3, 4, count=2), KnapsackItem(4, 5, count=2)]
bounded_knapsack_small_values(items, capacity=8)  # => 10
```

## `knapsack`

[ソース](../knapsack.py#L508)

重さの合計が上限以下となる範囲で、価値の合計の最大値を返します。

複数の形式のナップサック問題を同じ関数で解けます。各品物の個数は ``count`` に応じて、0 個または 1 個、上限付き、上限なしのいずれかです。

追加の制約がない場合は、等価な 0/1 ナップサック問題に変換し、以下のいずれかの手法で解きます。

- 品物数が少ない場合は半分全列挙
- 容量の方が小さい場合は重さを添字とする DP
- 価値の合計の方が小さい場合は価値を添字とする DP

```python
knapsack(
    items: Sequence[KnapsackItem],
    capacity: int,
    *,
    restore: bool = False,
    mitm_threshold: int = 40,
    limits: Sequence[int] | None = None,
    groups: Sequence[Hashable] | None = None,
    max_groups: int | None = None,
) -> int | KnapsackResult
```

<details><summary>問題の解答例 (5)</summary>

- [AOJ · DPL_1_B](../../../test/aoj/DPL_1_B.test.py)
- [AOJ · DPL_1_C](../../../test/aoj/DPL_1_C.test.py)
- [AOJ · DPL_1_F](../../../test/aoj/DPL_1_F.test.py)
- [AOJ · DPL_1_G](../../../test/aoj/DPL_1_G.test.py)
- [AOJ · DPL_1_H](../../../test/aoj/DPL_1_H.test.py)

</details>

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `items` | `Sequence[KnapsackItem]` | ``(weight, value, count)`` で表される品物。 |
| `capacity` | `int` | 重さの合計の上限（0 以上）。 |
| `restore` | `bool` | 元の各品物を選んだ個数も返すかどうか。 |
| `mitm_threshold` | `int` | 展開後の 0/1 ナップサック問題の品物数がこのしきい値以下なら、半分全列挙を使います。 |
| `limits` | `Sequence[int] \| None` | 品物を入力順に処理するとき、各品物を選ぶ直前に許される総重量の上限です。全品物で count=1 の場合に使えます。 |
| `groups` | `Sequence[Hashable] \| None` | 各品物のグループ名です。全品物で count=1 の場合に max_groups と一緒に指定します。limits とは併用できません。 |
| `max_groups` | `int \| None` | 選べるグループの種類数の上限です。0 以上の整数を指定します。 |

**戻り値**

達成可能な価値の合計の最大値。 ``restore=True`` の場合は ``KnapsackResult(value, chosen)`` を返し、``chosen[i]`` は ``items[i]`` を選んだ個数です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``capacity`` または ``mitm_threshold`` が負の場合、品物の重さまたは個数が不正な場合、あるいは重さ 0 で価値が正の品物を無制限に選べて最適値が非有界となる場合。追加制約の指定が不正な場合や、制約付きで選択可能な個数が 1 以外の品物を渡した場合も該当します。 |

**時間計算量**

展開後の 0/1 品物数を ``m`` とすると、半分全列挙は ``O(m 2^(m/2))``、DP は ``O(m * min(capacity, total_value))`` です。選択直前の重量制限または有効なグループ数制限がある場合は O(n W G) です。W は容量に 1 を足した値、G は max_groups に 1 を足した値です。重量制限だけなら G = 1 です。復元時には n ビットの整数演算のコストも加わります。

**空間計算量**

半分全列挙は ``O(2^ceil(m/2) + n)``。最適値だけを求める DP は ``O(m + n + min(capacity, total_value))``。解を復元する DP は ``O(m + n + m * min(capacity, total_value))``。ここで ``n = len(items)`` です。選択直前の重量制限または有効なグループ数制限がある場合は O(n + W G) です。復元時は各状態につき n ビットの集合も保存します。

**使用例**

```python
from cplib.optimization import KnapsackItem, knapsack

items = [
    KnapsackItem(weight=2, value=3, count=3),   # At most three.
    KnapsackItem(weight=3, value=4, count=-1),  # Unlimited.
]
knapsack(items, capacity=10)  # => 14
knapsack(items, capacity=10, restore=True)  # => KnapsackResult(value=14, chosen=[2, 2])
items = [KnapsackItem(1, v) for v in (2, 3, 4)]
knapsack(items, 3, groups='aab', max_groups=1)  # => 5
knapsack(items, 3, limits=[0, 0, 1], restore=True)  # => KnapsackResult(value=7, chosen=[0, 1, 1])
```

## `fractional_knapsack`

[ソース](../knapsack.py#L664) · [AOJ · ALDS1_15_B](../../../test/aoj/ALDS1_15_B.test.py)

品物を分割して選べる場合に、価値の合計の最大値を返します。

```python
fractional_knapsack(items: Sequence[tuple[int, int]], capacity: int) -> float
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `items` | `Sequence[tuple[int, int]]` | 各品物の ``(value, weight)`` の組。価値が 0 以下の品物は選ぶ必要がありません。すべての品物の重さは正である必要があります。 |
| `capacity` | `int` | 重さの合計の上限。 |

**戻り値** — 達成可能な価値の最大値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``capacity`` が負の場合、または正の重さを持たない品物がある場合。 |

**時間計算量** — O(n log n)、ここで ``n = len(items)``。

**空間計算量** — O(n)

**使用例**

```python
from cplib.optimization import fractional_knapsack

fractional_knapsack([(10, 2), (12, 4)], capacity=3)  # 10 + 12/4  => 13.0
```

## `subset_sum_bitset`

[ソース](../knapsack.py#L716)

``limit`` 以下の実現可能な部分和を Python の整数の各ビットで表します。

```python
subset_sum_bitset(values: Sequence[int], limit: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | 非負整数の列。各要素は 1 回ずつ使用できます。 |
| `limit` | `int` | 表現する和の上限（非負、上限を含む）。 |

**戻り値**

部分和 ``s`` が実現可能な場合に限りビット ``s`` が立つ整数。空集合を表すビット 0 は常に立ちます。添字の復元や負数の入力には半分全列挙を使います。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``limit`` または入力値が負の場合。 |

**使用例**

```python
from cplib.optimization import subset_sum_bitset

bits = subset_sum_bitset([2, 3, 3], 6)
[s for s in range(7) if (bits >> s) & 1]  # => [0, 2, 3, 5, 6]
```

**時間計算量**

``L = min(limit, sum(values))``、整数の 1 桁のビット幅を ``w`` として O(n ceil((L + 1) / w)) 回のワード演算。

**空間計算量** — 入力を除いて O(ceil((L + 1) / w)) ワード。
