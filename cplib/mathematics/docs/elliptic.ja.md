<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.elliptic

[English](elliptic.md)

[パッケージガイド](../README.ja.md) · [ソース](../elliptic.py)

[`EllipticCurve`](#ellipticcurve) · [`IntegralEllipticCurve`](#integralellipticcurve) · [`FermatCubic`](#fermatcubic) · [`PlaneCubic`](#planecubic) · [`BinaryQuartic`](#binaryquartic) · [`WeierstrassTransform`](#weierstrasstransform) · [`q_series_power`](#q_series_power) · [`divisor_power_sums`](#divisor_power_sums) · [`eisenstein_series`](#eisenstein_series) · [`theta_series`](#theta_series) · [`sum_of_squares_series`](#sum_of_squares_series) · [`triangular_sum_series`](#triangular_sum_series) · [`eta_power_series`](#eta_power_series) · [`modular_discriminant_series`](#modular_discriminant_series) · [`j_invariant_series`](#j_invariant_series) · [`sum_of_squares_count`](#sum_of_squares_count)

## `EllipticCurve`

[メソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L21)

素体または 2 元体の拡大体上の非特異なワイエルシュトラス形の楕円曲線です。

方程式は `y² + a1*x*y + a3*y = x³ + a2*x² + a4*x + a6` です。位置引数で渡す係数は a4 と a6 です。点は体の元の標準表現を 2 つ組にして表し、無限遠点には `None` を使います。

```python
EllipticCurve(
    field: FiniteField,
    a4: int = 0,
    a6: int = 0,
    *,
    a1: int = 0,
    a2: int = 0,
    a3: int = 0,
)
```

**空間計算量** — 点の列挙を除き、体の元 O(1) 個分。

**使用例**

```python
from cplib.mathematics import EllipticCurve

from cplib.mathematics import BinaryExtensionField
e = EllipticCurve(BinaryExtensionField(1, 3), 1, 1, a3=1)
[e.count_points(d) for d in range(1, 5)]  # => [1, 5, 13, 25]
e.zeta_function()  # => ([1, -2, 2], [1, -3, 2])
```

### `EllipticCurve` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`contains`](#ellipticcurvecontains) | 点が曲線上にあるか判定します。有限の点には標準表現の座標を指定します。 | 体演算 O(1) 回。 |
| [`point`](#ellipticcurvepoint) | 両座標を体の元に簡約し、曲線上にない場合は例外を送出します。 | 体演算 O(1) 回。 |
| [`negate`](#ellipticcurvenegate) | 点の加法に関する逆元を返します。 | 体演算 O(1) 回。 |
| [`add`](#ellipticcurveadd) | 弦と接線を使う規則で 2 点を加算します。 | 高々 1 回の除算を含む体演算 O(1) 回。 |
| [`multiply`](#ellipticcurvemultiply) | 負の値を含む任意の整数 n について、点の n 倍を返します。 | 群演算 O(log(abs(n)+2)) 回。 |
| [`points`](#ellipticcurvepoints) | 無限遠点に続けて、有限の点を x 座標の昇順に列挙します。 | 要素数 q の体で体演算 O(q) 回。 |
| [`count_points`](#ellipticcurvecount_points) | 指定した拡大次数の拡大体上で点の個数を求めます。 | 列挙する体の要素数を q として、算術演算 O(q + log(degree+1)) 回。 |
| [`point_counts`](#ellipticcurvepoint_counts) | 拡大次数 1 から max_degree までの点数を順に返します。 | 基礎体上での点の数え上げ 1 回と整数演算 O(max_degree) 回。 |
| [`closed_point_counts`](#ellipticcurveclosed_point_counts) | 長さ 1 から max_degree までのフロベニウス軌道を長さ別に数えます。 | n = max_degree として、基礎体上での点の数え上げ 1 回と整数演算 O(n log(n+1)) 回。 |
| [`zeta_function`](#ellipticcurvezeta_function) | 分子と分母の整数係数をそれぞれ低次から順に返します。 | 基礎体上での点の数え上げ 1 回。 |
| [`zeta_coefficient`](#ellipticcurvezeta_coefficient) | ゼータ関数の n 次の係数を返します。 | 基礎体上での点の数え上げ 1 回と整数演算 O(log(n+2)) 回。 |
| [`zeta_series`](#ellipticcurvezeta_series) | ゼータ関数の整数係数を先頭から size 個返します。 | 基礎体上での点の数え上げ 1 回と整数演算 O(size) 回。 |

### `EllipticCurve.contains`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L70)

```python
contains(point: EllipticPoint) -> bool
```

点が曲線上にあるか判定します。有限の点には標準表現の座標を指定します。

**時間計算量** — 体演算 O(1) 回。

### `EllipticCurve.point`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L87)

```python
point(x: int, y: int) -> tuple[int, int]
```

両座標を体の元に簡約し、曲線上にない場合は例外を送出します。

**時間計算量** — 体演算 O(1) 回。

### `EllipticCurve.negate`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L98)

```python
negate(point: EllipticPoint) -> EllipticPoint
```

点の加法に関する逆元を返します。

**時間計算量** — 体演算 O(1) 回。

### `EllipticCurve.add`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L133)

```python
add(p: EllipticPoint, q: EllipticPoint) -> EllipticPoint
```

弦と接線を使う規則で 2 点を加算します。

**時間計算量** — 高々 1 回の除算を含む体演算 O(1) 回。

**使用例**

```python
from cplib.mathematics import EllipticCurve

from cplib.mathematics import PrimeField
e = EllipticCurve(PrimeField(5), 1, 1)
e.add((0, 1), (0, 1))  # => (4, 2)
```

### `EllipticCurve.multiply`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L149)

```python
multiply(point: EllipticPoint, n: int) -> EllipticPoint
```

負の値を含む任意の整数 n について、点の n 倍を返します。

**時間計算量** — 群演算 O(log(abs(n)+2)) 回。

### `EllipticCurve.points`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L169)

```python
points(*, max_field_size: int = 65536) -> Iterator[EllipticPoint]
```

無限遠点に続けて、有限の点を x 座標の昇順に列挙します。

体全体の表を構築します。既定の上限を超える体では `max_field_size` を明示的に大きくしてください。

**時間計算量** — 要素数 q の体で体演算 O(q) 回。

**空間計算量** — 体の元 O(q) 個分。

### `EllipticCurve.count_points`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L211)

```python
count_points(degree: int = 1, *, mod: int | None = None, max_field_size: int = 65536) -> int
```

指定した拡大次数の拡大体上で点の個数を求めます。

呼び出しごとに基礎体を 1 回列挙します。標数 2 で曲線の係数が GF(2) に属する場合、大きな拡大体でも列挙するのは GF(2) だけです。無限遠点も数えます。正の mod を指定すると漸化式の途中でも剰余を取ります。

**時間計算量** — 列挙する体の要素数を q として、算術演算 O(q + log(degree+1)) 回。

**空間計算量** — 体の元 O(q) 個分に加え、答えと同程度の桁数の整数を保持します。

### `EllipticCurve.point_counts`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L249)

```python
point_counts(
    max_degree: int,
    *,
    mod: int | None = None,
    max_field_size: int = 65536,
) -> list[int]
```

拡大次数 1 から max_degree までの点数を順に返します。

**時間計算量** — 基礎体上での点の数え上げ 1 回と整数演算 O(max_degree) 回。

**使用例**

```python
from cplib.mathematics import EllipticCurve, PrimeField

e = EllipticCurve(PrimeField(2), 1, 1, a3=1)
e.point_counts(4)  # => [1, 5, 13, 25]
```

### `EllipticCurve.closed_point_counts`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L279)

```python
closed_point_counts(max_degree: int, *, max_field_size: int = 65536) -> list[int]
```

長さ 1 から max_degree までのフロベニウス軌道を長さ別に数えます。

長さ d の軌道は、拡大次数が d の倍数のときに d 個の点を与えます。

**時間計算量** — n = max_degree として、基礎体上での点の数え上げ 1 回と整数演算 O(n log(n+1)) 回。

**使用例**

```python
from cplib.mathematics import EllipticCurve, PrimeField

e = EllipticCurve(PrimeField(2), 1, 1, a3=1)
e.closed_point_counts(4)  # => [1, 2, 4, 5]
```

### `EllipticCurve.zeta_function`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L299)

```python
zeta_function(*, max_field_size: int = 65536) -> tuple[list[int], list[int]]
```

分子と分母の整数係数をそれぞれ低次から順に返します。

**時間計算量** — 基礎体上での点の数え上げ 1 回。

### `EllipticCurve.zeta_coefficient`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L309)

```python
zeta_coefficient(n: int, *, mod: int | None = None, max_field_size: int = 65536) -> int
```

ゼータ関数の n 次の係数を返します。

n が正のときは次数 n の有効因子の個数を表します。q−1 の約数を含む任意の正整数を法にできます。

**時間計算量** — 基礎体上での点の数え上げ 1 回と整数演算 O(log(n+2)) 回。

**使用例**

```python
from cplib.mathematics import EllipticCurve, PrimeField

e = EllipticCurve(PrimeField(5), 1, 1)
e.zeta_coefficient(2, mod=8)  # => 6
```

### `EllipticCurve.zeta_series`

[EllipticCurve のメソッド](#ellipticcurve-メソッド) · [ソース](../elliptic.py#L336)

```python
zeta_series(size: int, *, mod: int | None = None, max_field_size: int = 65536) -> list[int]
```

ゼータ関数の整数係数を先頭から size 個返します。

**時間計算量** — 基礎体上での点の数え上げ 1 回と整数演算 O(size) 回。

## `IntegralEllipticCurve`

[メソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L355)

整数係数のワイエルシュトラス方程式で与えられた有理数体上の楕円曲線です。

方程式は y² + a₁xy + a₃y = x³ + a₂x² + a₄x + a₆ です。RationalEllipticPoint は無限遠点を表す None または (X/Z², Y/Z³) を表す整数の三つ組 (X, Y, Z) です。返される三つ組は Z が正で gcd(X, Z) = 1 です。j 不変量は既約分数の分子と分母の組で返します。整数の不変量には b2、b4、b6、b8、c4、c6 と判別式 discriminant があります。

計算量は最大公約数や整数平方根の計算を含む整数演算の回数で表します。点の整数倍を求める際に座標のビット長が急増することがあります。

```python
IntegralEllipticCurve(a4: int = 0, a6: int = 0, *, a1: int = 0, a2: int = 0, a3: int = 0)
```

**空間計算量** — 係数と不変量のために整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

e = IntegralEllipticCurve(1, 1)
e.discriminant, e.j_invariant  # => (-496, (6912, 31))
p = e.point(0, 1)
e.multiply(p, 2)  # => (1, -9, 2)
e.reduce_point((1, -9, 2), 5)  # => (4, 2)
```

### `IntegralEllipticCurve` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`contains_integer`](#integralellipticcurvecontains_integer) | 整数点 (x, y) が曲線上にあるか判定します。 | O(1) 回の整数演算。 |
| [`integer_points`](#integralellipticcurveinteger_points) | x_min ≤ x ≤ x_max を満たす整数点を辞書順に列挙します。 | x ごとに整数平方根の計算を高々 1 回含む整数演算 O(1) 回。 |
| [`contains`](#integralellipticcurvecontains) | 有理点が曲線上にあるか判定します。Z が 0 でなければ正規化前の三つ組も指定できます。 | O(1) 回の整数演算。 |
| [`point`](#integralellipticcurvepoint) | 整数の三つ組を検証して正規化します。Z の既定値は 1 で、整数点を表します。 | O(1) 回の整数演算。 |
| [`negate`](#integralellipticcurvenegate) | 有理点の加法に関する逆元を返します。 | O(1) 回の整数演算。 |
| [`add`](#integralellipticcurveadd) | 2 つの有理点の和を、正規化した三つ組または None で返します。 | O(1) 回の整数演算。 |
| [`multiply`](#integralellipticcurvemultiply) | 任意の整数 n について有理点の n 倍を返します。 | 群演算 O(log(abs(n)+2)) 回。 |
| [`minimal_model`](#integralellipticcurveminimal_model) | 素数 p で最小な整数係数の方程式を返します。 | 素数判定後に整数演算 O(1 + v_p(discriminant)) 回。 |
| [`reduction`](#integralellipticcurvereduction) | p で最小なモデルを GF(p) に還元します。悪い還元の場合は ValueError を送出します。 | 局所的な最小化 1 回と有限体上の曲線の構築 1 回。 |
| [`reduce_point`](#integralellipticcurvereduce_point) | 良い還元を持つ素数について、有理点を reduction と同じモデル上の点に写します。 | 局所的な最小化 1 回と剰余逆元の計算を高々 1 回。 |
| [`frobenius_trace`](#integralellipticcurvefrobenius_trace) | 良い還元のときはフロベニウスのトレース、悪い還元のときは局所係数として a_p を返します。 | 局所的な最小化後に整数演算 O(p) 回。 |
| [`frobenius_traces`](#integralellipticcurvefrobenius_traces) | limit 以下の各素数 p をキー、a_p を値とする辞書を返します。 | 局所的な最小化に加えて、limit 以下の素数の総和を S として整数演算 O(S) 回。 |
| [`euler_factor`](#integralellipticcurveeuler_factor) | L 関数の局所因子の分母を T の低次から順に係数列で返します。 | 局所的な最小化後に整数演算 O(p) 回。 |
| [`l_coefficient`](#integralellipticcurvel_coefficient) | n ≥ 1 に対してハッセ・ヴェイユ L 関数のディリクレ級数の係数 a_n を返します。 | n の素因数分解、相異なる素因数ごとの局所因子の計算 1 回、さらに O(log(n+1)) 回の演算。 |
| [`l_series`](#integralellipticcurvel_series) | 0 ≤ n < size の係数 a_n を a_0 = 0、a_1 = 1 として順に返します。 | 局所的な最小化に加えて、size 未満の素数の総和を S として整数演算 O(S) 回。 |

### `IntegralEllipticCurve.contains_integer`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L398)

```python
contains_integer(x: int, y: int) -> bool
```

整数点 (x, y) が曲線上にあるか判定します。

**時間計算量** — O(1) 回の整数演算。

### `IntegralEllipticCurve.integer_points`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L410)

```python
integer_points(x_min: int, x_max: int) -> Iterator[tuple[int, int]]
```

x_min ≤ x ≤ x_max を満たす整数点を辞書順に列挙します。

広い区間では PlaneCubic の剰余によるふるいを使います。

**時間計算量** — x ごとに整数平方根の計算を高々 1 回含む整数演算 O(1) 回。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

list(IntegralEllipticCurve(1, 1).integer_points(-2, 3))  # => [(0, -1), (0, 1)]
```

### `IntegralEllipticCurve.contains`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L439)

```python
contains(point: RationalEllipticPoint) -> bool
```

有理点が曲線上にあるか判定します。Z が 0 でなければ正規化前の三つ組も指定できます。

**時間計算量** — O(1) 回の整数演算。

### `IntegralEllipticCurve.point`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L468)

```python
point(x: int, y: int, z: int = 1) -> tuple[int, int, int]
```

整数の三つ組を検証して正規化します。Z の既定値は 1 で、整数点を表します。

**時間計算量** — O(1) 回の整数演算。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

IntegralEllipticCurve(1, 1).point(4, -72, 4)  # => (1, -9, 2)
```

### `IntegralEllipticCurve.negate`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L489)

```python
negate(point: RationalEllipticPoint) -> RationalEllipticPoint
```

有理点の加法に関する逆元を返します。

**時間計算量** — O(1) 回の整数演算。

### `IntegralEllipticCurve.add`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L528)

```python
add(p: RationalEllipticPoint, q: RationalEllipticPoint) -> RationalEllipticPoint
```

2 つの有理点の和を、正規化した三つ組または None で返します。

**時間計算量** — O(1) 回の整数演算。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

e = IntegralEllipticCurve(1, 1)
e.add((0, 1, 1), (1, -9, 2))  # => (72, 611, 1)
```

### `IntegralEllipticCurve.multiply`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L541)

```python
multiply(point: RationalEllipticPoint, n: int) -> RationalEllipticPoint
```

任意の整数 n について有理点の n 倍を返します。

**時間計算量** — 群演算 O(log(abs(n)+2)) 回。

### `IntegralEllipticCurve.minimal_model`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L598)

```python
minimal_model(p: int) -> IntegralEllipticCurve
```

素数 p で最小な整数係数の方程式を返します。

変数変換に成功するたびに判別式を p の 12 乗で割ります。合同式を解くことで p = 2 と p = 3 にも対応します。

**時間計算量** — 素数判定後に整数演算 O(1 + v_p(discriminant)) 回。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

IntegralEllipticCurve(16, 64).minimal_model(2).discriminant  # => -496
```

### `IntegralEllipticCurve.reduction`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L613)

```python
reduction(p: int) -> EllipticCurve
```

p で最小なモデルを GF(p) に還元します。悪い還元の場合は ValueError を送出します。

**時間計算量** — 局所的な最小化 1 回と有限体上の曲線の構築 1 回。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

IntegralEllipticCurve(1, 1).reduction(5).count_points()  # => 9
```

### `IntegralEllipticCurve.reduce_point`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L629)

```python
reduce_point(point: RationalEllipticPoint, p: int) -> EllipticPoint
```

良い還元を持つ素数について、有理点を reduction と同じモデル上の点に写します。

正規化後の分母が p の倍数なら、像は無限遠点になります。

**時間計算量** — 局所的な最小化 1 回と剰余逆元の計算を高々 1 回。

### `IntegralEllipticCurve.frobenius_trace`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L666)

```python
frobenius_trace(p: int, *, max_field_size: int = 65536) -> int
```

良い還元のときはフロベニウスのトレース、悪い還元のときは局所係数として a_p を返します。

悪い還元のとき、分裂乗法的還元なら 1、非分裂乗法的還元なら −1、加法的還元なら 0 です。

**時間計算量** — 局所的な最小化後に整数演算 O(p) 回。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

IntegralEllipticCurve(1, 1).frobenius_trace(5)  # => -3
```

### `IntegralEllipticCurve.frobenius_traces`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L681)

```python
frobenius_traces(limit: int, *, max_field_size: int = 65536) -> dict[int, int]
```

limit 以下の各素数 p をキー、a_p を値とする辞書を返します。

**時間計算量** — 局所的な最小化に加えて、limit 以下の素数の総和を S として整数演算 O(S) 回。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

IntegralEllipticCurve(a2=-1, a3=1).frobenius_traces(11)  # => {2: -2, 3: -1, 5: 1, 7: -2, 11: 1}
```

### `IntegralEllipticCurve.euler_factor`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L696)

```python
euler_factor(p: int, *, max_field_size: int = 65536) -> list[int]
```

L 関数の局所因子の分母を T の低次から順に係数列で返します。

多項式は良い還元では 1 − a_p T + pT²、悪い還元では 1 − a_p T です。末尾の 0 は省きます。

**時間計算量** — 局所的な最小化後に整数演算 O(p) 回。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

e = IntegralEllipticCurve(a2=-1, a3=1)
e.euler_factor(2), e.euler_factor(11)  # => ([1, 2, 2], [1, -1])
```

### `IntegralEllipticCurve.l_coefficient`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L715)

```python
l_coefficient(n: int, *, mod: int | None = None, max_field_size: int = 65536) -> int
```

n ≥ 1 に対してハッセ・ヴェイユ L 関数のディリクレ級数の係数 a_n を返します。

n を割り切る素数についてのみ列挙を行います。正の mod を指定すると剰余を返します。

**時間計算量** — n の素因数分解、相異なる素因数ごとの局所因子の計算 1 回、さらに O(log(n+1)) 回の演算。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

IntegralEllipticCurve(a2=-1, a3=1).l_coefficient(12)  # => -2
```

### `IntegralEllipticCurve.l_series`

[IntegralEllipticCurve のメソッド](#integralellipticcurve-メソッド) · [ソース](../elliptic.py#L741)

```python
l_series(size: int, *, mod: int | None = None, max_field_size: int = 65536) -> list[int]
```

0 ≤ n < size の係数 a_n を a_0 = 0、a_1 = 1 として順に返します。

これらは対応する重さ 2 の正規化された新形式の q 展開の係数でもあります。正の mod を指定すると剰余を返します。最大の添字 size−1 は max_field_size 以下としてください。

**時間計算量** — 局所的な最小化に加えて、size 未満の素数の総和を S として整数演算 O(S) 回。

**空間計算量** — 整数 O(size) 個分。

**使用例**

```python
from cplib.mathematics import IntegralEllipticCurve

IntegralEllipticCurve(a2=-1, a3=1).l_series(9)  # => [0, 1, -2, -1, 2, 1, 2, -2, 0]
```

## `FermatCubic`

[メソッド](#fermatcubic-メソッド) · [ソース](../elliptic.py#L777)

2 つの立方数の和または差で表される方程式と整数係数の楕円曲線の間で点を変換します。

方程式は x³ + y³ = nz³ です。difference=True のときは x³ − y³ = nz³ です。n には 0 でない整数を指定します。z が 0 でないとき、三次曲線上の三つ組 (x, y, z) は (x/z, y/z) を表します。対応する楕円曲線は Y² = X³ − 432n² です。

```python
FermatCubic(n: int, *, difference: bool = False)
```

**空間計算量** — 整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import FermatCubic

cubic = FermatCubic(9)
p = cubic.to_elliptic(1, 2)
p  # => (36, -108, 1)
cubic.from_elliptic(cubic.curve.multiply(p, 2))  # => (20, -17, 7)
```

### `FermatCubic` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`to_elliptic`](#fermatcubicto_elliptic) | 三次曲線上の三つ組を、正規化した楕円曲線上の点に変換します。 | O(1) 回の整数演算。 |
| [`from_elliptic`](#fermatcubicfrom_elliptic) | 共通分母が正で、3 成分の最大公約数が 1 となる三次曲線上の三つ組を返します。 | O(1) 回の整数演算。 |
| [`integer_solutions`](#fermatcubicinteger_solutions) | 0 や負の座標も含め、順序を区別してすべての整数解を列挙します。 | 整数演算 O(\|n\|^(1/3)) 回。 |

### `FermatCubic.to_elliptic`

[FermatCubic のメソッド](#fermatcubic-メソッド) · [ソース](../elliptic.py#L803)

```python
to_elliptic(x: int, y: int, z: int = 1) -> RationalEllipticPoint
```

三次曲線上の三つ組を、正規化した楕円曲線上の点に変換します。

有理点である唯一の無限遠点を None に写します。すべての成分が 0 の三つ組や、曲線上にない三つ組を指定すると例外を送出します。

**時間計算量** — O(1) 回の整数演算。

**使用例**

```python
from cplib.mathematics import FermatCubic

FermatCubic(397, difference=True).to_elliptic(12, 11)  # => (4764, 328716, 1)
```

### `FermatCubic.from_elliptic`

[FermatCubic のメソッド](#fermatcubic-メソッド) · [ソース](../elliptic.py#L826)

```python
from_elliptic(point: RationalEllipticPoint) -> tuple[int, int, int]
```

共通分母が正で、3 成分の最大公約数が 1 となる三次曲線上の三つ組を返します。

無限遠点に対しては、和の場合は (1, -1, 0)、差の場合は (1, 1, 0) を返します。分母が 1 なら整数解です。

**時間計算量** — O(1) 回の整数演算。

**使用例**

```python
from cplib.mathematics import FermatCubic

FermatCubic(397, difference=True).from_elliptic((4764, 328716, 1))  # => (12, 11, 1)
```

### `FermatCubic.integer_solutions`

[FermatCubic のメソッド](#fermatcubic-メソッド) · [ソース](../elliptic.py#L850)

```python
integer_solutions() -> Iterator[tuple[int, int]]
```

0 や負の座標も含め、順序を区別してすべての整数解を列挙します。

**時間計算量** — 整数演算 O(|n|^(1/3)) 回。

**空間計算量** — 整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import FermatCubic

sorted(FermatCubic(9).integer_solutions())  # => [(1, 2), (2, 1)]
```

## `PlaneCubic`

[メソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1316)

整数係数を総次数の高い項から指定する平面三次曲線です。

アフィン座標で a から j までの係数は順に x³, x²y, xy², y³, x², xy, y², x, y, 1 に対応します。z が 0 でないとき、射影座標 (x, y, z) は (x/z, y/z) を表します。ワイエルシュトラス形への変換を構築する際に非特異性を確認します。

```python
PlaneCubic(
    a: int = 0,
    b: int = 0,
    c: int = 0,
    d: int = 0,
    e: int = 0,
    f: int = 0,
    g: int = 0,
    h: int = 0,
    i: int = 0,
    j: int = 0,
)
```

**空間計算量** — 整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(a=1, d=1, j=-9)
cubic.point(2, 4, 2)  # => (1, 2, 1)
cubic.point(1, -1, 0)  # => (1, -1, 0)
```

### `PlaneCubic` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`evaluate`](#planecubicevaluate) | 斉次三次式を (x, y, z) で評価します。 | O(1) 回の整数演算。 |
| [`contains`](#planecubiccontains) | 射影座標の三つ組またはアフィン座標の組が曲線上にあるか判定します。 | O(1) 回の整数演算。 |
| [`point`](#planecubicpoint) | 射影座標を検証し、有限の点では z が正になるよう正規化します。 | 最大公約数の計算を含む整数演算 O(1) 回。 |
| [`to_weierstrass`](#planecubicto_weierstrass) | 指定した有理点を無限遠点に写す変換を返します。変曲点以外も指定できます。 | 最大公約数と剰余逆元の計算を含む整数演算 O(1) 回。 |
| [`points_mod`](#planecubicpoints_mod) | 法 m ≥ 2 の原始的な射影解を単元倍でまとめ、各組の代表を整数 3 つの組で返します。 | 素因数分解後、最悪で O(m² log m) 回の整数演算です。 |
| [`has_point_mod`](#planecubichas_point_mod) | 無限遠点を含め、法 m ≥ 2 で原始的な射影解があるかを判定します。 | 素因数分解後、最悪で O(m²) 回の整数演算です。 |
| [`local_obstructions`](#planecubiclocal_obstructions) | 各素数について局所障害となる最小の素数冪を limit 以下で求め、昇順で返します。 | 最悪で O(limit³) 回の整数演算です。 |
| [`points_at_infinity`](#planecubicpoints_at_infinity) | Z = 0 の有理点を正規化してすべて列挙します。 | 係数の絶対値の最大値を H として O(log(2 + H)) 回の整数演算です。 |
| [`integer_points`](#planecubicinteger_points) | lo ≤ x ≤ hi の範囲にある整数点を辞書順に列挙します。 | x の候補数を n、代入後の係数の絶対値の最大値を H として、y の三次式なら O(n log(2 + H))、それ以外なら O(n) です。 |
| [`rational_points`](#planecubicrational_points) | 高さが bound 以下の有理点を正規化し、重複なく列挙します。 | 平面三次曲線では O(bound² log(2 + bound))、四次式では O(bound²) に無限遠点を求める時間が加わります。最大公約数と整数平方根はそれぞれ 1 回の演算と数えます。 |
| [`find_rational_point`](#planecubicfind_rational_point) | 指定した高さの範囲で有理点を 1 つ探し、見つからなければ None を返します。 | 最悪計算量は rational_points と同じで、最初の 1 点が見つかると終了します。 |

### `PlaneCubic.evaluate`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1345)

```python
evaluate(x: int, y: int, z: int = 1) -> int
```

斉次三次式を (x, y, z) で評価します。

**時間計算量** — O(1) 回の整数演算。

### `PlaneCubic.contains`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1355)

```python
contains(point: tuple[int, int, int] | tuple[int, int]) -> bool
```

射影座標の三つ組またはアフィン座標の組が曲線上にあるか判定します。

**時間計算量** — O(1) 回の整数演算。

### `PlaneCubic.point`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1367)

```python
point(x: int, y: int, z: int = 1) -> tuple[int, int, int]
```

射影座標を検証し、有限の点では z が正になるよう正規化します。

無限遠点では最初の 0 でない成分を正とします。

**時間計算量** — 最大公約数の計算を含む整数演算 O(1) 回。

### `PlaneCubic.to_weierstrass`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1383)

```python
to_weierstrass(base_point: tuple[int, int, int] | tuple[int, int]) -> WeierstrassTransform
```

指定した有理点を無限遠点に写す変換を返します。変曲点以外も指定できます。

**時間計算量** — 最大公約数と剰余逆元の計算を含む整数演算 O(1) 回。

**使用例**

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(a=1, d=1, j=-9)
transform = cubic.to_weierstrass((1, 2))
transform.inverse(None)  # => (1, 2, 1)
```

### `PlaneCubic.points_mod`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1006)

```python
points_mod(m: int, *, affine_only: bool = False) -> Iterator[tuple[int, int, int]]
```

法 m ≥ 2 の原始的な射影解を単元倍でまとめ、各組の代表を整数 3 つの組で返します。

m を素数冪に分解し、それぞれの法で Z, X, Y の順に最初に現れる単元を 1 に正規化します。四次式では Z と X だけを対象とし、u 倍する際は Y を u² 倍します。各代表元を中国剰余定理で合成します。各座標は [0, m) の範囲です。小さな法での列挙を想定しています。

affine_only=True のときは (X, Y, 1) の形の点だけを返します。素数冪への持ち上げや中国剰余定理による合成の前に、Z が単元でない点を除外します。

**時間計算量** — 素因数分解後、最悪で O(m² log m) 回の整数演算です。

**使用例**

```python
from cplib.mathematics import PlaneCubic

sorted(PlaneCubic(a=1, d=1, j=-1).points_mod(2))  # => [(0, 1, 1), (1, 0, 1), (1, 1, 0)]
sorted(PlaneCubic(a=1, i=-1).points_mod(4, affine_only=True))  # => [(0, 0, 1), (1, 1, 1), (2, 0, 1), (3, 3, 1)]
```

### `PlaneCubic.has_point_mod`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1046)

```python
has_point_mod(m: int) -> bool
```

無限遠点を含め、法 m ≥ 2 で原始的な射影解があるかを判定します。

各素数冪について最初の解を見つけた時点で探索を打ち切ります。False なら有理点は存在しません。True だけでは有理点の存在は保証されません。

**時間計算量** — 素因数分解後、最悪で O(m²) 回の整数演算です。

**使用例**

```python
from cplib.mathematics import BinaryQuartic

q = BinaryQuartic(-1, e=-1)
q.has_point_mod(998244353), q.has_point_mod(4)  # => (True, False)
```

### `PlaneCubic.local_obstructions`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1063)

```python
local_obstructions(limit: int) -> list[int]
```

各素数について局所障害となる最小の素数冪を limit 以下で求め、昇順で返します。

limit 以下の素数冪だけを調べます。空リストなら存在の有無は未判定で、要素があれば有理点の不存在が証明できます。

**時間計算量** — 最悪で O(limit³) 回の整数演算です。

**使用例**

```python
from cplib.mathematics import BinaryQuartic

BinaryQuartic(-1, e=-1).local_obstructions(8)  # => [4]
```

### `PlaneCubic.points_at_infinity`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1150)

```python
points_at_infinity() -> Iterator[tuple[int, int, int]]
```

Z = 0 の有理点を正規化してすべて列挙します。

**時間計算量** — 係数の絶対値の最大値を H として O(log(2 + H)) 回の整数演算です。

**使用例**

```python
from cplib.mathematics import BinaryQuartic, PlaneCubic

list(PlaneCubic(a=8, d=27).points_at_infinity())  # => [(3, -2, 0)]
list(BinaryQuartic(4, e=1).points_at_infinity())  # => [(1, -2, 0), (1, 2, 0)]
```

### `PlaneCubic.integer_points`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1225)

```python
integer_points(lo: int, hi: int) -> Iterator[tuple[int, int]]
```

lo ≤ x ≤ hi の範囲にある整数点を辞書順に列挙します。

y には制限がありません。区間内に垂直な直線成分がある場合、整数点が無限にあるため ValueError を送出します。

**時間計算量**

x の候補数を n、代入後の係数の絶対値の最大値を H として、y の三次式なら O(n log(2 + H))、それ以外なら O(n) です。

**使用例**

```python
from cplib.mathematics import PlaneCubic

list(PlaneCubic(a=1, d=1, j=-9).integer_points(-2, 2))  # => [(1, 2), (2, 1)]
```

### `PlaneCubic.rational_points`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1247)

```python
rational_points(bound: int, *, include_infinity: bool = True) -> Iterator[tuple[int, int, int]]
```

高さが bound 以下の有理点を正規化し、重複なく列挙します。

高さは平面三次曲線では max(abs(X), abs(Y), Z)、二元四次形式では max(abs(X), Z) です。後者では Y は符号を除いて定まります。除外を指定しない限り無限遠点を先に返します。上限には非負整数を指定します。

**時間計算量**

平面三次曲線では O(bound² log(2 + bound))、四次式では O(bound²) に無限遠点を求める時間が加わります。最大公約数と整数平方根はそれぞれ 1 回の演算と数えます。

**使用例**

```python
from cplib.mathematics import BinaryQuartic

list(BinaryQuartic(1, e=1).rational_points(1, include_infinity=False))  # => [(0, -1, 1), (0, 1, 1)]
```

### `PlaneCubic.find_rational_point`

[PlaneCubic のメソッド](#planecubic-メソッド) · [ソース](../elliptic.py#L1297)

```python
find_rational_point(bound: int, *, include_infinity: bool = True) -> tuple[int, int, int] | None
```

指定した高さの範囲で有理点を 1 つ探し、見つからなければ None を返します。

None が返っても、上限を超える高さでの有理点の有無は未判定です。高さと無限遠点の扱いは rational_points と同じです。

**時間計算量** — 最悪計算量は rational_points と同じで、最初の 1 点が見つかると終了します。

**使用例**

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(a=1, d=1, j=-9)
cubic.find_rational_point(1, include_infinity=False) is None  # => True
cubic.find_rational_point(2, include_infinity=False)  # => (1, 2, 1)
```

## `BinaryQuartic`

[メソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1398)

二元四次形式を使った二重被覆 y² = ax⁴ + bx³z + cx²z² + dxz³ + ez⁴ です。

z が 0 でないとき、三つ組 (x, y, z) は (x/z, y/z²) を表します。無限遠点には y² = a を満たす (1, y, 0) を使います。a = 0 の場合は右辺が三次式でも扱えます。変換の構築時に非特異性を確認します。

```python
BinaryQuartic(a: int = 0, b: int = 0, c: int = 0, d: int = 0, e: int = 0)
```

**空間計算量** — 整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import BinaryQuartic

quartic = BinaryQuartic(1, 0, 0, 0, 1)
quartic.point(0, 4, -2)  # => (0, 1, 1)
quartic.point(-2, -4, 0)  # => (1, -1, 0)
```

### `BinaryQuartic` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`evaluate`](#binaryquarticevaluate) | 右辺の二元形式を (x, z) で評価します。 | O(1) 回の整数演算。 |
| [`contains`](#binaryquarticcontains) | 重み付き射影座標の三つ組またはアフィン座標の組が曲線上にあるか判定します。 | O(1) 回の整数演算。 |
| [`point`](#binaryquarticpoint) | 点を検証し、x と z を最大公約数で割って互いに素にし、y をその最大公約数の 2 乗で割ります。 | 最大公約数の計算を含む整数演算 O(1) 回。 |
| [`to_weierstrass`](#binaryquarticto_weierstrass) | 有理点を基点として無限遠点に写す変換を返します。分岐点や無限遠点も基点にできます。 | 最大公約数と剰余逆元の計算を含む整数演算 O(1) 回。 |
| [`points_mod`](#binaryquarticpoints_mod) | 法 m ≥ 2 の原始的な射影解を単元倍でまとめ、各組の代表を整数 3 つの組で返します。 | 素因数分解後、最悪で O(m² log m) 回の整数演算です。 |
| [`has_point_mod`](#binaryquartichas_point_mod) | 無限遠点を含め、法 m ≥ 2 で原始的な射影解があるかを判定します。 | 素因数分解後、最悪で O(m²) 回の整数演算です。 |
| [`local_obstructions`](#binaryquarticlocal_obstructions) | 各素数について局所障害となる最小の素数冪を limit 以下で求め、昇順で返します。 | 最悪で O(limit³) 回の整数演算です。 |
| [`points_at_infinity`](#binaryquarticpoints_at_infinity) | Z = 0 の有理点を正規化してすべて列挙します。 | 係数の絶対値の最大値を H として O(log(2 + H)) 回の整数演算です。 |
| [`integer_points`](#binaryquarticinteger_points) | lo ≤ x ≤ hi の範囲にある整数点を辞書順に列挙します。 | x の候補数を n、代入後の係数の絶対値の最大値を H として、y の三次式なら O(n log(2 + H))、それ以外なら O(n) です。 |
| [`rational_points`](#binaryquarticrational_points) | 高さが bound 以下の有理点を正規化し、重複なく列挙します。 | 平面三次曲線では O(bound² log(2 + bound))、四次式では O(bound²) に無限遠点を求める時間が加わります。最大公約数と整数平方根はそれぞれ 1 回の演算と数えます。 |
| [`find_rational_point`](#binaryquarticfind_rational_point) | 指定した高さの範囲で有理点を 1 つ探し、見つからなければ None を返します。 | 最悪計算量は rational_points と同じで、最初の 1 点が見つかると終了します。 |

### `BinaryQuartic.evaluate`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1426)

```python
evaluate(x: int, z: int = 1) -> int
```

右辺の二元形式を (x, z) で評価します。

**時間計算量** — O(1) 回の整数演算。

### `BinaryQuartic.contains`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1436)

```python
contains(point: tuple[int, int, int] | tuple[int, int]) -> bool
```

重み付き射影座標の三つ組またはアフィン座標の組が曲線上にあるか判定します。

**時間計算量** — O(1) 回の整数演算。

### `BinaryQuartic.point`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1448)

```python
point(x: int, y: int, z: int = 1) -> tuple[int, int, int]
```

点を検証し、x と z を最大公約数で割って互いに素にし、y をその最大公約数の 2 乗で割ります。

**時間計算量** — 最大公約数の計算を含む整数演算 O(1) 回。

### `BinaryQuartic.to_weierstrass`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1462)

```python
to_weierstrass(base_point: tuple[int, int, int] | tuple[int, int]) -> WeierstrassTransform
```

有理点を基点として無限遠点に写す変換を返します。分岐点や無限遠点も基点にできます。

**時間計算量** — 最大公約数と剰余逆元の計算を含む整数演算 O(1) 回。

**使用例**

```python
from cplib.mathematics import BinaryQuartic

transform = BinaryQuartic(1, 0, 0, 0, 1).to_weierstrass((0, 1))
transform.curve.j_invariant  # => (1728, 1)
```

### `BinaryQuartic.points_mod`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1006)

```python
points_mod(m: int, *, affine_only: bool = False) -> Iterator[tuple[int, int, int]]
```

法 m ≥ 2 の原始的な射影解を単元倍でまとめ、各組の代表を整数 3 つの組で返します。

m を素数冪に分解し、それぞれの法で Z, X, Y の順に最初に現れる単元を 1 に正規化します。四次式では Z と X だけを対象とし、u 倍する際は Y を u² 倍します。各代表元を中国剰余定理で合成します。各座標は [0, m) の範囲です。小さな法での列挙を想定しています。

affine_only=True のときは (X, Y, 1) の形の点だけを返します。素数冪への持ち上げや中国剰余定理による合成の前に、Z が単元でない点を除外します。

**時間計算量** — 素因数分解後、最悪で O(m² log m) 回の整数演算です。

**使用例**

```python
from cplib.mathematics import PlaneCubic

sorted(PlaneCubic(a=1, d=1, j=-1).points_mod(2))  # => [(0, 1, 1), (1, 0, 1), (1, 1, 0)]
sorted(PlaneCubic(a=1, i=-1).points_mod(4, affine_only=True))  # => [(0, 0, 1), (1, 1, 1), (2, 0, 1), (3, 3, 1)]
```

### `BinaryQuartic.has_point_mod`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1046)

```python
has_point_mod(m: int) -> bool
```

無限遠点を含め、法 m ≥ 2 で原始的な射影解があるかを判定します。

各素数冪について最初の解を見つけた時点で探索を打ち切ります。False なら有理点は存在しません。True だけでは有理点の存在は保証されません。

**時間計算量** — 素因数分解後、最悪で O(m²) 回の整数演算です。

**使用例**

```python
from cplib.mathematics import BinaryQuartic

q = BinaryQuartic(-1, e=-1)
q.has_point_mod(998244353), q.has_point_mod(4)  # => (True, False)
```

### `BinaryQuartic.local_obstructions`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1063)

```python
local_obstructions(limit: int) -> list[int]
```

各素数について局所障害となる最小の素数冪を limit 以下で求め、昇順で返します。

limit 以下の素数冪だけを調べます。空リストなら存在の有無は未判定で、要素があれば有理点の不存在が証明できます。

**時間計算量** — 最悪で O(limit³) 回の整数演算です。

**使用例**

```python
from cplib.mathematics import BinaryQuartic

BinaryQuartic(-1, e=-1).local_obstructions(8)  # => [4]
```

### `BinaryQuartic.points_at_infinity`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1150)

```python
points_at_infinity() -> Iterator[tuple[int, int, int]]
```

Z = 0 の有理点を正規化してすべて列挙します。

**時間計算量** — 係数の絶対値の最大値を H として O(log(2 + H)) 回の整数演算です。

**使用例**

```python
from cplib.mathematics import BinaryQuartic, PlaneCubic

list(PlaneCubic(a=8, d=27).points_at_infinity())  # => [(3, -2, 0)]
list(BinaryQuartic(4, e=1).points_at_infinity())  # => [(1, -2, 0), (1, 2, 0)]
```

### `BinaryQuartic.integer_points`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1225)

```python
integer_points(lo: int, hi: int) -> Iterator[tuple[int, int]]
```

lo ≤ x ≤ hi の範囲にある整数点を辞書順に列挙します。

y には制限がありません。区間内に垂直な直線成分がある場合、整数点が無限にあるため ValueError を送出します。

**時間計算量**

x の候補数を n、代入後の係数の絶対値の最大値を H として、y の三次式なら O(n log(2 + H))、それ以外なら O(n) です。

**使用例**

```python
from cplib.mathematics import PlaneCubic

list(PlaneCubic(a=1, d=1, j=-9).integer_points(-2, 2))  # => [(1, 2), (2, 1)]
```

### `BinaryQuartic.rational_points`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1247)

```python
rational_points(bound: int, *, include_infinity: bool = True) -> Iterator[tuple[int, int, int]]
```

高さが bound 以下の有理点を正規化し、重複なく列挙します。

高さは平面三次曲線では max(abs(X), abs(Y), Z)、二元四次形式では max(abs(X), Z) です。後者では Y は符号を除いて定まります。除外を指定しない限り無限遠点を先に返します。上限には非負整数を指定します。

**時間計算量**

平面三次曲線では O(bound² log(2 + bound))、四次式では O(bound²) に無限遠点を求める時間が加わります。最大公約数と整数平方根はそれぞれ 1 回の演算と数えます。

**使用例**

```python
from cplib.mathematics import BinaryQuartic

list(BinaryQuartic(1, e=1).rational_points(1, include_infinity=False))  # => [(0, -1, 1), (0, 1, 1)]
```

### `BinaryQuartic.find_rational_point`

[BinaryQuartic のメソッド](#binaryquartic-メソッド) · [ソース](../elliptic.py#L1297)

```python
find_rational_point(bound: int, *, include_infinity: bool = True) -> tuple[int, int, int] | None
```

指定した高さの範囲で有理点を 1 つ探し、見つからなければ None を返します。

None が返っても、上限を超える高さでの有理点の有無は未判定です。高さと無限遠点の扱いは rational_points と同じです。

**時間計算量** — 最悪計算量は rational_points と同じで、最初の 1 点が見つかると終了します。

**使用例**

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(a=1, d=1, j=-9)
cubic.find_rational_point(1, include_infinity=False) is None  # => True
cubic.find_rational_point(2, include_infinity=False)  # => (1, 2, 1)
```

## `WeierstrassTransform`

[メソッド](#weierstrasstransform-メソッド) · [ソース](../elliptic.py#L1476)

基点を持つ三次曲線または四次曲線と IntegralEllipticCurve の間の厳密な双方向変換です。

変換元 source の基点を正規化した base_point は、変換先 curve の None に写ります。双方向とも整数の三つ組を使います。特異な曲線または不正な基点に対しては ValueError を送出します。有理点の探索は行いません。

```python
WeierstrassTransform(
    source: PlaneCubic | BinaryQuartic,
    base_point: tuple[int, int, int] | tuple[int, int],
)
```

**空間計算量** — 整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import PlaneCubic

cubic = PlaneCubic(a=1, d=1, j=-9)
t = cubic.to_weierstrass((1, -1, 0))
p = t.forward((1, 2))
t.inverse(t.curve.multiply(p, 2))  # => (20, -17, 7)
```

### `WeierstrassTransform` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`forward`](#weierstrasstransformforward) | 元の曲線上の点を楕円曲線上の正規化した三つ組に写します。変換先の無限遠点は None です。 | 最大公約数と整数平方根の計算を含む整数演算 O(1) 回。 |
| [`inverse`](#weierstrasstransforminverse) | 楕円曲線上の点を元の曲線上の正規化した三つ組に戻します。 | 最大公約数と整数平方根の計算を含む整数演算 O(1) 回。 |

### `WeierstrassTransform.forward`

[WeierstrassTransform のメソッド](#weierstrasstransform-メソッド) · [ソース](../elliptic.py#L1608)

```python
forward(point: tuple[int, int, int] | tuple[int, int]) -> RationalEllipticPoint
```

元の曲線上の点を楕円曲線上の正規化した三つ組に写します。変換先の無限遠点は None です。

**時間計算量** — 最大公約数と整数平方根の計算を含む整数演算 O(1) 回。

### `WeierstrassTransform.inverse`

[WeierstrassTransform のメソッド](#weierstrasstransform-メソッド) · [ソース](../elliptic.py#L1634)

```python
inverse(point: RationalEllipticPoint) -> tuple[int, int, int]
```

楕円曲線上の点を元の曲線上の正規化した三つ組に戻します。

**時間計算量** — 最大公約数と整数平方根の計算を含む整数演算 O(1) 回。

## `q_series_power`

[ソース](../elliptic.py#L1674)

整数係数の級数を整数乗し、size 次未満の係数を返します。

係数は 0 次から順に並べ、省略した項は 0 とします。剰余を求めるときは正の mod を指定します。負の累乗を求めるには、整数上では定数項が 1 または −1、剰余環上では mod と互いに素である必要があります。

```python
q_series_power(
    coefficients: Sequence[int],
    exponent: int,
    size: int,
    *,
    mod: int | None = None,
) -> list[int]
```

**時間計算量**

長さが高々 size の畳み込み O(log(abs(exponent)+2)) 回。負の累乗ではさらに長さを倍増させながら畳み込みを O(log(size+1)) 回行います。

**使用例**

```python
from cplib.mathematics import q_series_power

q_series_power([1, -1], -2, 5)  # => [1, 2, 3, 4, 5]
q_series_power([1, 1], 4, 4, mod=6)  # => [1, 4, 0, 4]
```

## `divisor_power_sums`

[ソース](../elliptic.py#L1731)

各添字の正の約数 d について `d**power` の総和を返します。

添字 0 の値は 0 とします。power が 0 のときは約数の個数を返します。

```python
divisor_power_sums(power: int, size: int, *, mod: int | None = None) -> list[int]
```

**時間計算量** — 加算 O(size log(size+1)) 回と累乗 O(size) 回。

**使用例**

```python
from cplib.mathematics import divisor_power_sums

divisor_power_sums(1, 7)  # => [0, 1, 3, 4, 7, 6, 12]
```

## `eisenstein_series`

[ソース](../elliptic.py#L1754)

重さ 2、4、6、8、10、14 の正規化したアイゼンシュタイン級数の係数を返します。

変数は exp(2πiτ) です。E2 は準モジュラー形式です。

```python
eisenstein_series(weight: int, size: int, *, mod: int | None = None) -> list[int]
```

**時間計算量** — 整数演算 O(size log(size+1)) 回。

**使用例**

```python
from cplib.mathematics import eisenstein_series

eisenstein_series(4, 4)  # => [1, 240, 2160, 6720]
```

## `theta_series`

[ソース](../elliptic.py#L1777)

引数 0 での θ₃、または符号が交互に変わる θ₄ の係数を size-1 次まで返します。

変数は exp(πiτ) です。正の平方数には正負 2 通りの表現があります。

```python
theta_series(size: int, *, alternating: bool = False, mod: int | None = None) -> list[int]
```

**時間計算量** — O(size)

**使用例**

```python
from cplib.mathematics import theta_series

theta_series(6)  # => [1, 2, 0, 0, 2, 0]
```

## `sum_of_squares_series`

[ソース](../elliptic.py#L1802)

size 未満の各添字について、その値を平方和とする整数 k 個の順序付きの組を数えます。

0 も使えます。符号が異なるものは別々に数えます。

```python
sum_of_squares_series(k: int, size: int, *, mod: int | None = None) -> list[int]
```

**時間計算量** — O(size) の前処理と長さが高々 size の畳み込み O(log(k+2)) 回。

**使用例**

```python
from cplib.mathematics import sum_of_squares_series

sum_of_squares_series(2, 6)  # => [1, 4, 4, 0, 4, 8]
```

## `triangular_sum_series`

[ソース](../elliptic.py#L1819)

各添字について、`x*(x+1)//2` の総和がその値になる非負整数 k 個の順序付きの組を数えます。

```python
triangular_sum_series(k: int, size: int, *, mod: int | None = None) -> list[int]
```

**時間計算量** — O(size) の前処理と長さが高々 size の畳み込み O(log(k+2)) 回。

**使用例**

```python
from cplib.mathematics import triangular_sum_series

triangular_sum_series(2, 6)  # => [1, 2, 1, 2, 2, 0]
```

## `eta_power_series`

[ソース](../elliptic.py#L1839)

正整数 n にわたる `(1-q^n)^exponent` の積の係数を返します。

デデキントのエータ関数の先頭に付く q の分数乗を除きます。指数を −1 にすると分割数が得られます。

```python
eta_power_series(exponent: int, size: int, *, mod: int | None = None) -> list[int]
```

**時間計算量** — O(size) の前処理と q_series_power の呼び出し 1 回。

**使用例**

```python
from cplib.mathematics import eta_power_series

eta_power_series(-1, 7)  # => [1, 1, 2, 3, 5, 7, 11]
```

## `modular_discriminant_series`

[ソース](../elliptic.py#L1876)

モジュラー判別式 Δ の整数係数を 0 次から順に返します。

正の添字 n の係数はラマヌジャンの τ(n) です。変数は exp(2πiτ) です。

```python
modular_discriminant_series(size: int, *, mod: int | None = None) -> list[int]
```

**時間計算量** — 長さが高々 size の整数列の畳み込み 3 回。

**使用例**

```python
from cplib.mathematics import modular_discriminant_series

modular_discriminant_series(6)  # => [0, 1, -24, 252, -1472, 4830]
```

## `j_invariant_series`

[ソース](../elliptic.py#L1896)

q·j(q) の係数を返します。添字 i は j の i−1 次の係数に対応します。

E4 の 3 乗を Δ/q で割ります。分母の定数項は 1 です。

```python
j_invariant_series(size: int, *, mod: int | None = None) -> list[int]
```

**時間計算量** — 算術演算 O(size log(size+1)) 回と畳み込み O(log(size+2)) 回。

**使用例**

```python
from cplib.mathematics import j_invariant_series

j_invariant_series(5)  # => [1, 744, 196884, 21493760, 864299970]
```

## `sum_of_squares_count`

[ソース](../elliptic.py#L1913)

k が 2、3、4、8 のとき、符号と順序を区別して n を k 個の平方数の和で表す方法を数えます。

0 を許します。3 平方和では最後の座標の候補ごとに 2 平方和の表現数を足します。先頭からまとめて求めるには sum_of_squares_series を使います。

```python
sum_of_squares_count(k: int, n: int) -> int
```

**時間計算量**

k = 2 なら素因数分解 1 回、k = 4 または 8 なら約数列挙、k = 3 なら最大 1 + sqrt(n) 回の素因数分解です。

**使用例**

```python
from cplib.mathematics import sum_of_squares_count

[sum_of_squares_count(k, 1) for k in (2, 3, 4, 8)]  # => [4, 6, 8, 16]
```
