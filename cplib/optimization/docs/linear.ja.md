<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.optimization.linear

[English](linear.md)

[パッケージガイド](../README.ja.md) · [ソース](../linear.py)

[`OptimizationResult`](#optimizationresult) · [`LinearProgramming`](#linearprogramming) · [`IntegerProgramming`](#integerprogramming) · [`linear_programming_2d`](#linear_programming_2d) · [`linear_programming_3d`](#linear_programming_3d)

## `OptimizationResult`

[ソース](../linear.py#L18)

目的関数値と主問題の最適解、または、それらが返らない場合にその理由を表すステータス。

整数探索を上限で打ち切ったときに限り、最適性が未確定の暫定解を返すことがあります。実行不可能な場合や目的関数が非有界の場合、目的値も解もありません。

```python
OptimizationResult(
    status: _Status,
    value: LPNumber | None = None,
    solution: list[LPNumber] | None = None,
)
```

**空間計算量** — 変数の数を n として O(n)。

**使用例**

```python
from cplib.optimization import LinearProgramming

result = LinearProgramming(1).maximize([1])
result.status, result.value, result.solution  # => ('UNBOUNDED', None, None)
```

## `LinearProgramming`

[メソッド](#linearprogramming-メソッド) · [ソース](../linear.py#L146)

係数行列が密な線形計画問題を二段階シンプレックス法で解きます。

変数の既定の範囲は [0, ∞) です。上限または下限を設けない場合は、その側に None を指定します。exact=True の場合、整数と Rational は精度を保ったまま扱い、浮動小数点数はその二進表現が表す値を厳密に使います。

```python
LinearProgramming(n: int, *, exact: bool = False, eps: float = 1e-09)
```

**時間計算量**

ピボット 1 回あたり O((m+1)(n+1)) 回の算術演算。最悪時のピボット回数は指数的に増加します。m には明示的に指定した上下限の制約も含みます。

**空間計算量** — O((m+1)(n+1)).

**使用例**

```python
from cplib.optimization import LinearProgramming

lp = LinearProgramming(2, exact=True)
lp.add_leq([2, 1], 4)
lp.add_leq([1, 2], 4)
lp.maximize([3, 2]).value  # => Rational(20, 3)
lp.set_bounds(0, lower=1, upper=None)
lp.minimize([3, 2]).value  # => Rational(3, 1)
```

### `LinearProgramming` メソッド

| メンバー | 概要 |
| --- | --- |
| [`add_leq`](#linearprogrammingadd_leq) | 制約 a · x <= b を追加します。 |
| [`add_geq`](#linearprogrammingadd_geq) | 制約 a · x >= b を追加します。 |
| [`add_eq`](#linearprogrammingadd_eq) | 制約 a · x == b を追加します。 |
| [`set_bounds`](#linearprogrammingset_bounds) | 変数 i の上下限を更新します。 |
| [`maximize`](#linearprogrammingmaximize) | モデルを変更せずに c · x を最大化します。 |
| [`minimize`](#linearprogrammingminimize) | モデルを変更せずに c · x を最小化します。 |

### `LinearProgramming.add_leq`

[LinearProgramming のメソッド](#linearprogramming-メソッド) · [ソース](../linear.py#L190)

```python
add_leq(a: Sequence[LPNumber], b: LPNumber) -> None
```

制約 a · x <= b を追加します。

### `LinearProgramming.add_geq`

[LinearProgramming のメソッド](#linearprogramming-メソッド) · [ソース](../linear.py#L194)

```python
add_geq(a: Sequence[LPNumber], b: LPNumber) -> None
```

制約 a · x >= b を追加します。

### `LinearProgramming.add_eq`

[LinearProgramming のメソッド](#linearprogramming-メソッド) · [ソース](../linear.py#L198)

```python
add_eq(a: Sequence[LPNumber], b: LPNumber) -> None
```

制約 a · x == b を追加します。

### `LinearProgramming.set_bounds`

[LinearProgramming のメソッド](#linearprogramming-メソッド) · [ソース](../linear.py#L203)

```python
set_bounds(i: int, lower: LPNumber | None, upper: LPNumber | None) -> None
```

変数 i の上下限を更新します。上下限が矛盾する場合、実行可能解はありません。

### `LinearProgramming.maximize`

[LinearProgramming のメソッド](#linearprogramming-メソッド) · [ソース](../linear.py#L242)

```python
maximize(c: Sequence[LPNumber]) -> OptimizationResult
```

モデルを変更せずに c · x を最大化します。

### `LinearProgramming.minimize`

[LinearProgramming のメソッド](#linearprogramming-メソッド) · [ソース](../linear.py#L246)

```python
minimize(c: Sequence[LPNumber]) -> OptimizationResult
```

モデルを変更せずに c · x を最小化します。

## `IntegerProgramming`

[メソッド](#integerprogramming-メソッド) · [ソース](../linear.py#L252)

線形緩和で厳密な限界値を求め、双対シンプレックス法で前回の解を再利用しながら、有理数係数の混合整数線形計画問題を解きます。

既定ではすべての変数に整数制約があります。一部だけを整数変数とするには integer_variables を指定するか、set_integer と set_binary を使います。変数の範囲が非有界でも分枝が続きすぎないように、探索ノード数に上限を設けています。LIMIT は最適性を保証しません。

```python
IntegerProgramming(
    n: int,
    *,
    integer_variables: Iterable[int] | None = None,
    node_limit: int | None = 10000,
)
```

**時間計算量**

最悪時は指数時間です。深さ d でのピボット 1 回につき O((m+d+1)(n+1)) 回の算術演算を行います。ピボット操作に伴って有理数の表現に必要なビット数が増えることがあります。

**空間計算量** — 深さ d までの深さ優先探索で使用する領域は O((d+1)(m+d+1)(n+1))。

**使用例**

```python
from cplib.optimization import IntegerProgramming

ip = IntegerProgramming(2)
ip.add_leq([2, 1], 4)
ip.add_leq([1, 2], 4)
ip.maximize([3, 2]).solution  # => [2, 0]
ip.set_binary(0)
ip.maximize([3, 2]).solution  # => [1, 1]
```

### `IntegerProgramming` メソッド

[`LinearProgramming`](#linearprogramming) のメソッドを継承します。

| メンバー | 概要 |
| --- | --- |
| [`set_integer`](#integerprogrammingset_integer) | 整数制約を課します。無効にすると連続値を許します。 |
| [`set_binary`](#integerprogrammingset_binary) | 変数 i に整数制約を課し、範囲を [0, 1] に設定します。 |

### `IntegerProgramming.set_integer`

[IntegerProgramming のメソッド](#integerprogramming-メソッド) · [ソース](../linear.py#L288)

```python
set_integer(i: int, enabled: bool = True) -> None
```

整数制約を課します。無効にすると連続値を許します。

### `IntegerProgramming.set_binary`

[IntegerProgramming のメソッド](#integerprogramming-メソッド) · [ソース](../linear.py#L294)

```python
set_binary(i: int) -> None
```

変数 i に整数制約を課し、範囲を [0, 1] に設定します。

## `linear_programming_2d`

[ソース](../linear.py#L398)

上下限のない実数変数 x、y について、整数係数の制約 a*x + b*y <= c のもとで p*x + q*y を最適化します。

各制約は (a, b, c)、目的関数の係数は (p, q) で指定します。結果は厳密な分数で返します。変数に非負制約を課すには (-1, 0, 0) と (0, -1, 0) を追加します。

```python
linear_programming_2d(
    constraints: Iterable[tuple[int, int, int]],
    objective: tuple[int, int],
    *,
    minimize: bool = False,
    seed: int | None = None,
) -> OptimizationResult
```

**時間計算量** — 制約数を m として、整数演算の回数は期待 O(m)、最悪 O(m^2) です。

**空間計算量** — O(m).

**使用例**

```python
from cplib.optimization import linear_programming_2d

linear_programming_2d([(2, 1, 4), (1, 2, 4)], (1, 1)).value  # => Rational(8, 3)
```

## `linear_programming_3d`

[ソース](../linear.py#L480)

上下限のない実数変数 x、y、z について、制約 a*x + b*y + c*z <= d のもとで線形関数を最適化します。

各制約は (a, b, c, d) で指定します。整数と Rational は厳密に扱います。有限の浮動小数点数は二進表現が表す値を厳密に使います。結果は分数で返します。

```python
linear_programming_3d(
    constraints: Iterable[tuple[LPNumber, LPNumber, LPNumber, LPNumber]],
    objective: tuple[LPNumber, LPNumber, LPNumber],
    *,
    minimize: bool = False,
    seed: int | None = None,
) -> OptimizationResult
```

**時間計算量** — 制約数を m として、整数演算の回数は期待 O(m)、最悪 O(m^3) です。

**空間計算量** — O(m).

**使用例**

```python
from cplib.optimization import linear_programming_3d

rows = [(1, 0, 0, 3), (0, 1, 0, 4), (0, 0, 2, 1)]
linear_programming_3d(rows, (1, 1, 1)).value  # => Rational(15, 2)
```
