<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.difference_constraints

[English](difference_constraints.md)

[パッケージガイド](../README.ja.md) · [ソース](../difference_constraints.py)

[`DifferenceConstraints`](#differenceconstraints)

## `DifferenceConstraints`

[メソッド](#differenceconstraints-メソッド) · [ソース](../difference_constraints.py#L7)

符号の制限がない整数変数に対する差分制約 x[i] - x[j] <= bound を表します。

solve() は実行可能な割り当てを返します。存在しなければ None を返します。upper_bounds(source) は各 i について、すべての実行可能な割り当ての中で x[i] - x[source] を最大化します。

```python
DifferenceConstraints(n: int)
```

**空間計算量** — 変数が n 個、不等式が m 個のとき O(n + m)。

**使用例**

```python
from cplib.optimization import DifferenceConstraints

model = DifferenceConstraints(3)
model.add_leq(1, 0, -2)
model.add_eq(2, 1, 5)
model.upper_bounds(0)  # => [0, -2, 3]
model.add_geq(1, 0, 0)  # Contradicts the first inequality.
model.solve() is None  # => True
```

### `DifferenceConstraints` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_leq`](#differenceconstraintsadd_leq) | 制約 x[i] - x[j] <= bound を課します。 | — |
| [`add_geq`](#differenceconstraintsadd_geq) | 制約 x[i] - x[j] >= bound を課します。 | — |
| [`add_eq`](#differenceconstraintsadd_eq) | 制約 x[i] - x[j] == bound を課します。 | — |
| [`solve`](#differenceconstraintssolve) | すべての x[i] <= 0 を満たす実行可能な割り当てのうち最大のものを返します。存在しなければ None を返します。 | 最悪時 O(n + n*m)。すべての辺の重みが非負なら O(n + m)。 |
| [`upper_bounds`](#differenceconstraintsupper_bounds) | x[i] - x[source] の最小上界を返します。 | 1 回の solve() 呼び出し後、Dijkstra 法では O((n + m) log(m + 2)) の計算量となります。 |

### `DifferenceConstraints.add_leq`

[DifferenceConstraints のメソッド](#differenceconstraints-メソッド) · [ソース](../difference_constraints.py#L34)

```python
add_leq(i: int, j: int, bound: int) -> None
```

制約 x[i] - x[j] <= bound を課します。

### `DifferenceConstraints.add_geq`

[DifferenceConstraints のメソッド](#differenceconstraints-メソッド) · [ソース](../difference_constraints.py#L41)

```python
add_geq(i: int, j: int, bound: int) -> None
```

制約 x[i] - x[j] >= bound を課します。

### `DifferenceConstraints.add_eq`

[DifferenceConstraints のメソッド](#differenceconstraints-メソッド) · [ソース](../difference_constraints.py#L45)

```python
add_eq(i: int, j: int, bound: int) -> None
```

制約 x[i] - x[j] == bound を課します。

### `DifferenceConstraints.solve`

[DifferenceConstraints のメソッド](#differenceconstraints-メソッド) · [ソース](../difference_constraints.py#L51)

```python
solve() -> list[int] | None
```

すべての x[i] <= 0 を満たす実行可能な割り当てのうち最大のものを返します。存在しなければ None を返します。

すべての変数を 0 で初期化します。これは仮想の始点から各頂点に重み 0 の辺を張り、Bellman-Ford 法を実行するのと同じです。n 回目の走査で更新があれば負閉路が存在します。

**時間計算量** — 最悪時 O(n + n*m)。すべての辺の重みが非負なら O(n + m)。

### `DifferenceConstraints.upper_bounds`

[DifferenceConstraints のメソッド](#differenceconstraints-メソッド) · [ソース](../difference_constraints.py#L74)

```python
upper_bounds(source: int) -> list[int | None]
```

x[i] - x[source] の最小上界を返します。

添字 i の値が None なら、その差には上限がありません。いずれかの連結成分で制約を満たせない場合は ValueError が発生します。

**時間計算量** — 1 回の solve() 呼び出し後、Dijkstra 法では O((n + m) log(m + 2)) の計算量となります。

**空間計算量** — O(n + m).
