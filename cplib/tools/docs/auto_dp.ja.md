<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.tools.auto_dp

[English](auto_dp.md)

[パッケージガイド](../README.ja.md) · [ソース](../auto_dp.py)

[`GuessResult`](#guessresult) · [`auto_guess`](#auto_guess) · [`WordGuessResult`](#wordguessresult) · [`auto_guess_word`](#auto_guess_word) · [`WeightGuessResult`](#weightguessresult) · [`auto_guess_weights`](#auto_guess_weights) · [`StructuredGuessResult`](#structuredguessresult) · [`auto_guess_tree`](#auto_guess_tree) · [`auto_guess_max_plus`](#auto_guess_max_plus) · [`auto_guess_fps`](#auto_guess_fps) · [`auto_guess_weighted_fps`](#auto_guess_weighted_fps) · [`OrderStatisticResult`](#orderstatisticresult) · [`DPSearchOptions`](#dpsearchoptions) · [`DPWordTree`](#dpwordtree) · [`DPSearchResult`](#dpsearchresult) · [`auto_guess_order_statistics`](#auto_guess_order_statistics) · [`auto_dp`](#auto_dp) · [`auto_sequence`](#auto_sequence) · [`FrequencyFit`](#frequencyfit) · [`MultisetTracker`](#multisettracker) · [`RangeResult`](#rangeresult) · [`RangeTree`](#rangetree) · [`auto_range`](#auto_range)

## `GuessResult`

[メソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L86)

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
| [`expression`](#guessresultexpression) | 複数の数列を組み合わせて使えるよう、初期化コードと n の式を返します。 |
| [`generate_code`](#guessresultgenerate_code) | 添字を 1 つ読み込む解答を生成します。 |

### `GuessResult.method`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L108)

```python
method: str | None
```

選択した手法を返します。候補を 1 つに絞れなかったときは None を返します。

### `GuessResult.evaluate`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L117)

```python
evaluate(n: int) -> int
```

評価可能な範囲の非負の添字に対して、選択したモデルの値を計算します。

### `GuessResult.validate`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L125)

```python
validate(checks: Iterable[tuple[int, int]]) -> bool
```

探索結果を変更せず、推測時の素数を法として追加のサンプルと比較します。

### `GuessResult.report`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L131)

```python
report() -> str
```

最後の探索と、残った各候補の計算量をまとめます。

### `GuessResult.expression`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L144)

```python
expression: tuple[str, str]
```

複数の数列を組み合わせて使えるよう、初期化コードと n の式を返します。

### `GuessResult.generate_code`

[GuessResult のメソッド](#guessresult-メソッド) · [ソース](../auto_dp.py#L148)

```python
generate_code(*, standalone: bool = False, minimal: bool = False) -> str
```

添字を 1 つ読み込む解答を生成します。minimal=True で単独で実行できる軽量版になります。

## `auto_guess`

[ソース](../auto_dp.py#L153)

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

result = auto_guess((n * n for n in range(100)), checks=[(1000, 1000000)])
assert (result.status, result.method, result.evaluate(50)) == ('VALIDATED', 'quasipolynomial', 2500)
```

**時間計算量**

各回の推測に O(L² + L P (h+1) + L U² d (h+1))。さらに多項式の求根、桁遷移の推測、既知数列との関係式の推測、代数方程式の変換、外部サンプルの検算にかかる時間が加わります。L は読み込んだ項数、P は周期の上限、d は多項式係数線形漸化式の階数の上限、h は次数の上限で、U = (d+1)(h+1) です。

**空間計算量** — 漸化式の推測に O(L U)。さらに桁遷移の推測、診断情報、サンプル、評価時の作業領域が必要です。

## `WordGuessResult`

[メソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L280)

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

[WordGuessResult のメソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L300)

```python
evaluate(word: Iterable[Symbol]) -> int
```

選択したオートマトンで 1 つの文字列を評価します。

### `WordGuessResult.validate`

[WordGuessResult のメソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L304)

```python
validate(checks: Iterable[tuple[Iterable[Symbol], int]]) -> bool
```

推測時の素数を法として、追加の文字列サンプルと比較します。

### `WordGuessResult.report`

[WordGuessResult のメソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L309)

```python
report() -> str
```

次元、サンプル数、結果の根拠を表示します。

### `WordGuessResult.generate_code`

[WordGuessResult のメソッド](#wordguessresult-メソッド) · [ソース](../auto_dp.py#L315)

```python
generate_code(
    *,
    standalone: bool = False,
    minimal: bool = False,
    operation: WordOperation = 'evaluate',
    choices: Mapping[Any, Iterable[Symbol]] | None = None,
) -> str
```

標準入力から文字列を 1 つ読み込む解答を生成します。必要に応じて expander.sh で展開します。

minimal=True または集計操作を指定すると、単独で実行できる DP のループを生成します。入出力形式と対応する操作は DPSearchResult.generate_code を参照してください。

## `auto_guess_word`

[ソース](../auto_dp.py#L350)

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
assert (result.status, result.evaluate('aba')) == ('PROVEN', 2)
```

**時間計算量**

列挙した文字列が N 個、文字が b 種類、状態数が d のとき O(max_length * (N (d+1)² + b d³)) に加え、愚直解と外部サンプルの検算の時間が必要です。文字が 1 種類のときはさらに消去法に O(N² (d+1)) かかります。

**空間計算量** — O(N (d+1) + b d²) に加え、検算データと愚直解の作業領域が必要です。

## `WeightGuessResult`

[メソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L442)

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

[WeightGuessResult のメソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L458)

```python
evaluate(weights: Iterable[int]) -> int
```

推測した DP を整数の重み列に適用します。

### `WeightGuessResult.validate`

[WeightGuessResult のメソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L462)

```python
validate(checks: Iterable[tuple[Sequence[int], int]]) -> bool
```

追加の重み列を検算します。

### `WeightGuessResult.report`

[WeightGuessResult のメソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L467)

```python
report() -> str
```

推測結果または最初の検算失敗の理由を示します。

### `WeightGuessResult.generate_code`

[WeightGuessResult のメソッド](#weightguessresult-メソッド) · [ソース](../auto_dp.py#L472)

```python
generate_code(*, standalone: bool = False, minimal: bool = False) -> str
```

空白区切りの重みを 1 行読み込む解答を生成します。

## `auto_guess_weights`

[ソース](../auto_dp.py#L477)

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
assert (result.status, result.evaluate([5, 8])) == ('VALIDATED', 13)
```

**時間計算量**

補間点 b 個、状態数 d に対して遷移の推測と O(b**max_length * max_length * (d+1)² b)。さらに愚直解と外部サンプルの検算の時間が必要です。

**空間計算量** — 遷移の推測の作業領域と検算データ。

## `StructuredGuessResult`

[メソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L549)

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
    _choice_rows: bool = False,
)
```

**空間計算量** — 推測したオートマトンと診断メッセージ1件分。

### `StructuredGuessResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`evaluate`](#structuredguessresultevaluate) | 木、記号列、行動別の得点表を評価します。 |
| [`validate`](#structuredguessresultvalidate) | 係数列の末尾の零を無視して追加の答えを検算します。 |
| [`report`](#structuredguessresultreport) | 復元した次元、サンプル数、検算結果を表示します。 |
| [`generate_code`](#structuredguessresultgenerate_code) | 1行読み込み、得点、None、または空白区切りの係数を出力するコードを生成します。 |

### `StructuredGuessResult.evaluate`

[StructuredGuessResult のメソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L571)

```python
evaluate(
    word: Iterable[Symbol] | GraphTree,
    *,
    tree_format: TreeFormat | None = None,
    root: int | None = None,
    labels: Iterable[Symbol] | None = None,
) -> int | None | list[int]
```

木、記号列、行動別の得点表を評価します。グラフ形式の木には頂点番号順のラベルを渡せます。

### `StructuredGuessResult.validate`

[StructuredGuessResult のメソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L587)

```python
validate(checks: Iterable[tuple[Iterable[Symbol] | GraphTree, _Answer]]) -> bool
```

係数列の末尾の零を無視して追加の答えを検算します。

### `StructuredGuessResult.report`

[StructuredGuessResult のメソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L592)

```python
report() -> str
```

復元した次元、サンプル数、検算結果を表示します。

### `StructuredGuessResult.generate_code`

[StructuredGuessResult のメソッド](#structuredguessresult-メソッド) · [ソース](../auto_dp.py#L598)

```python
generate_code(*, standalone: bool = False, minimal: bool = False) -> str
```

1行読み込み、得点、None、または空白区切りの係数を出力するコードを生成します。

## `auto_guess_tree`

[ソース](../auto_dp.py#L705)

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
assert (result.status, result.evaluate('xxx**')) == ('PROVEN', 3)
result = auto_guess_tree(len, tree_format='adjacency', max_nodes=5)
result.evaluate([[1, 2], [0], [0]])  # => 3
```

**時間計算量** — find_tree_automaton 1回分と、検証用・外部検算用の愚直解および評価のコスト。

**空間計算量** — 探索の作業領域に木 N 本分の O(N max_nodes) と検算データの保存領域を加えた量。

## `auto_guess_max_plus`

[ソース](../auto_dp.py#L795)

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

result = auto_guess_max_plus(len, 'ab', checks=[('a' * 50, 50)])
assert (result.status, result.evaluate('abba')) == ('VALIDATED', 4)
```

**時間計算量** — find_max_plus_automaton 1回分と、検証用・外部検算用の愚直解および評価のコスト。

**空間計算量** — 探索の作業領域と検算データの保存領域。

## `auto_guess_fps`

[ソース](../auto_dp.py#L843)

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

result = auto_guess_fps(lambda w: [0] * len(w) + [1], 'a')
result.evaluate('aa')  # => [0, 0, 1]
```

**時間計算量** — find_fps_automaton 1回分と、検証用・外部検算用の愚直解および評価のコスト。

**空間計算量** — 探索の作業領域と検算データの保存領域。

## `auto_guess_weighted_fps`

[ソース](../auto_dp.py#L872)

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
assert (result.status, result.evaluate([('a', 5), ('a', 7)])) == ('VALIDATED', [12])
```

**時間計算量** — find_weighted_fps_automaton 1回分と、保留した入力と検算に対する愚直解および評価の計算時間です。

**空間計算量** — 探索の作業領域と検算データの保存領域。

## `OrderStatisticResult`

[メソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L913)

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

[OrderStatisticResult のメソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L931)

```python
evaluate(rows: Iterable[Iterable[int]]) -> list[int]
```

sum_order_statistics を使い、末尾の 0 も含む全順位の答えを返します。

### `OrderStatisticResult.validate`

[OrderStatisticResult のメソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L936)

```python
validate(checks: Iterable[tuple[Iterable[Iterable[int]], Sequence[int]]]) -> bool
```

復元時の素数を法として全順位の答えを比較します。

### `OrderStatisticResult.report`

[OrderStatisticResult のメソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L940)

```python
report() -> str
```

復元した次数、選択肢数、検算の件数を表示します。

### `OrderStatisticResult.generate_code`

[OrderStatisticResult のメソッド](#orderstatisticresult-メソッド) · [ソース](../auto_dp.py#L945)

```python
generate_code(*, standalone: bool = False, minimal: bool = False) -> str
```

n と選択肢 n 行を読み、答えを 1 行ずつ出力します。

## `DPSearchOptions`

[ソース](../auto_dp.py#L1124)

追加検算の入力も含めた auto_dp の探索上限を指定します。

max_terms、max_dimension、max_degree を省略すると None になり、探索時に通常は 256、32、6 を使います。上界を指定した場合は、それぞれ order_bound の 2 倍、dimension_bound、degree_bound を下回らないように既定の上限を引き上げます。明示した上限や補間点を優先します。

max_cases は列や木で愚直解を呼ぶ異なる入力数の上限です。max_length と max_nodes は追加検算にも適用します。重み付きDPでは nodes に補間と検算で使える値を優先順に並べます。省略すると小さな非負整数を使います。probes は規則的な入力や乱数で作る追加検算の件数を調整します。0 なら内部検算と指定したサンプルだけを使います。

記号列と桁 DP の線形モデルの追加検算では、接頭辞と接尾辞を組み合わせ、常に 0 を返す候補には長い繰り返しや周期列も試します。標本の Hankel 行列の階数は必要な次元の下限です。正しさの証明には別途根拠が必要です。

digits の max_cases は先頭に 0 の列を加えた記号列も別々に数えます。同じ整数の組に対して愚直解を呼ぶのは 1 回です。states では max_cases が到達可能な状態数、max_terms が DP で求める先頭の項数の上限です。

重み付き FPS では max_weight_degree は重みの次数上限、max_degree は FPS 遷移の次数上限です。順序統計量では max_degree は得点の次数上限で、max_length は 3 以上にしてください。

```python
DPSearchOptions(
    max_terms: int | None = None,
    max_length: int = 12,
    max_nodes: int = 9,
    max_cases: int = 20000,
    max_dimension: int | None = None,
    max_degree: int | None = None,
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

[メソッド](#dpwordtree-メソッド) · [ソース](../auto_dp.py#L1216)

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

[DPWordTree のメソッド](#dpwordtree-メソッド) · [ソース](../auto_dp.py#L1230)

```python
set(i: int, c: Any) -> None
```

0 始まりの位置 i の記号を O(d³ log n) 時間で置き換えます。

### `DPWordTree.evaluate`

[DPWordTree のメソッド](#dpwordtree-メソッド) · [ソース](../auto_dp.py#L1238)

```python
evaluate(l: int, r: int) -> int | None
```

半開区間 [l,r) を O(d³ log n) 時間で評価します。

### `DPWordTree.evaluate_all`

[DPWordTree のメソッド](#dpwordtree-メソッド) · [ソース](../auto_dp.py#L1242)

```python
evaluate_all() -> int | None
```

列全体を O(d²) 時間で評価します。

## `DPSearchResult`

[メソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1248)

1 回の探索で選ばれたモデル、探索履歴、計測結果です。

FAILED と AMBIGUOUS では fit は None です。再探索の前に report() で原因を確認できます。その他の場合、evaluate は整数、整数のリスト、または到達不能を表す None を返します。探索終了時にキャッシュを解放します。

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
| [`automaton`](#dpsearchresultautomaton) | 記号列、木、得点、FPS のオートマトンを返します。それ以外の結果では None です。 |
| [`evaluate`](#dpsearchresultevaluate) | 添字、記号列、木、行動別の得点表を評価します。 |
| [`sum_ranges`](#dpsearchresultsum_ranges) | 桁 DP の各変数に区間を指定して総和を求めます。出力がベクトルなら成分ごとに合計します。 |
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
| [`best_choices`](#dpsearchresultbest_choices) | 学習した行動列の得点に各位置で選んだ行動の得点を加え、最大値または最小値を求めます。 |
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

### `DPSearchResult.automaton`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1278)

```python
automaton: WeightedAutomaton[Any] | TreeAutomaton[Any] | MaxPlusAutomaton[Any] | FPSAutomaton[Any] | None
```

記号列、木、得点、FPS のオートマトンを返します。それ以外の結果では None です。

isinstance でモデルの型を確認してから固有の操作を使えます。min-plus の場合は得点の符号が反転しています。choice_scores 指定時のオートマトンは行動列を読みます。木でベクトルを出力する場合、オートマトンは先頭成分を返します。全成分を得るには探索結果の evaluate を使います。

### `DPSearchResult.evaluate`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1291)

```python
evaluate(
    x: Any,
    *,
    tree_format: TreeFormat | None = None,
    root: int | None = None,
    labels: Iterable[Any] | None = None,
) -> int | None | list[int]
```

添字、記号列、木、行動別の得点表を評価します。グラフ形式の木には頂点番号順のラベルを渡せます。

### `DPSearchResult.sum_ranges`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1301)

```python
sum_ranges(
    *bounds: tuple[int | str, int | str],
    inclusive: bool | Sequence[bool] = False,
) -> int | list[int]
```

桁 DP の各変数に区間を指定して総和を求めます。出力がベクトルなら成分ごとに合計します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `*bounds` | `tuple[int \| str, int \| str]` | 変数ごとに 0 <= l <= r を満たす (l, r) を渡します。整数と数字列を混ぜて指定できます。文字列はモデルの基数（2～36）で読み、先頭の 0 も許します。 |
| `inclusive` | `bool \| Sequence[bool]` | False なら半開区間 [l, r)、True なら閉区間 [l, r] です。真偽値を変数の順に並べると右端を含めるかどうかを個別に指定できます。空区間が一つでもあれば全成分が 0 になります。 |

**使用例**

```python
from cplib.tools.auto_dp import auto_dp

def unit(x: int) -> int:
    return 1
r = auto_dp(unit, kind="digits", base=10)
assert (r.sum_ranges((1, "30")), r.sum_ranges((1, "30"), inclusive=True)) == (29, 30)
```

### `DPSearchResult.reverse`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1354)

```python
reverse() -> 'DPSearchResult'
```

記号列を逆順に評価する線形モデルを返します。

### `DPSearchResult.minimize`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1358)

```python
minimize() -> 'DPSearchResult'
```

素数を法として、等価で次元が最小の線形記号列モデルを返します。

### `DPSearchResult.counterexample`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1362)

```python
counterexample(other: 'DPSearchResult') -> tuple[Any, ...] | None
```

2 つの線形モデルの出力が異なる最短の記号列を返します。等価なら None を返します。

### `DPSearchResult.equivalent`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1366)

```python
equivalent(other: 'DPSearchResult') -> bool
```

復元した 2 つの線形モデルが全ての記号列で等しいかを判定します。

### `DPSearchResult.prefix_values`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1370)

```python
prefix_values(word: Iterable[Any]) -> list[int]
```

空列から順に全ての接頭辞を線形記号列モデルで評価します。

### `DPSearchResult.suffix_values`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1374)

```python
suffix_values(word: Iterable[Any]) -> list[int]
```

入力全体から空列まで順に全ての接尾辞を線形記号列モデルで評価します。

### `DPSearchResult.remove_each`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1378)

```python
remove_each(word: Iterable[Any]) -> list[int]
```

各位置を 1 つだけ削除した結果を線形記号列モデルで評価します。

### `DPSearchResult.replace_each`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1382)

```python
replace_each(word: Iterable[Any], c: Any) -> list[int]
```

各位置を独立に c へ置き換えた結果を線形記号列モデルで評価します。

### `DPSearchResult.evaluate_replacements`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1386)

```python
evaluate_replacements(
    word: Iterable[Any],
    alphabet: Iterable[Any] | None = None,
) -> list[list[int]]
```

位置ごとに各記号への置換結果を、指定順またはモデルの記号順で返します。

### `DPSearchResult.sum_substrings`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1391)

```python
sum_substrings(word: Iterable[Any]) -> int
```

空でない全連続区間について線形記号列モデルの値を合計します。

### `DPSearchResult.sum_choices`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1411)

```python
sum_choices(
    word: Iterable[Any],
    *,
    choices: Mapping[Any, Iterable[Any]] | None = None,
) -> int | list[int]
```

各位置の独立な選択肢、または記号に対応する置換候補について総和を求めます。

### `DPSearchResult.best_choices`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1436)

```python
best_choices(
    rows: Iterable[Mapping[Any, int] | Sequence[int]],
    *,
    steps: Mapping[Any, int] | None = None,
    restore: bool = False,
) -> int | tuple[int, list[Any]] | None
```

学習した行動列の得点に各位置で選んだ行動の得点を加え、最大値または最小値を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `rows` | `Iterable[Mapping[Any, int] \| Sequence[int]]` | 各行にアルファベット順の得点列、または選べる行動と得点の対応を与えます。 |
| `steps` | `Mapping[Any, int] \| None` | 行動ごとに進む正の距離。位置 0 から len(rows) まで進み、位置 i に着地するときに rows[i - 1] の得点を加算します。省略すると各行で 1 つずつ行動を選びます。 |
| `restore` | `bool` | True なら最適な経路の一例を (得点, 行動のリスト) で返します。到達できなければ None です。 |

**戻り値** — 学習した列の得点を含む最大値または最小値です。最終行まで進めなければ None です。

**使用例**

```python
from cplib.tools.auto_dp import auto_dp

def score(s: str) -> int | None:
    return None if 'aa' in s else 0
r = auto_dp(score, 'ab', objective='max')
r.best_choices([[5, 1], [8, 2]])  # => 9
r.best_choices([[5, 1], [8, 2]], steps={'a': 2, 'b': 1}, restore=True)  # => (8, ['a'])
```

### `DPSearchResult.expectation`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1464)

```python
expectation(rows: Iterable[Mapping[Any, int]]) -> int | list[int]
```

各位置の選択肢に整数の重みを付け、独立に選んだときの期待値を素数を法として求めます。各行の重みの総和に逆元が必要です。

### `DPSearchResult.sum_subsequences`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1468)

```python
sum_subsequences(word: Iterable[Any]) -> int
```

空部分列を含めて位置の選び方ごとに合計します。同じ列も重複して数えます。

### `DPSearchResult.sum_all`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1476)

```python
sum_all(length: int) -> int
```

各記号の遷移行列の和を累乗し、指定した長さの全ての列について総和を求めます。

### `DPSearchResult.segment_tree`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1483)

```python
segment_tree(word: Iterable[Any]) -> DPWordTree
```

順序を保った遷移積を管理する一点更新可能な木を O(n d³) 時間で構築します。

### `DPSearchResult.evaluate_runs`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1488)

```python
evaluate_runs(runs: Iterable[tuple[Any, int]]) -> int | None
```

(記号, 繰り返し回数) の列を展開せずに評価します。

### `DPSearchResult.sum_products`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1497)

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

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1508)

```python
validate(checks: Iterable[tuple[Any, Any]]) -> bool
```

探索を再開せずに新しい入力で検算します。

### `DPSearchResult.report`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1512)

```python
report() -> str
```

試したパラメーター、棄却した候補、選択した推測結果を表示します。

### `DPSearchResult.generate_code`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1517)

```python
generate_code(
    *,
    standalone: bool = False,
    minimal: bool = False,
    operation: WordOperation | Literal['sum_ranges', 'best_choices'] = 'evaluate',
    steps: Mapping[Any, int] | None = None,
    choices: Mapping[Any, Iterable[Any]] | None = None,
    inclusive: bool | Sequence[bool] = False,
) -> str
```

探索や愚直解の処理を含まない提出用コードを生成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `standalone` | `bool` | 必要な cplib の定義をコードに含めます。軽量版はこの引数を省いても単独で動作します。 |
| `minimal` | `bool` | 単独で動く評価コードを生成します。簡単な遷移はループで出力し、漸化式や多項式の計算には cplib の既存の関数を展開して使います。 |
| `operation` | `WordOperation \| Literal['sum_ranges', 'best_choices']` | 既定は evaluate です。word、vector、moments は sum_choices、word はさらに sum_subsequences と sum_substrings、digits は sum_ranges、max_plus と min_plus は best_choices に対応します。集計または best_choices を指定すると軽量版を生成します。 |
| `steps` | `Mapping[Any, int] \| None` | best_choices で行動ごとに進む正の距離です。生成コードは得点表全体を Python のリテラル形式で 1 行で読みます。 |
| `choices` | `Mapping[Any, Iterable[Any]] \| None` | sum_choices の置換表です。指定時は evaluate と同じ形式で列を 1 本読みます。省略時は各位置の選択肢を並べた Python リテラルを 1 行で読みます。 |
| `inclusive` | `bool \| Sequence[bool]` | sum_ranges の各区間の上端を含めるかどうかを、一括または座標ごとに指定します。生成コードは十進数で L1 R1 L2 R2 ... の順に 1 行読みます。 |

### `DPSearchResult.__add__`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1342)

```python
__add__(other: 'DPSearchResult') -> 'DPSearchResult'
```

### `DPSearchResult.__sub__`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1345)

```python
__sub__(other: 'DPSearchResult') -> 'DPSearchResult'
```

### `DPSearchResult.__mul__`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1348)

```python
__mul__(other: 'DPSearchResult') -> 'DPSearchResult'
```

### `DPSearchResult.__pow__`

[DPSearchResult のメソッド](#dpsearchresult-メソッド) · [ソース](../auto_dp.py#L1351)

```python
__pow__(exponent: int) -> 'DPSearchResult'
```

## `auto_guess_order_statistics`

[ソース](../auto_dp.py#L2637)

各行から独立に選ぶときの昇順の順位ごとの和を学習します。

```python
auto_guess_order_statistics(
    naive: Callable[[list[tuple[int, ...]]], Iterable[int]],
    *,
    choices: int = 2,
    checks: Iterable[tuple[Any, Any]] = (),
    mod: int = 998244353,
    time_limit: float = 10.0,
    options: DPSearchOptions | None = None,
    seed: int = 0,
    verbose: bool = False,
) -> DPSearchResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `naive` | `Callable[[list[tuple[int, ...]]], Iterable[int]]` | 行のリストを受け取り、昇順の各順位について和を 1 個ずつ返す関数です。 |
| `choices` | `int` | 各行の要素数です。 |
| `checks` | `Iterable[tuple[Any, Any]]` | 行のリストと期待する順位別の和の組を追加の検算に使います。 |
| `mod` | `int` | 各行の要素数より大きな素数です。 |
| `time_limit` | `float` | 探索時間の目安を秒単位で指定します。 |
| `options` | `DPSearchOptions \| None` | 得点の次数、探索用の入力、検算の上限です。 |
| `seed` | `int` | 追加検算に使う乱数のシードです。 |
| `verbose` | `bool` | 探索の進捗を標準エラー出力に表示します。 |

**戻り値** — 探索結果です。成功時は推測した得点多項式と順位分布の因子を含みます。

**時間計算量** — 探索予算内で行う多項式補間、順位分布の復元、検算にかかる時間です。

**空間計算量** — キャッシュした入力と答え、および復元した得点多項式と順位分布の因子の領域です。

## `auto_dp`

[ソース](../auto_dp.py#L2679)

愚直解の答えを保存し、時間予算を目安にDPの高速な評価方法を探索します。

```python
auto_dp(
    naive: Iterable[int | Sequence[int]] | Callable[..., Any],
    alphabet: Iterable[Any] | None = None,
    *,
    checks: Iterable[tuple[Any, Any]] = (),
    kind: _Kind = 'auto',
    objective: _Objective = 'auto',
    output: _Output = 'auto',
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
    accept: Callable[[Any], int | Sequence[int]] | None = None,
    canonicalize: Callable[[Any], Any] | None = None,
    affine: bool = False,
    domain: WeightDomain | None = None,
    subsets: bool = False,
    size: int | None = None,
    choose: int | None = None,
    strategy: Literal['auto', 'active', 'exhaustive'] = 'auto',
    moments: int | None = None,
    base: int = 2,
    arity: int = 1,
    choice_scores: tuple[int, int] | None = None,
    options: DPSearchOptions | None = None,
    seed: int = 0,
    verbose: bool = False,
) -> DPSearchResult
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `naive` | `Iterable[int \| Sequence[int]] \| Callable[..., Any]` | 0 始まりの数列、短い入力に対する愚直解、整数に対する得点関数、または状態遷移関数。digits の愚直解は整数または長さが一定の空でない整数ベクトルを返します。 |
| `alphabet` | `Iterable[Any] \| None` | 有限の記号集合、木の葉、または補間点。文字列を指定すると愚直解にも文字列を渡します。 |
| `checks` | `Iterable[tuple[Any, Any]]` | 正しいと分かっている入力と出力の組。学習や検算で愚直解に問い合わせた入力は外部検算に数えません。 |
| `kind` | `_Kind` | 入力の構造です。auto、sequence、word、weights、tree、digits、states、simulation から選びます。 |
| `objective` | `_Objective` | 剰余を取る数え上げには sum、記号列の整数最適化には max または min を指定します。既定は auto です。 |
| `output` | `_Output` | 得点が 1 個なら scalar、空でない固定長の整数ベクトルなら vector、多項式の係数列なら fps を指定します。記号列や重み列の各位置、または木の各頂点に対して整数を 1 個ずつ返す場合は per_element を指定します。木では頂点番号順に返します。後置記法では葉ごと、または全トークンごとに返します。vector と per_element は末尾の 0 を保持します。既定は auto です。 |
| `mod` | `int \| None` | 数え上げの法となる素数。既定値は 998244353 です。整数の数列を探索するときは 0 を指定します。法を指定すると整数最適化の自動探索は無効になります。 |
| `max_n` | `int \| None` | 数列で必要な最大の添字、または states で必要な最大のステップ数。範囲内に特異点がある漸化式は除外します。states の直接計算では max_n と検算用の添字の最大値までを保存します。 |
| `time_limit` | `float` | 正の秒数。呼び出しの合間に時間を確認するため、愚直解や推測処理の1回分が予算を超えることがあります。 |
| `order_bound` | `int \| None` | 初めから成立する定数係数線形漸化式の階数の上界。取得する項数の既定の上限を、この値の 2 倍以上に引き上げます。 |
| `dimension_bound` | `int \| None` | 全出力で共有する状態の次元について、正しいと仮定する上界。per_element では 2 つの状態の次元それぞれの上界です。必要に応じて次元の探索上限の既定値を引き上げます。 |
| `degree_bound` | `int \| None` | weights や選択数を固定した subsets で、重み 1 個に関する次数の上界。必要なら次数の既定の上限を引き上げ、自動で選ぶ補間点を増やします。 |
| `equation` | `Sequence[Sequence[int]] \| None` | auto_guess と同じ形式で与える証明済みの母関数の方程式。 |
| `operations` | `Iterable[Any]` | 後置記法の二項演算の記号、またはグラフ形式で使用できる辺ラベルの有限集合。 |
| `tree_format` | `TreeFormat` | adjacency、edges、parent のいずれかを指定すると kind="tree" が選ばれます。頂点が複数種類なら愚直解は naive(tree, labels)、検算の各要素は ((tree, labels), answer) です。 |
| `weights` | `Iterable[int] \| None` | （記号、重み）の列で試す整数の重みです。重みに関する補間を必須にするには output="fps" を指定します。 |
| `initial` | `Any` | states の初期状態、または simulation の初期整数ベクトル。 |
| `accept` | `Callable[[Any], int \| Sequence[int]] \| None` | 状態ごとの終了時の重みです。既定値は 1 です。ベクトル出力では固定長の重みのベクトルを返します。遷移先は選択肢ごとに 1 回ずつ列挙します。 |
| `canonicalize` | `Callable[[Any], Any] \| None` | 終了時の重みと遷移先ごとの重複度を保って状態をまとめます。 |
| `affine` | `bool` | 全成分に同じ整数を加える操作と、決定的な状態遷移の順序を交換できると仮定します。 |
| `domain` | `WeightDomain \| None` | 多項式として延長するための有効な重みの格子です。自作の関数には位置と節点数を渡します。 |
| `subsets` | `bool` | 部分集合の得点を要素数ごとに合計します。size と choose の両方を指定した場合も有効になります。 |
| `size` | `int \| None` | 選択数を指定する subsets の入力長です。 |
| `choose` | `int \| None` | 選ぶ位置の数です。subsets=True で size と choose を両方省略すると、全ての要素数について和を返します。 |
| `strategy` | `Literal['auto', 'active', 'exhaustive']` | word と digits のスカラー出力では、auto は予算に余裕があれば能動学習と全列挙による検査を組み合わせます。固定長ベクトルには能動学習を使います。word で per_element を指定した場合、記号の種類が多いときは auto が能動学習を優先します。ほかの kind では auto のみ指定できます。 |
| `moments` | `int \| None` | 記号列または桁 DP のスカラー得点について、0 乗から指定した指数までを学習します。 |
| `base` | `int` | kind="digits" の基数。2 以上で、文字列を入力する場合は 36 以下です。愚直解には 0 を含む整数を渡します。 |
| `arity` | `int` | 桁を並べて同時に読む非負整数の引数の数です。 |
| `choice_scores` | `tuple[int, int] \| None` | max_plus（既定）または min_plus の学習で試す得点 (低い値, 高い値) です。愚直解は各行から 1 つ選んだ得点の和を最適化し、選択の制約は得点に依存しないものとします。列はアルファベット順です。checks と evaluate にも得点表を渡します。 |
| `options` | `DPSearchOptions \| None` | 愚直解が重い場合などの探索上限と検算の設定。 |
| `seed` | `int` | 追加検算を再現するための乱数のシード。 |
| `verbose` | `bool` | 探索中に履歴を標準エラー出力に書き出すかどうか。 |

**使用例**

```python
from cplib.tools.auto_dp import auto_dp

r = auto_dp(sum, [1, 3], checks=[([3] * 20, 60)])
assert (r.status, r.evaluate([3, 1, 3])) == ('VALIDATED', 7)
r = auto_dp(lambda t: (t.count('x'), t.count('*')), kind='tree', output='vector')
r.evaluate('xxx**')  # => [3, 2]
r = auto_dp(lambda w: (sum(w), len(w), 0), kind='weights', output='vector')
r.evaluate([4, -1, 5])  # => [8, 3, 0]
r = auto_dp(lambda w: [sum(w)-x for x in w], kind='weights', output='per_element')
r.evaluate([4, -1, 5])  # => [4, 9, 3]
r.evaluate([])  # => []
def total(word: tuple[tuple[str, int], ...]) -> list[int]:
    return [sum(v for _, v in word)]
r = auto_dp(total, 'a', weights=range(10))
r.evaluate([('a', 7), ('a', 8)])  # => [15]
```

**時間計算量** — 試した推測処理、異なる入力に対する愚直解、検算の計算時間の合計。

**空間計算量** — 入力数または項数の上限まで保存した入力と答えに、推測の作業領域を加えた量。

## `auto_sequence`

[ソース](../auto_dp.py#L2978)

関数またはイテラブルから 0 始まりの数列を推測します。

mod を省略すると整数の準多項式、床商の和、約数の和、既知の数論関数を探索します。素数を指定すると auto_dp の剰余での数列モデルを探索し、漸化式の次数上限や代数方程式を使えます。どちらも同じ型の探索結果を返します。整数の式はサンプルからの推測です。

```python
auto_sequence(
    naive: Callable[[int], int] | Iterable[int],
    *,
    checks: Iterable[tuple[int, int]] = (),
    mod: int | None = None,
    max_n: int | None = None,
    time_limit: float = 10.0,
    order_bound: int | None = None,
    equation: Sequence[Sequence[int]] | None = None,
    options: DPSearchOptions | None = None,
    verbose: bool = False,
) -> DPSearchResult
```

**時間計算量**

整数では項数 L、周期上限 p、固定した次数 d に対し、愚直解と外部検算を除いて O(L p (d+1) + L^(7/4) + (d+1) L^(3/2))。剰余での探索は auto_dp の計算量です。

**使用例**

```python
from cplib.tools.auto_dp import auto_sequence

r = auto_sequence(lambda n: sum(n//i for i in range(1, n+1)))
r.method, r.evaluate(10)  # => ('floor_quotients', 27)
auto_sequence(lambda n: 2**n, mod=101, order_bound=1).evaluate(10)  # => 14
```

## `FrequencyFit`

[メソッド](#frequencyfit-メソッド) · [ソース](../auto_dp.py#L3058)

要素数に関する多項式と、各値の正の出現回数に適用して足し合わせる多項式を保持します。

```python
FrequencyFit(size_coefficients: tuple[int, ...], frequency_coefficients: tuple[int, ...])
```

**空間計算量** — 次数 d に対して O(d+1)。

### `FrequencyFit` メソッド

| メンバー | 概要 |
| --- | --- |
| [`report`](#frequencyfitreport) | 2 つの多項式と前提条件を説明します。 |
| [`contribution`](#frequencyfitcontribution) | 指定した出現回数に対して、推測した式から寄与を計算します。 |
| [`evaluate`](#frequencyfitevaluate) | 多重集合 1 個の値を期待 O(n (d+1)) 時間で計算します。 |
| [`solve`](#frequencyfitsolve) | 半開区間の問い合わせをまとめて O((n+q)d + q log(q+1) + n sqrt(q+1)) 時間で処理します。 |

### `FrequencyFit.report`

[FrequencyFit のメソッド](#frequencyfit-メソッド) · [ソース](../auto_dp.py#L3068)

```python
report() -> str
```

2 つの多項式と前提条件を説明します。

### `FrequencyFit.contribution`

[FrequencyFit のメソッド](#frequencyfit-メソッド) · [ソース](../auto_dp.py#L3073)

```python
contribution(f: int) -> int
```

指定した出現回数に対して、推測した式から寄与を計算します。

### `FrequencyFit.evaluate`

[FrequencyFit のメソッド](#frequencyfit-メソッド) · [ソース](../auto_dp.py#L3079)

```python
evaluate(values: Sequence[int]) -> int
```

多重集合 1 個の値を期待 O(n (d+1)) 時間で計算します。

### `FrequencyFit.solve`

[FrequencyFit のメソッド](#frequencyfit-メソッド) · [ソース](../auto_dp.py#L3084)

```python
solve(values: Sequence[int], queries: Sequence[tuple[int, int]]) -> list[int]
```

半開区間の問い合わせをまとめて O((n+q)d + q log(q+1) + n sqrt(q+1)) 時間で処理します。

## `MultisetTracker`

[メソッド](#multisettracker-メソッド) · [ソース](../auto_dp.py#L3112)

1 個ずつ挿入・削除しながら推測式の値を維持します。

```python
MultisetTracker(model: FrequencyFit)
```

**空間計算量** — 異なる値の数 u、次数 d に対し O(u+d)。

### `MultisetTracker` メソッド

| メンバー | 概要 |
| --- | --- |
| [`add`](#multisettrackeradd) | 1 個挿入して更新後の値を返します。 |
| [`remove`](#multisettrackerremove) | 1 個削除して更新後の値を返します。 |

### `MultisetTracker.add`

[MultisetTracker のメソッド](#multisettracker-メソッド) · [ソース](../auto_dp.py#L3139)

```python
add(x: int) -> int
```

1 個挿入して更新後の値を返します。

### `MultisetTracker.remove`

[MultisetTracker のメソッド](#multisettracker-メソッド) · [ソース](../auto_dp.py#L3143)

```python
remove(x: int) -> int
```

1 個削除して更新後の値を返します。存在しない値では KeyError が発生します。

## `RangeResult`

[メソッド](#rangeresult-メソッド) · [ソース](../auto_dp.py#L3156)

静的な区間集計、1 点更新、多重集合の追加・削除に対する探索結果。

```python
RangeResult(
    status: _Status,
    method: str | None,
    fit: _RangeFit | None,
    elapsed: float,
    oracle_calls: int,
    timed_out: bool,
    history: tuple[str, ...],
    counterexample: tuple[int, ...] | None = None,
)
```

**空間計算量** — 選んだモデル、探索履歴、および反例があればその保存領域。

### `RangeResult` メソッド

| メンバー | 概要 |
| --- | --- |
| [`report`](#rangeresultreport) | 選んだモデル、検算結果、操作の計算量を説明します。 |
| [`evaluate`](#rangeresultevaluate) | 一つの区間を直接評価します。 |
| [`validate`](#rangeresultvalidate) | 探索を再開せずに新しい入力で検算します。 |
| [`solve`](#rangeresultsolve) | 累積和、Mo 法、セグメント木のいずれかを使い、静的な半開区間の問い合わせに入力順で答えます。 |
| [`tracker`](#rangeresulttracker) | 頻度モデルに対して空の多重集合を作ります。 |
| [`segment_tree`](#rangeresultsegment_tree) | 整数列の要約の大きさや記号列モデルの次元を固定したとき、線形時間で木を構築します。 |

### `RangeResult.report`

[RangeResult のメソッド](#rangeresult-メソッド) · [ソース](../auto_dp.py#L3177)

```python
report() -> str
```

選んだモデル、検算結果、操作の計算量を説明します。

### `RangeResult.evaluate`

[RangeResult のメソッド](#rangeresult-メソッド) · [ソース](../auto_dp.py#L3190)

```python
evaluate(values: Sequence[Any]) -> int
```

一つの区間を直接評価します。

### `RangeResult.validate`

[RangeResult のメソッド](#rangeresult-メソッド) · [ソース](../auto_dp.py#L3196)

```python
validate(checks: Iterable[tuple[Sequence[Any], int]]) -> bool
```

探索を再開せずに新しい入力で検算します。

### `RangeResult.solve`

[RangeResult のメソッド](#rangeresult-メソッド) · [ソース](../auto_dp.py#L3203)

```python
solve(values: Sequence[Any], queries: Sequence[tuple[int, int]]) -> list[int]
```

累積和、Mo 法、セグメント木のいずれかを使い、静的な半開区間の問い合わせに入力順で答えます。

### `RangeResult.tracker`

[RangeResult のメソッド](#rangeresult-メソッド) · [ソース](../auto_dp.py#L3216)

```python
tracker() -> MultisetTracker
```

頻度モデルに対して空の多重集合を作ります。

### `RangeResult.segment_tree`

[RangeResult のメソッド](#rangeresult-メソッド) · [ソース](../auto_dp.py#L3223)

```python
segment_tree(values: Sequence[Any]) -> 'RangeTree'
```

整数列の要約の大きさや記号列モデルの次元を固定したとき、線形時間で木を構築します。

## `RangeTree`

[メソッド](#rangetree-メソッド) · [ソース](../auto_dp.py#L3228)

選択したモデルで 1 点代入・交換と半開区間の問い合わせを行います。

```python
RangeTree(model: RangeResult, values: Sequence[Any])
```

**空間計算量** — 整数列では O(n)、次元 d の記号列モデルでは O(n d^2)。

### `RangeTree` メソッド

| メンバー | 概要 |
| --- | --- |
| [`set`](#rangetreeset) | 0 始まりの添字 i の要素を置き換えます。 |
| [`swap`](#rangetreeswap) | 2 要素を交換します。 |
| [`evaluate`](#rangetreeevaluate) | 半開区間 [l,r) を評価します。 |

### `RangeTree.set`

[RangeTree のメソッド](#rangetree-メソッド) · [ソース](../auto_dp.py#L3262)

```python
set(i: int, x: Any) -> None
```

0 始まりの添字 i の要素を置き換えます。

### `RangeTree.swap`

[RangeTree のメソッド](#rangetree-メソッド) · [ソース](../auto_dp.py#L3272)

```python
swap(i: int, j: int) -> None
```

2 要素を交換します。

### `RangeTree.evaluate`

[RangeTree のメソッド](#rangetree-メソッド) · [ソース](../auto_dp.py#L3281)

```python
evaluate(l: int, r: int) -> int
```

半開区間 [l,r) を評価します。

## `auto_range`

[ソース](../auto_dp.py#L3293)

小さな入力に対する決定的な解法から区間の集計方法を探索します。

アルファベットを指定すると auto_dp で剰余を取る記号列モデルを探索します。省略すると空列を含む符号付き整数のタプルを試します。最大値・最小値は空列で 0 を返すものとします。静的な場合は要素数の多項式と、正の出現回数の多項式を値ごとに足した和も候補にします。非負のラベルだけで試すには kind='multiset' を指定します。1 点代入や交換には木を構築できるモデルが必要です。

オプションで異なる入力の数、長さ、追加の検算数を制限できます。頻度の多項式の既定の次数上限は 4 です。試した入力以外の検算があると VALIDATED になり得ます。有限個の入力での一致だけでは式の正しさを証明できません。

```python
auto_range(
    naive: Callable[..., int],
    alphabet: Iterable[Any] | None = None,
    *,
    kind: Literal['auto', 'integer', 'multiset', 'word'] = 'auto',
    update: Literal['none', 'set', 'swap'] = 'none',
    checks: Iterable[tuple[Sequence[Any], int]] = (),
    mod: int | None = None,
    dimension_bound: int | None = None,
    time_limit: float = 10.0,
    options: DPSearchOptions | None = None,
    seed: int = 0,
    verbose: bool = False,
) -> RangeResult
```

**時間計算量**

検算回数に上限を設け、頻度モデルは長さ n、次数 d のとき 1 回あたり O(n (d+1))。記号列は auto_dp の計算量です。

**使用例**

```python
from cplib.tools.auto_dp import auto_range

r = auto_range(lambda a: len(set(a)))
r.solve([2, 1, 2], [(0, 3), (1, 2)])  # => [2, 1]
tree = auto_range(sum, update='set').segment_tree([1, 2, 3])
tree.set(1, 7)
tree.evaluate(0, 2)  # => 8
```
