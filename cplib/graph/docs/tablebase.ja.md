<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.graph.tablebase

[English](tablebase.md)

[パッケージガイド](../README.ja.md) · [ソース](../tablebase.py)

[`Evaluation`](#evaluation) · [`Tablebase`](#tablebase) · [`RetrogradeSolver`](#retrogradesolver)

## `Evaluation`

[ソース](../tablebase.py#L15)

手番側から見た評価値です。

```python
Evaluation(outcome: int, distance: int)
```

| 属性 | 説明 |
| --- | --- |
| `outcome` | 勝ち (1)、引き分け (0)、負け (-1)。 |
| `distance` | 勝つ側が最短、負ける側が最長を選んだときの決着までの手数。引き分けは -1。 |

**空間計算量** — O(1)

## `Tablebase`

[メソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L30)

圧縮した局面評価表を使って最善手や勝敗を調べます。

各手は遷移先の ID で識別します。手番やルールに影響する履歴も状態 ID に含めてください。手の生成規則は解析時と同じものを使います。

```python
Tablebase(
    codes: array[int],
    successors: Callable[[int], Iterable[int]] | None = None,
    *,
    explicit_winner: bool = False,
)
```

圧縮済みの値を参照します。通常は solve または load で取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `codes` | `array[int]` | 解析表と共有する符号なし整数配列。0 は対象外、1 は引き分け、2 は終局の引き分け。それ以外は手数に 3 を足した値で、手数が奇数なら勝ちです。 |
| `successors` | `Callable[[int], Iterable[int]] \| None` | 終局以外の局面から手を生成する関数。 |
| `explicit_winner` | `bool` | 手数の代わりに、手数を 2 倍して勝ちなら 1 を加えた値を符号化します。 |

**構築時間** — O(1)

**空間計算量** — O(n)

**使用例**

```python
from cplib.graph import RetrogradeSolver

solver = RetrogradeSolver(4, lambda i: range(i), lambda i: range(i+1, 4))
table = solver.solve()
table.probe(3)  # => Evaluation(outcome=1, distance=1)
table.principal_variation(3)  # => [3, 0]
```

### `Tablebase` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`close`](#tablebaseclose) | メモリマップを解放します。 | O(1) |
| [`save`](#tablebasesave) | コールバックを除く評価値と符号化情報をファイルに保存し、保存先をアトミックに置き換えます。 | O(n) |
| [`load`](#tablebaseload) | 保存した解析表を読み取り専用でメモリにマップします。 | O(1) |
| [`probe`](#tablebaseprobe) | 状態の値を調べます。列挙した集合の外なら None を返します。 | O(1) |
| [`evaluate_moves`](#tablebaseevaluate_moves) | 各手の評価を現在の手番側から求めます。 | 手の数を d として O(d)。 |
| [`best_moves`](#tablebasebest_moves) | 最善手の遷移先を列挙順にすべて返します。 | 手の数を d として O(d)。 |
| [`best_move`](#tablebasebest_move) | 列挙順で最初の最善手の遷移先を返します。終局なら None。 | 手の数を d として O(d)。 |
| [`principal_variation`](#tablebaseprincipal_variation) | 終局または既出の局面に到達するまで、列挙順で最初の最善手をたどります。 | 訪問局面数を k、調べた手の総数を e として O(k + e)。 |
| [`validate`](#tablebasevalidate) | 順方向の手と終局判定だけを使って全評価値を検査します。 | O(n + m) |
| [`__len__`](#tablebase__len__) | 解析対象外の状態も含む ID の総枠数を返します。 | O(1) |
| [`__enter__`](#tablebase__enter__) | with 文で使う解析表を返します。 | O(1) |
| [`__exit__`](#tablebase__exit__) | コンテキストを抜けるときにメモリマップを解放します。 | O(1) |

### `Tablebase.close`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L101)

```python
close() -> None
```

メモリマップを解放します。メモリ上に直接構築した表は引き続き使えます。

**時間計算量** — O(1)

### `Tablebase.save`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L112)

```python
save(path: str | Path) -> None
```

コールバックを除く評価値と符号化情報をファイルに保存し、保存先をアトミックに置き換えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `path` | `str \| Path` | 保存先ファイル。 |

**時間計算量** — O(n)

### `Tablebase.load`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L135)

```python
Tablebase.load(path: str | Path, successors: Callable[[int], Iterable[int]] | None = None) -> Tablebase
```

保存した解析表を読み取り専用でメモリにマップします。コンテキストマネージャーを使って閉じてください。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `path` | `str \| Path` | 実行環境と同じバイト順の解析表ファイル。 |
| `successors` | `Callable[[int], Iterable[int]] \| None` | 解析時の合法手生成関数。評価値の照会だけなら省略できます。 |

**戻り値** — ファイルを参照する解析表。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 形式、バイト順、ファイルサイズのいずれかが不正な場合。 |

**時間計算量** — O(1)

### `Tablebase.probe`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L176)

```python
probe(state: int) -> Evaluation | None
```

状態の値を調べます。列挙した集合の外なら None を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 表の範囲内の整数 ID。 |

**戻り値** — 勝敗と手数。対象外の状態は None。

**時間計算量** — O(1)

### `Tablebase.evaluate_moves`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L206)

```python
evaluate_moves(state: int) -> list[tuple[int, Evaluation]]
```

各手の評価を現在の手番側から求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 解析対象の状態 ID。 |

**戻り値** — 各手について、遷移先とその手を含めた評価値の組を、手の生成順に並べたリスト。

**時間計算量** — 手の数を d として O(d)。

### `Tablebase.best_moves`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L226)

```python
best_moves(state: int) -> list[int]
```

最善手の遷移先を列挙順にすべて返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 解析対象の状態 ID。 |

**時間計算量** — 手の数を d として O(d)。

### `Tablebase.best_move`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L238)

```python
best_move(state: int) -> int | None
```

列挙順で最初の最善手の遷移先を返します。終局なら None。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 解析対象の状態 ID。 |

**時間計算量** — 手の数を d として O(d)。

### `Tablebase.principal_variation`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L250)

```python
principal_variation(state: int) -> list[int]
```

終局または既出の局面に到達するまで、列挙順で最初の最善手をたどります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 解析対象の初期状態 ID。 |

**戻り値** — 両端を含む状態 ID の列。

**時間計算量** — 訪問局面数を k、調べた手の総数を e として O(k + e)。

### `Tablebase.validate`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L273)

```python
validate(terminal: Callable[[int], int | None] | None = None) -> None
```

順方向の手と終局判定だけを使って全評価値を検査します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `terminal` | `Callable[[int], int \| None] \| None` | 解析時と同じ終局判定関数。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 最適プレイと評価値が一致しないか、遷移先が表にない場合。 |

**時間計算量** — O(n + m)

### `Tablebase.__len__`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L77)

```python
__len__() -> int
```

解析対象外の状態も含む ID の総枠数を返します。

**時間計算量** — O(1)

### `Tablebase.__enter__`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L85)

```python
__enter__() -> Tablebase
```

with 文で使う解析表を返します。

**時間計算量** — O(1)

### `Tablebase.__exit__`

[Tablebase のメソッド](#tablebase-メソッド) · [ソース](../tablebase.py#L93)

```python
__exit__(*args: object) -> None
```

コンテキストを抜けるときにメモリマップを解放します。

**時間計算量** — O(1)

## `RetrogradeSolver`

[メソッド](#retrogradesolver-メソッド) · [ソース](../tablebase.py#L309)

辺を保存せずに、暗黙グラフで表した有限の交互手番ゲームを解きます。

ID は [0, size) の整数です。無限に続く対局は引き分けです。順方向と逆方向のそれぞれで、同じ隣接頂点は 1 回だけ数えます。終局でない親とその子を結ぶ辺が、順方向と逆方向で一致する必要があります。評価値と残り候補数に最初は各状態 1 バイトずつを使い、必要に応じてそれぞれの配列の要素幅を広げます。

```python
RetrogradeSolver(
    size: int,
    successors: Callable[[int], Iterable[int]],
    predecessors: Callable[[int], Iterable[int]],
    terminal: Callable[[int], int | None] | None = None,
)
```

状態空間と手の生成関数を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `size` | `int` | 状態 ID の総枠数。 |
| `successors` | `Callable[[int], Iterable[int]]` | 終局以外の状態から遷移先を列挙します。 |
| `predecessors` | `Callable[[int], Iterable[int]]` | 子の出次数が 0 の場合も含めて、親の ID をすべて列挙します。 |
| `terminal` | `Callable[[int], int \| None] \| None` | 終局なら 1、0、-1 のいずれか、それ以外は None を返します。指定のない出次数 0 の状態は負けです。 |

**構築時間** — O(1)

**空間計算量** — 状態 ID の総枠数を n として O(n)。

**使用例**

```python
from cplib.graph import RetrogradeSolver

solver = RetrogradeSolver(6, lambda i: range(max(0, i-2), i),
                          lambda i: range(i+1, min(6, i+3)))
solver.enumerate(4)  # => 5
table = solver.solve()
table.probe(4), table.probe(5)  # => (Evaluation(outcome=1, distance=3), None)
```

### `RetrogradeSolver` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`enumerate`](#retrogradesolverenumerate) | 次の解析を指定した 1 つの初期状態から到達可能な状態に限定します。 | 状態 ID の総枠数を n、生成した辺数を m として O(n + m)。 |
| [`solve`](#retrogradesolversolve) | 全 ID または直前に列挙した部分集合を解析します。 | 状態 ID の総枠数を n、生成した辺数を m として期待 O(n + m)。 |
| [`save`](#retrogradesolversave) | 最後に解析した表を保存します。 | O(n) |

### `RetrogradeSolver.enumerate`

[RetrogradeSolver のメソッド](#retrogradesolver-メソッド) · [ソース](../tablebase.py#L391)

```python
enumerate(initial_state: int) -> int
```

次の解析を指定した 1 つの初期状態から到達可能な状態に限定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `initial_state` | `int` | 初期状態。指定した終局では列挙を打ち切ります。 |

**戻り値** — 到達した異なる状態の数。

**時間計算量** — 状態 ID の総枠数を n、生成した辺数を m として O(n + m)。

### `RetrogradeSolver.solve`

[RetrogradeSolver のメソッド](#retrogradesolver-メソッド) · [ソース](../tablebase.py#L423)

```python
solve() -> Tablebase
```

全 ID または直前に列挙した部分集合を解析します。

**戻り値** — 勝敗と手数を圧縮して保持し、必要なときに手を生成する解析表。

**時間計算量** — 状態 ID の総枠数を n、生成した辺数を m として期待 O(n + m)。

**空間計算量** — O(n)

### `RetrogradeSolver.save`

[RetrogradeSolver のメソッド](#retrogradesolver-メソッド) · [ソース](../tablebase.py#L489)

```python
save(path: str | Path) -> None
```

最後に解析した表を保存します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `path` | `str \| Path` | 保存先ファイル。 |

| 例外 | 説明 |
| --- | --- |
| `RuntimeError` | 利用できる解析結果がない場合。 |

**時間計算量** — O(n)
