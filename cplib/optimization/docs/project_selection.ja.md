<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.project_selection

[English](project_selection.md)

[パッケージガイド](../README.ja.md) · [ソース](../project_selection.py)

[`ProjectSelectionResult`](#projectselectionresult) · [`ProjectSelection`](#projectselection)

## `ProjectSelectionResult`

[ソース](../project_selection.py#L10)

最大純利益と、プロジェクト ID ごとの選択の有無を示す真偽値の列。

```python
ProjectSelectionResult(value: int, selected: list[bool])
```

**空間計算量** — n プロジェクトの場合、O(n)。

**使用例**

```python
from cplib.optimization import ProjectSelection

model = ProjectSelection(2)
model.add_profit(0, 8)
model.add_profit(1, -3)
model.imply(0, 1)
result = model.solve()
result.value, result.selected  # => (5, [True, True])
```

## `ProjectSelection`

[メソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L29)

前提条件を満たす選択のうち、符号付きの利益の合計から選択の不一致に伴うコストを引いた値を最大化します。

プロジェクト ID は 0 から n-1 までです。追加した項は加算され、プロジェクトを 1 つも選ばない場合も実行可能です。solve は毎回フローを最初から計算するため、次の呼び出しまでに項を追加できます。

```python
ProjectSelection(n: int)
```

**空間計算量** — プロジェクト数を n、プロジェクトの組に対する項の数を m として O(n + m)。

**使用例**

```python
from cplib.optimization import ProjectSelection

model = ProjectSelection(3)
model.add_profit(0, 10)
model.add_profit(1, -4)
model.add_profit(2, -3)
model.imply(0, 1)
model.add_disagreement_cost(0, 2, 2)
model.solve()  # => ProjectSelectionResult(value=4, selected=[True, True, False])
```

### `ProjectSelection` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_profit`](#projectselectionadd_profit) | プロジェクト i を選択したときに目的関数に value を加えます。 | — |
| [`imply`](#projectselectionimply) | プロジェクト i を選ぶ場合は j も選ぶという制約を加えます。 | — |
| [`add_disagreement_cost`](#projectselectionadd_disagreement_cost) | i と j のうちちょうど一方だけを選んだ場合に非負のコストを課します。 | — |
| [`solve`](#projectselectionsolve) | 最大純利益と、それを達成する選択のうち包含関係で極小のものを返します。 | Dinic 法を用いる場合、O(V^2 E + V) の計算量となります。ここで V = n+2、E はネットワークの辺数を表します。選択状態の復元には O(V + E) の時間がかかります。 |

### `ProjectSelection.add_profit`

[ProjectSelection のメソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L61)

```python
add_profit(i: int, value: int) -> None
```

プロジェクト i を選択したときに目的関数に value を加えます。負の値は費用を表します。

### `ProjectSelection.imply`

[ProjectSelection のメソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L66)

```python
imply(i: int, j: int) -> None
```

プロジェクト i を選ぶ場合は j も選ぶという制約を加えます。

### `ProjectSelection.add_disagreement_cost`

[ProjectSelection のメソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L73)

```python
add_disagreement_cost(i: int, j: int, cost: int) -> None
```

i と j のうちちょうど一方だけを選んだ場合に非負のコストを課します。

### `ProjectSelection.solve`

[ProjectSelection のメソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L83)

```python
solve() -> ProjectSelectionResult
```

最大純利益と、それを達成する選択のうち包含関係で極小のものを返します。

**時間計算量**

Dinic 法を用いる場合、O(V^2 E + V) の計算量となります。ここで V = n+2、E はネットワークの辺数を表します。選択状態の復元には O(V + E) の時間がかかります。
