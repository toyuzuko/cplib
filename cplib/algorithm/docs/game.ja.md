<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.algorithm.game

[English](game.md)

[パッケージガイド](../README.ja.md) · [ソース](../game.py)

[`grundy_number`](#grundy_number) · [`GameSearchResult`](#gamesearchresult) · [`minimax`](#minimax) · [`negamax`](#negamax) · [`AlphaBetaSearch`](#alphabetasearch) · [`ProofResult`](#proofresult) · [`ProofNumberSearch`](#proofnumbersearch)

## `grundy_number`

[ソース](../game.py#L16)

メモ化した帰りがけ順の探索で、動けない側が負けるゲームの Grundy 数を求めます。

```python
grundy_number(state: StateT, successors: Callable[[StateT], Iterable[StateT]]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `StateT` | ハッシュ可能な初期局面。 |
| `successors` | `Callable[[StateT], Iterable[StateT]]` | 不偏ゲームの局面から遷移先を列挙します。 |

**戻り値** — 遷移先の値に含まれない最小の非負整数。遷移先がない場合は 0 です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 到達可能な閉路が見つかった場合。 |

**時間計算量** — 到達局面数を n、手の総数を m として期待 O(n + m)。

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.algorithm import grundy_number

grundy_number(5, lambda n: range(max(0, n - 2), n))  # => 2
```

## `GameSearchResult`

[ソース](../game.py#L65)

最適な評価値と、列挙順で最初の最善手です。

```python
GameSearchResult(value: int, move: MoveT | None)
```

| 属性 | 説明 |
| --- | --- |
| `value` | ゲームの厳密な評価値。 |
| `move` | 選択した操作。終局では None。 |

**空間計算量** — O(1)

## `minimax`

[ソース](../game.py#L80)

閉路のないゲームを特定のプレイヤーの視点で解きます。

```python
minimax(
    state: StateT,
    moves: Callable[[StateT], Iterable[tuple[MoveT, StateT] | tuple[MoveT, StateT, int]]],
    terminal: Callable[[StateT], int | None],
    is_maximizing: Callable[[StateT], bool] | None,
    *,
    memoize: bool = True,
) -> GameSearchResult[MoveT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `StateT` | 必要に応じて手番を含めた、ハッシュ可能な初期局面。 |
| `moves` | `Callable[[StateT], Iterable[tuple[MoveT, StateT] \| tuple[MoveT, StateT, int]]]` | (操作, 遷移先) または (操作, 遷移先, その手の得点) を列挙します。 |
| `terminal` | `Callable[[StateT], int \| None]` | 終局なら整数の得点、展開する局面なら None を返します。 |
| `is_maximizing` | `Callable[[StateT], bool] \| None` | 最大化する局面では True、最小化する局面では False を返します。None を指定すると交互手番の Negamax として手番側の視点で計算します。 |
| `memoize` | `bool` | 同じ探索内で同一状態の計算結果を再利用します。 |

**戻り値** — 最適な評価値と、列挙順で最初の最善手です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 閉路、または終局でないのに合法手がない局面を検出した場合。 |

**時間計算量** — メモ化ありなら期待 O(n + m)、なしなら展開したゲーム木の大きさに比例します。

**空間計算量** — コールバックが使う領域を除き、メモ化ありなら O(n)、なしなら O(深さ)。

**使用例**

```python
from cplib.algorithm import minimax

moves = lambda v: enumerate(v)
terminal = lambda v: v if isinstance(v, int) else None
minimax(((3, 1), (2, 4)), moves, terminal, lambda v: isinstance(v[0], tuple))  # => GameSearchResult(value=2, move=1)
```

## `negamax`

[ソース](../game.py#L170)

交互手番のゲームで、その手の得点から相手の評価値を引いた値を最大化します。

```python
negamax(
    state: StateT,
    moves: Callable[[StateT], Iterable[tuple[MoveT, StateT] | tuple[MoveT, StateT, int]]],
    terminal: Callable[[StateT], int | None],
    *,
    memoize: bool = True,
) -> GameSearchResult[MoveT]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `StateT` | ハッシュ可能な初期局面。 |
| `moves` | `Callable[[StateT], Iterable[tuple[MoveT, StateT] \| tuple[MoveT, StateT, int]]]` | (操作, 遷移先) または (操作, 遷移先, その手の得点) を列挙します。 |
| `terminal` | `Callable[[StateT], int \| None]` | 手番側から見た得点。終局以外は None。 |
| `memoize` | `bool` | 同じ探索内で同一状態の計算結果を再利用します。 |

**戻り値** — 最適な評価値と、列挙順で最初の最善手です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 閉路、または終局でないのに合法手がない局面を検出した場合。 |

**時間計算量** — メモ化ありなら期待 O(n + m)、なしなら展開したゲーム木の大きさに比例します。

**使用例**

```python
from cplib.algorithm import negamax

def moves(n):
    return ((k, n - k) for k in (1, 2) if k <= n)
negamax(5, moves, lambda n: -1 if n == 0 else None)  # => GameSearchResult(value=1, move=2)
```

## `AlphaBetaSearch`

[メソッド](#alphabetasearch-メソッド) · [ソース](../game.py#L203)

Negamax による αβ 枝刈りと上下界の再利用で終局まで探索します。

ハッシュ可能な局面で表せる、有限で閉路のないゲームを対象とします。必要に応じて手番を状態に含めてください。clear を呼ぶまでコールバックの振る舞いを変えないでください。

```python
AlphaBetaSearch(
    moves: Callable[[StateT], Iterable[tuple[MoveT, StateT]]],
    terminal: Callable[[StateT], int | None],
    *,
    use_transposition_table: bool = True,
)
```

合法手と終局判定のコールバックを設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `moves` | `Callable[[StateT], Iterable[tuple[MoveT, StateT]]]` | 探索順に (操作, 遷移先) を列挙します。 |
| `terminal` | `Callable[[StateT], int \| None]` | 手番側から見た得点。終局以外は None。 |
| `use_transposition_table` | `bool` | 呼び出しをまたいで確定値と上下界を保存します。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `nodes` | 直近の探索で調べた局面数。キャッシュの利用も含みます。 |
| `cutoffs` | 直近の探索で枝刈りした回数。 |
| `cache_hits` | 直近の探索で確定値または上下界を再利用した回数。 |

**空間計算量** — O(深さ) に加え、キャッシュした局面ごとに 1 要素。

**使用例**

```python
from cplib.algorithm import AlphaBetaSearch

moves = lambda n: ((k, n - k) for k in (1, 2) if k <= n)
solver = AlphaBetaSearch(moves, lambda n: -1 if n == 0 else None)
solver.solve(5)  # => GameSearchResult(value=1, move=2)
solver.solve(6)  # => GameSearchResult(value=-1, move=1)
```

### `AlphaBetaSearch` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`clear`](#alphabetasearchclear) | キャッシュした局面と統計値を消去します。 | キャッシュした局面数を n として O(n)。 |
| [`solve`](#alphabetasearchsolve) | 探索統計をリセットし、根の探索窓を負の無限大から正の無限大にして探索します。 | 分岐数を b、深さを d として最悪 O(b**d)。 |

### `AlphaBetaSearch.clear`

[AlphaBetaSearch のメソッド](#alphabetasearch-メソッド) · [ソース](../game.py#L261)

```python
clear() -> None
```

キャッシュした局面と統計値を消去します。

**時間計算量** — キャッシュした局面数を n として O(n)。

### `AlphaBetaSearch.solve`

[AlphaBetaSearch のメソッド](#alphabetasearch-メソッド) · [ソース](../game.py#L270)

```python
solve(state: StateT) -> GameSearchResult[MoveT]
```

探索統計をリセットし、根の探索窓を負の無限大から正の無限大にして探索します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `StateT` | ハッシュ可能な初期局面。 |

**戻り値** — 最適な評価値と、列挙順で最初の最善手です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 閉路、または終局でないのに合法手がない局面を検出した場合。 |

**時間計算量** — 分岐数を b、深さを d として最悪 O(b**d)。

## `ProofResult`

[ソース](../game.py#L343)

命題の真偽と、該当する場合は根での証明に使える手です。

```python
ProofResult(proven: bool, move: MoveT | None)
```

| 属性 | 説明 |
| --- | --- |
| `proven` | 最適に行動したときに命題が成立するか。 |
| `move` | 根が証明済みの OR 節点なら、証明済みの子のうち列挙順で最初の手。それ以外は None。 |

**空間計算量** — O(1)

## `ProofNumberSearch`

[メソッド](#proofnumbersearch-メソッド) · [ソース](../game.py#L358)

証明数または反証数に基づいて葉を選び、命題を証明または反証します。

有限で閉路のないゲームを対象とします。同じ状態でも探索木で出現する箇所ごとに証明数と反証数を持ちます。

```python
ProofNumberSearch(
    moves: Callable[[StateT], Iterable[tuple[MoveT, StateT]]],
    terminal: Callable[[StateT], bool | None],
    is_or_node: Callable[[StateT], bool],
)
```

AND/OR 木を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `moves` | `Callable[[StateT], Iterable[tuple[MoveT, StateT]]]` | 探索順に (操作, 遷移先) を列挙します。 |
| `terminal` | `Callable[[StateT], bool \| None]` | 終局での真偽値。終局以外は None。 |
| `is_or_node` | `Callable[[StateT], bool]` | 子の 1 つを証明すれば十分なら True、すべての子の証明が必要なら False。 |

**構築時間** — O(1)

**空間計算量** — 生成した木の節点数を t として O(t)。

**使用例**

```python
from cplib.algorithm import ProofNumberSearch

def moves(state):
    n, turn = state
    return ((k, (n - k, 1 - turn)) for k in (1, 2) if k <= n)
end = lambda s: s[1] == 1 if s[0] == 0 else None
solver = ProofNumberSearch(moves, end, lambda s: s[1] == 0)
solver.solve((5, 0))  # => ProofResult(proven=True, move=2)
```

### `ProofNumberSearch` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`solve`](#proofnumbersearchsolve) | 根の命題を証明または反証できるまで展開します。 | 生成節点数を t、最大分岐数を b、深さを d として O(t * b * d)。 |

### `ProofNumberSearch.solve`

[ProofNumberSearch のメソッド](#proofnumbersearch-メソッド) · [ソース](../game.py#L397)

```python
solve(state: StateT) -> ProofResult[MoveT]
```

根の命題を証明または反証できるまで展開します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `StateT` | ハッシュ可能な初期局面。 |

**戻り値** — 命題の真偽。根が終局でない証明済みの OR 節点なら、証明に使える手も返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 閉路、または終局でないのに合法手がない局面を検出した場合。 |

**時間計算量** — 生成節点数を t、最大分岐数を b、深さを d として O(t * b * d)。
