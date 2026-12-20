<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.beam_search

[English](beam_search.md)

[パッケージガイド](../README.ja.md) · [ソース](../beam_search.py)

[`Trace`](#trace) · [`AdaptiveBeamWidth`](#adaptivebeamwidth) · [`BeamSearchResult`](#beamsearchresult) · [`BeamSearch`](#beamsearch)

## `Trace`

[メソッド](#trace-メソッド) · [ソース](../beam_search.py#L32)

操作と共有する接頭辞を結び、反復処理で経路を復元できるようにします。

空の経路は None で表します。作成後のノードは変更しないでください。

```python
Trace(action: ActionT, parent: Trace[ActionT] | None = None)
```

接頭辞をコピーせずに操作を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `action` | `ActionT` | この経路の最後の操作。 |
| `parent` | `Trace[ActionT] \| None` | 直前のノード。最初の操作なら None。 |

**構築時間** — O(1)

**空間計算量** — 操作 1 回につき O(1)

**使用例**

```python
from cplib.heuristic import Trace

prefix = Trace('A')
Trace('B', prefix).to_list()  # => ['A', 'B']
Trace('C', prefix).to_list()  # => ['A', 'C']
```

### `Trace` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`to_list`](#traceto_list) | すべての操作を実行順に並べて返します。 | O(depth) |

### `Trace.to_list`

[Trace のメソッド](#trace-メソッド) · [ソース](../beam_search.py#L64)

```python
to_list() -> list[ActionT]
```

すべての操作を実行順に並べて返します。

**時間計算量** — O(depth)

**空間計算量** — O(depth)

## `AdaptiveBeamWidth`

[メソッド](#adaptivebeamwidth-メソッド) · [ソース](../beam_search.py#L83)

残り時間を、これから展開する各層に均等に配分します。

直前の層の処理時間から、親 1 件の展開にかかる時間を推定します。最初の展開には max_width を使います。処理時間は変動するため、余裕を持たせてください。

```python
AdaptiveBeamWidth(max_width: int, min_width: int = 1, reserve: float = 0.0)
```

| 属性 | 説明 |
| --- | --- |
| `max_width` | 保持する候補数の上限。 |
| `min_width` | 候補が十分にある場合に展開する親の数の下限。 |
| `reserve` | 後処理と出力のために確保する秒数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 幅の範囲が不正な場合、または reserve が負か有限値でない場合。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import AdaptiveBeamWidth

policy = AdaptiveBeamWidth(100, min_width=2)
policy.estimate(1.0, 4, 0.01)  # => 25
```

### `AdaptiveBeamWidth` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`estimate`](#adaptivebeamwidthestimate) | 展開する幅を返します。時間や残りの層を使い切った場合は 0 を返します。 | O(1) |

### `AdaptiveBeamWidth.estimate`

[AdaptiveBeamWidth のメソッド](#adaptivebeamwidth-メソッド) · [ソース](../beam_search.py#L116)

```python
estimate(remaining: float, layers_left: int, seconds_per_parent: float) -> int
```

展開する幅を返します。時間や残りの層を使い切った場合は 0 を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `remaining` | `float` | 後処理用の時間を含む残り秒数。 |
| `layers_left` | `int` | これから展開する層の数。 |
| `seconds_per_parent` | `float` | 親 1 件の展開にかかった秒数。最初の計測前は 0。 |

**時間計算量** — O(1)

## `BeamSearchResult`

[ソース](../beam_search.py#L136)

ビーム探索の実行結果の概要。

```python
BeamSearchResult(
    best_state: StateT,
    best_score: float,
    depth_reached: int,
    nodes_expanded: int,
    best_depth: int = 0,
    goal_found: bool = False,
    frontier: tuple[tuple[float, StateT], ...] = (),
)
```

| 属性 | 説明 |
| --- | --- |
| `best_state` | 選択された状態。ゴールがあれば優先します。 |
| `best_score` | ``best_state`` のスコア。 |
| `depth_reached` | 状態を評価した最大の深さ。 |
| `nodes_expanded` | 探索中に評価された状態の数。 |
| `best_depth` | 選択された状態の深さ。 |
| `goal_found` | 選択された状態がゴール判定を満たしたかどうか。 |
| `frontier` | 取得を指定した場合の最終ビーム。評価の良い順に並べた (スコア, 状態) の組です。 |

**空間計算量** — 最終ビームを保持する場合は O(B)、それ以外は O(1)。

**使用例**

```python
from cplib.heuristic import BeamSearchResult

BeamSearchResult('101', 3.0, 3, 7, best_depth=3).best_state  # => '101'
```

## `BeamSearch`

[メソッド](#beamsearch-メソッド) · [ソース](../beam_search.py#L166)

再利用可能なビーム探索ソルバー。

評価関数は各状態のスコアを返します。既定ではスコアの高い状態を優先しますが、最小化も選べます。

```python
BeamSearch(
    expand: Callable[[StateT], Iterable[StateT]],
    evaluate: Callable[[StateT], float],
    beam_width: int | Callable[[int], int] | AdaptiveBeamWidth,
    maximize: bool = True,
    state_key: Callable[[StateT], object] | None = None,
    *,
    dedup: Literal['first', 'best'] = 'first',
    group_key: Callable[[StateT], object] | None = None,
    group_limit: int = 1,
)
```

ビーム探索ソルバーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `expand` | `Callable[[StateT], Iterable[StateT]]` | 入力や以前に生成した状態を変更せず、互いに独立した次の状態を列挙する関数。 |
| `evaluate` | `Callable[[StateT], float]` | 状態のスコアを返す関数。NaN を返してはいけません。 |
| `beam_width` | `int \| Callable[[int], int] \| AdaptiveBeamWidth` | 正の幅、0 から始まる深さを受け取る関数、または有限の制限時間に基づく幅の調整方針。 |
| `maximize` | `bool` | True ならスコアの高い状態を優先します。 |
| `state_key` | `Callable[[StateT], object] \| None` | 初期状態を含む各深さで重複を除くためのハッシュ可能なキー。同じキーの状態は、ゴール判定と以降に選べる操作が同じである必要があります。 |
| `dedup` | `Literal['first', 'best']` | キーを指定した場合、'first' は同一キーのスコアが等しいと仮定して先頭の状態だけを評価します。'best' はすべて評価し、キーごとに最良の状態を残します。同点なら先に現れた状態を優先します。 |
| `group_key` | `Callable[[StateT], object] \| None` | 重複排除後に候補の多様性を保つための、ハッシュ可能なグループ識別子を返す関数（省略可）。 |
| `group_limit` | `int` | 各グループの候補数の上限。ビーム幅に空きが出ることがあります。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 幅かグループの上限が正でない場合、または dedup が不正な場合。 |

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

O(B) に加え、重複排除用の異なるキーが U 個なら O(U)、各グループの上限が L でグループ数が H なら O(H * L) です。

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
| [`search`](#beamsearchsearch) | 1 つ以上の初期状態からビーム探索を実行します。 | 重複を含む生成状態数を G、評価した状態数を S、最大ビーム幅を B とすると、期待計算量は O(G + S log(B + 1)) です。ハッシュを使った集合の操作は期待定数時間とします。これに各コールバックの実行時間が加わります。 |

### `BeamSearch.search`

[BeamSearch のメソッド](#beamsearch-メソッド) · [ソース](../beam_search.py#L335)

```python
search(
    initial_states: Iterable[StateT],
    max_depth: int,
    is_goal: Callable[[StateT], bool] | None = None,
    *,
    return_last: bool = False,
    keep_frontier: bool = False,
    timer: TimeManager | None = None,
) -> BeamSearchResult[StateT]
```

1 つ以上の初期状態からビーム探索を実行します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `initial_states` | `Iterable[StateT]` | 探索の初期状態。 |
| `max_depth` | `int` | 展開処理の最大ステップ数。 |
| `is_goal` | `Callable[[StateT], bool] \| None` | 早期終了の判定関数（省略可）。 |
| `return_last` | `bool` | ゴールが見つからなかった場合に、候補が残った最も深い層から最良の状態を選びます。 |
| `keep_frontier` | `bool` | ビーム幅で絞り込んだ最終層の候補を結果に含めます。 |
| `timer` | `TimeManager \| None` | 各層を展開する前に期限を確認します。初期層は必ず評価し、処理を始めた層は最後まで処理します。 |

**戻り値**

探索で見つけた最良状態を含む結果の概要。``is_goal`` を指定してゴールが見つかった場合、初めてゴールが現れた層で重複を除き、ビーム幅で絞り込む前に最良のゴールを選びます。同点なら発見順です。ゴールがなく return_last を指定しなければ、より浅い層の状態を返すことがあります。状態はコピーしません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | max_depth が負、initial_states が空、幅が不正、幅の自動調整に有限の制限時間が指定されていない、または evaluate が NaN を返す場合。 |
| `TypeError` | 状態またはグループのキーがハッシュ可能でない場合。 |

**時間計算量**

重複を含む生成状態数を G、評価した状態数を S、最大ビーム幅を B とすると、期待計算量は O(G + S log(B + 1)) です。ハッシュを使った集合の操作は期待定数時間とします。これに各コールバックの実行時間が加わります。

**空間計算量**

O(B) に加え、重複排除用の異なるキーが U 個なら O(U)、各グループの上限が L でグループ数が H なら O(H * L) です。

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
