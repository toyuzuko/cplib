<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.simulated_annealing

[English](simulated_annealing.md)

[パッケージガイド](../README.ja.md) · [ソース](../simulated_annealing.py)

[`AnnealingSchedule`](#annealingschedule) · [`AnnealingResult`](#annealingresult) · [`SimulatedAnnealing`](#simulatedannealing)

## `AnnealingSchedule`

[メソッド](#annealingschedule-メソッド) · [ソース](../simulated_annealing.py#L44)

焼きなまし法の冷却スケジュール。

開始温度と終了温度の間で指数関数的な補間を行います。

```python
AnnealingSchedule(start_temp: float, end_temp: float)
```

| 属性 | 説明 |
| --- | --- |
| `start_temp` | 反復 0 で使う温度。 |
| `end_temp` | 最後の反復で使う温度。 |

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

[AnnealingSchedule のメソッド](#annealingschedule-メソッド) · [ソース](../simulated_annealing.py#L75)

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

[ソース](../simulated_annealing.py#L117)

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

## `SimulatedAnnealing`

[メソッド](#simulatedannealing-メソッド) · [ソース](../simulated_annealing.py#L150)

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

[SimulatedAnnealing のメソッド](#simulatedannealing-メソッド) · [ソース](../simulated_annealing.py#L230)

```python
run(initial_state: StateT, iterations: int) -> AnnealingResult[StateT]
```

初期状態から焼きなまし法を実行します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `initial_state` | `StateT` | 初期解。 |
| `iterations` | `int` | 試行する近傍への遷移の回数。 |

**戻り値** — 探索中に見つけた最良の状態を含む実行結果。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``iterations`` が正でない場合、または evaluate が有限でないスコアを返す場合。 |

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
