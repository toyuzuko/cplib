<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.pair_sums

[English](pair_sums.md)

[パッケージガイド](../README.ja.md) · [ソース](../pair_sums.py)

[`PairSumPlan`](#pairsumplan) · [`compile_pair_sum`](#compile_pair_sum) · [`pair_sum`](#pair_sum)

## `PairSumPlan`

[メソッド](#pairsumplan-メソッド) · [ソース](../pair_sums.py#L107)

厳密な場合分けと、集計に必要な先行要素のべき指数。

```python
PairSumPlan(_pieces: tuple[tuple[tuple[_Test, ...], _Poly], ...], powers: tuple[int, ...])
```

**空間計算量** — 展開後の比較条件と単項式の合計数 s に対して O(s)。

### `PairSumPlan` メソッド

| メンバー | 概要 |
| --- | --- |
| [`method`](#pairsumplanmethod) | 比較条件から選んだデータ構造を返します。 |
| [`report`](#pairsumplanreport) | 式を固定したときの計算量を示します。 |
| [`evaluate`](#pairsumplanevaluate) | 入力順を保って i < j の組の得点を評価します。 |

### `PairSumPlan.method`

[PairSumPlan のメソッド](#pairsumplan-メソッド) · [ソース](../pair_sums.py#L119)

```python
method: str
```

比較条件から選んだデータ構造を返します。

### `PairSumPlan.report`

[PairSumPlan のメソッド](#pairsumplan-メソッド) · [ソース](../pair_sums.py#L123)

```python
report() -> str
```

式を固定したときの計算量を示します。

### `PairSumPlan.evaluate`

[PairSumPlan のメソッド](#pairsumplan-メソッド) · [ソース](../pair_sums.py#L128)

```python
evaluate(values: Sequence[int]) -> int
```

入力順を保って i < j の組の得点を評価します。

## `compile_pair_sum`

[ソース](../pair_sums.py#L163)

整数の加減乗算、非負整数乗、アフィン式の比較、abs、max を展開します。

副作用のない関数で、これらの演算だけを使ってください。未確定の比較ごとに処理を 2 通りに分けます。未対応の比較や分岐数の上限超過では ValueError が発生します。

```python
compile_pair_sum(score: _Score, *, max_pieces: int = 64) -> PairSumPlan
```

**時間計算量** — O(max_pieces) 回の記号評価に多項式の展開時間を加えたもの。

**使用例**

```python
from cplib.mathematics import compile_pair_sum

compile_pair_sum(lambda x, y: max(0, y-x)**2).powers  # => (0, 1, 2)
```

## `pair_sum`

[ソース](../pair_sums.py#L203)

compile_pair_sum を使い i < j の組の score(values[i], values[j]) を合計します。

```python
pair_sum(values: Sequence[int], score: _Score) -> int
```

**時間計算量** — 式を固定すると O(n log(n+1))。x に関する比較がないときは O(n)。

**空間計算量** — O(n+1)

**使用例**

```python
from cplib.mathematics import pair_sum

pair_sum([2, 5, 3], lambda x, y: max(0, y-x))  # => 4
```
