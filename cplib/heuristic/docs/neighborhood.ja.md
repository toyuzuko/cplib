<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.neighborhood

[English](neighborhood.md)

[パッケージガイド](../README.ja.md) · [ソース](../neighborhood.py)

[`Move`](#move) · [`Neighborhood`](#neighborhood)

## `Move`

[メソッド](#move-メソッド) · [ソース](../neighborhood.py#L37)

局所探索で取り消し可能な操作を定義するプロトコル。

各操作には、状態を変更する `apply`、その変更を取り消す `revert`、適用時のスコアの増減を表す `score_delta` が必要です。`Neighborhood` は `apply` の直後に `score_delta` を加え、`revert` の直後に同じ値を引きます。どちらの時点でも `score_delta` は適用時の増減を返してください。操作が重なる場合は、後から適用した操作から順に取り消します。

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

[Move のメソッド](#move-メソッド) · [ソース](../neighborhood.py#L69)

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

[Move のメソッド](#move-メソッド) · [ソース](../neighborhood.py#L87)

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

[Move のメソッド](#move-メソッド) · [ソース](../neighborhood.py#L105)

```python
score_delta() -> float
```

操作を適用したときのスコアの変化量を返します。

**戻り値** — 操作を適用したときの符号付きのスコア変化量。適用後も取り消し後も同じ値を返します。

**時間計算量** — 具体的な操作の実装に依存します。

**空間計算量** — 具体的な操作の実装に依存します。

## `Neighborhood`

[メソッド](#neighborhood-メソッド) · [ソース](../neighborhood.py#L122)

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
| [`revert`](#neighborhoodrevert) | ``move`` を取り消し、キャッシュされたスコアを更新します。 | ``O(cost(move))`` |

### `Neighborhood.apply`

[Neighborhood のメソッド](#neighborhood-メソッド) · [ソース](../neighborhood.py#L155)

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

### `Neighborhood.revert`

[Neighborhood のメソッド](#neighborhood-メソッド) · [ソース](../neighborhood.py#L176)

```python
revert(move: Move[StateT]) -> float
```

``move`` を取り消し、キャッシュされたスコアを更新します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `move` | `Move[StateT]` | 取り消す対象の可逆な操作。 |

**戻り値** — 操作を取り消した後のスコア。

**時間計算量**

- ``O(cost(move))``

**空間計算量** — 操作のコールバックが使う領域を除いて O(1)。
