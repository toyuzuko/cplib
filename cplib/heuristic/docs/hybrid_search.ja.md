<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.hybrid_search

[English](hybrid_search.md)

[パッケージガイド](../README.ja.md) · [ソース](../hybrid_search.py)

[`hybrid_search`](#hybrid_search)

## `hybrid_search`

[ソース](../hybrid_search.py#L15)

完全な解を構築し、取り消し可能な操作で改善します。

制限時間を過ぎていても構築関数を 1 回呼び出します。途中までの経路は完成させ、実際の目的関数で採点してから返してください。局所探索は進捗 0 から始め、reserve を除いた残り時間を使います。各段階でタイマーを確認してください。処理中の層や一括処理の分だけ時間を超過することがあります。

```python
hybrid_search(
    construct: Callable[[TimeManager | None], Neighborhood[StateT]],
    solver: Annealer | HillClimbing,
    generate_move: Callable[[StateT, AnnealingRng], Move[StateT]] | NeighborhoodSelector[StateT],
    iterations: int | None = None,
    *,
    copy_state: Callable[[StateT], StateT],
    timer: TimeManager | None = None,
    construction_ratio: float = 0.3,
    reserve: float = 0.0,
    check_interval: int = 1,
    stats: SearchStats | None = None,
) -> AnnealingResult[StateT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `construct` | `Callable[[TimeManager \| None], Neighborhood[StateT]]` | 構築用タイマーまたは None を受け取り、実行可能な状態とそのスコアを返す関数。 |
| `solver` | `Annealer \| HillClimbing` | 最適化の方向を設定した局所探索ソルバー。 |
| `generate_move` | `Callable[[StateT, AnnealingRng], Move[StateT]] \| NeighborhoodSelector[StateT]` | 近傍生成関数、または重みに応じて近傍を選ぶセレクター。 |
| `iterations` | `int \| None` | 局所探索で試す操作数の上限（正の整数）。有限の制限時間がない場合は必須です。 |
| `copy_state` | `Callable[[StateT], StateT]` | 解の独立したコピーを作る関数。 |
| `timer` | `TimeManager \| None` | 全探索で共有するタイマー。省略可能です。 |
| `construction_ratio` | `float` | 利用可能な時間のうち構築に割り当てる割合。0 以上 1 以下で指定します。 |
| `reserve` | `float` | 後処理と出力のために確保する秒数。 |
| `check_interval` | `int` | 時計を確認する間隔を局所探索の操作数で指定します（正の整数）。 |
| `stats` | `SearchStats \| None` | 局所探索のみを対象とする統計（省略可）。 |

**戻り値**

初期解も候補に含めた局所探索の結果。操作を試す時間がなければ初期解が選ばれます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 探索の上限が不正な場合、またはスコアや差分が有限でない場合。 |

**時間計算量** — O(1) に構築と run_moves の実行時間を加えたもの。

**空間計算量** — 各探索と解のコピーを除いて O(1) です。

**使用例**

```python
from cplib.heuristic import HillClimbing, Neighborhood, hybrid_search

from cplib.heuristic import BeamSearch
class Add:
    def apply(self, state):
        state[0] += 1
    def revert(self, state):
        state[0] -= 1
    def score_delta(self):
        return 1
def build(phase):
    beam = BeamSearch(lambda x: (x + 1, x + 2), float, 2)
    result = beam.search([0], 3, return_last=True, timer=phase)
    return Neighborhood([result.best_state], result.best_score)
result = hybrid_search(build, HillClimbing(), lambda s, r: Add(), 4, copy_state=list.copy)
result.best_state, result.iterations  # => ([10], 4)
```
