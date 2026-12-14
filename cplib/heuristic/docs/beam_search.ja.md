<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.beam_search

[English](beam_search.md)

[パッケージガイド](../README.ja.md) · [ソース](../beam_search.py)

[`BeamSearchResult`](#beamsearchresult) · [`BeamSearch`](#beamsearch)

## `BeamSearchResult`

[ソース](../beam_search.py#L30)

ビーム探索の実行結果の概要。

```python
BeamSearchResult(best_state: StateT, best_score: float, depth_reached: int, nodes_expanded: int)
```

| 属性 | 説明 |
| --- | --- |
| `best_state` | 評価した状態のうち最良の状態。ゴール判定を指定してゴールに到達した場合は、最初に到達した深さで見つかったゴールのうち最良の状態。 |
| `best_score` | ``best_state`` のスコア。 |
| `depth_reached` | すべての候補の処理を終えた最大の深さ。ゴールが見つかった場合はその深さです。 |
| `nodes_expanded` | 探索中に評価された状態の数。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import BeamSearchResult

BeamSearchResult(best_state='101', best_score=3.0, depth_reached=3, nodes_expanded=7)  # => BeamSearchResult(best_state='101', best_score=3.0, depth_reached=3, nodes_expanded=7)
```

## `BeamSearch`

[メソッド](#beamsearch-メソッド) · [ソース](../beam_search.py#L55)

再利用可能なビーム探索ソルバー。

評価関数は各状態のスコアを返します。既定ではスコアの高い状態を優先しますが、最小化も選べます。

```python
BeamSearch(
    expand: Callable[[StateT], Iterable[StateT]],
    evaluate: Callable[[StateT], float],
    beam_width: int,
    maximize: bool = True,
    state_key: Callable[[StateT], object] | None = None,
)
```

ビーム探索ソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `expand` | `Callable[[StateT], Iterable[StateT]]` | 入力や以前に生成した状態を変更せず、互いに独立した次の状態を列挙する関数。 |
| `evaluate` | `Callable[[StateT], float]` | 状態のスコアを返す関数。NaN を返してはいけません。 |
| `beam_width` | `int` | 各深さで保持する状態数。 |
| `maximize` | `bool` | True ならスコアの高い状態を優先します。 |
| `state_key` | `Callable[[StateT], object] \| None` | 初期状態を含め、深さごとに重複を除くためのハッシュ可能なキー（省略可）。同じキーを持つ状態のうち、評価とゴール判定を行うのは最初の 1 つだけです。同じキーを持つ状態は、スコア、ゴール判定の結果、以後の遷移が等しくなるようにしてください。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``beam_width`` が正でない場合。 |

**構築時間**

- ``O(1)``

**構築時の空間計算量**

- ``O(1)``

**初期化の例**

```python
from cplib.heuristic import BeamSearch

solver = BeamSearch[int](expand=lambda x: (x + 1,), evaluate=float, beam_width=1)
solver.beam_width  # => 1
```

**空間計算量**

- ``O(B)`` に加えて、次の深さの候補を一時的に保持する領域。

**使用例**

```python
from cplib.heuristic import BeamSearch

solver = BeamSearch[int](
    expand=lambda x: (x + 1, x + 2),
    evaluate=lambda x: -abs(10 - x),
    beam_width=3,
    state_key=lambda x: x,
)
solver.search(initial_states=[0], max_depth=6).best_state  # => 10
```

### `BeamSearch` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`search`](#beamsearchsearch) | 1 つ以上の初期状態からビーム探索を実行します。 | 重複を含む生成状態数を G、評価した状態数を S、ビーム幅 beam_width を B とすると、期待計算量は O(G + S log(B + 1)) です。ハッシュを使った集合の操作は期待定数時間とします。これに各コールバックの実行時間が加わります。 |

### `BeamSearch.search`

[BeamSearch のメソッド](#beamsearch-メソッド) · [ソース](../beam_search.py#L138)

```python
search(
    initial_states: Iterable[StateT],
    max_depth: int,
    is_goal: Callable[[StateT], bool] | None = None,
) -> BeamSearchResult[StateT]
```

1 つ以上の初期状態からビーム探索を実行します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `initial_states` | `Iterable[StateT]` | 探索の初期状態。 |
| `max_depth` | `int` | 展開処理の最大ステップ数。 |
| `is_goal` | `Callable[[StateT], bool] \| None` | 早期終了の判定関数（省略可）。 |

**戻り値**

探索で見つけた最良状態を含む結果の概要。``is_goal`` を指定してゴールが見つかった場合、初めてゴールが現れた深さで重複を除き、ビーム幅で候補を絞る前に最良のゴールを選びます。同点なら発見順です。ゴールがなければ、より浅い深さの状態を返すこともあります。状態はコピーしません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | max_depth が負の場合、initial_states が空の場合、または evaluate 関数が NaN を返す場合。 |
| `TypeError` | state_key の結果がハッシュ可能でない場合。 |

**時間計算量**

重複を含む生成状態数を G、評価した状態数を S、ビーム幅 beam_width を B とすると、期待計算量は O(G + S log(B + 1)) です。ハッシュを使った集合の操作は期待定数時間とします。これに各コールバックの実行時間が加わります。

**空間計算量**

- ``O(B)`` に加えて、次の深さの候補を一時的に保持する領域。

**使用例**

```python
from cplib.heuristic import BeamSearch

solver = BeamSearch[str](
    expand=lambda s: (s + 'A', s + 'B'),
    evaluate=lambda s: float(s.count('A')),
    beam_width=2,
)
solver.search(initial_states=[''], max_depth=3).best_state  # => 'AAA'
```
