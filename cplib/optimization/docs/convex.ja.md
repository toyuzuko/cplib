<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.convex

[English](convex.md)

[パッケージガイド](../README.ja.md) · [ソース](../convex.py)

[`ternary_search`](#ternary_search) · [`golden_section_search`](#golden_section_search) · [`discrete_convex_minimize`](#discrete_convex_minimize) · [`fibonacci_search`](#fibonacci_search) · [`geometric_median`](#geometric_median) · [`IsotonicRegression`](#isotonicregression) · [`isotonic_regression`](#isotonic_regression)

## `ternary_search`

[ソース](../convex.py#L21)

区間 [left, right] 上の単峰関数が極値を取る位置を近似します。

既定では最小化します。最適値を取る区間は 1 点でも幅があっても構いませんが、その左右でそれぞれ厳密に単調である必要があります。戻り値は最適値を取る座標です。

```python
ternary_search(
    f: Callable[[float], float],
    left: float,
    right: float,
    *,
    maximize: bool = False,
    iterations: int = 100,
) -> float
```

**時間計算量** — O(iterations)、各ステップあたり最大 2 回の評価。

**空間計算量** — O(1).

**使用例**

```python
from cplib.optimization import ternary_search

round(ternary_search(lambda x: -(x - 2)**2, 0, 5, maximize=True), 6)  # => 2.0
```

## `golden_section_search`

[ソース](../convex.py#L51)

ternary_search と同じ仮定のもとで、極値を取る位置を近似します。

```python
golden_section_search(
    f: Callable[[float], float],
    left: float,
    right: float,
    *,
    maximize: bool = False,
    iterations: int = 80,
) -> float
```

**時間計算量** — O(iterations)、最大で反復回数 + 1 回の関数評価。

**空間計算量** — O(1).

**使用例**

```python
from cplib.optimization import golden_section_search

round(golden_section_search(lambda x: (x - 3)**2, -10, 10), 6)  # => 3.0
```

## `discrete_convex_minimize`

[ソース](../convex.py#L88)

[left, right] で離散凸関数が最小値を取る最も左の点を返します。

```python
discrete_convex_minimize(f: Callable[[int], float], left: int, right: int) -> int
```

**時間計算量** — O(log(right - left + 2)) 回の関数評価。

**空間計算量** — O(1).

**使用例**

```python
from cplib.optimization import discrete_convex_minimize

discrete_convex_minimize(lambda x: (2*x - 7)**2, 0, 10)  # => 3
```

## `fibonacci_search`

[ソース](../convex.py#L112)

フィボナッチ探索で、区間 [left, right] 内で最適値をとる最も左の整数を返します。

既定では最小化します。最適値を取る区間の左右でそれぞれ厳密に単調である必要があります。探索のために末尾に補った部分では関数を評価しません。

```python
fibonacci_search(
    f: Callable[[int], float],
    left: int,
    right: int,
    *,
    maximize: bool = False,
) -> int
```

**時間計算量** — 評価回数は O(log(right - left + 2))。各ステップで評価済みの関数値を 1 つ再利用します。

**空間計算量** — O(1).

**使用例**

```python
from cplib.optimization import fibonacci_search

fibonacci_search(lambda x: x * (10 - x), 0, 10, maximize=True)  # => 5
```

## `geometric_median`

[ソース](../convex.py#L151)

ユークリッド距離の重み付き総和を最小化する点を近似します。

修正 Weiszfeld 法に、ステップ幅を制御するニュートン法と入力点での劣勾配による判定を組み合わせます。重みはすべて非負で、合計が正である必要があります。eps はデータの広がりに対する相対的なステップ幅を制御します。反復回数の上限に達した場合は最後の反復で得た点を返します。

```python
geometric_median(
    points: Iterable[tuple[float, float]],
    *,
    weights: Iterable[float] | None = None,
    eps: float = 1e-10,
    iterations: int = 1000,
) -> tuple[float, float]
```

**時間計算量** — O(n * (iterations + 1))。すべての点が同一直線上にある場合は O(n log n)。

**空間計算量** — O(n).

**使用例**

```python
from cplib.optimization import geometric_median

geometric_median([(0, 0), (2, 0), (1, 0)])  # => (1.0, 0.0)
```

## `IsotonicRegression`

[メソッド](#isotonicregression-メソッド) · [ソース](../convex.py#L261)

平均値の順序が逆転した隣接ブロックをまとめ、連続する観測値に単調な列を当てはめます。

当てはめた値が非減少となる制約のもとで、重み × (当てはめた値 - 観測値)^2 の総和を最小化します。非増加にするには increasing=False を指定します。観測値には整数または有限の Rational、重みには正の整数を指定します。各点の値は厳密に計算します。

```python
IsotonicRegression(*, increasing: bool = True)
```

**空間計算量** — n 個の観測値に対して O(n) 個のブロック。

**使用例**

```python
from cplib.optimization import IsotonicRegression

fit = IsotonicRegression()
fit.append(4)  # => Rational(4, 1)
fit.append(1, weight=2)  # The first fitted value also changes.  => Rational(2, 1)
fit.fitted()  # => [Rational(2, 1), Rational(2, 1)]
```

### `IsotonicRegression` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`append`](#isotonicregressionappend) | 観測値を追加し、近似列の新しい末尾の値を返します。 | 償却 O(1) の算術演算。 |
| [`fitted`](#isotonicregressionfitted) | 現時点で当てはめた列を返します。時間と出力領域はともに O(n) です。 | — |

### `IsotonicRegression.append`

[IsotonicRegression のメソッド](#isotonicregression-メソッド) · [ソース](../convex.py#L287)

```python
append(value: int | Rational, weight: int = 1) -> Rational
```

観測値を追加し、近似列の新しい末尾の値を返します。

非減少の列を当てはめる場合、この値は各接尾辞の重み付き平均の最大値です。

**時間計算量** — 償却 O(1) の算術演算。

### `IsotonicRegression.fitted`

[IsotonicRegression のメソッド](#isotonicregression-メソッド) · [ソース](../convex.py#L314)

```python
fitted() -> list[Rational]
```

現時点で当てはめた列を返します。時間と出力領域はともに O(n) です。

## `isotonic_regression`

[ソース](../convex.py#L322)

重み付き最小二乗法で単調な列を当てはめます。既定の重みはすべて 1 です。

```python
isotonic_regression(
    values: Sequence[int | Rational],
    weights: Sequence[int] | None = None,
    *,
    increasing: bool = True,
) -> list[Rational]
```

**時間計算量** — O(n) の算術演算。

**空間計算量** — O(n).

**使用例**

```python
from cplib.optimization import isotonic_regression

isotonic_regression([4, 1, 5], [1, 3, 2])  # => [Rational(7, 4), Rational(7, 4), Rational(5, 1)]
```
