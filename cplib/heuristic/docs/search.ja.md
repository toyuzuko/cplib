<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.heuristic.search

[English](search.md)

[パッケージガイド](../README.ja.md) · [ソース](../search.py)

[`MoveStats`](#movestats) · [`SearchStats`](#searchstats) · [`NeighborhoodSelector`](#neighborhoodselector)

## `MoveStats`

[メソッド](#movestats-メソッド) · [ソース](../search.py#L21)

近傍別または探索全体の統計。

```python
MoveStats(
    attempts: int = 0,
    accepted: int = 0,
    improvements: int = 0,
    gain: float = 0.0,
    worsening: int = 0,
    accepted_worse: int = 0,
    best_updates: int = 0,
)
```

| 属性 | 説明 |
| --- | --- |
| `attempts` | 試行回数。 |
| `accepted` | 同点を含む受理回数。 |
| `improvements` | 直前の状態よりスコアが改善した遷移を受理した回数。 |
| `gain` | 改善幅の合計。悪化による減少分は引きません。 |
| `worsening` | 候補のスコアが悪化した回数。 |
| `accepted_worse` | スコアが悪化する遷移を受理した回数。 |
| `best_updates` | 各探索で最良スコアを更新した回数。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.heuristic import MoveStats

MoveStats(attempts=4, accepted=3).acceptance_rate  # => 0.75
```

### `MoveStats` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`acceptance_rate`](#movestatsacceptance_rate) | 試行に対する受理の割合。試行がなければ 0。 | O(1) |
| [`worse_acceptance_rate`](#movestatsworse_acceptance_rate) | 悪化する候補のうち受理した割合。悪化する候補がなければ 0。 | O(1) |

### `MoveStats.acceptance_rate`

[MoveStats のメソッド](#movestats-メソッド) · [ソース](../search.py#L50)

```python
acceptance_rate: float
```

試行に対する受理の割合。試行がなければ 0。

**時間計算量** — O(1)

### `MoveStats.worse_acceptance_rate`

[MoveStats のメソッド](#movestats-メソッド) · [ソース](../search.py#L59)

```python
worse_acceptance_rate: float
```

悪化する候補のうち受理した割合。悪化する候補がなければ 0。

**時間計算量** — O(1)

## `SearchStats`

[メソッド](#searchstats-メソッド) · [ソース](../search.py#L69)

複数の局所探索にわたって統計を集計します。

```python
SearchStats()
```

| 属性 | 説明 |
| --- | --- |
| `total` | すべての試行の統計。 |
| `by_name` | 試行した名前付き近傍ごとの統計。 |

**空間計算量** — 名前の種類数を K として O(K)。

**使用例**

```python
from cplib.heuristic import SearchStats

stats = SearchStats()
stats.record(-3, True, maximize=False, name='swap', new_best=True)
stats.total.gain, stats.by_name['swap'].best_updates  # => (3.0, 1)
```

### `SearchStats` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`record`](#searchstatsrecord) | 自作のループから 1 回分の試行結果を記録します。 | 期待 O(1)。 |

### `SearchStats.record`

[SearchStats のメソッド](#searchstats-メソッド) · [ソース](../search.py#L106)

```python
record(
    delta: float,
    accepted: bool,
    *,
    maximize: bool = True,
    name: str | None = None,
    new_best: bool = False,
) -> None
```

自作のループから 1 回分の試行結果を記録します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `delta` | `float` | 最小化の場合も、候補のスコアから現在のスコアを引いた値。 |
| `accepted` | `bool` | 遷移を受理したかどうか。 |
| `maximize` | `bool` | スコアの高い方を優先するかどうか。 |
| `name` | `str \| None` | 提案した近傍の名前。省略可能です。 |
| `new_best` | `bool` | 最良スコアを更新したかどうか。 |

**時間計算量** — 期待 O(1)。

## `NeighborhoodSelector`

[メソッド](#neighborhoodselector-メソッド) · [ソース](../search.py#L135)

run_moves で使う名前付き近傍を重みに応じて選びます。

自動調整を有効にすると、区間ごとに各近傍の初期重みに「1 ＋ その近傍の試行で現在のスコアが改善した割合」を掛けます。その区間で試さなかった近傍には初期重みを使います。学習を継続する場合は同じインスタンスを使い、独立した探索では新しく作成してください。

```python
NeighborhoodSelector(
    moves: Mapping[str, tuple[float, Callable[[StateT, AnnealingRng], Move[StateT]]]],
    *,
    adapt_interval: int = 0,
)
```

近傍生成関数と初期重みを設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `moves` | `Mapping[str, tuple[float, Callable[[StateT, AnnealingRng], Move[StateT]]]]` | 各名前に非負の重みと近傍生成関数の組を対応させます。重みが 0 の近傍は選ばれません。少なくとも 1 つには正の重みが必要です。 |
| `adapt_interval` | `int` | 指定した試行回数ごとに重みを更新します。0 なら固定します。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 重みが不正な場合、または更新間隔が負の場合。 |

**構築時間** — 近傍の種類数を K として O(K)。

**空間計算量** — 近傍の種類数を K として O(K)。

### `NeighborhoodSelector` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`probabilities`](#neighborhoodselectorprobabilities) | 現在の選択確率を名前ごとに返します。 | 近傍の種類数を K として O(K)。 |
| [`propose`](#neighborhoodselectorpropose) | 近傍を選び、名前と提案された操作を返します。 | O(log(K + 1)) に操作の生成コストを加えたもの。 |
| [`observe`](#neighborhoodselectorobserve) | 1 回分の試行結果を報告します。 | 更新時は O(K)、それ以外は O(1)。 |

### `NeighborhoodSelector.probabilities`

[NeighborhoodSelector のメソッド](#neighborhoodselector-メソッド) · [ソース](../search.py#L187)

```python
probabilities: dict[str, float]
```

現在の選択確率を名前ごとに返します。

**時間計算量** — 近傍の種類数を K として O(K)。

### `NeighborhoodSelector.propose`

[NeighborhoodSelector のメソッド](#neighborhoodselector-メソッド) · [ソース](../search.py#L196)

```python
propose(state: StateT, rng: AnnealingRng) -> tuple[str, Move[StateT]]
```

近傍を選び、名前と提案された操作を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `StateT` | 現在の解。近傍生成関数は変更しないでください。 |
| `rng` | `AnnealingRng` | 選択と操作の生成に使う乱数生成器。 |

**時間計算量** — O(log(K + 1)) に操作の生成コストを加えたもの。

### `NeighborhoodSelector.observe`

[NeighborhoodSelector のメソッド](#neighborhoodselector-メソッド) · [ソース](../search.py#L209)

```python
observe(name: str, improved: bool) -> None
```

1 回分の試行結果を報告します。ソルバーは自動的にこの処理を行います。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `name` | `str` | propose が返した名前。 |
| `improved` | `bool` | 受理した遷移で現在のスコアが改善したかどうか。 |

**時間計算量** — 更新時は O(K)、それ以外は O(1)。
