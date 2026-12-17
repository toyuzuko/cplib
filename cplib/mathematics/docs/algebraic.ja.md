<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.algebraic

[English](algebraic.md)

[パッケージガイド](../README.ja.md) · [ソース](../algebraic.py)

[`algebraic_series_prefix`](#algebraic_series_prefix) · [`verify_algebraic_recurrence`](#verify_algebraic_recurrence) · [`algebraic_to_recurrence`](#algebraic_to_recurrence)

## `algebraic_series_prefix`

[ソース](../algebraic.py#L17)

P(0,y) の単純根から P(x,F)=0 の解の先頭 count 項を求めます。

行 i は y**i の係数を x の次数の昇順に並べたものです。FPS の法は素数を指定します。定数項が根でない場合や、その点で y に関する偏微分が 0 になる場合は ValueError を送出します。

```python
algebraic_series_prefix(
    equation: Sequence[Sequence[int]],
    constant: int,
    count: int,
) -> list[int]
```

**使用例**

```python
from cplib.mathematics import algebraic_series_prefix

algebraic_series_prefix([[1], [-1], [0, 1]], 1, 6)  # => [1, 1, 2, 5, 14, 42]
```

**時間計算量** — y に関する次数が m、多項式乗算の計算量が M のとき O(m M(count) + 入力サイズ)。

**空間計算量** — O(count + 入力サイズ)。

## `verify_algebraic_recurrence`

[ソース](../algebraic.py#L80)

指定した単純根に対応する分枝で多項式係数線形漸化式の成否を判定します。

終結式の次数上界を使い、全ての n >= 0 で sum_i coef[i](n) a[n+i] = 0 が成立するかを検証します。恒等式を証明しますが、最高次係数の可逆性や推測した入力方程式の正しさは別途確認が必要です。

```python
verify_algebraic_recurrence(
    equation: Sequence[Sequence[int]],
    constant: int,
    coef: Sequence[Sequence[int]],
) -> bool
```

**使用例**

```python
from cplib.mathematics import verify_algebraic_recurrence

verify_algebraic_recurrence([[1], [-1], [0, 1]], 1, [[-2, -4], [2, 1]])  # => True
```

**時間計算量** — y に関する次数が m、係数の個数が U、証明に必要な項数が L のとき O(m M(L) + L U)。

**空間計算量** — O(L + 入力サイズ)。

## `algebraic_to_recurrence`

[ソース](../algebraic.py#L117)

単純根に対応する分枝から成立を証明できる多項式係数線形漸化式を導きます。探索範囲で見つからない場合は None を返します。

find_algebraic_generating_function と同じ形式の方程式を使います。特異点の先まで評価するときは十分な初項を渡してください。

```python
algebraic_to_recurrence(
    equation: Sequence[Sequence[int]],
    constant: int,
    max_order: int = 4,
    max_degree: int = 6,
) -> list[list[int]] | None
```

**使用例**

```python
from cplib.mathematics import algebraic_to_recurrence

algebraic_to_recurrence([[1], [-1], [0, 1]], 1, 2, 1)  # => [[998244351, 998244349], [2, 1]]
```

**時間計算量**

y に関する次数が m、必要な項数が L のとき、解の計算に O(m M(L))、未知数 U 個の推測 1 回あたり O(L U²)。

**空間計算量** — O(L U + 入力サイズ)。
