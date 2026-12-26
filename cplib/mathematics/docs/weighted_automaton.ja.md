<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.weighted_automaton

[English](weighted_automaton.md)

[パッケージガイド](../README.ja.md) · [ソース](../weighted_automaton.py)

[`WeightedAutomaton`](#weightedautomaton) · [`find_weighted_automaton`](#find_weighted_automaton) · [`find_regular_sequence`](#find_regular_sequence) · [`PolynomialTransition`](#polynomialtransition) · [`find_polynomial_transition`](#find_polynomial_transition)

## `WeightedAutomaton`

[メソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L16)

初期行ベクトル、文字ごとの行列、終端列ベクトルの積を計算します。

初期ベクトルと終端ベクトルは d 次元で、各行列は d 次正方行列です。行列のキーにはハッシュ可能な記号を数字の順に使います。空列には単位行列を使います。オートマトンは自身の法と疎な行を保持します。

演算子 +、-、* は同じ入力に対する出力を法 mod で加減乗算します。両モデルの記号集合と法は同じものを使います。和と差の次元は元の次元の和、積の次元は元の次元の積です。非負整数 k 乗の次元は d の k 乗です。0 乗は常に 1 を返します。

```python
WeightedAutomaton(
    initial: Sequence[int],
    matrices: Mapping[Symbol, Sequence[Sequence[int]]],
    final: Sequence[int],
    mod: int = 998244353,
)
```

**空間計算量** — 文字が b 種類のとき O(b d²)。

**使用例**

```python
from cplib.mathematics import WeightedAutomaton

machine = WeightedAutomaton([1, 0], {'a': [[1, 1], [0, 1]]}, [0, 1])
machine.evaluate_repeated('aa', 100)  # => 200
```

### `WeightedAutomaton` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`step`](#weightedautomatonstep) | 行ベクトルの状態を 1 文字分進めます。計算量は O(d + E) です。 | — |
| [`output`](#weightedautomatonoutput) | 状態に終端ベクトルを適用します。計算量は O(d) です。 | — |
| [`evaluate`](#weightedautomatonevaluate) | 非零の遷移だけを使い、文字列を左から右に読みます。 | 1 文字あたりの非零成分数が最大 E のとき O(d + length * (d + E))。 |
| [`prefix_values`](#weightedautomatonprefix_values) | i を 0 から n まで動かした word[:i] の値を O(n (d + E)) 時間で返します。 | — |
| [`suffix_values`](#weightedautomatonsuffix_values) | i を 0 から n まで動かした word[i:] の値を O(n (d + E)) 時間で返します。 | — |
| [`remove_each`](#weightedautomatonremove_each) | 各位置を 1 つだけ削除した結果を O(n (d + E)) 時間、O(n (d + 1)) 空間で評価します。 | — |
| [`replace_each`](#weightedautomatonreplace_each) | 各位置を独立に c へ置き換えた結果を O(n (d + E)) 時間で評価します。 | — |
| [`evaluate_replacements`](#weightedautomatonevaluate_replacements) | 位置ごとに各記号への置換結果を、指定順またはモデルの記号順で返します。 | 指定した記号数を k として O(n (d + E + k (1 + E)))。 |
| [`sum_substrings`](#weightedautomatonsum_substrings) | 空でない全連続区間の値を O(n (d + E)) 時間、O(d) 空間で合計します。 | — |
| [`reverse`](#weightedautomatonreverse) | 記号列を逆順に評価するモデルを O(b d²) 時間で構築します。 | — |
| [`counterexample`](#weightedautomatoncounterexample) | 素数を法として、出力が異なる最短の記号列を返します。等価なら None を返します。 | 次元の和を D、記号数を b として O(b D³)。 |
| [`equivalent`](#weightedautomatonequivalent) | 素数を法として全ての記号列で出力が等しいかを O(b D³) 時間で判定します。 | — |
| [`minimize`](#weightedautomatonminimize) | 素数を法として到達不能な次元と観測不能な次元を O(b d³) 時間で取り除きます。 | — |
| [`evaluate_index`](#weightedautomatonevaluate_index) | 文字の順に桁の値を割り当て、n の b 進表記を上位桁から読みます。0 には空文字列を使います。 | 体上の演算 O((d + E) log_b(n+2)) 回。 |
| [`compose`](#weightedautomatoncompose) | SegmentTree で使えるように、連結順に 2 つの遷移行列の積を求めます。 | O(d³). |
| [`product`](#weightedautomatonproduct) | 文字列全体の遷移行列を返します。 | O(length * d * (d + E))。 |
| [`evaluate_product`](#weightedautomatonevaluate_product) | 遷移行列の積に初期・終端ベクトルを適用します。 | O(d²). |
| [`evaluate_repeated`](#weightedautomatonevaluate_repeated) | 二分累乗法で文字列を count 回繰り返した結果を評価します。 | O(length * d * (d + E) + d³ log(count+2))。 |
| [`__add__`](#weightedautomaton__add__) | — | — |
| [`__sub__`](#weightedautomaton__sub__) | — | — |
| [`__mul__`](#weightedautomaton__mul__) | — | — |
| [`__pow__`](#weightedautomaton__pow__) | — | — |

### `WeightedAutomaton.step`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L60)

```python
step(state: Sequence[int], c: Symbol) -> list[int]
```

行ベクトルの状態を 1 文字分進めます。計算量は O(d + E) です。

### `WeightedAutomaton.output`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L69)

```python
output(state: Sequence[int]) -> int
```

状態に終端ベクトルを適用します。計算量は O(d) です。

### `WeightedAutomaton.evaluate`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L75)

```python
evaluate(word: Iterable[Symbol]) -> int
```

非零の遷移だけを使い、文字列を左から右に読みます。

**時間計算量** — 1 文字あたりの非零成分数が最大 E のとき O(d + length * (d + E))。

### `WeightedAutomaton.prefix_values`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L86)

```python
prefix_values(word: Iterable[Symbol]) -> list[int]
```

i を 0 から n まで動かした word[:i] の値を O(n (d + E)) 時間で返します。

### `WeightedAutomaton.suffix_values`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L101)

```python
suffix_values(word: Iterable[Symbol]) -> list[int]
```

i を 0 から n まで動かした word[i:] の値を O(n (d + E)) 時間で返します。

### `WeightedAutomaton.remove_each`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L121)

```python
remove_each(word: Iterable[Symbol]) -> list[int]
```

各位置を 1 つだけ削除した結果を O(n (d + E)) 時間、O(n (d + 1)) 空間で評価します。

### `WeightedAutomaton.replace_each`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L129)

```python
replace_each(word: Iterable[Symbol], c: Symbol) -> list[int]
```

各位置を独立に c へ置き換えた結果を O(n (d + E)) 時間で評価します。

### `WeightedAutomaton.evaluate_replacements`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L133)

```python
evaluate_replacements(
    word: Iterable[Symbol],
    alphabet: Iterable[Symbol] | None = None,
) -> list[list[int]]
```

位置ごとに各記号への置換結果を、指定順またはモデルの記号順で返します。

**時間計算量** — 指定した記号数を k として O(n (d + E + k (1 + E)))。

### `WeightedAutomaton.sum_substrings`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L144)

```python
sum_substrings(word: Iterable[Symbol]) -> int
```

空でない全連続区間の値を O(n (d + E)) 時間、O(d) 空間で合計します。

### `WeightedAutomaton.reverse`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L195)

```python
reverse() -> 'WeightedAutomaton[Symbol]'
```

記号列を逆順に評価するモデルを O(b d²) 時間で構築します。

### `WeightedAutomaton.counterexample`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L200)

```python
counterexample(other: 'WeightedAutomaton[Symbol]') -> tuple[Symbol, ...] | None
```

素数を法として、出力が異なる最短の記号列を返します。等価なら None を返します。

**時間計算量** — 次元の和を D、記号数を b として O(b D³)。

### `WeightedAutomaton.equivalent`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L225)

```python
equivalent(other: 'WeightedAutomaton[Symbol]') -> bool
```

素数を法として全ての記号列で出力が等しいかを O(b D³) 時間で判定します。

### `WeightedAutomaton.minimize`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L252)

```python
minimize() -> 'WeightedAutomaton[Symbol]'
```

素数を法として到達不能な次元と観測不能な次元を O(b d³) 時間で取り除きます。

### `WeightedAutomaton.evaluate_index`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L257)

```python
evaluate_index(n: int) -> int
```

文字の順に桁の値を割り当て、n の b 進表記を上位桁から読みます。0 には空文字列を使います。

**時間計算量** — 体上の演算 O((d + E) log_b(n+2)) 回。

### `WeightedAutomaton.compose`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L272)

```python
compose(
    left: tuple[tuple[int, ...], ...],
    right: tuple[tuple[int, ...], ...],
) -> tuple[tuple[int, ...], ...]
```

SegmentTree で使えるように、連結順に 2 つの遷移行列の積を求めます。

**時間計算量** — O(d³).

### `WeightedAutomaton.product`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L292)

```python
product(word: Iterable[Symbol]) -> tuple[tuple[int, ...], ...]
```

文字列全体の遷移行列を返します。

**時間計算量** — O(length * d * (d + E))。

### `WeightedAutomaton.evaluate_product`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L303)

```python
evaluate_product(matrix: Sequence[Sequence[int]]) -> int
```

遷移行列の積に初期・終端ベクトルを適用します。

**時間計算量** — O(d²).

### `WeightedAutomaton.evaluate_repeated`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L313)

```python
evaluate_repeated(word: Iterable[Symbol], count: int) -> int
```

二分累乗法で文字列を count 回繰り返した結果を評価します。

**時間計算量** — O(length * d * (d + E) + d³ log(count+2))。

### `WeightedAutomaton.__add__`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L166)

```python
__add__(other: 'WeightedAutomaton[Symbol]') -> 'WeightedAutomaton[Symbol]'
```

### `WeightedAutomaton.__sub__`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L169)

```python
__sub__(other: 'WeightedAutomaton[Symbol]') -> 'WeightedAutomaton[Symbol]'
```

### `WeightedAutomaton.__mul__`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L172)

```python
__mul__(other: 'WeightedAutomaton[Symbol]') -> 'WeightedAutomaton[Symbol]'
```

### `WeightedAutomaton.__pow__`

[WeightedAutomaton のメソッド](#weightedautomaton-メソッド) · [ソース](../weighted_automaton.py#L183)

```python
__pow__(exponent: int) -> 'WeightedAutomaton[Symbol]'
```

## `find_weighted_automaton`

[ソース](../weighted_automaton.py#L381)

空文字列を含む指定長以下の全ての文字列から線形表現を推測します。

推測する階数の上限は max_dimension です。標本から作ったハンケル行列のどの部分行列でも全標本を再現できなければ None を返します。階数が証明済みの次元上界に達するか、別途同値性を示すまで、結果は推測です。愚直解が文字列を受け取る場合は重複のない文字列を指定します。ハッシュ可能な要素からなる他の有限のイテラブルを指定すると、各要素の初出だけを残し、愚直解にはタプルが渡されます。法には素数を使い、既定値は FPS の法です。

```python
find_weighted_automaton(
    naive: Callable[[str], int] | Callable[[tuple[Symbol, ...]], int],
    alphabet: Iterable[Symbol],
    max_length: int = 5,
    *,
    max_dimension: int = 32,
    mod: int | None = None,
) -> WeightedAutomaton[Symbol] | None
```

**使用例**

```python
from cplib.mathematics import find_weighted_automaton

model = find_weighted_automaton(lambda s: s.count('a'), 'ab', 3)
model.dimension, model.evaluate('ababaaa')  # => (2, 5)
find_weighted_automaton(sum, [1, 3, 3], 3).evaluate(iter([1, 3, 1]))  # => 5
```

**時間計算量**

文字が b 種類、次元が d、N = sum(b**i, i=0..max_length) のとき、部分行列あたり O(N (d+1)² + b d³)。別途、愚直解を N 回呼び出し、文字列の構築に O(N max_length) かかります。

最大 max_length 個の部分行列を試します。文字が 1 種類のときは 1 個だけ使い、消去法に O(N² (d+1)) かかります。

**空間計算量** — O(N (d+1) + b d²) に加え、愚直解の作業領域が必要です。

## `find_regular_sequence`

[ソース](../weighted_automaton.py#L422)

0 始まりの数列の先頭部分から k 進線形表現を推測し、失敗すると None を返します。

戻り値の evaluate_index(n) で評価します。先頭のゼロは初期状態を変えません。数字には 0〜9、続いて a〜z を使います。有限個の項から得た結果は推測です。

```python
find_regular_sequence(
    sequence: Sequence[int],
    base: int = 2,
    *,
    max_dimension: int = 32,
    mod: int | None = None,
) -> WeightedAutomaton[str] | None
```

**使用例**

```python
from cplib.mathematics import find_regular_sequence

model = find_regular_sequence([i.bit_count() for i in range(64)])
model.evaluate_index(2**100 - 1)  # => 100
```

**時間計算量** — サンプル数が N、次元が d のとき O((N (d+1)² + base * d³) log_base(N+2))。

**空間計算量** — O(N (d+1) + base * d²)。

## `PolynomialTransition`

[メソッド](#polynomialtransition-メソッド) · [ソース](../weighted_automaton.py#L448)

行ベクトルに作用する遷移行列が各入力の重みについて多項式となる線形 DP です。

coefficients の (i,j) 成分は次数の昇順に並べた多項式です。負の入力も扱えます。計算には保存した素数の法を使います。

```python
PolynomialTransition(
    initial: Sequence[int],
    coefficients: Sequence[Sequence[Sequence[int]]],
    final: Sequence[int],
    mod: int = 998244353,
)
```

**空間計算量** — 次元 d、次数 h に対して O(d² (h+1))。

### `PolynomialTransition` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`evaluate`](#polynomialtransitionevaluate) | 重みに依存する遷移を入力順に適用します。 | 非零成分数が E のとき O(d + length * (d + E (h+1)))。 |
| [`fold`](#polynomialtransitionfold) | 最終ベクトルを適用する前の状態を返します。計算量は evaluate と同じです。 | — |
| [`evaluate_progression`](#polynomialtransitionevaluate_progression) | FPS の法を合わせて、start から始まる連続する n 個の重みを評価します。 | 次元と次数を固定したとき O(M(sqrt(min(n,p))) + log(n+2))。 |

### `PolynomialTransition.evaluate`

[PolynomialTransition のメソッド](#polynomialtransition-メソッド) · [ソース](../weighted_automaton.py#L471)

```python
evaluate(weights: Iterable[int]) -> int
```

重みに依存する遷移を入力順に適用します。

**時間計算量** — 非零成分数が E のとき O(d + length * (d + E (h+1)))。

### `PolynomialTransition.fold`

[PolynomialTransition のメソッド](#polynomialtransition-メソッド) · [ソース](../weighted_automaton.py#L479)

```python
fold(weights: Iterable[int]) -> list[int]
```

最終ベクトルを適用する前の状態を返します。計算量は evaluate と同じです。

### `PolynomialTransition.evaluate_progression`

[PolynomialTransition のメソッド](#polynomialtransition-メソッド) · [ソース](../weighted_automaton.py#L494)

```python
evaluate_progression(n: int, *, start: int = 0) -> int
```

FPS の法を合わせて、start から始まる連続する n 個の重みを評価します。

**時間計算量** — 次元と次数を固定したとき O(M(sqrt(min(n,p))) + log(n+2))。

## `find_polynomial_transition`

[ソース](../weighted_automaton.py#L510)

共通の Hankel 基底で重みに依存する遷移を補間します。

空のタプルを含め、異なる h+1 個の補間点（既定では 0 から h）からなるタプルを列挙します。ほかの重みを checks に渡して次数の仮定を検査できます。復元や検算に失敗した場合は None を返します。空のタプルも含めた列挙数の上限を愚直解の呼び出し前に確認します。

```python
find_polynomial_transition(
    naive: Callable[[tuple[int, ...]], int],
    max_degree: int,
    max_length: int = 5,
    *,
    nodes: Sequence[int] | None = None,
    max_dimension: int = 32,
    max_words: int = 10000,
    checks: Iterable[tuple[Sequence[int], int]] = (),
    mod: int | None = None,
) -> PolynomialTransition | None
```

**使用例**

```python
from cplib.mathematics import find_polynomial_transition

model = find_polynomial_transition(sum, 1, 3)
model.evaluate([25, -3, 10])  # => 32
```

**時間計算量**

文字数 b=h+1 の文字列の推測に加え、次元を d として補間に O(b³ + d² b²)、さらに検算にかかる時間が必要です。

**空間計算量** — 文字列の推測に必要な領域と O(b² + d² b)。
