<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.guessing

[English](guessing.md)

[パッケージガイド](../README.ja.md) · [ソース](../guessing.py)

[`find_sequence_relation`](#find_sequence_relation) · [`find_polynomial_recurrence`](#find_polynomial_recurrence) · [`find_algebraic_generating_function`](#find_algebraic_generating_function) · [`forward_differences`](#forward_differences) · [`evaluate_newton`](#evaluate_newton) · [`Quasipolynomial`](#quasipolynomial) · [`find_quasipolynomial`](#find_quasipolynomial) · [`AffineCycle`](#affinecycle) · [`find_affine_cycle`](#find_affine_cycle)

## `find_sequence_relation`

[ソース](../guessing.py#L64)

`sum(P_i(n) sequences[i][n]) = 0` を満たす多項式 P_i を求めます。

```python
find_sequence_relation(
    sequences: Sequence[Sequence[int]],
    max_degree: int = 0,
) -> list[list[int]] | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `sequences` | `Sequence[Sequence[int]]` | 添字が 0 始まりで長さの等しい列。 |
| `max_degree` | `int` | n に関する次数の上限。`FormalPowerSeriesMod` に設定した素数より小さい値を指定します。 |

**戻り値**

条件を満たす最小次数の多項式の組。見つからなければ `None` を返します。各多項式の係数は昇べき順で、最後の非零多項式の最高次係数は 1 です。候補を求めるには、未知数の個数以上の方程式が必要です。関係式が成り立つかどうかは入力データの範囲でのみ確認します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 列がない、長さが異なる、次数が無効、または法が素数でない場合。 |

**使用例**

```python
from cplib.mathematics import find_sequence_relation

find_sequence_relation([[1, 2, 3], [2, 4, 6]])  # -2*a[n] + b[n] = 0  => [[998244351], [1]]
```

**時間計算量** — 方程式が L 本、未知数が U 個のとき、次数ごとに `O(L U**2)`。

**空間計算量** — 候補 1 つあたり O(L U)。

## `find_polynomial_recurrence`

[ソース](../guessing.py#L104)

多項式を係数とする漸化式 `sum(P_i(n) a[n+i]) = 0` を推定します。

```python
find_polynomial_recurrence(
    sequence: Sequence[int],
    max_order: int,
    max_degree: int,
) -> list[list[int]] | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `sequence` | `Sequence[int]` | 数列の先頭の数項。`FormalPowerSeriesMod` に設定した素数を法として扱います。 |
| `max_order` | `int` | 漸化式の階数 d の上限。正の整数を指定します。 |
| `max_degree` | `int` | 多項式の次数の上限 h。法より小さい値を指定します。 |

**戻り値**

P_0 から P_d までの各多項式の係数を昇べき順で返します。P_d の最高次係数は 1 です。漸化式が見つからなければ `None` を返します。漸化式の階数 d が小さい順に、同じ階数では多項式の次数 h が小さい順に試します。シフト後に少なくとも (d+1)(h+1) 行が必要です。得られた漸化式には特異な添字が存在することがあり、入力の範囲を超えて成り立つ保証はありません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 境界が不正、または法が素数でない場合。 |

**使用例**

カタラン数は (n + 2) C[n+1] = (4n + 2) C[n] を満たします。

```python
from cplib.mathematics import find_polynomial_recurrence

from cplib.mathematics import evaluate_polynomial_recurrence
coef = find_polynomial_recurrence([1, 1, 2, 5, 14, 42, 132], 2, 1)
coef  # => [[998244351, 998244349], [2, 1]]
evaluate_polynomial_recurrence(coef, [1], 10)  # => 16796
```

**時間計算量** — サンプル数を L、U = (d+1)(h+1) とすると、候補 1 つあたり `O(L U**2)`。

**空間計算量** — 候補 1 つあたり O(L U)。

## `find_algebraic_generating_function`

[ソース](../guessing.py#L153)

普通母関数 F(x) が満たす多項式方程式 `sum(P_i(x) F(x)**i) = 0` を推定します。

```python
find_algebraic_generating_function(
    sequence: Sequence[int],
    max_power: int,
    max_degree: int,
) -> list[list[int]] | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `sequence` | `Sequence[int]` | x**0 の項から昇べき順に並べた F の係数。`FormalPowerSeriesMod` に設定した素数を法として扱います。 |
| `max_power` | `int` | F の指数 d の上限。正の整数を指定します。 |
| `max_degree` | `int` | x に関する次数 h の上限。 |

**戻り値**

P_0 から P_d までの各多項式の係数を昇べき順で返します。P_d の最高次係数は 1 です。関係式が見つからなければ `None` を返します。指数 d が小さい順に、同じ指数では次数 h が小さい順に試します。少なくとも (d+1)(h+1) 個のサンプルが必要です。P(x,y) が x を因子に持つ場合や、F が定数でなく P(x,y) が y-F(0) を因子に持つ場合は、その候補を除外します。これらの因子によって誤差の現れる次数が入力の範囲を超えることがあるためです。得られた等式が保証されるのは `x**len(sequence)` を法とした場合だけです。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 境界が不正、または法が素数でない場合。 |

**使用例**

返す係数は 1 - F(x) + x F(x)**2 = 0 を表します。

```python
from cplib.mathematics import find_algebraic_generating_function

find_algebraic_generating_function([1, 1, 2, 5, 14, 42, 132, 429], 2, 1)  # => [[1], [998244352], [0, 1]]
```

**時間計算量**

サンプル数を L、U = (d+1)(h+1) とすると、候補 1 つあたり `O(L U**2)`。さらに、F の指数を 1 つ増やすごとに級数の乗算が 1 回必要です。

**空間計算量** — 候補 1 つあたり O(L U)。

## `forward_differences`

[ソース](../guessing.py#L205)

各階差の先頭項を並べ、末尾の 0 を取り除いて返します。

得られた係数 c に対し、添字 i の値を sum(c[k]*comb(i,k)) で補間できます。

```python
forward_differences(values: Sequence[int]) -> tuple[int, ...]
```

**時間計算量** — O(n^2)

**空間計算量** — O(n)

**使用例**

```python
from cplib.mathematics import forward_differences

forward_differences([0, 1, 4, 9])  # => (0, 1, 2)
```

## `evaluate_newton`

[ソース](../guessing.py#L228)

非負整数 n で整数のニュートン級数 sum(c[k]*comb(n,k)) を評価します。

```python
evaluate_newton(coefficients: Sequence[int], n: int) -> int
```

**時間計算量** — 次数 d に対して O(d+1) 回の算術演算。

**使用例**

```python
from cplib.mathematics import evaluate_newton, forward_differences

evaluate_newton(forward_differences([0, 1, 4]), 101)  # => 10201
```

## `Quasipolynomial`

[メソッド](#quasipolynomial-メソッド) · [ソース](../guessing.py#L251)

添字を周期で割った余りごとに、商を変数とする多項式のニュートン係数を保持します。

周期は len(differences) です。法が 0 のときは整数で厳密に計算します。

```python
Quasipolynomial(differences: list[list[int]], mod: int)
```

**使用例**

```python
from cplib.mathematics import Quasipolynomial

Quasipolynomial([[1, 2], [3]], 17).evaluate(6)  # => 7
```

**空間計算量** — O(period * (degree+1)).

### `Quasipolynomial` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`evaluate`](#quasipolynomialevaluate) | 推定した準多項式の添字 k における値を求めます。k は非負整数です。 | O(degree+1) 回の算術演算。剰余を取る場合はさらに逆元を 1 回求めます。 |

### `Quasipolynomial.evaluate`

[Quasipolynomial のメソッド](#quasipolynomial-メソッド) · [ソース](../guessing.py#L266)

```python
evaluate(k: int) -> int
```

推定した準多項式の添字 k における値を求めます。k は非負整数です。

**使用例**

```python
from cplib.mathematics import Quasipolynomial

Quasipolynomial([[0, 1]], 17).evaluate(20)  # => 3
```

**時間計算量** — O(degree+1) 回の算術演算。剰余を取る場合はさらに逆元を 1 回求めます。

## `find_quasipolynomial`

[ソース](../guessing.py#L291)

各剰余類の前進差分を使い、指定範囲で周期が最も短い準多項式を推定します。

```python
find_quasipolynomial(
    sequence: Sequence[int],
    max_period: int,
    max_degree: int,
    *,
    exact: bool = False,
) -> Quasipolynomial | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `sequence` | `Sequence[int]` | 添字順に並べた先頭の項。 |
| `exact` | `bool` | 整数上で当てはめます。省略時は FPS の素数を法とします。 |
| `max_period` | `int` | 探索する周期の上限。正の整数を指定します。 |
| `max_degree` | `int` | 商に関する次数の上限。剰余を取る場合は法未満とします。 |

**戻り値**

推定した準多項式。見つからなければ `None` を返します。各剰余類について、推定した多項式の次数を `degree` とすると、少なくとも `degree + 2` 個のサンプルが必要です。入力範囲外でも成り立つことは別途証明してください。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 境界が不正、または法が素数でない場合。 |

**使用例**

```python
from cplib.mathematics import find_quasipolynomial

fit = find_quasipolynomial([0, 0, 1, 1, 2, 2, 3, 3], 2, 1)
fit.evaluate(101)  # => 50
```

**時間計算量** — L 個のサンプルに対して O(L * max_period * (max_degree+1))。

**空間計算量** — O(L).

## `AffineCycle`

[メソッド](#affinecycle-メソッド) · [ソース](../guessing.py#L342)

周期の開始位置、周期の長さ、1 周期で各成分に共通して加わる値を保持します。

```python
AffineCycle(start: int, period: int, gain: int)
```

**使用例**

```python
from cplib.mathematics import AffineCycle

AffineCycle(1, 2, 5).reduce(8)  # => (2, 15)
```

**空間計算量** — O(1).

### `AffineCycle` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`reduce`](#affinecyclereduce) | 参照する状態の添字と、その状態の各成分に加える値を返します。 | O(1). |

### `AffineCycle.reduce`

[AffineCycle のメソッド](#affinecycle-メソッド) · [ソース](../guessing.py#L356)

```python
reduce(k: int) -> tuple[int, int]
```

参照する状態の添字と、その状態の各成分に加える値を返します。

**使用例**

```python
from cplib.mathematics import AffineCycle

AffineCycle(0, 3, -2).reduce(10)  # => (1, -6)
```

**時間計算量** — O(1).

## `find_affine_cycle`

[ソース](../guessing.py#L374)

全成分に同じ値を加えて一致する状態を同一とみなし、最初に状態が繰り返される位置を探します。

```python
find_affine_cycle(states: Iterable[Sequence[int]]) -> AffineCycle | None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `states` | `Iterable[Sequence[int]]` | 時間順に並べた同じ次元の空でないベクトルの列。状態が繰り返す保証がない場合は、渡すベクトルの個数に上限を設けてください。 |

**戻り値**

周期の開始位置、周期の長さ、1 周期あたりの増分。入力を最後まで調べても繰り返しが見つからなければ `None` を返します。状態遷移 T が固定かつ決定的で、`T(v+c) = T(v)+c` を満たす場合に外挿できます。出力の 1 成分だけでは周期を判定できないため、状態全体を渡してください。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 空のベクトルがある場合、またはベクトルの次元が揃っていない場合。 |

**使用例**

```python
from cplib.mathematics import find_affine_cycle

states = [[3, 1], [1, 2], [2, 1], [5, 6]]
cycle = find_affine_cycle(states)
cycle  # => AffineCycle(start=1, period=2, gain=4)
index, shift = cycle.reduce(7)
[x + shift for x in states[index]]  # => [13, 14]
```

**時間計算量** — 次元 D の状態を L 個訪問する場合、期待計算量は O(L D) です。

**空間計算量** — O(L D).
