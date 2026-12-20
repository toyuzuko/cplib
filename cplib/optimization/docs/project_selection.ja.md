<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.project_selection

[English](project_selection.md)

[パッケージガイド](../README.ja.md) · [ソース](../project_selection.py)

[`ProjectSelectionResult`](#projectselectionresult) · [`ProjectSelection`](#projectselection) · [`BinarySubmodularResult`](#binarysubmodularresult) · [`BinarySubmodularMinimizer`](#binarysubmodularminimizer) · [`minimize_binary_quadratic`](#minimize_binary_quadratic)

## `ProjectSelectionResult`

[ソース](../project_selection.py#L12)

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

[メソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L31)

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

[ProjectSelection のメソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L63)

```python
add_profit(i: int, value: int) -> None
```

プロジェクト i を選択したときに目的関数に value を加えます。負の値は費用を表します。

### `ProjectSelection.imply`

[ProjectSelection のメソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L68)

```python
imply(i: int, j: int) -> None
```

プロジェクト i を選ぶ場合は j も選ぶという制約を加えます。

### `ProjectSelection.add_disagreement_cost`

[ProjectSelection のメソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L75)

```python
add_disagreement_cost(i: int, j: int, cost: int) -> None
```

i と j のうちちょうど一方だけを選んだ場合に非負のコストを課します。

### `ProjectSelection.solve`

[ProjectSelection のメソッド](#projectselection-メソッド) · [ソース](../project_selection.py#L85)

```python
solve() -> ProjectSelectionResult
```

最大純利益と、それを達成する選択のうち包含関係で極小のものを返します。

**時間計算量**

Dinic 法を用いる場合、O(V^2 E + V) の計算量となります。ここで V = n+2、E はネットワークの辺数を表します。選択状態の復元には O(V + E) の時間がかかります。

## `BinarySubmodularResult`

[ソース](../project_selection.py#L135)

最小費用と、それを達成するビットの割り当ての一例。

```python
BinarySubmodularResult(cost: int, assignment: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `cost` | 最小の総費用（負数も可）。 |
| `assignment` | 変数の添字順に並べたビット（0 または 1）。同点時の選び方は未規定です。 |

**空間計算量** — O(n)

## `BinarySubmodularMinimizer`

[メソッド](#binarysubmodularminimizer-メソッド) · [ソース](../project_selection.py#L149)

二値変数に対する有限の整数費用の総和を最小化します。負の費用も扱えます。

単項費用は任意です。異なる変数の二項費用は ``c00 + c11 <= c01 + c10`` を満たす必要があります。変数の 0 と 1 を入れ替えると条件を満たす場合があります。入れ替えは呼び出し側で行います。同じ変数に対する項は加算します。含意制約と整数利益には ``ProjectSelection`` を参照してください。

```python
BinarySubmodularMinimizer(n: int)
```

費用項が空のモデルを作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 変数の個数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**構築時間** — O(n)

**空間計算量** — 二項費用の個数を m として O(n + m)。

**使用例**

```python
from cplib.optimization.project_selection import BinarySubmodularMinimizer, Node

solver = BinarySubmodularMinimizer(2)
solver.add_unary(Node(0), 0, -4)
solver.add_unary(Node(1), 0, 2)
solver.add_pairwise(Node(0), Node(1), 0, 0, 5, 0)
solver.solve()  # => BinarySubmodularResult(cost=-2, assignment=[1, 1])
```

### `BinarySubmodularMinimizer` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add_unary`](#binarysubmodularminimizeradd_unary) | 1 ビットに依存する費用を追加します。 | O(1) |
| [`add_pairwise`](#binarysubmodularminimizeradd_pairwise) | (u, v) の順で劣モジュラな費用表を追加します。 | 償却 O(1)。 |
| [`solve`](#binarysubmodularminimizersolve) | 最小費用と、それを達成するビットの割り当てを返します。 | Dinic 法による最大流を使い O((n + 2)**2 * (n + m) + n)。 |

### `BinarySubmodularMinimizer.add_unary`

[BinarySubmodularMinimizer のメソッド](#binarysubmodularminimizer-メソッド) · [ソース](../project_selection.py#L195)

```python
add_unary(v: Node, c0: int, c1: int) -> None
```

1 ビットに依存する費用を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `v` | `Node` | 変数の添字。 |
| `c0` | `int` | ビットが 0 のときの費用。 |
| `c1` | `int` | ビットが 1 のときの費用。 |

| 例外 | 説明 |
| --- | --- |
| `IndexError` | v が変数の範囲外の場合。 |

**時間計算量** — O(1)

### `BinarySubmodularMinimizer.add_pairwise`

[BinarySubmodularMinimizer のメソッド](#binarysubmodularminimizer-メソッド) · [ソース](../project_selection.py#L213)

```python
add_pairwise(u: Node, v: Node, c00: int, c01: int, c10: int, c11: int) -> None
```

(u, v) の順で劣モジュラな費用表を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `u` | `Node` | 第 1 変数の添字（行）。 |
| `v` | `Node` | 第 2 変数の添字（列）。 |
| `c00` | `int` | ビットが (0, 0) のときの費用。 |
| `c01` | `int` | ビットが (0, 1) のときの費用。 |
| `c10` | `int` | ビットが (1, 0) のときの費用。 |
| `c11` | `int` | ビットが (1, 1) のときの費用。 |

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの変数が範囲外の場合。 |
| `ValueError` | 異なる変数で c00 + c11 > c01 + c10 の場合。 |

**注意点**

u と v が同じなら c00 と c11 だけが可能なので、単項費用として扱い、非対角成分を無視します。

**時間計算量** — 償却 O(1)。

### `BinarySubmodularMinimizer.solve`

[BinarySubmodularMinimizer のメソッド](#binarysubmodularminimizer-メソッド) · [ソース](../project_selection.py#L252)

```python
solve() -> BinarySubmodularResult
```

最小費用と、それを達成するビットの割り当てを返します。

**戻り値** — 最小の総費用と添字順の割り当て。

**注意点**

解くたびにネットワークを構築します。項を追加して再度解いても以前の割り当ては変わりません。固定の無限大を使わず任意精度の整数費用を扱います。

**時間計算量** — Dinic 法による最大流を使い O((n + 2)**2 * (n + m) + n)。

## `minimize_binary_quadratic`

[ソース](../project_selection.py#L286)

各組 (i,j,w) の w*x[i]*x[j] と線形項の和を、ビット反転と最小カットで最小化します。

同じ変数対の項を合算した後、全項を劣モジュラにできる反転がなければ None を返します。これは実行可能性の判定には使えません。解のビットは反転前の値で返します。

```python
minimize_binary_quadratic(
    linear: Sequence[int],
    quadratic: Iterable[tuple[int, int, int]],
) -> BinarySubmodularResult | None
```

**時間計算量** — ビット数 n、項数 m に対して O((n+2)^2 (n+m))。

**空間計算量** — O(n+m)

**使用例**

```python
from cplib.optimization import minimize_binary_quadratic

minimize_binary_quadratic([-2, -2], [(0, 1, 4)]).cost  # => -2
```
