<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.time_manager

[English](time_manager.md)

[パッケージガイド](../README.ja.md) · [ソース](../time_manager.py)

[`TimeManager`](#timemanager)

## `TimeManager`

[メソッド](#timemanager-メソッド) · [ソース](../time_manager.py#L25)

制限時間を設定し、経過時間を管理します。

```python
TimeManager(
    timeout_seconds: float,
    start_time: float | None = None,
    clock: Callable[[], float] | None = None,
)
```

タイムマネージャーを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `timeout_seconds` | `float` | 制限時間（秒、非負）。正の無限大なら時間制限はありません。 |
| `start_time` | `float \| None` | ``elapsed()`` 関数の基準点。省略した場合、インスタンス作成時の現在時刻が使用されます。 |
| `clock` | `Callable[[], float] \| None` | start_time と同じ基準で、時刻を秒単位の有限値として返す単調時計。既定では perf_counter を使います。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | timeout_seconds が負または NaN の場合、あるいは start_time の初期値（明示した値または時計から読み取った値）が有限でない場合。 |

**構築時間**

- ``O(1)``

**構築時の空間計算量**

- ``O(1)``

**初期化の例**

```python
from cplib.heuristic import TimeManager

tm = TimeManager(timeout_seconds=3.0, start_time=1.0, clock=lambda: 2.25)
round(tm.remaining(), 2)  # => 1.75
```

| 属性 | 説明 |
| --- | --- |
| `timeout_seconds (float)` | 秒単位で許可される最大経過時間。 |
| `start_time (float)` | ``elapsed()`` で使用される基準点。 |
| `clock (Callable[[], float])` | 現在時刻を秒単位で返す単調時計の関数。 |

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import TimeManager

tm = TimeManager(timeout_seconds=3.0, start_time=1.0, clock=lambda: 2.25)
round(tm.elapsed(), 2)  # => 1.25
round(tm.remaining(), 2)  # => 1.75
tm.is_timeout()  # => False
```

### `TimeManager` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`elapsed`](#timemanagerelapsed) | インスタンスの構築時点、または指定した ``start_time`` からの経過時間を返します。 | ``O(1)`` |
| [`remaining`](#timemanagerremaining) | 残り時間を非負の値で返します。 | ``O(1)`` |
| [`is_timeout`](#timemanageris_timeout) | 制限時間に達したかどうかを返します。 | ``O(1)`` |
| [`progress`](#timemanagerprogress) | 制限時間に対する経過時間の割合を [0, 1] に収めて返します。 | O(1) |
| [`remaining_ratio`](#timemanagerremaining_ratio) | 制限時間に対する残り時間の割合を [0, 1] に収めて返します。 | O(1) |
| [`reset`](#timemanagerreset) | 現在時刻を起点に同じ制限時間で計測を再開します。 | O(1) |
| [`subtimer`](#timemanagersubtimer) | 残り時間を上限とするフェーズを開始します。 | O(1) |

### `TimeManager.elapsed`

[TimeManager のメソッド](#timemanager-メソッド) · [ソース](../time_manager.py#L93)

```python
elapsed() -> float
```

インスタンスの構築時点、または指定した ``start_time`` からの経過時間を返します。

**戻り値**

経過時間（秒）。未来の時刻を start_time に指定した場合、その時刻に達するまでは負の値になります。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import TimeManager

tm = TimeManager(timeout_seconds=3.0, start_time=1.0, clock=lambda: 2.25)
round(tm.elapsed(), 2)  # => 1.25
```

### `TimeManager.remaining`

[TimeManager のメソッド](#timemanager-メソッド) · [ソース](../time_manager.py#L115)

```python
remaining() -> float
```

残り時間を非負の値で返します。

**戻り値** — 残り時間（秒）。下限を ``0.0`` とします。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import TimeManager

tm = TimeManager(timeout_seconds=3.0, start_time=1.0, clock=lambda: 2.25)
round(tm.remaining(), 2)  # => 1.75
```

### `TimeManager.is_timeout`

[TimeManager のメソッド](#timemanager-メソッド) · [ソース](../time_manager.py#L138)

```python
is_timeout() -> bool
```

制限時間に達したかどうかを返します。

**戻り値**

経過時間が ``timeout_seconds`` 以上なら ``True``、それ以外は ``False``。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import TimeManager

tm = TimeManager(timeout_seconds=3.0, start_time=1.0, clock=lambda: 4.25)
tm.is_timeout()  # => True
```

### `TimeManager.progress`

[TimeManager のメソッド](#timemanager-メソッド) · [ソース](../time_manager.py#L160)

```python
progress() -> float
```

制限時間に対する経過時間の割合を [0, 1] に収めて返します。

無制限の場合は常に 0、制限時間が 0 なら開始時刻に達した時点で 1 になります。

**時間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import TimeManager

TimeManager(4, start_time=2, clock=lambda: 3).progress()  # => 0.25
```

### `TimeManager.remaining_ratio`

[TimeManager のメソッド](#timemanager-メソッド) · [ソース](../time_manager.py#L181)

```python
remaining_ratio() -> float
```

制限時間に対する残り時間の割合を [0, 1] に収めて返します。

**時間計算量** — O(1)

### `TimeManager.reset`

[TimeManager のメソッド](#timemanager-メソッド) · [ソース](../time_manager.py#L189)

```python
reset() -> None
```

現在時刻を起点に同じ制限時間で計測を再開します。

**時間計算量** — O(1)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 時計が有限でない時刻を返す場合。 |

### `TimeManager.subtimer`

[TimeManager のメソッド](#timemanager-メソッド) · [ソース](../time_manager.py#L203)

```python
subtimer(seconds: float) -> TimeManager
```

残り時間を上限とするフェーズを開始します。

親子のタイマーは同じ時計を使います。上限は作成時に一度だけ計算します。どちらをリセットしても、そのタイマーは独立して新たに計測を始めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `seconds` | `float` | 希望する秒数。正の無限大も指定できます。 |

**戻り値** — 現在時刻から計測を開始する新しいタイマー。制限時間は親の残り時間が上限です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | seconds が負または NaN の場合、または時計が有限でない時刻を返す場合。 |

**時間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import TimeManager

timer = TimeManager(5, start_time=1, clock=lambda: 4)
timer.subtimer(3).timeout_seconds  # => 2
```
