<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic

[English](README.md)

`cplib.heuristic` には、ヒューリスティック探索や最適化に使う機能が揃っています。

シグネチャ、使用例、計算量については[API リファレンス](#api-リファレンス)を参照してください。

## 探索戦略の選び方

- 解を段階的に組み立てる場合は [`BeamSearch`](docs/beam_search.ja.md#beamsearch) を使います。各深さで、評価の高い候補を指定したビーム幅まで残します。幅を広げると、評価回数とメモリ使用量が増えます。
- 完成した解に変更を加えられる場合は [`SimulatedAnnealing`](docs/simulated_annealing.ja.md#simulatedannealing) を使います。スコアが悪化する変更の受理しやすさは、温度の推移によって変わります。
- 探索ループを自分で書く場合は、変更とその取り消しを [`Move`](docs/neighborhood.ja.md#move) に実装し、[`Neighborhood`](docs/neighborhood.ja.md#neighborhood) でスコアを管理します。

## クイックスタート

0 と 1 からなる文字列を 1 文字ずつ作ります。これまでに決めた文字のうち、目標の文字列と同じ位置で一致する文字の数をスコアとします。既定では高いスコアを優先するので、深さ 3 では 3 文字すべてが一致する候補が最良の解になります。

```python
from cplib.heuristic import BeamSearch

target = "101"
solver = BeamSearch(
    expand=lambda prefix: (prefix + "0", prefix + "1"),
    evaluate=lambda prefix: float(sum(a == b for a, b in zip(prefix, target))),
    beam_width=2,
)
result = solver.search(initial_states=[""], max_depth=len(target))
assert result.best_state == target
assert result.best_score == 3.0
```

同じ条件で結果を比較するには、[`random`](docs/random.ja.md) で使う乱数のシードと探索の反復回数を固定します。制限時間がある場合は、バッチの合間に [`TimeManager.remaining`](docs/time_manager.ja.md#timemanagerremaining) で残り時間を確認し、最後のバッチの処理と結果の出力に必要な時間を確保してください。

## API リファレンス

### [`beam_search.py`](docs/beam_search.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`BeamSearchResult`](docs/beam_search.ja.md#beamsearchresult) | class | ビーム探索の実行結果の概要。 |
| [`BeamSearch`](docs/beam_search.ja.md#beamsearch) | class | 再利用可能なビーム探索ソルバー。 |

### [`neighborhood.py`](docs/neighborhood.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`Move`](docs/neighborhood.ja.md#move) | class | 局所探索で取り消し可能な操作を定義するプロトコル。 |
| [`Neighborhood`](docs/neighborhood.ja.md#neighborhood) | class | 変更可能な状態と現在のスコアを一緒に管理します。 |

### [`random.py`](docs/random.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`SplitMix64`](docs/random.ja.md#splitmix64) | class | 64 ビット版の SplitMix64 擬似乱数生成器。 |
| [`XorShift`](docs/random.ja.md#xorshift) | class | xorshift128+ 擬似乱数生成器。 |
| [`XorShift32`](docs/random.ja.md#xorshift32) | class | 周期が 2**32 - 1 の Marsaglia xorshift32 アルゴリズム。 |

### [`simulated_annealing.py`](docs/simulated_annealing.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`AnnealingSchedule`](docs/simulated_annealing.ja.md#annealingschedule) | class | 焼きなまし法の冷却スケジュール。 |
| [`AnnealingResult`](docs/simulated_annealing.ja.md#annealingresult) | class | 焼きなまし法の実行結果。 |
| [`SimulatedAnnealing`](docs/simulated_annealing.ja.md#simulatedannealing) | class | 再利用可能な焼きなまし法のソルバー。 |

### [`time_manager.py`](docs/time_manager.ja.md)

| API | 種類 | 概要 |
| --- | --- | --- |
| [`TimeManager`](docs/time_manager.ja.md#timemanager) | class | 制限時間を設定し、経過時間を管理します。 |
