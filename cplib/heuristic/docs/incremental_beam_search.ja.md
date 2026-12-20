<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.incremental_beam_search

[English](incremental_beam_search.md)

[パッケージガイド](../README.ja.md) · [ソース](../incremental_beam_search.py)

[`IncrementalBeamResult`](#incrementalbeamresult) · [`IncrementalBeamSearch`](#incrementalbeamsearch)

## `IncrementalBeamResult`

[メソッド](#incrementalbeamresult-メソッド) · [ソース](../incremental_beam_search.py#L16)

元の盤面で再現できる、選択された経路。

```python
IncrementalBeamResult(
    moves: tuple[Move[StateT], ...],
    best_score: float,
    depth_reached: int,
    nodes_expanded: int,
    goal_found: bool,
)
```

| 属性 | 説明 |
| --- | --- |
| `moves` | 適用順に並べた取り消し可能な操作。 |
| `best_score` | 選択した操作列を適用した後のスコア。 |
| `depth_reached` | 候補が 1 つ以上あった層のうち、処理した最大の深さ。 |
| `nodes_expanded` | BeamSearch が選択時に考慮したスコアの数。最初の出現だけを採用する場合も、重複する候補の操作を試すことがあります。 |
| `goal_found` | 選択された状態がゴール判定を満たしたかどうか。 |

**空間計算量** — 経路長を D として O(D) です。

### `IncrementalBeamResult` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`best_depth`](#incrementalbeamresultbest_depth) | 選択された状態の深さ。 | O(1) |

### `IncrementalBeamResult.best_depth`

[IncrementalBeamResult のメソッド](#incrementalbeamresult-メソッド) · [ソース](../incremental_beam_search.py#L38)

```python
best_depth: int
```

選択された状態の深さ。

**時間計算量** — O(1)

## `IncrementalBeamSearch`

[メソッド](#incrementalbeamsearch-メソッド) · [ソース](../incremental_beam_search.py#L78)

1 つの盤面で操作の適用と取り消しを繰り返してビーム探索を行います。

残った経路は共通の先頭部分を共有します。別の親へ移るときは共通祖先より後の操作だけを取り消します。候補の順位、グループ上限、時間配分の扱いは BeamSearch と同じです。

```python
IncrementalBeamSearch(
    expand: Callable[[StateT], Iterable[Move[StateT]]],
    beam_width: int | Callable[[int], int] | AdaptiveBeamWidth,
    maximize: bool = True,
    state_key: Callable[[StateT], object] | None = None,
    *,
    dedup: Literal['first', 'best'] = 'first',
    group_key: Callable[[StateT], object] | None = None,
    group_limit: int = 1,
    precomputed_delta: bool = False,
)
```

取り消し可能な操作による探索を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `expand` | `Callable[[StateT], Iterable[Move[StateT]]]` | 盤面を変更せずに独立した操作を列挙する関数。各操作は適用と取り消しを繰り返せる必要があります。 |
| `beam_width` | `int \| Callable[[int], int] \| AdaptiveBeamWidth` | 正の幅、0 から始まる深さを受け取る関数、または有限の制限時間に基づく幅の調整方針。 |
| `maximize` | `bool` | スコアの高い方を優先するかどうか。 |
| `state_key` | `Callable[[StateT], object] \| None` | 操作後の盤面から不変のキーを計算する関数（省略可）。 |
| `dedup` | `Literal['first', 'best']` | 状態のキーごとに最初または最良の候補を残します。 |
| `group_key` | `Callable[[StateT], object] \| None` | 重複排除後に候補の多様性を保つための、ハッシュ可能なグループ識別子を返す関数（省略可）。 |
| `group_limit` | `int` | 各グループの候補数の上限。ビーム幅に空きが出ることがあります。 |
| `precomputed_delta` | `bool` | キーの計算やゴール判定に子の盤面を使わない場合、apply の前に score_delta を読み、候補ごとの試行を省きます。 |

**構築時間** — O(1)

**空間計算量**

幅 B、深さ D に対して共有する経路のノードは O(B * D) 個です。これに盤面 1 つと、BeamSearch が一時的に保持する候補とキーが加わります。

**使用例**

```python
from cplib.heuristic import IncrementalBeamSearch, Neighborhood

class Push:
    def __init__(self, value):
        self.value = value
    def apply(self, state):
        state.append(self.value)
    def revert(self, state):
        state.pop()
    def score_delta(self):
        return self.value
current = Neighborhood([], 0)
solver = IncrementalBeamSearch(lambda s: (Push(1), Push(2)), beam_width=2)
result = solver.search(current, 3, return_last=True)
current.state, result.best_score  # => ([], 6)
for move in result.moves:
    _ = current.apply(move)
current.state  # => [2, 2, 2]
```

### `IncrementalBeamSearch` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`search`](#incrementalbeamsearchsearch) | 現在の盤面から探索し、返す前に盤面を元に戻します。 | BeamSearch の候補選択に加え、各操作の試行や親の間を移動する際にたどった各辺の処理を含む、コールバックの実行時間がかかります。 |

### `IncrementalBeamSearch.search`

[IncrementalBeamSearch のメソッド](#incrementalbeamsearch-メソッド) · [ソース](../incremental_beam_search.py#L149)

```python
search(
    current: Neighborhood[StateT],
    max_depth: int,
    is_goal: Callable[[StateT], bool] | None = None,
    *,
    return_last: bool = False,
    timer: TimeManager | None = None,
) -> IncrementalBeamResult[StateT]
```

現在の盤面から探索し、返す前に盤面を元に戻します。

各スコアは親のスコアに操作の差分を加えた値です。キーとゴール判定の結果は操作を適用した状態で取得します。盤面内の可変データへの参照を保持しないでください。apply が失敗した場合は盤面が変わらず、revert は常に成功する必要があります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `current` | `Neighborhood[StateT]` | 初期の可変な盤面とスコア。 |
| `max_depth` | `int` | 展開処理の最大ステップ数。 |
| `is_goal` | `Callable[[StateT], bool] \| None` | 早期終了の判定関数（省略可）。 |
| `return_last` | `bool` | ゴールが見つからなかった場合に、候補が残った最も深い層から最良の状態を選びます。 |
| `timer` | `TimeManager \| None` | 各層を展開する前に期限を確認します。初期層は必ず評価し、処理を始めた層は最後まで処理します。 |

**戻り値** — 入力の盤面を起点とする経路。操作列を再適用すると選択された状態を復元できます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 探索パラメータが不正、またはスコアが NaN の場合。 |

**時間計算量**

BeamSearch の候補選択に加え、各操作の試行や親の間を移動する際にたどった各辺の処理を含む、コールバックの実行時間がかかります。
