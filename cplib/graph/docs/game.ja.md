<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.game

[English](game.md)

[パッケージガイド](../README.ja.md) · [ソース](../game.py)

[`RetrogradeResult`](#retrograderesult) · [`retrograde_analysis`](#retrograde_analysis) · [`WeightedRetrogradeResult`](#weightedretrograderesult) · [`weighted_retrograde_analysis`](#weighted_retrograde_analysis) · [`grundy_numbers`](#grundy_numbers) · [`winning_move`](#winning_move)

## `RetrogradeResult`

[ソース](../game.py#L12)

全頂点における手番側から見た最適なプレイの結果です。

```python
RetrogradeResult(outcome: list[int], distance: list[int], next_vertex: list[int])
```

| 属性 | 説明 |
| --- | --- |
| `outcome` | 勝ち (1)、引き分け (0)、負け (-1)。 |
| `distance` | 勝つ側が最短、負ける側が最長を選んだときの決着までの手数。引き分けは -1。 |
| `next_vertex` | 辺の順で最初の最善手の遷移先。終局では -1。 |

**空間計算量** — O(n)

## `retrograde_analysis`

[ソース](../game.py#L29)

無限に続く対局を引き分けとして交互手番のゲームを解きます。

```python
retrograde_analysis(
    graph: Graph | CSRGraph,
    *,
    terminal: Mapping[int, int] | None = None,
) -> RetrogradeResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph \| CSRGraph` | 各辺が 1 手を表す有向グラフ。重みは無視します。 |
| `terminal` | `Mapping[int, int] \| None` | 指定した頂点では、出辺の有無にかかわらず、指定した勝敗（-1、0、1）でゲームを終了します。指定のない頂点で出辺がなければ負けです。 |

**戻り値** — 全頂点の勝敗、手数、最善手の遷移先。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 無向グラフ、または無効な勝敗が指定された場合。 |
| `IndexError` | 終局の頂点番号が範囲外の場合。 |

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import CSRGraph, retrograde_analysis

g = CSRGraph(4, [(1, 0), (2, 1), (3, 3)], is_directed=True)
result = retrograde_analysis(g)
result.outcome, result.distance, result.next_vertex  # => ([-1, 1, -1, 0], [0, 1, 2, -1], [-1, 0, 1, 3])
```

## `WeightedRetrogradeResult`

[ソース](../game.py#L108)

どちらの手番から始めた場合についても、費用と最善手を格納します。

```python
WeightedRetrogradeResult(
    min_cost: list[int | None],
    max_cost: list[int | None],
    min_edge: list[int],
    max_edge: list[int],
)
```

| 属性 | 説明 |
| --- | --- |
| `min_cost` | 最小化側の手番での費用。無限に続く場合は None です。 |
| `max_cost` | 最大化側の手番での費用。無限に続く場合は None です。 |
| `min_edge` | 最小化側の最善手となる辺の ID。出辺がない頂点では -1 です。 |
| `max_edge` | 最大化側の最善手となる辺の ID。出辺がない頂点では -1 です。 |

**空間計算量** — O(n)

## `weighted_retrograde_analysis`

[ソース](../game.py#L127)

移動費用の合計を最小化する人と最大化する人が交互に動くゲームを解きます。

出辺がない頂点に着くまで、必ず辺を 1 本たどって手番を交代します。重み 0 の閉路であっても、無限に続く場合の費用はどの有限の費用よりも大きいとみなします。

```python
weighted_retrograde_analysis(graph: Graph | CSRGraph) -> WeightedRetrogradeResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph \| CSRGraph` | 辺の重みが非負の有向グラフ。 |

**戻り値** — 各頂点で、どちらの手番から始めた場合についても費用と最善手の辺 ID を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 無向グラフの場合、または負の重みの辺がある場合。 |

**時間計算量** — O(n + m log(n + m + 2))

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.graph import CSRGraph, weighted_retrograde_analysis

g = CSRGraph(3, [(0, 1, 4), (0, 2, 1), (2, 2, 0)], is_directed=True)
result = weighted_retrograde_analysis(g)
result.min_cost, result.max_cost  # => ([4, 0, None], [None, 0, None])
```

## `grundy_numbers`

[ソース](../game.py#L207)

動けない側が負けるルールで、DAG の全頂点の Grundy 数を求めます。

```python
grundy_numbers(graph: Graph | CSRGraph) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph \| CSRGraph` | 不偏ゲームの手を表す有向非巡回グラフ。重みは無視します。 |

**戻り値** — 各頂点について、遷移先の値に含まれない最小の非負整数。出次数が 0 の場合は 0。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | グラフが無向または閉路を含む場合。 |

**時間計算量** — O(n + m)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import CSRGraph, grundy_numbers

g = CSRGraph(3, [(1, 0), (2, 0), (2, 1)], is_directed=True)
grundy_numbers(g)  # => [0, 1, 2]
```

## `winning_move`

[ソース](../game.py#L266)

独立したゲームの Grundy 数の XOR を 0 にする手を求めます。

```python
winning_move(
    graph: Graph | CSRGraph,
    grundy: Sequence[int],
    positions: Sequence[int],
) -> tuple[int, int] | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `graph` | `Graph \| CSRGraph` | 不偏ゲームの手を表す有向非巡回グラフ。 |
| `grundy` | `Sequence[int]` | ``grundy_numbers(graph)`` の戻り値。 |
| `positions` | `Sequence[int]` | 各ゲームの現在の頂点を並べた列。重複も許します。 |

**戻り値** — 1 つの Grundy 数を減らす (ゲームの添字, 遷移先の頂点)。XOR が 0 なら None。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 局面の頂点番号が範囲外の場合。 |
| `ValueError` | 無向グラフ、Grundy 数の列の長さが不正、または必要な遷移が存在しない場合。 |

**時間計算量** — ゲームの個数を k、選んだゲームの手の数を d として O(k + d)。

**使用例**

```python
from cplib.graph import CSRGraph, grundy_numbers, winning_move

g = CSRGraph(3, [(1, 0), (2, 0), (2, 1)], is_directed=True)
winning_move(g, grundy_numbers(g), [2, 1])  # => (0, 1)
```
