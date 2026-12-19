<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.known_sequences

[English](known_sequences.md)

[パッケージガイド](../README.ja.md) · [ソース](../known_sequences.py)

[`find_hypergeometric_ratio`](#find_hypergeometric_ratio) · [`verify_hypergeometric_recurrence`](#verify_hypergeometric_recurrence) · [`KnownSequenceRelation`](#knownsequencerelation) · [`find_known_sequence_relation`](#find_known_sequence_relation)

## `find_hypergeometric_ratio`

[ソース](../known_sequences.py#L19)

a[n+1] = P(n) a[n] / Q(n) を推測し、次数の昇順の係数列の組 (P,Q) を返します。

観測した各ステップで分母が非零であることを要求します。将来の項に特異点がある可能性は残ります。evaluate_polynomial_recurrence には P の各係数の符号を反転して [-P,Q] を渡します。

```python
find_hypergeometric_ratio(
    sequence: Sequence[int],
    max_degree: int = 3,
) -> tuple[list[int], list[int]] | None
```

**使用例**

```python
from cplib.mathematics import find_hypergeometric_ratio

find_hypergeometric_ratio([1, 1, 2, 6, 24, 120])  # => ([1, 1], [1])
```

**時間計算量** — 項数 L、次数上界 h に対して O(L (h+1)³)。

**空間計算量** — O(L (h+1)).

## `verify_hypergeometric_recurrence`

[ソース](../known_sequences.py#L45)

隣接項の比 P(n)/Q(n) を使って漸化式を記号的に検証します。

添字をずらした比を代入して分母を払います。与えた比が成立し、全ての除算が可能な範囲で、この恒等式により漸化式が成立します。

```python
verify_hypergeometric_recurrence(
    numerator: Sequence[int],
    denominator: Sequence[int],
    coef: Sequence[Sequence[int]],
) -> bool
```

**使用例**

```python
from cplib.mathematics import verify_hypergeometric_recurrence

verify_hypergeometric_recurrence([1, 1], [1], [[-2, -3, -1], [0], [1]])  # => True
```

**時間計算量** — 階数 d、次数上界 h に対して O(d M((d+1)(h+1))) とテイラーシフト d 回。

**空間計算量** — O((d+1)(h+1)).

## `KnownSequenceRelation`

[メソッド](#knownsequencerelation-メソッド) · [ソース](../known_sequences.py#L117)

現在の FPS の法で、指定された既知数列に有理関数 P(n)/Q(n) を掛けた式です。

```python
KnownSequenceRelation(name: str, numerator: list[int], denominator: list[int])
```

**空間計算量** — 多項式の次数が h のとき O(h+1)。

### `KnownSequenceRelation` メソッド

| メンバー | 概要 |
| --- | --- |
| [`evaluate`](#knownsequencerelationevaluate) | n >= 0 で評価し、分母や既知数列に特異点があれば ValueError を送出します。 |
| [`first_singularity`](#knownsequencerelationfirst_singularity) | この式で定義できない最初の添字を返します。存在しない場合は None を返します。 |

### `KnownSequenceRelation.evaluate`

[KnownSequenceRelation のメソッド](#knownsequencerelation-メソッド) · [ソース](../known_sequences.py#L128)

```python
evaluate(n: int) -> int
```

n >= 0 で評価し、分母や既知数列に特異点があれば ValueError を送出します。

### `KnownSequenceRelation.first_singularity`

[KnownSequenceRelation のメソッド](#knownsequencerelation-メソッド) · [ソース](../known_sequences.py#L136)

```python
first_singularity() -> int | None
```

この式で定義できない最初の添字を返します。存在しない場合は None を返します。

## `find_known_sequence_relation`

[ソース](../known_sequences.py#L145)

既知数列に掛ける有理関数を推測し、失敗すると None を返します。

指定できる名前は one、factorial、inverse_factorial、central_binomial、catalan、fibonacci、pow2、pow3 です。両方の多項式の次数を max_degree 以下に制限し、与えた先頭部分に特異点のない候補を返します。

```python
find_known_sequence_relation(
    sequence: Sequence[int],
    name: str,
    max_degree: int = 3,
) -> KnownSequenceRelation | None
```

**使用例**

```python
from cplib.mathematics import find_known_sequence_relation

fit = find_known_sequence_relation([0, 2, 3, 8, 15, 30], 'fibonacci')
fit.evaluate(10)  # => 605
```

**時間計算量** — 項数 L、次数上界 h に対して体上の演算 O(L (h+1)³) 回。

**空間計算量** — O(L (h+1)).
