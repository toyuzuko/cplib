<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.neighborhood

[English](neighborhood.md)

[パッケージガイド](../README.ja.md) · [ソース](../neighborhood.py)

[`Move`](#move) · [`Neighborhood`](#neighborhood)

## `Move`

[メソッド](#move-メソッド) · [ソース](../neighborhood.py#L37)

局所探索で取り消し可能な操作を定義するプロトコル。

各操作は状態を変更し、その変更を取り消し、適用時に加算するスコア差分を返せるようにします。変更前のスコアを指定しない場合、Neighborhood は apply 直後に足した差分と同じ値を revert 直後に取得して引きます。重なる操作は後から適用した順に取り消してください。

```python
class Move(Protocol[StateT_contra])
```

**空間計算量** — 具体的な操作の実装に依存します。

**使用例**

```python
from cplib.heuristic import Move

class Increment:
    def apply(self, state):
        state[0] += 1
    def revert(self, state):
        state[0] -= 1
    def score_delta(self):
        return 1.0
state, move = [4], Increment()
move.apply(state)
state, move.score_delta()  # => ([5], 1.0)
move.revert(state)
state  # => [4]
```

### `Move` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`apply`](#moveapply) | ``state`` に操作を適用します。 | 具体的な操作の実装に依存します。 |
| [`revert`](#moverevert) | ``state`` に適用した操作を取り消します。 | 具体的な操作の実装に依存します。 |
| [`score_delta`](#movescore_delta) | 操作を適用したときのスコアの変化量を返します。 | 具体的な操作の実装に依存します。 |

### `Move.apply`

[Move のメソッド](#move-メソッド) · [ソース](../neighborhood.py#L68)

```python
apply(state: StateT_contra) -> None
```

``state`` に操作を適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `StateT_contra` | 操作や探索によって変更する状態。 |

**戻り値** — None。状態をその場で変更します。

**時間計算量** — 具体的な操作の実装に依存します。

**空間計算量** — 具体的な操作の実装に依存します。

### `Move.revert`

[Move のメソッド](#move-メソッド) · [ソース](../neighborhood.py#L86)

```python
revert(state: StateT_contra) -> None
```

``state`` に適用した操作を取り消します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `StateT_contra` | 操作や探索によって変更する状態。 |

**戻り値** — None。状態をその場で元に戻します。

**時間計算量** — 具体的な操作の実装に依存します。

**空間計算量** — 具体的な操作の実装に依存します。

### `Move.score_delta`

[Move のメソッド](#move-メソッド) · [ソース](../neighborhood.py#L104)

```python
score_delta() -> float
```

操作を適用したときのスコアの変化量を返します。

**戻り値** — 操作を適用したときの符号付きのスコア変化量。適用後も取り消し後も同じ値を返します。

**時間計算量** — 具体的な操作の実装に依存します。

**空間計算量** — 具体的な操作の実装に依存します。

## `Neighborhood`

[メソッド](#neighborhood-メソッド) · [ソース](../neighborhood.py#L121)

変更可能な状態と現在のスコアを一緒に管理します。

現在の状態とスコアだけを管理し、``Move`` インスタンスを使って両方を更新します。

```python
Neighborhood(state: StateT, score: float)
```

| 属性 | 説明 |
| --- | --- |
| `state` | 変更可能な解の状態。 |
| `score` | 現在の解のスコア。 |

**空間計算量**

- ``O(1)``

**使用例**

```python
from cplib.heuristic import Neighborhood

class Push:
    def apply(self, state):
        state.append(3)
    def revert(self, state):
        state.pop()
    def score_delta(self):
        return 3.0
current = Neighborhood([1, 2], 3.0)
move = Push()
current.apply(move), current.state  # => (6.0, [1, 2, 3])
current.revert(move), current.state  # => (3.0, [1, 2])
```

### `Neighborhood` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`apply`](#neighborhoodapply) | ``move`` を適用し、キャッシュされたスコアを更新します。 | ``O(cost(move))`` |
| [`apply_delta`](#neighborhoodapply_delta) | 操作を適用してスコアを更新し、符号付きの差分そのものを返します。 | O(cost(move)) |
| [`revert`](#neighborhoodrevert) | ``move`` を取り消し、キャッシュされたスコアを更新します。 | ``O(cost(move))`` |

### `Neighborhood.apply`

[Neighborhood のメソッド](#neighborhood-メソッド) · [ソース](../neighborhood.py#L154)

```python
apply(move: Move[StateT]) -> float
```

``move`` を適用し、キャッシュされたスコアを更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `move` | `Move[StateT]` | 適用する、取り消し可能な操作。 |

**戻り値** — 操作を適用した後のスコア。

**時間計算量**

- ``O(cost(move))``

**空間計算量** — 操作のコールバックが使う領域を除いて O(1)。

### `Neighborhood.apply_delta`

[Neighborhood のメソッド](#neighborhood-メソッド) · [ソース](../neighborhood.py#L174)

```python
apply_delta(move: Move[StateT]) -> float
```

操作を適用してスコアを更新し、符号付きの差分そのものを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `move` | `Move[StateT]` | 適用する、取り消し可能な操作。 |

**戻り値** — スコアへの加算で丸めが生じる前に、操作が返した差分。

**時間計算量** — O(cost(move))

**空間計算量** — 操作のコールバックが使う領域を除いて O(1)。

### `Neighborhood.revert`

[Neighborhood のメソッド](#neighborhood-メソッド) · [ソース](../neighborhood.py#L194)

```python
revert(move: Move[StateT], *, previous_score: float | None = None) -> float
```

``move`` を取り消し、キャッシュされたスコアを更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `move` | `Move[StateT]` | 取り消す対象の可逆な操作。 |
| `previous_score` | `float \| None` | 操作の適用前に保存したスコア。指定すると差分を引かずに元の値に正確に戻します。 |

**戻り値** — 操作を取り消した後のスコア。

**時間計算量**

- ``O(cost(move))``

**空間計算量** — 操作のコールバックが使う領域を除いて O(1)。
