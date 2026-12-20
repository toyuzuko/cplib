<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.simulated_annealing

[English](simulated_annealing.md)

[パッケージガイド](../README.ja.md) · [ソース](../simulated_annealing.py)

[`AnnealingSchedule`](#annealingschedule) · [`AnnealingResult`](#annealingresult) · [`Annealer`](#annealer) · [`HillClimbing`](#hillclimbing) · [`SimulatedAnnealing`](#simulatedannealing)

## `AnnealingSchedule`

[メソッド](#annealingschedule-メソッド) · [ソース](../simulated_annealing.py#L41)

焼きなまし法の冷却スケジュール。

開始温度と終了温度の間で指数関数的な補間を行います。

```python
AnnealingSchedule(start_temp: float, end_temp: float)
```

| 属性 | 説明 |
| --- | --- |
| `start_temp` | 進捗率が 0 のときの温度。 |
| `end_temp` | 進捗率が 1 のときの温度。 |

**使用例**

```python
from cplib.heuristic import AnnealingSchedule

schedule = AnnealingSchedule(start_temp=10.0, end_temp=0.1)
round(schedule.temperature(0.0), 1)  # => 10.0
round(schedule.temperature(1.0), 1)  # => 0.1
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの温度が 0 以下、または有限でない場合。 |

**空間計算量** — O(1)

### `AnnealingSchedule` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`temperature`](#annealingscheduletemperature) | [0, 1] の範囲に正規化された進捗値における温度を返します。 | ``O(1)`` |

### `AnnealingSchedule.temperature`

[AnnealingSchedule のメソッド](#annealingschedule-メソッド) · [ソース](../simulated_annealing.py#L72)

```python
temperature(progress: float) -> float
```

[0, 1] の範囲に正規化された進捗値における温度を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `progress` | `float` | 探索の進捗率。[0, 1] の範囲外の値は近い方の端点に丸めます。 |

**戻り値**

指定した進捗率における、正で有限の温度。進捗率が両端の値なら、対応する設定温度をそのまま返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 進捗率が NaN の場合。負の無限大は 0、正の無限大は 1 として扱います。 |

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

## `AnnealingResult`

[ソース](../simulated_annealing.py#L114)

焼きなまし法の実行結果。

```python
AnnealingResult(
    best_state: StateT,
    best_score: float,
    current_state: StateT,
    current_score: float,
    accepted_moves: int,
    iterations: int,
)
```

| 属性 | 説明 |
| --- | --- |
| `best_state` | 探索中に見つかった最良の状態。 |
| `best_score` | ``best_state`` のスコア。 |
| `current_state` | 実行終了時の状態。 |
| `current_score` | ``current_state`` のスコア。 |
| `accepted_moves` | 受理した近傍への遷移の回数。 |
| `iterations` | 試行された遷移の回数。 |

焼きなまし法ではスコアが一時的に悪化する遷移も受理するため、最良の状態と最終状態が異なることがあります。

**空間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import AnnealingSchedule, SimulatedAnnealing

solver = SimulatedAnnealing(float, lambda x, rng: x + 1, AnnealingSchedule(2, 1))
result = solver.run(initial_state=0, iterations=3)
result.best_state, result.accepted_moves  # => (3, 3)
```

## `Annealer`

[メソッド](#annealer-メソッド) · [ソース](../simulated_annealing.py#L260)

自分で書いた焼きなましのループで、操作ごとに受理するかを判定します。

最大化でも最小化でも、スコアの変化量をそのまま渡します。受理判定で乱数を使うのは悪化する場合だけです。結果を再現するには、近傍の生成にも同じ乱数生成器を使います。

```python
Annealer(
    start_temp: float,
    end_temp: float,
    *,
    maximize: bool = True,
    rng: AnnealingRng | None = None,
)
```

指数冷却の温度と最適化の方向を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `start_temp` | `float` | 進捗率が 0 のときの温度。 |
| `end_temp` | `float` | 進捗率が 1 のときの温度。 |
| `maximize` | `bool` | スコアの高い方を優先するかどうか。 |
| `rng` | `AnnealingRng \| None` | 乱数生成器。既定では新しい random.Random インスタンスが使用されます。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの温度が 0 以下、または有限でない場合。 |

**構築時間** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import Annealer

from cplib.heuristic.random import SplitMix64
annealer = Annealer(10.0, 0.1, maximize=False, rng=SplitMix64(0))
annealer.accept(-5.0, 0.5)  # => True
```

### `Annealer` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`accept`](#annealeraccept) | 提案されたスコアの変化を受理するか判定します。 | O(1) |
| [`run_moves`](#annealerrun_moves) | 取り消し可能な操作と差分評価で、状態を直接更新しながら探索します。 | 試行回数を I、最良解の更新回数を B として O(I * C_move + (1 + B) * C_copy)。C_move には近傍の選択と重みの更新のコストも含めます。 |

### `Annealer.accept`

[Annealer のメソッド](#annealer-メソッド) · [ソース](../simulated_annealing.py#L302)

```python
accept(delta: float, progress: float) -> bool
```

提案されたスコアの変化を受理するか判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `delta` | `float` | 最小化の場合も、候補のスコアから現在のスコアを引いた値。 |
| `progress` | `float` | 探索の進捗率。[0, 1] の範囲外の値は近い方の端点に丸めます。 |

**戻り値** — 改善と同点なら True。悪化幅が d の遷移を受理する確率は exp(-d/T) です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | delta が有限でない場合、または progress が NaN の場合。 |

**時間計算量** — O(1)

### `Annealer.run_moves`

[Annealer のメソッド](#annealer-メソッド) · [ソース](../simulated_annealing.py#L185)

```python
run_moves(
    current: Neighborhood[StateT],
    generate_move: Callable[[StateT, AnnealingRng], Move[StateT]] | NeighborhoodSelector[StateT],
    iterations: int | None = None,
    *,
    copy_state: Callable[[StateT], StateT],
    timer: TimeManager | None = None,
    check_interval: int = 1,
    stats: SearchStats | None = None,
) -> AnnealingResult[StateT]
```

取り消し可能な操作と差分評価で、状態を直接更新しながら探索します。

初期解と、最良スコアを更新したときの解だけをコピーします。棄却時には変更前のスコアに正確に戻します。制限時間が有限なら経過時間から進捗率を求め、iterations を指定するとその回数を上限とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `current` | `Neighborhood[StateT]` | 変更可能な状態と初期スコア。直接更新されます。 |
| `generate_move` | `Callable[[StateT, AnnealingRng], Move[StateT]] \| NeighborhoodSelector[StateT]` | 近傍生成関数、または重みに応じて近傍を選ぶセレクター。 |
| `iterations` | `int \| None` | 試行回数の上限を正の整数で指定します。有限の制限時間がない場合は必須です。 |
| `copy_state` | `Callable[[StateT], StateT]` | 解の独立したコピーを作る関数。 |
| `timer` | `TimeManager \| None` | 省略可能なタイマー。すでに期限に達していれば試行回数は 0 です。 |
| `check_interval` | `int` | 時刻を確認する間隔を正の試行回数で指定します。最後のバッチの途中で期限を過ぎる場合があります。 |
| `stats` | `SearchStats \| None` | 呼び出しをまたいで累積する統計。省略可能です。 |

**戻り値** — 最良解のコピーと終了時の状態を含む結果。終了時の状態は current.state と同じオブジェクトです。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 探索の上限が不正な場合、またはスコアや差分が有限でない場合。 |

**時間計算量**

試行回数を I、最良解の更新回数を B として O(I * C_move + (1 + B) * C_copy)。C_move には近傍の選択と重みの更新のコストも含めます。

**空間計算量** — コールバックが管理する状態を除いて O(状態のサイズ)。

## `HillClimbing`

[メソッド](#hillclimbing-メソッド) · [ソース](../simulated_annealing.py#L326)

取り消し可能な操作で解を改善する山登り法。同点の遷移も許可できます。

Annealer と同じ引数で run_moves を呼び出し、両手法を比較できます。

```python
HillClimbing(
    *,
    maximize: bool = True,
    accept_equal: bool = False,
    rng: AnnealingRng | None = None,
)
```

山登り法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `maximize` | `bool` | スコアの高い方を優先するかどうか。 |
| `accept_equal` | `bool` | スコアが変化しない遷移も受理します。 |
| `rng` | `AnnealingRng \| None` | 乱数生成器。既定では新しい random.Random インスタンスが使用されます。 |

**構築時間** — O(1)

**空間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import HillClimbing

solver = HillClimbing(maximize=False)
solver.accept(-1.0), solver.accept(0.0), solver.accept(1.0)  # => (True, False, False)
```

### `HillClimbing` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`accept`](#hillclimbingaccept) | 改善する遷移を受理します。設定により同点の遷移も受理します。 | O(1) |
| [`run_moves`](#hillclimbingrun_moves) | 取り消し可能な操作と差分評価で、状態を直接更新しながら探索します。 | 試行回数を I、最良解の更新回数を B として O(I * C_move + (1 + B) * C_copy)。C_move には近傍の選択と重みの更新のコストも含めます。 |

### `HillClimbing.accept`

[HillClimbing のメソッド](#hillclimbing-メソッド) · [ソース](../simulated_annealing.py#L361)

```python
accept(delta: float, progress: float = 0.0) -> bool
```

改善する遷移を受理します。設定により同点の遷移も受理します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `delta` | `float` | 最小化の場合も、候補のスコアから現在のスコアを引いた値。 |
| `progress` | `float` | 山登り法では使用しません。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | delta が有限でない場合。 |

**時間計算量** — O(1)

### `HillClimbing.run_moves`

[HillClimbing のメソッド](#hillclimbing-メソッド) · [ソース](../simulated_annealing.py#L185)

```python
run_moves(
    current: Neighborhood[StateT],
    generate_move: Callable[[StateT, AnnealingRng], Move[StateT]] | NeighborhoodSelector[StateT],
    iterations: int | None = None,
    *,
    copy_state: Callable[[StateT], StateT],
    timer: TimeManager | None = None,
    check_interval: int = 1,
    stats: SearchStats | None = None,
) -> AnnealingResult[StateT]
```

取り消し可能な操作と差分評価で、状態を直接更新しながら探索します。

初期解と、最良スコアを更新したときの解だけをコピーします。棄却時には変更前のスコアに正確に戻します。制限時間が有限なら経過時間から進捗率を求め、iterations を指定するとその回数を上限とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `current` | `Neighborhood[StateT]` | 変更可能な状態と初期スコア。直接更新されます。 |
| `generate_move` | `Callable[[StateT, AnnealingRng], Move[StateT]] \| NeighborhoodSelector[StateT]` | 近傍生成関数、または重みに応じて近傍を選ぶセレクター。 |
| `iterations` | `int \| None` | 試行回数の上限を正の整数で指定します。有限の制限時間がない場合は必須です。 |
| `copy_state` | `Callable[[StateT], StateT]` | 解の独立したコピーを作る関数。 |
| `timer` | `TimeManager \| None` | 省略可能なタイマー。すでに期限に達していれば試行回数は 0 です。 |
| `check_interval` | `int` | 時刻を確認する間隔を正の試行回数で指定します。最後のバッチの途中で期限を過ぎる場合があります。 |
| `stats` | `SearchStats \| None` | 呼び出しをまたいで累積する統計。省略可能です。 |

**戻り値** — 最良解のコピーと終了時の状態を含む結果。終了時の状態は current.state と同じオブジェクトです。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 探索の上限が不正な場合、またはスコアや差分が有限でない場合。 |

**時間計算量**

試行回数を I、最良解の更新回数を B として O(I * C_move + (1 + B) * C_copy)。C_move には近傍の選択と重みの更新のコストも含めます。

**空間計算量** — コールバックが管理する状態を除いて O(状態のサイズ)。

## `SimulatedAnnealing`

[メソッド](#simulatedannealing-メソッド) · [ソース](../simulated_annealing.py#L381)

再利用可能な焼きなまし法のソルバー。

探索中に保持するのは現在の状態と最良の状態だけです。状態には可変・不変のどちらのオブジェクトも使えます。`copy_state` を省略する場合、近傍を生成する関数は入力や過去に返した状態を変更せず、独立した候補を返す必要があります。`copy_state` を指定した場合は、渡されたコピーを直接変更できます。

```python
SimulatedAnnealing(
    evaluate: Callable[[StateT], float],
    generate_neighbor: Callable[[StateT, AnnealingRng], StateT],
    schedule: AnnealingSchedule,
    maximize: bool = True,
    rng: AnnealingRng | None = None,
    copy_state: Callable[[StateT], StateT] | None = None,
)
```

探索を実行せずにソルバーを設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `evaluate` | `Callable[[StateT], float]` | 状態に対する有限なスコアを返す関数。 |
| `generate_neighbor` | `Callable[[StateT, AnnealingRng], StateT]` | 現在の状態（またはそのコピー）と指定した乱数生成器を受け取り、候補を返す関数。状態のコピーに関するクラスの説明を参照してください。 |
| `schedule` | `AnnealingSchedule` | 各温度が正かつ有限である温度スケジュール。 |
| `maximize` | `bool` | スコアの高い方を優先するかどうか。 |
| `rng` | `AnnealingRng \| None` | 乱数生成器。既定では新しい random.Random インスタンスが使用されます。 |
| `copy_state` | `Callable[[StateT], StateT] \| None` | 変更可能な状態の独立したコピーを作る関数（省略可）。 |

**構築時間** — O(1).

**構築時の空間計算量** — O(1)。参照されるコールバック関数と乱数生成器オブジェクトは含まない。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 温度が正かつ有限という条件を満たさない場合に ``AnnealingSchedule`` が送出します。 |

**空間計算量**

- コールバックが使う領域を除いて ``O(size of state)``。

**使用例**

```python
from cplib.heuristic import AnnealingSchedule, SimulatedAnnealing

import random
solver = SimulatedAnnealing[int](
    evaluate=lambda x: -float((x - 3) ** 2),
    generate_neighbor=lambda x, rng: max(0, min(6, x + rng.choice((-1, 1)))),
    schedule=AnnealingSchedule(start_temp=3.0, end_temp=0.1),
    rng=random.Random(1),
)
result = solver.run(initial_state=0, iterations=100)
result.best_state  # => 3
```

### `SimulatedAnnealing` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`run`](#simulatedannealingrun) | 初期状態から焼きなまし法を実行します。 | ``O(iterations * (C_eval + C_neighbor + C_copy))``。``C_eval`` は ``evaluate``、``C_neighbor`` は ``generate_neighbor``、``C_copy`` は指定した場合の ``copy_state`` の実行コストです。 |

### `SimulatedAnnealing.run`

[SimulatedAnnealing のメソッド](#simulatedannealing-メソッド) · [ソース](../simulated_annealing.py#L461)

```python
run(
    initial_state: StateT,
    iterations: int | None = None,
    *,
    timer: TimeManager | None = None,
    check_interval: int = 1,
    stats: SearchStats | None = None,
) -> AnnealingResult[StateT]
```

初期状態から焼きなまし法を実行します。

制限時間が有限なら経過時間に応じて冷却し、iterations を指定するとその回数を上限とします。回数だけで冷却する場合は最初の試行で進捗率 0、最後で 1 とします。1 回だけなら進捗率は 0 です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `initial_state` | `StateT` | 初期解。 |
| `iterations` | `int \| None` | 試行回数の上限を正の整数で指定します。有限の制限時間がない場合は必須です。 |
| `timer` | `TimeManager \| None` | 省略可能なタイマー。すでに期限に達していれば試行回数は 0 です。 |
| `check_interval` | `int` | 時刻を確認する間隔を正の試行回数で指定します。最後のバッチの途中で期限を過ぎる場合があります。 |
| `stats` | `SearchStats \| None` | 呼び出しをまたいで累積する統計。省略可能です。 |

**戻り値** — 探索中に見つけた最良の状態を含む実行結果。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 探索の上限が不正な場合、または evaluate が有限でないスコアを返す場合。 |

**時間計算量**

- ``O(iterations * (C_eval + C_neighbor + C_copy))``。``C_eval`` は ``evaluate``、``C_neighbor`` は ``generate_neighbor``、``C_copy`` は指定した場合の ``copy_state`` の実行コストです。

**空間計算量**

- コールバックが管理する状態を除いて ``O(size of state)``。

**使用例**

```python
from cplib.heuristic import AnnealingSchedule, SimulatedAnnealing

import random
solver = SimulatedAnnealing[int](
    evaluate=lambda x: -float((x - 2) ** 2),
    generate_neighbor=lambda x, rng: max(0, min(4, x + rng.choice((-1, 1)))),
    schedule=AnnealingSchedule(start_temp=2.0, end_temp=0.1),
    rng=random.Random(0),
)
solver.run(initial_state=0, iterations=80).best_state  # => 2
```
