<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.auto_dp

[English](auto_dp.md)

[パッケージガイド](../README.ja.md) · [ソース](../auto_dp.py)

[`GuessResult`](#guessresult) · [`auto_guess`](#auto_guess) · [`WordGuessResult`](#wordguessresult) · [`auto_guess_word`](#auto_guess_word) · [`WeightGuessResult`](#weightguessresult) · [`auto_guess_weights`](#auto_guess_weights) · [`StructuredGuessResult`](#structuredguessresult) · [`auto_guess_tree`](#auto_guess_tree) · [`auto_guess_max_plus`](#auto_guess_max_plus) · [`auto_guess_fps`](#auto_guess_fps) · [`auto_guess_weighted_fps`](#auto_guess_weighted_fps) · [`OrderStatisticResult`](#orderstatisticresult) · [`DPSearchOptions`](#dpsearchoptions) · [`DPWordTree`](#dpwordtree) · [`DPSearchResult`](#dpsearchresult) · [`auto_dp`](#auto_dp)

## `GuessResult`

[メソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L75)

検算件数、候補ごとの計算量、棄却理由を含む探索結果です。

PROVEN は指定した定数係数線形漸化式の階数上界または代数方程式を前提とします。VALIDATED は推測に使わなかった項と、読み込んだ範囲より後の検算データの両方で一致した場合です。外部サンプルがない場合は CONJECTURED です。AMBIGUOUS と FAILED では評価とコード生成ができません。

```python
GuessResult(
    status: _Status,
    mod: int,
    training_terms: int,
    validation_terms: int,
    external_checks: int,
    max_n: int | None,
    _models: tuple[SequenceCandidate, ...],
    diagnostics: tuple[str, ...],
    algebraic_relation: list[list[int]] | None = None,
)
```

**空間計算量** — 読み込んだ項数を L、求めた係数の個数を U として O(L + U)。

### `GuessResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`method`](#guessresultmethod) | 選択した手法を返します。候補を 1 つに絞れなかったときは None を返します。 |
| [`evaluate`](#guessresultevaluate) | 評価可能な範囲の非負の添字に対して、選択したモデルの値を計算します。 |
| [`validate`](#guessresultvalidate) | 探索結果を変更せず、推測時の素数を法として追加のサンプルと比較します。 |
| [`report`](#guessresultreport) | 最後の探索と、残った各候補の計算量をまとめます。 |
| [`generate_code`](#guessresultgenerate_code) | 標準入力から添字を 1 つ読み込む解答を生成します。必要に応じてリポジトリの expander.sh で展開します。 |

### `GuessResult.method`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L97)

```python
method: str | None
```

選択した手法を返します。候補を 1 つに絞れなかったときは None を返します。

### `GuessResult.evaluate`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L106)

```python
evaluate(n: int) -> int
```

評価可能な範囲の非負の添字に対して、選択したモデルの値を計算します。

### `GuessResult.validate`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L114)

```python
validate(checks: Iterable[tuple[int, int]]) -> bool
```

探索結果を変更せず、推測時の素数を法として追加のサンプルと比較します。

### `GuessResult.report`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L120)

```python
report() -> str
```

最後の探索と、残った各候補の計算量をまとめます。

### `GuessResult.generate_code`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L132)

```python
generate_code(*, standalone: bool = False) -> str
```

標準入力から添字を 1 つ読み込む解答を生成します。必要に応じてリポジトリの expander.sh で展開します。

## `auto_guess`

[ソース](../auto_dp.py#L137)

素数を法とする 0 始まりのスカラー値の DP について、第 n 項を高速に求める方法を探索します。

```python
auto_guess(
    sequence: Iterable[int],
    *,
    checks: Iterable[tuple[int, int]] = (),
    mod: int = 998244353,
    max_n: int | None = None,
    max_terms: int = 256,
    validation_terms: int = 4,
    order_bound: int | None = None,
    bases: Sequence[int] = (2, 10),
    max_dimension: int = 16,
    max_period: int = 32,
    max_order: int = 4,
    max_degree: int = 6,
    max_power: int = 0,
    known_sequences: Sequence[str] = ('one', 'fibonacci', 'pow2', 'pow3', 'factorial', 'inverse_factorial', 'central_binomial', 'catalan'),
    equation: Sequence[Sequence[int]] | None = None,
) -> GuessResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `sequence` | `Iterable[int]` | 先頭から順に並ぶ項。イテレーターは探索に成功すると読み込みを止めます。Sequence は上限までの全項を使います。 |
| `checks` | `Iterable[tuple[int, int]]` | 同じ問題パラメーターに対する、検算用の添字と正解の組。 |
| `mod` | `int` | 推測・検算・評価の法に使う素数。 |
| `max_n` | `int \| None` | 必要な添字の上限（省略可）。この範囲内で特異点を越えられない漸化式は棄却します。 |
| `max_terms` | `int` | 検算分を含む読み込み項数の上限。 |
| `validation_terms` | `int` | 検算用に残す項数の目安。入力が短い場合は減らします。 |
| `order_bound` | `int \| None` | 証明済みの定数係数線形漸化式の階数上界 D。Berlekamp–Massey に限定し、階数 d の候補には D+d 項以上を要求します。 |
| `bases` | `Sequence[int]` | 順に試す基数。空のタプルを指定すると桁遷移の推測を省きます。 |
| `max_dimension` | `int` | 桁列の線形表現の階数の上限。 |
| `max_period` | `int` | 準多項式の周期の上限。 |
| `max_order` | `int` | 多項式係数線形漸化式の階数の上限。 |
| `max_degree` | `int` | 多項式の次数の上限。最大で mod-1 に制限します。 |
| `max_power` | `int` | 正の値を指定すると代数方程式を推測し、漸化式への変換を試します。 |
| `known_sequences` | `Sequence[str]` | 有理関数を掛ける既知数列の名前。無効にする場合は () を指定します。 |
| `equation` | `Sequence[Sequence[int]] \| None` | 正しいと分かっている多項式方程式。y の次数の昇順に各係数を x の次数の昇順で指定し、初項で単純根に対応する分枝を選びます。 |

**戻り値** — 探索結果。候補を選択できた場合は評価器も含みます。サンプルへの一致だけでは正しさを保証できません。

**注意点**

準多項式、定数係数線形漸化式、桁列の線形表現、超幾何数列の隣接項の比、既知数列を使った式、高階漸化式を試します。次の最大 16 項で予測の食い違いを調べます。探索中は FPS と畳み込みの法を一時的に変更します。

**使用例**

```python
from cplib.tools.auto_dp import auto_guess

result = auto_guess((n*n for n in range(100)), checks=[(1000, 1000000)])
result.status, result.method, result.evaluate(50)  # => ('VALIDATED', 'quasipolynomial', 2500)
```

**時間計算量**

各回の推測に O(L² + L P (h+1) + L U² d (h+1))。さらに多項式の求根、桁遷移の推測、既知数列との関係式の推測、代数方程式の変換、外部サンプルの検算にかかる時間が加わります。L は読み込んだ項数、P は周期の上限、d は多項式係数線形漸化式の階数の上限、h は次数の上限で、U = (d+1)(h+1) です。

**空間計算量** — 漸化式の推測に O(L U)。さらに桁遷移の推測、診断情報、サンプル、評価時の作業領域が必要です。

## `WordGuessResult`

[メソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L265)

復元したオートマトンまたは失敗した理由を含む文字列の探索結果です。

```python
WordGuessResult(
    status: _Status,
    automaton: WeightedAutomaton[Symbol] | None,
    training_words: int,
    validation_words: int,
    external_checks: int,
    reason: str,
    _text: bool = True,
)
```

**空間計算量** — 文字が b 種類、状態数が d のとき O(b d²) に加え、診断情報の領域が必要です。

### `WordGuessResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`evaluate`](#wordguessresultevaluate) | 選択したオートマトンで 1 つの文字列を評価します。 |
| [`validate`](#wordguessresultvalidate) | 推測時の素数を法として、追加の文字列サンプルと比較します。 |
| [`report`](#wordguessresultreport) | 次元、サンプル数、結果の根拠を表示します。 |
| [`generate_code`](#wordguessresultgenerate_code) | 標準入力から文字列を 1 つ読み込む解答を生成します。必要に応じて expander.sh で展開します。 |

### `WordGuessResult.evaluate`

[WordGuessResult のメソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L285)

```python
evaluate(word: Iterable[Symbol]) -> int
```

選択したオートマトンで 1 つの文字列を評価します。

### `WordGuessResult.validate`

[WordGuessResult のメソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L289)

```python
validate(checks: Iterable[tuple[Iterable[Symbol], int]]) -> bool
```

推測時の素数を法として、追加の文字列サンプルと比較します。

### `WordGuessResult.report`

[WordGuessResult のメソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L294)

```python
report() -> str
```

次元、サンプル数、結果の根拠を表示します。

### `WordGuessResult.generate_code`

[WordGuessResult のメソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L300)

```python
generate_code(*, standalone: bool = False) -> str
```

標準入力から文字列を 1 つ読み込む解答を生成します。必要に応じて expander.sh で展開します。

## `auto_guess_word`

[ソース](../auto_dp.py#L325)

文字ごとの行列を推測します。最長の文字列は全て検算用に残します。

```python
auto_guess_word(
    naive: Callable[[str], int] | Callable[[tuple[Symbol, ...]], int],
    alphabet: Iterable[Symbol],
    *,
    checks: Iterable[tuple[Iterable[Symbol], int]] = (),
    mod: int = 998244353,
    max_length: int = 6,
    max_dimension: int = 32,
    dimension_bound: int | None = None,
    max_words: int = 10000,
) -> WordGuessResult[Symbol]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `naive` | `Callable[[str], int] \| Callable[[tuple[Symbol, ...]], int]` | 空文字列を含む任意の短い文字列に対する答えを返す関数。 |
| `alphabet` | `Iterable[Symbol]` | 重複のない文字列、または愚直解にタプルを渡すためのハッシュ可能な要素からなる有限のイテラブル。 |
| `checks` | `Iterable[tuple[Iterable[Symbol], int]]` | 既知の答え。列挙した最長の文字列より長いものだけを外部サンプルと数えます。 |
| `mod` | `int` | 法に使う素数。 |
| `max_length` | `int` | 列挙する長さの上限。2 以上で指定します。 |
| `max_dimension` | `int` | 推測する階数の上限。 |
| `dimension_bound` | `int \| None` | 証明済みの次元上界 D。階数が D に達するか、長さ D+d-1 以下の全ての文字列で一致することを要求します。 |
| `max_words` | `int` | 列挙数がこの上限を超える場合は naive を呼ぶ前にエラーにします。 |

**使用例**

```python
from cplib.tools.auto_dp import auto_guess_word

result = auto_guess_word(lambda w: w.count('a'), 'ab', dimension_bound=2)
result.status, result.evaluate('aba')  # => ('PROVEN', 2)
```

**時間計算量**

列挙した文字列が N 個、文字が b 種類、状態数が d のとき O(max_length * (N (d+1)² + b d³)) に加え、愚直解と外部サンプルの検算の時間が必要です。文字が 1 種類のときはさらに消去法に O(N² (d+1)) かかります。

**空間計算量** — O(N (d+1) + b d²) に加え、検算データと愚直解の作業領域が必要です。

## `WeightGuessResult`

[メソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L403)

多項式遷移を使う整数の重み列の探索結果です。

```python
WeightGuessResult(status: _Status, model: PolynomialTransition | None, reason: str)
```

**空間計算量** — 次元 d、次数 h に対して O(d² (h+1))。

### `WeightGuessResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`evaluate`](#weightguessresultevaluate) | 推測した DP を整数の重み列に適用します。 |
| [`validate`](#weightguessresultvalidate) | 追加の重み列を検算します。 |
| [`report`](#weightguessresultreport) | 推測結果または最初の検算失敗の理由を示します。 |
| [`generate_code`](#weightguessresultgenerate_code) | 空白区切りの重みを 1 行読み込む解答を生成します。 |

### `WeightGuessResult.evaluate`

[WeightGuessResult のメソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L419)

```python
evaluate(weights: Iterable[int]) -> int
```

推測した DP を整数の重み列に適用します。

### `WeightGuessResult.validate`

[WeightGuessResult のメソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L423)

```python
validate(checks: Iterable[tuple[Sequence[int], int]]) -> bool
```

追加の重み列を検算します。

### `WeightGuessResult.report`

[WeightGuessResult のメソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L428)

```python
report() -> str
```

推測結果または最初の検算失敗の理由を示します。

### `WeightGuessResult.generate_code`

[WeightGuessResult のメソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L433)

```python
generate_code(*, standalone: bool = False) -> str
```

空白区切りの重みを 1 行読み込む解答を生成します。

## `auto_guess_weights`

[ソース](../auto_dp.py#L442)

補間点からなる最長の列を検算用に残し、多項式遷移を推測します。

異なる max_degree+1 個の補間点を使います。補間点に含まれない値でも検算してください。PROVEN は指定した次元と各重みの次数の両方の上界を前提とします。

```python
auto_guess_weights(
    naive: Callable[[tuple[int, ...]], int],
    max_degree: int,
    *,
    nodes: Sequence[int] | None = None,
    checks: Iterable[tuple[Sequence[int], int]] = (),
    mod: int = 998244353,
    max_length: int = 6,
    max_dimension: int = 32,
    dimension_bound: int | None = None,
    max_words: int = 10000,
) -> WeightGuessResult
```

**使用例**

```python
from cplib.tools.auto_dp import auto_guess_weights

result = auto_guess_weights(sum, 1, checks=[([10, -2], 8)])
result.status, result.evaluate([5, 8])  # => ('VALIDATED', 13)
```

**時間計算量**

補間点 b 個、状態数 d に対して遷移の推測と O(b**max_length * max_length * (d+1)² b)。さらに愚直解と外部サンプルの検算の時間が必要です。

**空間計算量** — 遷移の推測の作業領域と検算データ。

## `StructuredGuessResult`

[メソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L517)

木、max-plus の得点、多項式の答えに対する探索結果です。

```python
StructuredGuessResult(
    status: _Status,
    automaton: _Machine | None,
    training_cases: int,
    validation_cases: int,
    external_checks: int,
    reason: str,
    _text: bool = True,
    _minimize: bool = False,
)
```

**空間計算量** — 推測したオートマトンと診断メッセージ1件分。

### `StructuredGuessResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`evaluate`](#structuredguessresultevaluate) | 木または列を評価します。 |
| [`validate`](#structuredguessresultvalidate) | 係数列の末尾の零を無視して追加の答えを検算します。 |
| [`report`](#structuredguessresultreport) | 復元した次元、サンプル数、検算結果を表示します。 |
| [`generate_code`](#structuredguessresultgenerate_code) | 1行読み込み、得点、None、または空白区切りの係数を出力するコードを生成します。 |

### `StructuredGuessResult.evaluate`

[StructuredGuessResult のメソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L538)

```python
evaluate(
    word: Iterable[Symbol] | GraphTree,
    *,
    tree_format: TreeFormat | None = None,
    root: int | None = None,
    labels: Iterable[Symbol] | None = None,
) -> int | None | list[int]
```

木または列を評価します。グラフ形式では頂点番号順にラベルを渡せます。

### `StructuredGuessResult.validate`

[StructuredGuessResult のメソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L549)

```python
validate(checks: Iterable[tuple[Iterable[Symbol] | GraphTree, _Answer]]) -> bool
```

係数列の末尾の零を無視して追加の答えを検算します。

### `StructuredGuessResult.report`

[StructuredGuessResult のメソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L554)

```python
report() -> str
```

復元した次元、サンプル数、検算結果を表示します。

### `StructuredGuessResult.generate_code`

[StructuredGuessResult のメソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L560)

```python
generate_code(*, standalone: bool = False) -> str
```

1行読み込み、得点、None、または空白区切りの係数を出力するコードを生成します。

## `auto_guess_tree`

[ソース](../auto_dp.py#L663)

二項演算がちょうど max_nodes 回の木を検証用に取り分け、それより小さい後置記法の木で学習します。

愚直解と検算には同じ tree_format を使い、評価時も既定ではその形式を使います。"adjacency"、"edges"、"parent" では max_nodes は辺数で、愚直解には根の 0 から行きがけ順に番号を振った木を渡します。葉が複数種類なら愚直解は naive(tree, labels)、検算の各要素は ((tree, labels), answer) です。演算が複数種類なら辺にラベルが付きます。TreeAutomaton を参照してください。

max_nodes の既定値は 8 です。ラベル付きのグラフ形式では max_trees を超えないように既定値を引き下げます。明示する場合は列挙数が上限に収まる値を指定してください。

テンソルを保証するには双線形な表現の次元の既知の上界が観測した階数と一致する必要があります。文字列の長さに基づく判定は適用できません。

```python
auto_guess_tree(
    naive: Callable[..., int],
    leaves: Iterable[Symbol] = 'x',
    *,
    operations: Iterable[Symbol] = '*',
    checks: Iterable[tuple[Iterable[Symbol] | GraphTree, int]] = (),
    mod: int = 998244353,
    max_nodes: int | None = None,
    max_dimension: int = 16,
    dimension_bound: int | None = None,
    max_trees: int = 10000,
    tree_format: TreeFormat = 'postfix',
) -> StructuredGuessResult[TreeAutomaton[Symbol], Symbol]
```

**使用例**

```python
from cplib.tools.auto_dp import auto_guess_tree

result = auto_guess_tree(lambda t: t.count('x'), dimension_bound=2)
result.status, result.evaluate('xxx**')  # => ('PROVEN', 3)
result = auto_guess_tree(len, tree_format='adjacency', max_nodes=5)
result.evaluate([[1, 2], [0], [0]])  # => 3
```

**時間計算量** — find_tree_automaton 1回分と、検証用・外部検算用の愚直解および評価のコスト。

**空間計算量** — 探索の作業領域に木 N 本分の O(N max_nodes) と検算データの保存領域を加えた量。

## `auto_guess_max_plus`

[ソース](../auto_dp.py#L754)

整数の max-plus 得点を学習し、最大長の全文字列で検算します。

```python
auto_guess_max_plus(
    naive: Callable[[str], int | None] | Callable[[tuple[Symbol, ...]], int | None],
    alphabet: Iterable[Symbol],
    *,
    checks: Iterable[tuple[Iterable[Symbol], int | None]] = (),
    max_length: int = 6,
    max_dimension: int = 16,
    max_words: int = 10000,
) -> StructuredGuessResult[MaxPlusAutomaton[Symbol], Symbol]
```

**使用例**

```python
from cplib.tools.auto_dp import auto_guess_max_plus

result = auto_guess_max_plus(len, 'ab', checks=[('a'*50, 50)])
result.status, result.evaluate('abba')  # => ('VALIDATED', 4)
```

**時間計算量** — find_max_plus_automaton 1回分と、検証用・外部検算用の愚直解および評価のコスト。

**空間計算量** — 探索の作業領域と検算データの保存領域。

## `auto_guess_fps`

[ソース](../auto_dp.py#L803)

多項式行列を学習し、最大長の全文字列で係数列全体を比較します。

```python
auto_guess_fps(
    naive: Callable[[str], Sequence[int]] | Callable[[tuple[Symbol, ...]], Sequence[int]],
    alphabet: Iterable[Symbol],
    *,
    checks: Iterable[tuple[Iterable[Symbol], Sequence[int]]] = (),
    max_length: int = 6,
    max_degree: int = 1,
    max_dimension: int = 8,
    max_words: int = 10000,
    mod: int = 998244353,
) -> StructuredGuessResult[FPSAutomaton[Symbol], Symbol]
```

**使用例**

```python
from cplib.tools.auto_dp import auto_guess_fps

result = auto_guess_fps(lambda w: [0]*len(w) + [1], 'a')
result.evaluate('aa')  # => [0, 0, 1]
```

**時間計算量** — find_fps_automaton 1回分と、検証用・外部検算用の愚直解および評価のコスト。

**空間計算量** — 探索の作業領域と検算データの保存領域。

## `auto_guess_weighted_fps`

[ソース](../auto_dp.py#L832)

(記号, 重み) の組に対して FPS の遷移を復元し、最大長を検証用に残します。

weight_degree は重みに関する補間次数、max_degree は FPS の変数に関する次数上限です。mod を法として標本点にない重みを含むケースか、max_length を超える長さのケースを外部検算として数えます。

```python
auto_guess_weighted_fps(
    naive: Callable[[tuple[tuple[Symbol, int], ...]], Sequence[int]],
    alphabet: Iterable[Symbol],
    weight_degree: int = 1,
    *,
    nodes: Sequence[int] | None = None,
    checks: Iterable[tuple[Iterable[tuple[Symbol, int]], Sequence[int]]] = (),
    max_length: int = 5,
    max_degree: int = 1,
    max_dimension: int = 8,
    max_words: int = 10000,
    mod: int = 998244353,
) -> StructuredGuessResult[WeightedFPSAutomaton[Symbol], tuple[Symbol, int]]
```

**使用例**

```python
from cplib.tools.auto_dp import auto_guess_weighted_fps

result = auto_guess_weighted_fps(lambda w: [sum(v for _, v in w)], 'a',
                                 checks=[([('a', 8)], [8])])
result.status, result.evaluate([('a', 5), ('a', 7)])  # => ('VALIDATED', [12])
```

**時間計算量** — find_weighted_fps_automaton 1回分と、保留した入力と検算に対する愚直解および評価の計算時間です。

**空間計算量** — 探索の作業領域と検算データの保存領域。

## `OrderStatisticResult`

[メソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L874)

独立な選択に対して復元した得点多項式と順位分布の因子です。

得点の係数は昇べき順です。添字 j の因子は候補に先行する選択肢が j 個ある行を表します。順位ごとに各候補の得点と因子の積の対応する係数を掛けて足し合わせます。

```python
OrderStatisticResult(
    status: _Status,
    score: tuple[int, ...],
    factors: tuple[tuple[int, ...], ...],
    mod: int,
    validation_cases: int,
    external_checks: int,
)
```

**空間計算量** — O(選択肢数 + 得点多項式の次数)。

### `OrderStatisticResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`evaluate`](#orderstatisticresultevaluate) | sum_order_statistics を使い、末尾の 0 も含む全順位の答えを返します。 |
| [`validate`](#orderstatisticresultvalidate) | 復元時の素数を法として全順位の答えを比較します。 |
| [`report`](#orderstatisticresultreport) | 復元した次数、選択肢数、検算の件数を表示します。 |
| [`generate_code`](#orderstatisticresultgenerate_code) | n と選択肢 n 行を読み、答えを 1 行ずつ出力します。 |

### `OrderStatisticResult.evaluate`

[OrderStatisticResult のメソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L892)

```python
evaluate(rows: Iterable[Iterable[int]]) -> list[int]
```

sum_order_statistics を使い、末尾の 0 も含む全順位の答えを返します。

### `OrderStatisticResult.validate`

[OrderStatisticResult のメソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L897)

```python
validate(checks: Iterable[tuple[Iterable[Iterable[int]], Sequence[int]]]) -> bool
```

復元時の素数を法として全順位の答えを比較します。

### `OrderStatisticResult.report`

[OrderStatisticResult のメソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L901)

```python
report() -> str
```

復元した次数、選択肢数、検算の件数を表示します。

### `OrderStatisticResult.generate_code`

[OrderStatisticResult のメソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L906)

```python
generate_code(*, standalone: bool = False) -> str
```

n と選択肢 n 行を読み、答えを 1 行ずつ出力します。

## `DPSearchOptions`

[ソース](../auto_dp.py#L1025)

追加検算の入力も含めた auto_dp の探索上限を指定します。

max_cases は列や木で愚直解を呼ぶ異なる入力数の上限です。max_length と max_nodes は追加検算にも適用します。重み付きDPでは nodes に補間と検算で使える値を優先順に並べます。省略すると小さな非負整数を使います。probes は規則的な入力や乱数で作る追加検算の件数を調整します。0 なら内部検算と指定したサンプルだけを使います。

重み付き FPS では max_weight_degree は重みの次数上限、max_degree は FPS 遷移の次数上限です。順序統計量では max_degree は得点の次数上限で、max_length は 3 以上にしてください。

```python
DPSearchOptions(
    max_terms: int = 256,
    max_length: int = 12,
    max_nodes: int = 9,
    max_cases: int = 20000,
    max_dimension: int = 32,
    max_degree: int = 6,
    max_order: int = 6,
    max_period: int = 64,
    max_power: int = 4,
    bases: tuple[int, ...] = (2, 10),
    nodes: Sequence[int] | None = None,
    probes: int = 12,
    max_weight_degree: int = 6,
)
```

**空間計算量** — O(len(nodes) + len(bases))。

## `DPWordTree`

[メソッド](#dpwordtree-メソッド) · [ソース](../auto_dp.py#L1080)

数え上げ、最大化、最小化を行う記号列モデルの遷移積を更新しながら管理します。

```python
DPWordTree(machine: _LetterMachine, word: Iterable[Any], minimize: bool = False)
```

**空間計算量** — 記号列の長さを n、次元を d として O(n d²)。

### `DPWordTree` メソッド

| メンバー | 概要 |
| --- | --- |
| [`set`](#dpwordtreeset) | 0 始まりの位置 i の記号を O(d³ log n) 時間で置き換えます。 |
| [`evaluate`](#dpwordtreeevaluate) | 半開区間 [l,r) を O(d³ log n) 時間で評価します。 |
| [`evaluate_all`](#dpwordtreeevaluate_all) | 列全体を O(d²) 時間で評価します。 |

### `DPWordTree.set`

[DPWordTree のメソッド](#dpwordtree-メソッド) · [ソース](../auto_dp.py#L1094)

```python
set(i: int, c: Any) -> None
```

0 始まりの位置 i の記号を O(d³ log n) 時間で置き換えます。

### `DPWordTree.evaluate`

[DPWordTree のメソッド](#dpwordtree-メソッド) · [ソース](../auto_dp.py#L1102)

```python
evaluate(l: int, r: int) -> int | None
```

半開区間 [l,r) を O(d³ log n) 時間で評価します。

### `DPWordTree.evaluate_all`

[DPWordTree のメソッド](#dpwordtree-メソッド) · [ソース](../auto_dp.py#L1106)

```python
evaluate_all() -> int | None
```

列全体を O(d²) 時間で評価します。

## `DPSearchResult`

[メソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1112)

auto_dp が選んだ推測結果、探索履歴、計測結果です。

fit からオートマトンや多項式モデルを含む元の推測結果を参照できます。探索中のキャッシュは結果を返す前に解放します。

線形記号列モデルでは同じ入力に対する出力の加算、減算、乗算、非負整数乗ができます。演算結果は全ての元モデルが PROVEN の場合に PROVEN、それ以外では CONJECTURED です。等価性判定は復元したモデル同士を比較します。元の愚直解との一致は保証しません。

```python
DPSearchResult(
    status: _Status,
    method: str | None,
    fit: _Fit | None,
    elapsed: float,
    oracle_calls: int,
    timed_out: bool,
    history: tuple[str, ...],
)
```

**空間計算量** — 選択したモデルと記録した探索履歴の分。

### `DPSearchResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`evaluate`](#dpsearchresultevaluate) | 添字、列、木を評価します。 |
| [`sum_ranges`](#dpsearchresultsum_ranges) | 各変数の閉区間を指定し、桁 DP モデルの値の総和を求めます。 |
| [`reverse`](#dpsearchresultreverse) | 記号列を逆順に評価する線形モデルを返します。 |
| [`minimize`](#dpsearchresultminimize) | 素数を法として、等価で次元が最小の線形記号列モデルを返します。 |
| [`counterexample`](#dpsearchresultcounterexample) | 2 つの線形モデルの出力が異なる最短の記号列を返します。等価なら None を返します。 |
| [`equivalent`](#dpsearchresultequivalent) | 復元した 2 つの線形モデルが全ての記号列で等しいかを判定します。 |
| [`prefix_values`](#dpsearchresultprefix_values) | 空列から順に全ての接頭辞を線形記号列モデルで評価します。 |
| [`suffix_values`](#dpsearchresultsuffix_values) | 入力全体から空列まで順に全ての接尾辞を線形記号列モデルで評価します。 |
| [`remove_each`](#dpsearchresultremove_each) | 各位置を 1 つだけ削除した結果を線形記号列モデルで評価します。 |
| [`replace_each`](#dpsearchresultreplace_each) | 各位置を独立に c へ置き換えた結果を線形記号列モデルで評価します。 |
| [`evaluate_replacements`](#dpsearchresultevaluate_replacements) | 位置ごとに各記号への置換結果を、指定順またはモデルの記号順で返します。 |
| [`sum_substrings`](#dpsearchresultsum_substrings) | 空でない全連続区間について線形記号列モデルの値を合計します。 |
| [`sum_choices`](#dpsearchresultsum_choices) | 各位置の独立な選択肢、または記号に対応する置換候補について総和を求めます。 |
| [`expectation`](#dpsearchresultexpectation) | 各位置の選択肢に整数の重みを付け、独立に選んだときの期待値を素数を法として求めます。 |
| [`sum_subsequences`](#dpsearchresultsum_subsequences) | 空部分列を含めて位置の選び方ごとに合計します。同じ列も重複して数えます。 |
| [`sum_all`](#dpsearchresultsum_all) | 各記号の遷移行列の和を累乗し、指定した長さの全ての列について総和を求めます。 |
| [`segment_tree`](#dpsearchresultsegment_tree) | 順序を保った遷移積を管理する一点更新可能な木を O(n d³) 時間で構築します。 |
| [`evaluate_runs`](#dpsearchresultevaluate_runs) | (記号, 繰り返し回数) の列を展開せずに評価します。 |
| [`sum_products`](#dpsearchresultsum_products) | 選択した 1 状態の FPS モデルで、記号の出現回数を使って出力を定数倍して足し合わせます。 |
| [`validate`](#dpsearchresultvalidate) | 探索を再開せずに新しい入力で検算します。 |
| [`report`](#dpsearchresultreport) | 試したパラメーター、棄却した候補、選択した推測結果を表示します。 |
| [`generate_code`](#dpsearchresultgenerate_code) | 探索や愚直解の処理を含まない提出用コードを生成します。 |
| [`__add__`](#dpsearchresult__add__) | — |
| [`__sub__`](#dpsearchresult__sub__) | — |
| [`__mul__`](#dpsearchresult__mul__) | — |
| [`__pow__`](#dpsearchresult__pow__) | — |

### `DPSearchResult.evaluate`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1140)

```python
evaluate(
    x: Any,
    *,
    tree_format: TreeFormat | None = None,
    root: int | None = None,
    labels: Iterable[Any] | None = None,
) -> int | None | list[int]
```

添字、列、木を評価します。グラフ形式では頂点番号順にラベルを渡せます。

### `DPSearchResult.sum_ranges`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1150)

```python
sum_ranges(*bounds: tuple[int, int]) -> int
```

各変数の閉区間を指定し、桁 DP モデルの値の総和を求めます。

### `DPSearchResult.reverse`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1196)

```python
reverse() -> 'DPSearchResult'
```

記号列を逆順に評価する線形モデルを返します。

### `DPSearchResult.minimize`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1200)

```python
minimize() -> 'DPSearchResult'
```

素数を法として、等価で次元が最小の線形記号列モデルを返します。

### `DPSearchResult.counterexample`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1204)

```python
counterexample(other: 'DPSearchResult') -> tuple[Any, ...] | None
```

2 つの線形モデルの出力が異なる最短の記号列を返します。等価なら None を返します。

### `DPSearchResult.equivalent`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1208)

```python
equivalent(other: 'DPSearchResult') -> bool
```

復元した 2 つの線形モデルが全ての記号列で等しいかを判定します。

### `DPSearchResult.prefix_values`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1212)

```python
prefix_values(word: Iterable[Any]) -> list[int]
```

空列から順に全ての接頭辞を線形記号列モデルで評価します。

### `DPSearchResult.suffix_values`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1216)

```python
suffix_values(word: Iterable[Any]) -> list[int]
```

入力全体から空列まで順に全ての接尾辞を線形記号列モデルで評価します。

### `DPSearchResult.remove_each`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1220)

```python
remove_each(word: Iterable[Any]) -> list[int]
```

各位置を 1 つだけ削除した結果を線形記号列モデルで評価します。

### `DPSearchResult.replace_each`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1224)

```python
replace_each(word: Iterable[Any], c: Any) -> list[int]
```

各位置を独立に c へ置き換えた結果を線形記号列モデルで評価します。

### `DPSearchResult.evaluate_replacements`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1228)

```python
evaluate_replacements(
    word: Iterable[Any],
    alphabet: Iterable[Any] | None = None,
) -> list[list[int]]
```

位置ごとに各記号への置換結果を、指定順またはモデルの記号順で返します。

### `DPSearchResult.sum_substrings`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1233)

```python
sum_substrings(word: Iterable[Any]) -> int
```

空でない全連続区間について線形記号列モデルの値を合計します。

### `DPSearchResult.sum_choices`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1253)

```python
sum_choices(
    word: Iterable[Any],
    *,
    choices: Mapping[Any, Iterable[Any]] | None = None,
) -> int | list[int]
```

各位置の独立な選択肢、または記号に対応する置換候補について総和を求めます。

### `DPSearchResult.expectation`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1260)

```python
expectation(rows: Iterable[Mapping[Any, int]]) -> int | list[int]
```

各位置の選択肢に整数の重みを付け、独立に選んだときの期待値を素数を法として求めます。各行の重みの総和に逆元が必要です。

### `DPSearchResult.sum_subsequences`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1264)

```python
sum_subsequences(word: Iterable[Any]) -> int
```

空部分列を含めて位置の選び方ごとに合計します。同じ列も重複して数えます。

### `DPSearchResult.sum_all`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1272)

```python
sum_all(length: int) -> int
```

各記号の遷移行列の和を累乗し、指定した長さの全ての列について総和を求めます。

### `DPSearchResult.segment_tree`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1279)

```python
segment_tree(word: Iterable[Any]) -> DPWordTree
```

順序を保った遷移積を管理する一点更新可能な木を O(n d³) 時間で構築します。

### `DPSearchResult.evaluate_runs`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1284)

```python
evaluate_runs(runs: Iterable[tuple[Any, int]]) -> int | None
```

(記号, 繰り返し回数) の列を展開せずに評価します。

### `DPSearchResult.sum_products`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1293)

```python
sum_products(
    symbols: Iterable[Any],
    terms: Iterable[tuple[int, Sequence[int]]],
    *,
    precision: int | None = None,
) -> list[int]
```

選択した 1 状態の FPS モデルで、記号の出現回数を使って出力を定数倍して足し合わせます。

### `DPSearchResult.validate`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1305)

```python
validate(checks: Iterable[tuple[Any, Any]]) -> bool
```

探索を再開せずに新しい入力で検算します。

### `DPSearchResult.report`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1309)

```python
report() -> str
```

試したパラメーター、棄却した候補、選択した推測結果を表示します。

### `DPSearchResult.generate_code`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1315)

```python
generate_code(*, standalone: bool = False) -> str
```

探索や愚直解の処理を含まない提出用コードを生成します。

### `DPSearchResult.__add__`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1184)

```python
__add__(other: 'DPSearchResult') -> 'DPSearchResult'
```

### `DPSearchResult.__sub__`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1187)

```python
__sub__(other: 'DPSearchResult') -> 'DPSearchResult'
```

### `DPSearchResult.__mul__`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1190)

```python
__mul__(other: 'DPSearchResult') -> 'DPSearchResult'
```

### `DPSearchResult.__pow__`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1193)

```python
__pow__(exponent: int) -> 'DPSearchResult'
```

## `auto_dp`

[ソース](../auto_dp.py#L2119)

愚直解の答えを保存し、時間予算を目安にDPの高速な評価方法を探索します。

```python
auto_dp(
    naive: Iterable[int] | Callable[..., Any],
    alphabet: Iterable[Any] | None = None,
    *,
    checks: Iterable[tuple[Any, Any]] = (),
    kind: _Kind = 'auto',
    mod: int | None = None,
    max_n: int | None = None,
    time_limit: float = 10.0,
    order_bound: int | None = None,
    dimension_bound: int | None = None,
    degree_bound: int | None = None,
    equation: Sequence[Sequence[int]] | None = None,
    operations: Iterable[Any] = '*',
    tree_format: TreeFormat = 'postfix',
    weights: Iterable[int] | None = None,
    initial: Any = _NO_STATE,
    accept: Callable[[Any], int] | None = None,
    canonicalize: Callable[[Any], Any] | None = None,
    affine: bool = False,
    domain: WeightDomain | None = None,
    size: int | None = None,
    choose: int | None = None,
    strategy: Literal['auto', 'active', 'exhaustive'] = 'auto',
    moments: int = 2,
    base: int = 2,
    arity: int = 1,
    choices: int | None = None,
    options: DPSearchOptions | None = None,
    seed: int = 0,
    verbose: bool = False,
) -> DPSearchResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `naive` | `Iterable[int] \| Callable[..., Any]` | 0 始まりの数列、短い入力に対する愚直解、整数に対する判定関数、または状態遷移関数。 |
| `alphabet` | `Iterable[Any] \| None` | 有限の記号集合、木の葉、または補間点。文字列を指定すると愚直解にも文字列を渡します。 |
| `checks` | `Iterable[tuple[Any, Any]]` | 学習データと別に与える、正しいと分かっている入力と出力の組。 |
| `kind` | `_Kind` | auto、sequence、word、weights、tree、max_plus、min_plus、fps、weighted_fps、order_statistics、digits、states、simulation、subsets、vector、moments のいずれか。 |
| `mod` | `int \| None` | 数え上げの法となる素数。既定値は 998244353。明示すると整数の最適化を自動探索から除外します。 |
| `max_n` | `int \| None` | 特異点を持つ漸化式を除外するための、評価が必要な最大の添字。 |
| `time_limit` | `float` | 正の秒数。呼び出しの合間に時間を確認するため、愚直解や推測処理の1回分が予算を超えることがあります。 |
| `order_bound` | `int \| None` | 数列の定数係数線形漸化式の証明済みの次数上界。 |
| `dimension_bound` | `int \| None` | 列、木、重み付きDPの証明済みの次元上界。 |
| `degree_bound` | `int \| None` | 重み付きDPを保証するための各重みに関する証明済みの次数上界。 |
| `equation` | `Sequence[Sequence[int]] \| None` | auto_guess と同じ形式で与える証明済みの母関数の方程式。 |
| `operations` | `Iterable[Any]` | 後置記法の二項演算の記号、またはグラフ形式で使用できる辺ラベルの有限集合。 |
| `tree_format` | `TreeFormat` | adjacency、edges、parent のいずれかを指定すると kind="tree" が選ばれます。頂点が複数種類なら愚直解は naive(tree, labels)、検算の各要素は ((tree, labels), answer) です。 |
| `weights` | `Iterable[int] \| None` | （記号、重み）の列で試す整数の重み。重み付き FPS と有限アルファベットの FPS を試します。 |
| `initial` | `Any` | states の初期状態、または simulation の初期整数ベクトル。 |
| `accept` | `Callable[[Any], int] \| None` | 状態ごとの終了時の重みです。既定値は 1 です。遷移先を選択肢ごとに 1 回ずつ列挙します。 |
| `canonicalize` | `Callable[[Any], Any] \| None` | 終了時の重みと遷移先ごとの重複度を保って状態をまとめます。 |
| `affine` | `bool` | 全成分に同じ整数を加える操作と、決定的な状態遷移の順序を交換できると仮定します。 |
| `domain` | `WeightDomain \| None` | 多項式として延長するための有効な重みの格子です。自作の関数には位置と節点数を渡します。 |
| `size` | `int \| None` | 選択数を指定する subsets の入力長です。 |
| `choose` | `int \| None` | subsets で選ぶ位置の数です。size と choose を両方省略すると、全ての選択数の結果を返します。 |
| `strategy` | `Literal['auto', 'active', 'exhaustive']` | word と digits で反例を利用する能動学習か、長さごとの全列挙を選びます。 |
| `moments` | `int` | kind="moments" で求める最大のべき指数です。出力は 0 乗から始まります。 |
| `base` | `int` | kind="digits" の基数です。愚直解は 0 を含む整数を受け取ります。 |
| `arity` | `int` | 桁を並べて同時に読む非負整数の引数の数です。 |
| `choices` | `int \| None` | 各行から独立に選ぶときの選択肢数。多項式の得点関数と昇順の全順位の和を推測します。 |
| `options` | `DPSearchOptions \| None` | 愚直解が重い場合などの探索上限と検算の設定。 |
| `seed` | `int` | 追加検算を再現するための乱数のシード。 |
| `verbose` | `bool` | 探索中に履歴を標準エラー出力に書き出すかどうか。 |

**使用例**

```python
from cplib.tools.auto_dp import auto_dp

r = auto_dp(sum, [1, 3], checks=[([3]*20, 60)])
r.status, r.evaluate([3, 1, 3])  # => ('VALIDATED', 7)
r = auto_dp(lambda w: [sum(v for _, v in w)], 'a', weights=range(10))
r.evaluate([('a', 7), ('a', 8)])  # => [15]
```

**時間計算量** — 試した推測処理、異なる入力に対する愚直解、検算の計算時間の合計。

**空間計算量** — 入力数または項数の上限まで保存した入力と答えに、推測の作業領域を加えた量。
