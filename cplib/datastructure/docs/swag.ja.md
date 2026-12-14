<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.datastructure.swag

[English](swag.md)

[パッケージガイド](../README.ja.md) · [ソース](../swag.py)

[`SlidingWindowAggregation`](#slidingwindowaggregation)

## `SlidingWindowAggregation`

[メソッド](#slidingwindowaggregation-メソッド) · [ソース](../swag.py#L8) · [AOJ · DSL_3_D](../../../test/aoj/DSL_3_D.test.py)

両端から操作できるスライディングウィンドウ集約構造。

両端から要素を追加・削除でき、ウィンドウ全体を定数時間で集約できます。

```python
SlidingWindowAggregation(op: Callable[[ValueT, ValueT], ValueT])
```

空のスライディングウィンドウを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `op` | `Callable[[ValueT, ValueT], ValueT]` | 結合的な集約演算（可換性は不要）。計算量は呼び出し O(1)、値サイズ一定を前提とします。 |

**構築時間** — O(1)

**使用例**

```python
from cplib.datastructure import SlidingWindowAggregation

swag = SlidingWindowAggregation[int](lambda a, b: a + b)
swag.push_back(1)
swag.push_back(2)
swag.push_back(3)
swag.all_prod()  # => 6
swag.pop_front()
swag.all_prod()  # => 5
```

**空間計算量** — O(n)

### `SlidingWindowAggregation` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`is_empty`](#slidingwindowaggregationis_empty) | ウィンドウが空かどうかを確認します。 | O(1) |
| [`push_front`](#slidingwindowaggregationpush_front) | ウィンドウの先頭に要素を追加します。 | O(1) |
| [`push_back`](#slidingwindowaggregationpush_back) | ウィンドウの末尾に要素を追加します。 | O(1) |
| [`pop_front`](#slidingwindowaggregationpop_front) | ウィンドウの先頭から要素を取り出します。 | 償却 O(1) 時間 |
| [`pop_back`](#slidingwindowaggregationpop_back) | ウィンドウの末尾から要素を取り出します。 | 償却 O(1) 時間 |
| [`all_prod`](#slidingwindowaggregationall_prod) | 空でないウィンドウのすべての要素を先頭から末尾に向かって集約します。 | O(1) |

### `SlidingWindowAggregation.is_empty`

[SlidingWindowAggregation のメソッド](#slidingwindowaggregation-メソッド) · [ソース](../swag.py#L50)

```python
is_empty() -> bool
```

ウィンドウが空かどうかを確認します。

**戻り値** — ウィンドウが空の場合は ``True``、それ以外の場合は ``False``。

**時間計算量** — O(1)

### `SlidingWindowAggregation.push_front`

[SlidingWindowAggregation のメソッド](#slidingwindowaggregation-メソッド) · [ソース](../swag.py#L62)

```python
push_front(x: ValueT) -> None
```

ウィンドウの先頭に要素を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `ValueT` | プッシュする要素。 |

**戻り値** — なし。

**時間計算量** — O(1)

### `SlidingWindowAggregation.push_back`

[SlidingWindowAggregation のメソッド](#slidingwindowaggregation-メソッド) · [ソース](../swag.py#L82)

```python
push_back(x: ValueT) -> None
```

ウィンドウの末尾に要素を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `ValueT` | プッシュする要素。 |

**戻り値** — なし。

**時間計算量** — O(1)

### `SlidingWindowAggregation.pop_front`

[SlidingWindowAggregation のメソッド](#slidingwindowaggregation-メソッド) · [ソース](../swag.py#L102)

```python
pop_front() -> None
```

ウィンドウの先頭から要素を取り出します。

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ウィンドウが空の場合。 |

**時間計算量** — 償却 O(1) 時間

### `SlidingWindowAggregation.pop_back`

[SlidingWindowAggregation のメソッド](#slidingwindowaggregation-メソッド) · [ソース](../swag.py#L139)

```python
pop_back() -> None
```

ウィンドウの末尾から要素を取り出します。

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ウィンドウが空の場合。 |

**時間計算量** — 償却 O(1) 時間

### `SlidingWindowAggregation.all_prod`

[SlidingWindowAggregation のメソッド](#slidingwindowaggregation-メソッド) · [ソース](../swag.py#L176)

```python
all_prod() -> ValueT
```

空でないウィンドウのすべての要素を先頭から末尾に向かって集約します。

**戻り値** — ウィンドウ内の全要素の集約値。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | ウィンドウが空の場合。単位元は保存しません。 |

**時間計算量** — O(1)
