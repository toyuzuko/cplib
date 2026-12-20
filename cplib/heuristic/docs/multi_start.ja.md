<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.multi_start

[English](multi_start.md)

[パッケージガイド](../README.ja.md) · [ソース](../multi_start.py)

[`MultiStartResult`](#multistartresult) · [`MultiStart`](#multistart)

## `MultiStartResult`

[ソース](../multi_start.py#L16)

完了した各探索の最良解と集計結果。

```python
MultiStartResult(
    best_state: StateT,
    best_score: float,
    best_seed: int,
    scores: tuple[float, ...],
    iterations: int,
    accepted_moves: int,
)
```

| 属性 | 説明 |
| --- | --- |
| `best_state` | すべての探索を通じた最良解。 |
| `best_score` | ``best_state`` のスコア。 |
| `best_seed` | 最良スコアを最初に達成した探索のシード。 |
| `scores` | 完了した各探索の最良スコアをシード順に並べたもの。 |
| `iterations` | 全探索の試行回数の合計。 |
| `accepted_moves` | 全探索の受理回数の合計。 |

**空間計算量** — 完了した探索の数を R として、解を除き O(R)。

## `MultiStart`

[メソッド](#multistart-メソッド) · [ソース](../multi_start.py#L39)

総反復回数や制限時間を独立した複数の局所探索に配分します。

各探索には連番のシードを渡し、制限時間がある場合は探索ごとに新しいタイマーも渡します。コールバック内で初期解と乱数生成器を新たに作成してください。

```python
MultiStart(starts: int, *, seed: int = 0, maximize: bool = True)
```

探索の回数と順序を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `starts` | `int` | 独立した探索の最大回数。 |
| `seed` | `int` | 最初の探索に使う乱数シード。 |
| `maximize` | `bool` | スコアの高い方を優先するかどうか。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | starts が正でない場合。 |

**構築時間** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import MultiStart

from cplib.heuristic import AnnealingSchedule, SimulatedAnnealing
def solve(seed, iterations, timer):
    solver = SimulatedAnnealing(float, lambda x, r: x+1, AnnealingSchedule(2, 1))
    return solver.run(seed, iterations, timer=timer)
result = MultiStart(3, seed=10).run(solve, iterations=8)
result.scores, result.best_seed  # => ((13.0, 14.0, 14.0), 11)
```

### `MultiStart` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`run`](#multistartrun) | 順に探索を実行し、同点の場合は最初に見つけた解を残します。 | 探索の数を R として、O(R) にコールバックとコピーのコストを加えたもの。 |

### `MultiStart.run`

[MultiStart のメソッド](#multistart-メソッド) · [ソース](../multi_start.py#L78)

```python
run(
    search: Callable[[int, int | None, TimeManager | None], AnnealingResult[StateT]],
    iterations: int | None = None,
    *,
    timer: TimeManager | None = None,
    copy_state: Callable[[StateT], StateT] | None = None,
) -> MultiStartResult[StateT] | None
```

順に探索を実行し、同点の場合は最初に見つけた解を残します。

反復回数は均等に配分し、余りは最初の探索から順に 1 回ずつ割り当てます。時間は開始時点の残り時間を残りの探索数で割って配分します。コールバック側で両方の上限を守ってください。時間を超過すると後続の探索を省く場合があります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `search` | `Callable[[int, int \| None, TimeManager \| None], AnnealingResult[StateT]]` | シード、反復回数の上限、各探索のタイマーを受け取る関数。後ろの 2 つは run または run_moves に渡してください。 |
| `iterations` | `int \| None` | 全探索を通じた試行回数の上限を正の整数で指定します。有限の制限時間がない場合は必須です。 |
| `timer` | `TimeManager \| None` | 全探索で共有するタイマー。省略可能です。 |
| `copy_state` | `Callable[[StateT], StateT] \| None` | コールバックが可変の状態を使い回す場合に、最良解を更新するたびにコピーする関数。 |

**戻り値** — 集計結果。初回の探索前に期限を過ぎた場合は None。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 探索の上限が不正な場合、または最良スコアが有限でない場合。 |

**時間計算量** — 探索の数を R として、O(R) にコールバックとコピーのコストを加えたもの。

**空間計算量** — 解とコールバックの使用領域を除いて O(R)。
