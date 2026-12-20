<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.chokudai_search

[English](chokudai_search.md)

[パッケージガイド](../README.ja.md) · [ソース](../chokudai_search.py)

[`ChokudaiSearch`](#chokudaisearch)

## `ChokudaiSearch`

[メソッド](#chokudaisearch-メソッド) · [ソース](../chokudai_search.py#L15)

深さごとの優先度付きキューを使って、有望な別の候補を後の周回で試します。

各周回では浅い層から順に進み、深さごとに最大 beam_width 件の親を展開します。未展開の候補は後の周回に残ります。キューに上限を設けると、候補の一部を捨ててメモリ使用量を減らせます。

```python
ChokudaiSearch(
    expand: Callable[[StateT], Iterable[StateT]],
    evaluate: Callable[[StateT], float],
    beam_width: int = 1,
    maximize: bool = True,
    state_key: Callable[[StateT], object] | None = None,
    *,
    queue_limit: int | None = None,
)
```

各周回と未展開候補のキューを設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `expand` | `Callable[[StateT], Iterable[StateT]]` | 親を変更せず、互いに独立した次の状態を列挙する関数。 |
| `evaluate` | `Callable[[StateT], float]` | 状態のスコアを返す関数。NaN を返してはいけません。 |
| `beam_width` | `int` | 各周回で深さごとに展開する親の数の上限。 |
| `maximize` | `bool` | スコアの高い方を優先するかどうか。 |
| `state_key` | `Callable[[StateT], object] \| None` | 全周回を通して各深さで最初の出現だけを採用します。キーは同等な状態を識別できるものとし、候補を枝刈りした後も記録を保持します。 |
| `queue_limit` | `int \| None` | 次の周回に残す未展開候補の数の上限（深さごと、省略可）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 幅またはキューの上限が正でない場合。 |

**構築時間** — O(1)

**空間計算量**

深さを D、キュー内の状態の総数を Q、保存したキーの数を U として O(D + Q + U) です。キューの上限を L とすると Q は O(D * L) です。

**使用例**

```python
from cplib.heuristic import ChokudaiSearch

edges = {'': ('A', 'B'), 'A': ('AX',), 'B': ('BY',)}
scores = {'': 0, 'A': 4, 'B': 3, 'AX': 5, 'BY': 9}
solver = ChokudaiSearch(lambda s: edges[s], scores.__getitem__)
solver.search([''], 2, passes=1).best_state  # => 'AX'
solver.search([''], 2, passes=2).best_state  # => 'BY'
```

### `ChokudaiSearch` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`search`](#chokudaisearchsearch) | キューが空になるか、周回数の上限か制限時間に達するまで探索します。 | 周回数を P、生成状態数を G、評価回数を S、キューの最大サイズを Q とすると、コールバックを除く期待計算量は O(D * P + G + S log(Q + 1)) です。キューの上限 L を設けると、各層を訪れるたびにキューを絞る処理が最大 O(L log(L + 1)) 加わります。 |

### `ChokudaiSearch.search`

[ChokudaiSearch のメソッド](#chokudaisearch-メソッド) · [ソース](../chokudai_search.py#L72)

```python
search(
    initial_states: Iterable[StateT],
    max_depth: int,
    is_goal: Callable[[StateT], bool] | None = None,
    *,
    passes: int | None = None,
    return_last: bool = True,
    timer: TimeManager | None = None,
) -> BeamSearchResult[StateT]
```

キューが空になるか、周回数の上限か制限時間に達するまで探索します。

初期層を処理した後、親を 1 件展開する前に毎回時間を確認します。開始した展開は最後まで処理します。ゴールは展開せず、全周回を通して最良のゴールを選びます。同点なら先に見つけた候補を優先します。結果に最終候補の一覧は含みません。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `initial_states` | `Iterable[StateT]` | 探索の初期状態。 |
| `max_depth` | `int` | 展開処理の最大ステップ数。 |
| `is_goal` | `Callable[[StateT], bool] \| None` | 終端となる解の判定関数（省略可）。 |
| `passes` | `int \| None` | 正の周回数の上限。有限の制限時間がない場合は必須です。 |
| `return_last` | `bool` | ゴールが見つからなかった場合に、候補が残った最も深い層から最良の状態を選びます。 |
| `timer` | `TimeManager \| None` | 全探索で共有するタイマー。省略可能です。 |

**戻り値** — 選択した状態とスコア、評価した最大の深さ、評価した状態の総数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 上限が不正、初期層が空、またはスコアが NaN の場合。 |

**時間計算量**

周回数を P、生成状態数を G、評価回数を S、キューの最大サイズを Q とすると、コールバックを除く期待計算量は O(D * P + G + S log(Q + 1)) です。キューの上限 L を設けると、各層を訪れるたびにキューを絞る処理が最大 O(L log(L + 1)) 加わります。
