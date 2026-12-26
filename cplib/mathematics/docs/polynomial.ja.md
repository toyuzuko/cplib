<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.polynomial

[English](polynomial.md)

[パッケージガイド](../README.ja.md) · [ソース](../polynomial.py)

[`polynomial_trim`](#polynomial_trim) · [`polynomial_normalize_monic`](#polynomial_normalize_monic) · [`polynomial_add`](#polynomial_add) · [`polynomial_sub`](#polynomial_sub) · [`polynomial_mul_naive`](#polynomial_mul_naive) · [`polynomial_divmod_naive`](#polynomial_divmod_naive) · [`polynomial_is_zero`](#polynomial_is_zero) · [`FormalPowerSeriesBinaryField`](#formalpowerseriesbinaryfield) · [`FormalPowerSeriesMod`](#formalpowerseriesmod) · [`polynomial_product`](#polynomial_product) · [`coefficient_of_rational_polynomial`](#coefficient_of_rational_polynomial) · [`multipoint_evaluation`](#multipoint_evaluation) · [`polynomial_interpolation`](#polynomial_interpolation) · [`polynomial_shift_sampling`](#polynomial_shift_sampling) · [`sum_of_exponential_times_polynomial`](#sum_of_exponential_times_polynomial) · [`polynomial_shift`](#polynomial_shift) · [`polynomial_roots`](#polynomial_roots)

## `polynomial_trim`

[ソース](../polynomial.py#L27)

低次から高次の多項式係数リストを正規化します。具体的には、``mod`` で剰余をとり、末尾のゼロを除去します。

```python
polynomial_trim(coeffs: PolynomialLike, mod: int | None = None) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coeffs` | `PolynomialLike` | 昇べき順の係数列、または ``FormalPowerSeriesMod`` オブジェクト。 |
| `mod` | `int \| None` | 正の法。省略時は ``FormalPowerSeriesMod.get_mod()`` を使います。 |

**戻り値** — 末尾のゼロ係数を除いた係数リスト。零多項式は ``[0]`` として返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — ``O(n)``

**空間計算量** — ``O(n)``

**使用例**

```python
from cplib.mathematics import polynomial_trim

polynomial_trim([1, 2, 0], 7)  # => [1, 2]
```

## `polynomial_normalize_monic`

[ソース](../polynomial.py#L65)

非零多項式を、最高次係数が 1 になるように正規化します。

```python
polynomial_normalize_monic(coeffs: PolynomialLike, mod: int | None = None) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coeffs` | `PolynomialLike` | 昇べき順の係数列、または ``FormalPowerSeriesMod`` オブジェクト。 |
| `mod` | `int \| None` | 素数法。省略時は ``FormalPowerSeriesMod.get_mod()`` を使います。 |

**戻り値**

同じ根を持つモニック多項式。零多項式は ``[0]`` を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正でない場合、または演算に必要な逆元が mod を法として存在しない場合。 |

**時間計算量** — ``O(n)``

**空間計算量** — ``O(n)``

**使用例**

```python
from cplib.mathematics import polynomial_normalize_monic

polynomial_normalize_monic([2, 4], 7)  # => [4, 1]
```

## `polynomial_add`

[ソース](../polynomial.py#L103)

低次から高次の係数順で表した 2 つの多項式を加算します。

```python
polynomial_add(left: PolynomialLike, right: PolynomialLike, mod: int | None = None) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `PolynomialLike` | 左側の多項式。係数列または ``FormalPowerSeriesMod`` で指定します。 |
| `right` | `PolynomialLike` | 右側の多項式。係数列または ``FormalPowerSeriesMod`` で指定します。 |
| `mod` | `int \| None` | 正の法。省略時は ``FormalPowerSeriesMod.get_mod()`` を使います。 |

**戻り値** — ``left + right`` を末尾の零係数を除いた低次から高次の係数順で返します。零なら [0]。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — ``O(max(n, m))``

**空間計算量** — ``O(max(n, m))``

**使用例**

```python
from cplib.mathematics import polynomial_add

polynomial_add([1, 2], [3, 4], 7)  # => [4, 6]
```

## `polynomial_sub`

[ソース](../polynomial.py#L149)

低次から高次の係数順で表した 2 つの多項式を減算します。

```python
polynomial_sub(left: PolynomialLike, right: PolynomialLike, mod: int | None = None) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `PolynomialLike` | 左側の多項式。係数列または ``FormalPowerSeriesMod`` で指定します。 |
| `right` | `PolynomialLike` | 右側の多項式。係数列または ``FormalPowerSeriesMod`` で指定します。 |
| `mod` | `int \| None` | 正の法。省略時は ``FormalPowerSeriesMod.get_mod()`` を使います。 |

**戻り値** — ``left - right`` を末尾の零係数を除いた低次から高次の係数順で返します。零なら [0]。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — ``O(max(n, m))``

**空間計算量** — ``O(max(n, m))``

**使用例**

```python
from cplib.mathematics import polynomial_sub

polynomial_sub([1, 2], [3, 4], 7)  # => [5, 5]
```

## `polynomial_mul_naive`

[ソース](../polynomial.py#L195)

二次時間のアルゴリズムで、低次から高次の係数順の多項式を乗算します。

```python
polynomial_mul_naive(
    left: PolynomialLike,
    right: PolynomialLike,
    mod: int | None = None,
) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `PolynomialLike` | 左側の多項式。係数列または ``FormalPowerSeriesMod`` で指定します。 |
| `right` | `PolynomialLike` | 右側の多項式。係数列または ``FormalPowerSeriesMod`` で指定します。 |
| `mod` | `int \| None` | 正の法。省略時は ``FormalPowerSeriesMod.get_mod()`` を使います。 |

**戻り値** — 末尾の零係数を除いた低次から高次の係数順の積多項式。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — ``O(nm)``

**空間計算量** — ``O(n + m)``

**使用例**

```python
from cplib.mathematics import polynomial_mul_naive

polynomial_mul_naive([1, 2], [3, 4], 7)  # => [3, 3, 1]
```

## `polynomial_divmod_naive`

[ソース](../polynomial.py#L241)

二次時間のアルゴリズムで、低次から高次の係数順の多項式を割ります。

```python
polynomial_divmod_naive(
    left: PolynomialLike,
    right: PolynomialLike,
    mod: int | None = None,
) -> tuple[list[int], list[int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `PolynomialLike` | 被除数多項式。係数列または ``FormalPowerSeriesMod`` で指定します。 |
| `right` | `PolynomialLike` | 除数多項式。係数列または ``FormalPowerSeriesMod`` で指定します。 |
| `mod` | `int \| None` | 素数法。省略時は ``FormalPowerSeriesMod.get_mod()`` を使います。 |

**戻り値** — 商と余りの組 ``(quotient, remainder)``。どちらも係数を昇べき順に並べ、高次側の不要な 0 を取り除きます。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | ``right`` が零多項式の場合。 |
| `ValueError` | mod が正でない場合、または演算に必要な逆元が mod を法として存在しない場合。 |

**時間計算量** — ``O((n - m + 1) m)``

**空間計算量** — ``O(n + m)``

**使用例**

```python
from cplib.mathematics import polynomial_divmod_naive

polynomial_divmod_naive([1, 3, 2], [1, 1], 7)  # => ([1, 2], [0])
```

## `polynomial_is_zero`

[ソース](../polynomial.py#L296)

``mod`` を法としてすべての係数が 0 であるかどうかを判定します。

```python
polynomial_is_zero(coeffs: PolynomialLike, mod: int | None = None) -> bool
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coeffs` | `PolynomialLike` | 昇べき順の係数列、または ``FormalPowerSeriesMod`` オブジェクト。 |
| `mod` | `int \| None` | 正の法。省略時は ``FormalPowerSeriesMod.get_mod()`` を使います。 |

**戻り値** — mod を法として多項式が零多項式になる場合に限り True を返します。空の入力も含みます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — ``O(n)``

**空間計算量** — ``O(1)``

**使用例**

```python
from cplib.mathematics import polynomial_is_zero

polynomial_is_zero([0, 7], 7)  # => True
```

## `FormalPowerSeriesBinaryField`

[メソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L328)

2 元体の拡大体上の多項式と打ち切り形式的冪級数です。係数は低次から並べます。

既定の体は BinaryField64 です。積の係数列は末尾の 0 も保持します。多項式の除算、最大公約多項式、補間では末尾の 0 を取り除き、零多項式を空リストで表します。M(n) は長さ n の係数列同士の乗算にかかる計算量です。

```python
FormalPowerSeriesBinaryField(coef: Iterable[int], *, field: BinaryField = BinaryField64)
```

**空間計算量** — 係数 n 個に対して O(n)。

**使用例**

```python
from cplib.mathematics import FormalPowerSeriesBinaryField

f = FormalPowerSeriesBinaryField([1, 2])
(f * f).coef  # => [1, 0, 4]
(f * f.inv(5)).coef[:5]  # => [1, 0, 0, 0, 0]
```

### `FormalPowerSeriesBinaryField` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`inv`](#formalpowerseriesbinaryfieldinv) | X**size を法とする逆数を求めます。既定の精度は入力の長さです。 | 乗算の計算量が通常の増加条件を満たすとき、精度 n で O(M(n))。 |
| [`divmod_poly`](#formalpowerseriesbinaryfielddivmod_poly) | 商と余りを返します。 | 入力の長さがそれぞれ n 以下のとき O(M(n))。 |
| [`gcd`](#formalpowerseriesbinaryfieldgcd) | 最高次の係数が 1 の最大公約多項式を返します。両方とも零多項式のときは零多項式を返します。 | 通常の多項式除算では体演算 O(n²) 回。 |
| [`evaluate`](#formalpowerseriesbinaryfieldevaluate) | Horner 法で 1 点における値を求めます。 | 体演算 O(n) 回。 |
| [`multipoint_evaluation`](#formalpowerseriesbinaryfieldmultipoint_evaluation) | 任意の点で順に評価します。同じ点を複数回指定できます。 | 係数 n 個、評価点 m 個に対して O(M(n+m) log(m+2))。 |
| [`interpolate`](#formalpowerseriesbinaryfieldinterpolate) | 相異なる点の個数未満の次数を持ち、指定した値を通る多項式を一意に求めます。 | n 点に対して O(M(n) log(n+2))。 |
| [`rational_coefficient`](#formalpowerseriesbinaryfieldrational_coefficient) | Bostan–Mori 法で self / denominator の k 次の係数を求めます。 | 各多項式の長さが n 以下のとき O(M(n) log(k+2))。 |
| [`__len__`](#formalpowerseriesbinaryfield__len__) | — | — |
| [`__getitem__`](#formalpowerseriesbinaryfield__getitem__) | — | — |
| [`__add__`](#formalpowerseriesbinaryfield__add__) | — | — |
| [`__mul__`](#formalpowerseriesbinaryfield__mul__) | — | — |
| [`__pow__`](#formalpowerseriesbinaryfield__pow__) | 多項式の非負整数乗を打ち切らずに返します。 | 多項式の乗算 O(log(k+2)) 回。 |
| [`__divmod__`](#formalpowerseriesbinaryfield__divmod__) | — | — |
| [`__floordiv__`](#formalpowerseriesbinaryfield__floordiv__) | — | — |
| [`__mod__`](#formalpowerseriesbinaryfield__mod__) | — | — |

### `FormalPowerSeriesBinaryField.inv`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L420)

```python
inv(size: int | None = None) -> FormalPowerSeriesBinaryField
```

X**size を法とする逆数を求めます。既定の精度は入力の長さです。

精度が正のときは定数項が 0 以外である必要があります。

**時間計算量** — 乗算の計算量が通常の増加条件を満たすとき、精度 n で O(M(n))。

### `FormalPowerSeriesBinaryField.divmod_poly`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L444)

```python
divmod_poly(
    other: FormalPowerSeriesBinaryField,
) -> tuple[FormalPowerSeriesBinaryField, FormalPowerSeriesBinaryField]
```

商と余りを返します。零多項式で割ると `ZeroDivisionError` が発生します。

**時間計算量** — 入力の長さがそれぞれ n 以下のとき O(M(n))。

### `FormalPowerSeriesBinaryField.gcd`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L484)

```python
gcd(other: FormalPowerSeriesBinaryField) -> FormalPowerSeriesBinaryField
```

最高次の係数が 1 の最大公約多項式を返します。両方とも零多項式のときは零多項式を返します。

**時間計算量** — 通常の多項式除算では体演算 O(n²) 回。

### `FormalPowerSeriesBinaryField.evaluate`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L496)

```python
evaluate(x: int) -> int
```

Horner 法で 1 点における値を求めます。

**時間計算量** — 体演算 O(n) 回。

### `FormalPowerSeriesBinaryField.multipoint_evaluation`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L521)

```python
multipoint_evaluation(xs: Sequence[int]) -> list[int]
```

任意の点で順に評価します。同じ点を複数回指定できます。

**時間計算量** — 係数 n 個、評価点 m 個に対して O(M(n+m) log(m+2))。

### `FormalPowerSeriesBinaryField.interpolate`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L532)

```python
FormalPowerSeriesBinaryField.interpolate(
    xs: Sequence[int],
    ys: Sequence[int],
    *,
    field: BinaryField = BinaryField64,
) -> FormalPowerSeriesBinaryField
```

相異なる点の個数未満の次数を持ち、指定した値を通る多項式を一意に求めます。

下位ビットを取り出した後に点が重複するか、入力の長さが異なる場合は `ValueError` が発生します。

**時間計算量** — n 点に対して O(M(n) log(n+2))。

**使用例**

```python
from cplib.mathematics import FormalPowerSeriesBinaryField

FormalPowerSeriesBinaryField.interpolate([2, 3], [17, 26]).coef  # => [7, 11]
```

### `FormalPowerSeriesBinaryField.rational_coefficient`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L560)

```python
rational_coefficient(denominator: FormalPowerSeriesBinaryField, k: int) -> int
```

Bostan–Mori 法で self / denominator の k 次の係数を求めます。

**時間計算量** — 各多項式の長さが n 以下のとき O(M(n) log(k+2))。

### `FormalPowerSeriesBinaryField.__len__`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L350)

```python
__len__() -> int
```

### `FormalPowerSeriesBinaryField.__getitem__`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L353)

```python
__getitem__(i: int) -> int
```

### `FormalPowerSeriesBinaryField.__add__`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L368)

```python
__add__(other: FormalPowerSeriesBinaryField) -> FormalPowerSeriesBinaryField
```

### `FormalPowerSeriesBinaryField.__mul__`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L374)

```python
__mul__(other: int | FormalPowerSeriesBinaryField) -> FormalPowerSeriesBinaryField
```

### `FormalPowerSeriesBinaryField.__pow__`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L402)

```python
__pow__(k: int) -> FormalPowerSeriesBinaryField
```

多項式の非負整数乗を打ち切らずに返します。

**時間計算量** — 多項式の乗算 O(log(k+2)) 回。

### `FormalPowerSeriesBinaryField.__divmod__`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L474)

```python
__divmod__(
    other: FormalPowerSeriesBinaryField,
) -> tuple[FormalPowerSeriesBinaryField, FormalPowerSeriesBinaryField]
```

### `FormalPowerSeriesBinaryField.__floordiv__`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L478)

```python
__floordiv__(other: FormalPowerSeriesBinaryField) -> FormalPowerSeriesBinaryField
```

### `FormalPowerSeriesBinaryField.__mod__`

[FormalPowerSeriesBinaryField のメソッド](#formalpowerseriesbinaryfield-メソッド) · [ソース](../polynomial.py#L481)

```python
__mod__(other: FormalPowerSeriesBinaryField) -> FormalPowerSeriesBinaryField
```

## `FormalPowerSeriesMod`

[メソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L583)

法演算を行う形式的冪級数。

係数が剰余環 Z/modZ に属する形式的冪級数 f(x) = a_0 + a_1*x + a_2*x^2 + ... + a_n*x^n を表します。級数は有限の係数リストとして格納するため、実質的には次数 n の多項式を表します。

```python
FormalPowerSeriesMod(coef: Iterable[int])
```

<details><summary>問題の解答例 (20)</summary>

- [Library Checker · composition_of_formal_power_series](../../../test/library_checker/composition_of_formal_power_series.test.py)
- [Library Checker · composition_of_formal_power_series_large](../../../test/library_checker/composition_of_formal_power_series_large.test.py)
- [Library Checker · compositional_inverse_of_formal_power_series](../../../test/library_checker/compositional_inverse_of_formal_power_series.test.py)
- [Library Checker · compositional_inverse_of_formal_power_series_large](../../../test/library_checker/compositional_inverse_of_formal_power_series_large.test.py)
- [Library Checker · division_of_polynomials](../../../test/library_checker/division_of_polynomials.test.py)
- [Library Checker · exp_of_formal_power_series](../../../test/library_checker/exp_of_formal_power_series.test.py)
- [Library Checker · exp_of_formal_power_series_sparse](../../../test/library_checker/exp_of_formal_power_series_sparse.test.py)
- [Library Checker · inv_of_formal_power_series](../../../test/library_checker/inv_of_formal_power_series.test.py)
- [Library Checker · inv_of_formal_power_series_sparse](../../../test/library_checker/inv_of_formal_power_series_sparse.test.py)
- [Library Checker · inv_of_polynomials](../../../test/library_checker/inv_of_polynomials.test.py)
- [Library Checker · log_of_formal_power_series](../../../test/library_checker/log_of_formal_power_series.test.py)
- [Library Checker · log_of_formal_power_series_sparse](../../../test/library_checker/log_of_formal_power_series_sparse.test.py)
- [Library Checker · multipoint_evaluation](../../../test/library_checker/multipoint_evaluation.test.py)
- [Library Checker · polynomial_root_finding](../../../test/library_checker/polynomial_root_finding.test.py)
- [Library Checker · polynomial_taylor_shift](../../../test/library_checker/polynomial_taylor_shift.test.py)
- [Library Checker · pow_of_formal_power_series](../../../test/library_checker/pow_of_formal_power_series.test.py)
- [Library Checker · pow_of_formal_power_series_sparse](../../../test/library_checker/pow_of_formal_power_series_sparse.test.py)
- [Library Checker · product_of_polynomial_sequence](../../../test/library_checker/product_of_polynomial_sequence.test.py)
- [Library Checker · sqrt_of_formal_power_series](../../../test/library_checker/sqrt_of_formal_power_series.test.py)
- [Library Checker · sqrt_of_formal_power_series_sparse](../../../test/library_checker/sqrt_of_formal_power_series_sparse.test.py)

</details>

係数を持つ形式的冪級数を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coef` | `Iterable[int]` | 多項式 a_0 + a_1*x + ... + a_n*x^n の係数 [a_0, a_1, ..., a_n]。 |

**構築時間** — O(n)

**注意点**

- 係数は入力値のまま保持されます。算術演算では、結果を ``_mod`` で割った余りが計算されます。
- 空のリストは零多項式を作ります。
- 格納している係数の最大の添字は len(coef) - 1 です。degree() は、法で割った余りが 0 になる末尾の係数を無視して次数を求めます。

| 属性 | 説明 |
| --- | --- |
| `coef` | 係数リスト ``[a_0, a_1, ..., a_n]``。 |
| `_mod` | 演算に使う法。 |
| `_sparse_threshold` | スパースアルゴリズム選択のしきい値。 |

**注意点**

- 算術結果は ``_mod`` を法として剰余にします。係数が未正規化でも、零・単位の判定には剰余を使います。
- 級数の演算は、特に記載のない限り格納する係数の個数を保ちます。多項式の除算では末尾の零係数を無視します。
- 法が合成数の場合、密な積には CRT 畳み込みを使います。基本演算、微分、非負整数乗、合成は係数環上で動作します。級数の除算では定数項が、多項式の除算では最高次係数が可逆である必要があります。合成逆関数には定数項が 0 で一次係数が可逆であることが必要です。法が奇数の合成数の場合、平方根は定数項が 1 の級数に対応します。積分、log、exp、多項式の最大公約数、多項式を法とする累乗と逆元の計算には、現時点では素数の法が必要です。
- 末尾に 0 があると、保存長は degree() + 1 より大きくなります。
- 非零項の数が _sparse_threshold 以下なら、疎アルゴリズムを使います。
- 疎な多項式では、疎なオペランドの非零項数を s として乗算は ``O((s + 1) n)`` です。
- 特に指定がない限り、ほとんどの演算は入力級数の次数を保ちます。

**空間計算量** — ``O(n)``

**計算量の記号**

``n`` と ``m`` はそれぞれ被演算多項式の係数の個数、``s`` は疎な多項式の非零係数の個数です。

**使用例**

```python
from cplib.mathematics import FormalPowerSeriesMod

f = FormalPowerSeriesMod([1, -1, 0, 0])
f.inv().coef  # 1 / (1 - x) modulo x**4  => [1, 1, 1, 1]
```

### `FormalPowerSeriesMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#formalpowerseriesmodset_mod) | すべての演算に対して法を設定します。 | 係数の法を変えたときは素数判定、変換用の素数法を変えたときは変換に使う根の設定を行います。変更がなければ O(1)。 |
| [`get_mod`](#formalpowerseriesmodget_mod) | 現在の法を返します。 | O(1) |
| [`get_prime_mod`](#formalpowerseriesmodget_prime_mod) | 体を必要とするアルゴリズムで使う現在の法を返します。 | — |
| [`set_sparse_threshold`](#formalpowerseriesmodset_sparse_threshold) | スパースアルゴリズムの使用しきい値を設定します。 | O(1) |
| [`nzcount`](#formalpowerseriesmodnzcount) | 非零係数の個数を数えます。 | ``O(n)`` |
| [`shrink`](#formalpowerseriesmodshrink) | get_mod() を法として 0 となる末尾係数を、その場で削除します。 | O(n) |
| [`resize`](#formalpowerseriesmodresize) | 正確に n 個の係数にリサイズします。 | ``O(n)`` |
| [`is_sparse`](#formalpowerseriesmodis_sparse) | 係数の個数に基づいて、疎な多項式向けのアルゴリズムを使うかどうかを判定します。 | 疎な多項式向けのアルゴリズムが有効なら、非零係数を数えるため ``O(n)``。無効なら ``O(1)``。 |
| [`inv`](#formalpowerseriesmodinv) | 乗法逆元の別名。 | `__invert__` と同じ動作をします。 |
| [`derivative`](#formalpowerseriesmodderivative) | 形式的導関数を計算します。 | O(n) |
| [`integral`](#formalpowerseriesmodintegral) | 定数項が 0 の形式的積分を計算します。 | O(n) |
| [`log`](#formalpowerseriesmodlog) | 形式的な対数を計算します。 | NTT で必要な長さを扱える場合は O(n log n)、それ以外は O(n**2)。 |
| [`exp`](#formalpowerseriesmodexp) | 形式的な指数関数を計算します。 | 一般の場合はニュートン法で O(n log n)。疎な場合は非零項数を s として O((s + 1) n)。 |
| [`trimmed`](#formalpowerseriesmodtrimmed) | 末尾のゼロ剰余を除去したコピーを返します。 | ``O(n)`` |
| [`degree`](#formalpowerseriesmoddegree) | 末尾の零剰余を無視した次数を返します。 | O(n) |
| [`is_zero`](#formalpowerseriesmodis_zero) | get_mod() で割った余りがすべてゼロかどうかを判定して返します。 | O(n) |
| [`div_xk`](#formalpowerseriesmoddiv_xk) | x^k で割り、負の次数に当たる項は捨てます。 | ``O(n)`` |
| [`divmod_poly`](#formalpowerseriesmoddivmod_poly) | 多項式除算の商と余りを返します。 | 多項式除算 1 回と乗算・減算 1 回。 |
| [`gcd_transform`](#formalpowerseriesmodgcd_transform) | 多項式の最大公約数（GCD）を計算し、関連するベズー変換を求めます。 | O(M(n) log(n + 1)) となります。ここで n = max(len(left), len(right)) であり、M(n) は乗算コストを表します：十分な NTT の対応長があれば O(n log n)、そうでない場合は O(n**2) となります。 |
| [`gcd`](#formalpowerseriesmodgcd) | 多項式の最大公約数を、最高次係数が 1 になるように正規化して求めます。 | n = max(len(self), len(other))、多項式乗算の計算量を M(n) として O(M(n) log(n + 1))。NTT の対応長が足りない場合、M(n) は最大 O(n**2) です。 |
| [`pow_mod`](#formalpowerseriesmodpow_mod) | 多項式を法として、``self ** exponent`` を計算します。 | 最初に self の剰余を 1 回求めます。その後は O(deg(mod_poly)) 個の係数を持つ多項式の乗算と剰余演算を O(log(exponent + 1)) 回行います。係数の個数を m とすると、各回の計算量は NTT の対応長が十分なら O(m log m)、それ以外なら O(m**2) です。指数が 0 の場合や法が定数の場合は法多項式の走査だけで済みます。 |
| [`inv_mod_poly`](#formalpowerseriesmodinv_mod_poly) | 別の多項式を法とする逆元を計算します。 | n = max(len(self), len(mod_poly))、多項式乗算の計算量を M(n) として O(M(n) log(n + 1))。NTT の対応長が足りない場合、M(n) は最大 O(n**2) です。 |
| [`compose`](#formalpowerseriesmodcompose) | 格納している多項式を合成し、x^n を法とする f(g(x)) を求めます。 | NTT が必要な変換長に対応していれば O(n log^2 n)。それ以外では、多項式乗算の計算量を M(n) として O(n M(n))、最大で O(n**3) です。 |
| [`compositional_inverse`](#formalpowerseriesmodcompositional_inverse) | x^n を法とする合成逆関数を計算します。 | NTT の対応長が十分で n <= mod なら O(n log^2 n)。それ以外はニュートン法で合成逆関数を求めるため O(n M(n))、最大で O(n**3) です。M(n) は多項式乗算の計算量です。 |
| [`sqrt`](#formalpowerseriesmodsqrt) | 形式的冪級数の平方根を計算します。 | NTT の対応長が十分なら O(n log n)、それ以外は O(n**2)。標数 2 では O(n)。 |
| [`__len__`](#formalpowerseriesmod__len__) | — | — |
| [`__str__`](#formalpowerseriesmod__str__) | — | — |
| [`__getitem__`](#formalpowerseriesmod__getitem__) | — | — |
| [`__setitem__`](#formalpowerseriesmod__setitem__) | — | — |
| [`__pos__`](#formalpowerseriesmod__pos__) | — | — |
| [`__neg__`](#formalpowerseriesmod__neg__) | — | — |
| [`__add__`](#formalpowerseriesmod__add__) | — | — |
| [`__radd__`](#formalpowerseriesmod__radd__) | — | — |
| [`__sub__`](#formalpowerseriesmod__sub__) | — | — |
| [`__rsub__`](#formalpowerseriesmod__rsub__) | — | — |
| [`__mul__`](#formalpowerseriesmod__mul__) | スカラーまたは別の形式的冪級数を乗じます。 | スカラー倍は O(n)。FPS 同士の乗算は NTT を使えば O((n + m) log(n + m))。法が素数で NTT の対応長が足りなければ O(nm)。法が合成数なら、剰余を取った係数に CRT 畳み込みを使い、係数と変換長には ConvolutionLargeIntegers と同じ制限がかかります。疎な積は、疎な側の非零項数を s、もう一方の長さを m として O(n + (s + 1) m)。 |
| [`__rmul__`](#formalpowerseriesmod__rmul__) | — | — |
| [`__invert__`](#formalpowerseriesmod__invert__) | 乗法逆元 (1/f) を計算します。 | 一般の場合はニュートン法で O(n log n)。疎な場合は、非零項数を s として O((s + 1) n)。NTT の対応長が不足する場合は O(n**2)。 |
| [`__truediv__`](#formalpowerseriesmod__truediv__) | スカラーまたは形式的冪級数で割ります。 | スカラー除算は O(n)。FPS 除算は NTT の対応長が十分なら O(n log n)、不足時は O(n**2)。疎な除数では、除数の非零項数を s として O((s + 1) n)。 |
| [`__rtruediv__`](#formalpowerseriesmod__rtruediv__) | — | — |
| [`__pow__`](#formalpowerseriesmod__pow__) | 形式的冪級数の k 乗を計算します。 | 通常は exp(k * log(f)) によって O(n log n)、NTT の対応長が足りなければ O(n**2)。法が合成数の場合や n > mod の場合は繰り返し二乗法を使い、多項式乗算の計算量を M(n) として O(M(n) log(k + 1))。疎な場合は非零項数を s として O((s + 1) n)。 |
| [`__floordiv__`](#formalpowerseriesmod__floordiv__) | 多項式除算（商） | スカラー除算は O(n)。多項式除算は NTT の対応長が十分なら O(n log n)、不足時は O(n**2)。疎な除数では、除数の非零項数を s として O((s + 1) n)。 |
| [`__rfloordiv__`](#formalpowerseriesmod__rfloordiv__) | — | — |
| [`__mod__`](#formalpowerseriesmod__mod__) | 多項式の除算で得られる余り。 | 一般の場合は O(n log n)、NTT の対応長が不足する場合は O(n**2)。疎な除数では、非零項数を s として O((s + 1) n)。 |

### `FormalPowerSeriesMod.set_mod`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L660)

```python
FormalPowerSeriesMod.set_mod(mod: int) -> None
```

すべての演算に対して法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 係数の法（2 以上）。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が 2 未満の場合。 |

**注意点**

既存と今後の級数に適用されます。素数法ではその法に対応する NTT を使います。合成数法を選んだ場合、NTT 用の法は変更しません。64 ビットを超える場合、素数判定は確率的です。

**時間計算量**

係数の法を変えたときは素数判定、変換用の素数法を変えたときは変換に使う根の設定を行います。変更がなければ O(1)。

### `FormalPowerSeriesMod.get_mod`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L693)

```python
FormalPowerSeriesMod.get_mod() -> int
```

現在の法を返します。

**戻り値** — 既存および今後の級数で使う係数の法。

**時間計算量** — O(1)

### `FormalPowerSeriesMod.get_prime_mod`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L706)

```python
FormalPowerSeriesMod.get_prime_mod() -> int
```

体を必要とするアルゴリズムで使う現在の法を返します。

### `FormalPowerSeriesMod.set_sparse_threshold`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L713)

```python
FormalPowerSeriesMod.set_sparse_threshold(threshold: int | None) -> None
```

スパースアルゴリズムの使用しきい値を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `threshold` | `int \| None` | 非零項数がしきい値以下なら疎アルゴリズムを使います。None を指定すると自動選択を無効にします。指定する場合は 0 以上でなければなりません。容量不足時のフォールバックは引き続き有効です。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | しきい値が負の場合。 |

**時間計算量** — O(1)

### `FormalPowerSeriesMod.nzcount`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L759)

```python
nzcount() -> int
```

非零係数の個数を数えます。

**戻り値** — get_mod() を法として非零である係数の個数。

**時間計算量** — ``O(n)``

### `FormalPowerSeriesMod.shrink`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L771)

```python
shrink() -> None
```

get_mod() を法として 0 となる末尾係数を、その場で削除します。

**戻り値** — None。保持される係数は元の整数値のままです。

**時間計算量** — O(n)

### `FormalPowerSeriesMod.resize`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L784)

```python
resize(n: int) -> FPS
```

正確に n 個の係数にリサイズします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 係数の目標数 |

**戻り値**

長さ n に切り詰めるか、0 で埋めた新しい FPS を返します。係数は法で剰余を取らず、入力値のまま保持します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**時間計算量** — ``O(n)``

### `FormalPowerSeriesMod.is_sparse`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L831)

```python
is_sparse() -> bool
```

係数の個数に基づいて、疎な多項式向けのアルゴリズムを使うかどうかを判定します。

**戻り値**

法を取った後の 0 でない係数の個数が、設定したしきい値以下なら `True` を返します。疎な多項式向けのアルゴリズムを自動選択しない設定では、常に `False` を返します。

**時間計算量**

疎な多項式向けのアルゴリズムが有効なら、非零係数を数えるため ``O(n)``。無効なら ``O(1)``。

### `FormalPowerSeriesMod.inv`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1000)

```python
inv() -> FPS
```

乗法逆元の別名。

**戻り値** — ~self と同じ

**時間計算量** — `__invert__` と同じ動作をします。

### `FormalPowerSeriesMod.derivative`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1071)

```python
derivative() -> FPS
```

形式的導関数を計算します。

**戻り値**

FormalPowerSeriesMod: ``(x^n)' = n*x^(n-1)`` に従う導関数 f'(x)。
- この結果は len(self) 個の係数を含んでいます。

**注意点**

- 結果の定数項は self の x の係数になります。
- 最後の係数をゼロでパディングすることで、保存された長さを保持します。

**時間計算量** — O(n)

### `FormalPowerSeriesMod.integral`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1091)

```python
integral() -> FPS
```

定数項が 0 の形式的積分を計算します。

**戻り値**

FormalPowerSeriesMod: ∫x^n dx = x^(n+1)/(n+1) による形式的積分 ∫f(x)dx。
- この結果は len(self) 個の係数を含んでいます。

**注意点**

- 積分結果の定数項は常に 0 です。
- len(self) 個の係数を返し、次数 len(self) の積分項は捨てます。空入力なら空の級数を返します。
- 分母に現れる 1..len(self)-1 のすべての整数が逆元を持つ必要があります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | len(self) > get_mod() の場合。 |

**時間計算量** — O(n)

### `FormalPowerSeriesMod.log`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1122)

```python
log() -> FPS
```

形式的な対数を計算します。

**戻り値**

FormalPowerSeriesMod: 形式的冪級数 log(f(x))。
- この結果は len(self) 個の係数を含んでいます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 非空入力の定数項が 1 と合同でない、または len(self) > get_mod() の場合。 |

**注意点**

- 公式 log(f) = ∫(f'/f)dx を使います。
- 結果の定数項は常に 0 です。
- 空の入力に対しては空の級数を返します。
- 乗算と逆元計算では、疎なアルゴリズムや二次時間の方法に切り替える場合があります。

**時間計算量** — NTT で必要な長さを扱える場合は O(n log n)、それ以外は O(n**2)。

### `FormalPowerSeriesMod.exp`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1152)

```python
exp() -> FPS
```

形式的な指数関数を計算します。

**戻り値**

FormalPowerSeriesMod: 形式的冪級数 exp(f(x))。
- この結果は len(self) 個の係数を含んでいます。

**時間計算量**

- 一般ケース：ニュートン法を用いて O(n log n) の時間計算量
- 疎な場合は非零項数を s として O((s + 1) n)。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 定数項が 0 と合同でない場合、または len(self) > get_mod() の場合。 |

**注意点**

- 一般の場合、ニュートン法で e^f(x) を計算します。
- 疎な多項式では、導関数に基づく反復法を使います。
- 入力が空でなければ定数項は 1 です。空入力なら [] を返します。
- NTT の対応長が不足する場合、O(n**2) の係数漸化式を使います。

### `FormalPowerSeriesMod.trimmed`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1427)

```python
trimmed() -> FPS
```

末尾のゼロ剰余を除去したコピーを返します。

**戻り値** — 保持する係数を変えずに新しい級数を返します。零の場合は [] です。

**時間計算量** — ``O(n)``

### `FormalPowerSeriesMod.degree`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1441)

```python
degree() -> int
```

末尾の零剰余を無視した次数を返します。

**戻り値** — 非零剰余を持つ最大添字。零多項式の場合は -1。

**時間計算量** — O(n)

### `FormalPowerSeriesMod.is_zero`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1456)

```python
is_zero() -> bool
```

get_mod() で割った余りがすべてゼロかどうかを判定して返します。

**戻り値** — 零多項式なら True を返します。空の級数も含みます。

**時間計算量** — O(n)

### `FormalPowerSeriesMod.div_xk`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1468)

```python
div_xk(k: int) -> FPS
```

x^k で割り、負の次数に当たる項は捨てます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 取り除く低次係数の個数（0 以上）。 |

**戻り値** — 添字 k 以降の係数を含む新しい級数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | k が負の場合。 |

**時間計算量** — ``O(n)``

### `FormalPowerSeriesMod.divmod_poly`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1492)

```python
divmod_poly(other: FPS) -> tuple[FPS, FPS]
```

多項式除算の商と余りを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `FPS` | get_mod() を法として非零となる除数多項式。 |

**戻り値**

商と余りを計算し、末尾のゼロ剰余は無視します。ゼロ多項式は係数リストが空の状態で表されます。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | ``other`` が法の下で零多項式の場合。 |
| `ValueError` | 最高次の非零係数が単元でない場合。 |

**時間計算量** — 多項式除算 1 回と乗算・減算 1 回。

### `FormalPowerSeriesMod.gcd_transform`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1561)

```python
FormalPowerSeriesMod.gcd_transform(left: FPS, right: FPS) -> tuple[FPS, tuple[FPS, FPS, FPS, FPS]]
```

多項式の最大公約数（GCD）を計算し、関連するベズー変換を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `FPS` | 最初の多項式。 |
| `right` | `FPS` | 2 つ目の多項式。 |

**戻り値**

現在の体上で ``a*left + b*right = g`` かつ ``c*left + d*right = 0`` を満たす組 ``(g, (a, b, c, d))``。``g`` は多項式の最大公約数で、最高次係数が 1 とは限りません。係数は正規化され、末尾のゼロはありません。両方の入力が零なら ``g`` は空リスト、行列は単位行列です。入力は変更しません。

**時間計算量**

O(M(n) log(n + 1)) となります。ここで n = max(len(left), len(right)) であり、M(n) は乗算コストを表します：十分な NTT の対応長があれば O(n log n)、そうでない場合は O(n**2) となります。

**空間計算量** — O(n log(n + 1)).

### `FormalPowerSeriesMod.gcd`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1598)

```python
gcd(other: FPS) -> FPS
```

多項式の最大公約数を、最高次係数が 1 になるように正規化して求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `FPS` | ``self`` と比較する多項式。 |

**戻り値**

係数を正規化して末尾の 0 を取り除いたモニックな最大公約数。入力が両方とも零多項式の場合は空の多項式を返します。どちらの入力も変更しません。

**時間計算量**

n = max(len(self), len(other))、多項式乗算の計算量を M(n) として O(M(n) log(n + 1))。NTT の対応長が足りない場合、M(n) は最大 O(n**2) です。

**空間計算量** — O(n log(n + 1)).

### `FormalPowerSeriesMod.pow_mod`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1628)

```python
pow_mod(exponent: int, mod_poly: FPS) -> FPS
```

多項式を法として、``self ** exponent`` を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `exponent` | `int` | 非負の整数指数。 |
| `mod_poly` | `FPS` | 零でない多項式の法。末尾の零剰余は無視します。 |

**戻り値**

self ** exponent を mod_poly で割った正規化剰余。末尾のゼロはありません。非零定数の mod_poly では唯一の剰余として空多項式を返します。指数 0 なら self が零でも 1 を法多項式で剰余した結果を返します。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 指数が負の場合。 |
| `ZeroDivisionError` | mod_poly が零多項式である場合。 |

**時間計算量**

最初に self の剰余を 1 回求めます。その後は O(deg(mod_poly)) 個の係数を持つ多項式の乗算と剰余演算を O(log(exponent + 1)) 回行います。係数の個数を m とすると、各回の計算量は NTT の対応長が十分なら O(m log m)、それ以外なら O(m**2) です。指数が 0 の場合や法が定数の場合は法多項式の走査だけで済みます。

**空間計算量** — O(len(self) + len(mod_poly)).

### `FormalPowerSeriesMod.inv_mod_poly`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1676)

```python
inv_mod_poly(mod_poly: FPS) -> FPS | None
```

別の多項式を法とする逆元を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod_poly` | `FPS` | 零でない法多項式 g(x)。末尾の零係数は無視します。 |

**戻り値**

FormalPowerSeriesMod | None: ``self(x) * h(x) ≡ 1 (mod g(x))`` を満たす ``deg(h) < deg(g)`` の多項式 ``h``。モニック GCD が 1 でなければ None です。係数は正規化し、末尾のゼロを除きます。非零定数の法多項式では唯一の剰余である空多項式を返します。入力は変更しません。

**時間計算量**

n = max(len(self), len(mod_poly))、多項式乗算の計算量を M(n) として O(M(n) log(n + 1))。NTT の対応長が足りない場合、M(n) は最大 O(n**2) です。

**空間計算量** — O(n log(n + 1)).

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | mod_poly が零多項式である場合 |

**注意点**

- これは多項式の法逆元です。x^n を法とする FPS の逆元ではありません。
- 可逆性とは、gcd(self, mod_poly) が非ゼロの定数であることと同値である

### `FormalPowerSeriesMod.compose`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1866)

```python
compose(other: FPS) -> FPS
```

格納している多項式を合成し、x^n を法とする f(g(x)) を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `FPS` | 多項式 g(x)。定数項は 0 でなくても構いません。 |

**戻り値**

FormalPowerSeriesMod: f(g(x)) の最初の n 項係数。n は max(len(self), len(other)) で定義されます。どちらの入力も変更されません。両方の入力が空の場合、結果は空になります。

**注意点**

g の定数項が非零の場合も含め、f の格納係数すべてが表す有限多項式を使います。合成数法や NTT の対応長が不足する素数法では、切り詰めたホーナー法で評価します。

**時間計算量**

NTT が必要な変換長に対応していれば O(n log^2 n)。それ以外では、多項式乗算の計算量を M(n) として O(n M(n))、最大で O(n**3) です。

**空間計算量** — 変換アルゴリズムの計算量は O(n log n)、ホーナー法による評価では O(n) となります。

### `FormalPowerSeriesMod.compositional_inverse`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1902)

```python
compositional_inverse() -> FPS
```

x^n を法とする合成逆関数を計算します。

**戻り値**

FormalPowerSeriesMod: 定数項が 0 の g(x) で、self(g(x)) ≡ x (mod x^n) を満たすものを生成します。ここで n = len(self) です。self 自体を変更することなく、正確に n 個の正規化された係数を返します。空の入力に対しては空の結果を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 入力が空でなく、定数項が法の下で非零である場合、または一次係数が可逆でない場合。 |

**時間計算量**

NTT の対応長が十分で n <= mod なら O(n log^2 n)。それ以外はニュートン法で合成逆関数を求めるため O(n M(n))、最大で O(n**3) です。M(n) は多項式乗算の計算量です。

**空間計算量** — O(n log n) または、すべてのニュートンステップでホーナー評価を使用する場合は O(n) となります。

**注意点**

ニュートン法による合成逆関数は合成数法や小標数でも動作します。除数の定数項は self[1] です。

### `FormalPowerSeriesMod.sqrt`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1947)

```python
sqrt() -> FPS
```

形式的冪級数の平方根を計算します。

**戻り値**

FormalPowerSeriesMod: g^2 ≡ f (mod x^n) を満たす平方根 g。
- この結果は len(self) 個の係数を含んでいます。

**時間計算量**

NTT の対応長が十分なら O(n log n)、それ以外は O(n**2)。標数 2 では O(n)。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 素数法で平方根が存在しない場合、または入力が対応する合成数法の条件を満たさない場合。 |

**注意点**

- 奇数の合成数法で定数項が 1 と合同なら、ニュートン反復は定数項が 1 の一意な平方根を返します。
- 奇数素数法ではニュートン法を使います。標数 2 では奇数添字の係数がすべて 0 である必要があり、偶数添字の係数の指数を半分にして根を求めます。
- 疎な多項式専用の実装はありません。
- 最初の非零係数が平方剰余である必要があります。
- 最初の非零係数の添字は偶数である必要があります。

### `FormalPowerSeriesMod.__len__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L653)

```python
__len__() -> int
```

### `FormalPowerSeriesMod.__str__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L656)

```python
__str__() -> str
```

### `FormalPowerSeriesMod.__getitem__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L743)

```python
__getitem__(key: int | slice) -> int | FPS
```

### `FormalPowerSeriesMod.__setitem__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L752)

```python
__setitem__(key: int, value: int) -> None
```

### `FormalPowerSeriesMod.__pos__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L809)

```python
__pos__() -> FPS
```

### `FormalPowerSeriesMod.__neg__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L812)

```python
__neg__() -> FPS
```

### `FormalPowerSeriesMod.__add__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L815)

```python
__add__(other: int | FPS) -> FPS
```

### `FormalPowerSeriesMod.__radd__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L820)

```python
__radd__(other: int | FPS) -> FPS
```

### `FormalPowerSeriesMod.__sub__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L823)

```python
__sub__(other: int | FPS) -> FPS
```

### `FormalPowerSeriesMod.__rsub__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L828)

```python
__rsub__(other: int | FPS) -> FPS
```

### `FormalPowerSeriesMod.__mul__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L845)

```python
__mul__(other: int | FPS) -> FPS
```

スカラーまたは別の形式的冪級数を乗じます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `int \| FPS` | スカラー整数または FormalPowerSeriesMod |

**戻り値**

FormalPowerSeriesMod: self と other の積。
- スカラー乗算は保存された長さを保持します。
- 両方の級数が空でなければ、積の係数は len(self) + len(other) - 1 個です。

**時間計算量**

- スカラー乗算：O(n)
- NTT を使う FPS 乗算：O((n + m) log(n + m))。
- NTT の対応長が不十分な素数法の場合：O(nm)
- 法が合成数の場合は、各係数を法で割った余りに直して CRT 畳み込みを行います。係数と変換長には ConvolutionLargeIntegers と同じ制限があります。
- 疎な多項式のオペランドが s 個の非零項を持ち、他方のサイズが m のとき、疎な乗算は O(n + (s + 1) m) です。

**注意点**

- 一般ケースでは FFT ベースの畳み込み処理を採用
- いずれかのオペランドが疎なら、疎アルゴリズムを自動的に使います。
- 両方の FPS 入力が非空なら len(self) + len(other) - 1 個の係数を返し、どちらかが空なら空を返します。

### `FormalPowerSeriesMod.__rmul__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L890)

```python
__rmul__(other: int | FPS) -> FPS
```

### `FormalPowerSeriesMod.__invert__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L903)

```python
__invert__() -> FPS
```

乗法逆元 (1/f) を計算します。

**戻り値**

FormalPowerSeriesMod: f * g ≡ 1 (mod x^n) を満たす逆元 g。
- この結果は len(self) 個の係数を含んでいます。

**時間計算量**

- 一般ケース：ニュートン法を用いて O(n log n) の時間計算量
- 疎な場合は非零項数を s として O((s + 1) n)。
- NTT の対応長が不足する場合：O(n**2)

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | 空入力を含め、定数項が法の下で 0 の場合。 |
| `ValueError` | 非ゼロの定数項が可逆でない場合。 |

**注意点**

- `~f` の構文でも呼び出せます。
- 逆元は n = len(self) として x^n を法に計算します。
- 疎な多項式では FFT の代わりに反復法を使います。

### `FormalPowerSeriesMod.__truediv__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1012)

```python
__truediv__(other: int | FPS) -> FPS
```

スカラーまたは形式的冪級数で割ります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `int \| FPS` | スカラー整数または FormalPowerSeriesMod |

**戻り値**

FormalPowerSeriesMod: f/g の商。
- 結果の次数は max(len(self), len(other)) - 1。

**時間計算量**

- スカラー除算：O(n)
- FPS 除算：O(n log n)。NTT の対応長が不足する場合は O(n**2)。
- 疎な除数の場合：O((s + 1) n)。``s`` は除数の非零項数です。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | スカラーまたは除数の定数項が法の下で 0 の場合。 |
| `ValueError` | その係数がゼロでないが非可逆である場合。 |

**注意点**

- FPS の除算では、f * g^(-1) を x^n を法として計算します。
- 結果の係数の個数は max(len(self), len(other)) に切り詰められます。

### `FormalPowerSeriesMod.__rtruediv__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1063)

```python
__rtruediv__(other: int | FPS) -> FPS
```

### `FormalPowerSeriesMod.__pow__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1219)

```python
__pow__(k: int) -> FPS
```

形式的冪級数の k 乗を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 非負の指数 |

**戻り値**

FormalPowerSeriesMod: 形式的冪級数 f(x)^k。
- この結果は len(self) 個の係数を含んでいます。

**時間計算量**

- 一般の場合は exp(k * log(f)) を用いて O(n log n)。法の NTT の対応長が不足する場合は O(n**2)。
- 合成数法または n > mod の場合は、反復二乗法により O(M(n) log(k + 1))。M(n) は多項式乗算の計算量です。
- 疎な場合は非零項数を s として O((s + 1) n)。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | k < 0 の場合。 |

**注意点**

- 入力が空なら、非負の k に対して常に空の級数を返します。
- k = 0 で入力が空でない場合、同じ長さの [1, 0, ..., 0] を返します。
- f(x) = x^m * g(x) かつ g(0) ≠ 0 の場合、x^m をくくり出して計算します。
- 疎な多項式では exp/log の代わりに反復法を使います。
- 最低次の項が x^m で、k*m >= len(self) なら零多項式を返します。

### `FormalPowerSeriesMod.__floordiv__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1329)

```python
__floordiv__(other: int | FPS) -> FPS
```

多項式除算（商）

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `int \| FPS` | 除数（スカラーまたは多項式） |

**戻り値**

FormalPowerSeriesMod: f = q*g + r かつ deg(r) < deg(g) を満たす商 q。
- deg(f) >= deg(g) なら結果の次数は deg(f) - deg(g)、それ以外は空です。

**時間計算量**

- スカラー除算：O(n)
- 多項式除算：O(n log n)。NTT の対応長が不足する場合は O(n**2)。
- 疎な除数の場合：O((s + 1) n)。``s`` は除数の非零項数です。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | 除数が法に対する剰余としてゼロである場合。 |
| `ValueError` | 最高次の非零係数が単元でない場合。 |

**注意点**

- deg(f) < deg(g) の場合は空の多項式を返します。
- 多項式の場合は厳密な商を計算します（打ち切った形式的冪級数ではありません）。
- 除数が疎な多項式の場合に使える疎アルゴリズム。

### `FormalPowerSeriesMod.__rfloordiv__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1392)

```python
__rfloordiv__(other: int) -> FPS
```

### `FormalPowerSeriesMod.__mod__`

[FormalPowerSeriesMod のメソッド](#formalpowerseriesmod-メソッド) · [ソース](../polynomial.py#L1395)

```python
__mod__(other: int | FPS) -> FPS
```

多項式の除算で得られる余り。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `int \| FPS` | 除数（スカラーまたは多項式） |

**戻り値**

FormalPowerSeriesMod: f = q*g + r かつ deg(r) < deg(g) を満たす剰余 r。
- 結果の次数は deg(g) - 1 以下です。

**時間計算量**

- 一般の場合：O(n log n)。NTT の対応長が不足する場合は O(n**2)。
- 疎な除数の場合：O((s + 1) n)。``s`` は除数の非零項数です。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | 除数が法に対する剰余としてゼロである場合。 |
| `ValueError` | 最高次の非零係数が単元でない場合。 |

**注意点**

- 可逆なスカラーで割る場合は、零多項式を返します。
- deg(f) < deg(g) なら、self の係数を正規化し、末尾の 0 を除いたコピーを返します。
- 結果から末尾のゼロは削除されます。

## `polynomial_product`

[ソース](../polynomial.py#L2033) · [Library Checker · product_of_polynomial_sequence](../../../test/library_checker/product_of_polynomial_sequence.test.py)

複数の多項式の積を効率的に計算します。

```python
polynomial_product(polys: list[FPS]) -> FPS
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `polys` | `list[FPS]` | 中間積の作業領域として使う多項式リスト。個々の入力多項式は変更しません。 |

**戻り値**

係数を正規化した新しい多項式。入力リストが空なら [1]、各多項式の係数リストのうち 1 つでも空なら [] を返します。それ以外の場合、末尾の 0 も含めて係数は 1 + sum(len(poly) - 1 for poly in polys) 個です。入力が 1 つだけでも係数を正規化したコピーを返します。

**注意点**

- 中間サイズを抑えるため、ヒープを使った分割統治法で計算します。
- 効率のため、常に次数が最小の多項式同士から先に乗算します。
- 入力リストが空なら乗法単位元 [1] を返します。
- 消費済み領域を解放するため、リスト要素を中間積や空多項式で置き換えます。最終的なリスト配置は未規定です。
- 空入力、空の因子、または要素数 1 の入力では、入力リストを変更せず直ちに返します。

**時間計算量**

O(M(S) log(k + 1) + k log(k + 1)) となります。ここで k は因数の数、S は入力係数の総数、M(S) は乗算コストを表します：十分な NTT の対応長があれば O(S log S)、そうでない場合は O(S**2) となります。

**空間計算量** — 中間多項式とヒープを含めて O(S + k) の空間を使います。

**使用例**

```python
from cplib.mathematics import FormalPowerSeriesMod, polynomial_product

polynomial_product([FormalPowerSeriesMod([1, 1]), FormalPowerSeriesMod([1, 1])]).coef  # => [1, 2, 1]
```

## `coefficient_of_rational_polynomial`

[ソース](../polynomial.py#L2093)

P(x)/Q(x) の係数を 1 個求めるか、指定したビットを変えて得られる添字の係数を合計します。

```python
coefficient_of_rational_polynomial(numer: FPS, denom: FPS, k: int, *, free_bits: int = 0) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `numer` | `FPS` | 分子多項式 P(x) |
| `denom` | `FPS` | 定数項が可逆な分母多項式 Q(x)。 |
| `k` | `int` | 対象とする非負の添字の最大値。 |
| `free_bits` | `int` | k の部分マスク。指定した各ビットを独立に 0 にできます。 |

**戻り値**

FormalPowerSeriesMod.get_mod() を法とした総和。既定では添字 k だけを使い、``free_bits=k`` では k のすべての部分マスクを使います。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | k が負の場合、free_bits が k の部分マスクでない場合、または Q(0) が逆元を持たない場合。 |

**注意点**

- 効率的な計算にボストン・モリ法を使います。
- 自由に選べるビットでは、偶数番目の部分列と奇数番目の部分列を 1 回の処理で足し合わせます。
- Q(0) は可逆である必要がありますが、1 である必要はありません。
- 設定された素数法を使います。NTT の対応長が足りない場合、多項式積は二次時間の乗算に切り替わります。

**時間計算量**

``d = max(len(numer), len(denom))`` として、NTT 使用時は O(d log(d + 1) log(k + 2))、それ以外は O(d**2 log(k + 2))。

**空間計算量** — ``O(d)``

**使用例**

```python
from cplib.mathematics import FormalPowerSeriesMod, coefficient_of_rational_polynomial

coefficient_of_rational_polynomial(FormalPowerSeriesMod([1]), FormalPowerSeriesMod([1, -1]), 4)  # => 1
# 1/(1-x)^2 has coefficient i+1. The submasks of 5 are 0, 1, 4, 5.
coefficient_of_rational_polynomial(FormalPowerSeriesMod([1]), FormalPowerSeriesMod([1, -2, 1]), 5, free_bits=5)  # => 14
```

## `multipoint_evaluation`

[ソース](../polynomial.py#L2157) · [Library Checker · multipoint_evaluation](../../../test/library_checker/multipoint_evaluation.test.py)

多項式を複数の点で評価します。

```python
multipoint_evaluation(poly: FPS, xs: list[int]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `poly` | `FPS` | 評価する多項式 f(x)。 |
| `xs` | `list[int]` | 評価点のリスト |

**戻り値** — list[int]: [f(xs[0]), f(xs[1]), ..., f(xs[n-1])] の値。

**注意点**

- 分割統治法と多項式剰余木を組み合わせたアルゴリズム
- n が大きい場合、n 回の個別評価よりも効率的
- 評価はすべて FormalPowerSeriesMod._mod を法として行います。

**時間計算量**

``n = len(poly)``、``m = len(xs)`` として ``O((n + m) log^2(n + m))``。

**空間計算量** — ``O(n + m log m)``

**使用例**

```python
from cplib.mathematics import FormalPowerSeriesMod, multipoint_evaluation

multipoint_evaluation(FormalPowerSeriesMod([1, 2]), [0, 1, 2])  # => [1, 3, 5]
```

## `polynomial_interpolation`

[ソース](../polynomial.py#L2200) · [Library Checker · polynomial_interpolation](../../../test/library_checker/polynomial_interpolation.test.py)

与えられた点を通る多項式を求めます。

```python
polynomial_interpolation(xs: list[int], ys: list[int]) -> FPS
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `xs` | `list[int]` | x 座標（相異なる必要があります）。 |
| `ys` | `list[int]` | ys[i] = f(xs[i]) を満たす y 座標。 |

**戻り値**

FormalPowerSeriesMod: f(xs[i]) = ys[i] を満たす次数 n 未満の一意な多項式 f。
- 結果の次数は len(xs) - 1 以下です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 長さが異なる、または現在の法の下で合同な座標が 2 つある場合。 |

**注意点**

- ラグランジュ補間を分割統治法で計算します。
- すべての x 座標は FormalPowerSeriesMod._mod を法として相異なる必要があります。
- すべての点を通る、最小次数の一意な多項式を返します。

**時間計算量** — ``O(n log^2 n)`` です。ここで、``n = len(xs)`` となります。

**空間計算量** — ``O(n log n)``

**使用例**

```python
from cplib.mathematics import polynomial_interpolation

polynomial_interpolation([0, 1, 2], [1, 2, 5]).coef  # => [1, 0, 1]
```

## `polynomial_shift_sampling`

[ソース](../polynomial.py#L2256) · [Library Checker · shift_of_sampling_points_of_polynomial](../../../test/library_checker/shift_of_sampling_points_of_polynomial.test.py)

与えたサンプルを使い、ずらした位置から連続する点で多項式を評価します。

与えられた多項式の値 f(0)、f(1)、...、f(n-1) から、値 f(c)、f(c+1)、...、f(c+m-1) を計算します。ここで、f は指定された点を補間する次数 < n の一意な多項式です。

```python
polynomial_shift_sampling(n: int, m: int, ys: list[int], c: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 既知のサンプル点の個数。0 <= n <= get_mod()。 |
| `m` | `int` | 値を求める評価点の個数（非負）。 |
| `ys` | `list[int]` | 既知の値 [f(0), f(1), ..., f(n-1)] |
| `c` | `int` | 評価開始位置。法の下で剰余を取ります。 |

**戻り値**

値 ``[f(c), f(c+1), ..., f(c+m-1)]`` を get_mod() を法として返します。空のサンプルは零多項式を定め、m 個のゼロを返します。m=0 なら [] です。サンプルは変更しません。

**時間計算量**

既知の値を直接参照できる場合や定数多項式の場合は O(m)。それ以外では t = min(m, mod) として、NTT なら O((n+t) log(n+t) + m + log mod)、直接乗算なら O(n(n+t) + m + log mod) です。

**空間計算量** — O(n + m)

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n または m が負、n が法を超える、または len(ys) != n の場合。 |

**注意点**

- 利用できる場合はネイティブまたは CRT 畳み込みを用いたラグランジュ補間を使います。直接乗算もフォールバックとして使います。
- c を _mod で剰余にすることで、大きな c を扱います。
- 評価点が既知の点と重なる場合の特別な処理。
- サンプル境界と法をまたぐ位置で分割し、再帰は使いません。
- 最大 1 周期分を評価し、法を超える長さの出力では繰り返します。
- サンプル範囲外の区間には一括逆元計算と畳み込みを使います。

**使用例**

```python
from cplib.mathematics import polynomial_shift_sampling

# f(x) = x^2, known values f(0)=0, f(1)=1, f(2)=4
# f(3)=9, f(4)=16, f(5)=25
polynomial_shift_sampling(3, 3, [0, 1, 4], 3)  # => [9, 16, 25]

# Direct lookup when c < n
# f(2)=5, f(3)=10
polynomial_shift_sampling(5, 2, [1, 2, 5, 10, 17], 2)  # => [5, 10]
```

## `sum_of_exponential_times_polynomial`

[ソース](../polynomial.py#L2372) · [Library Checker · sum_of_exponential_times_polynomial](../../../test/library_checker/sum_of_exponential_times_polynomial.test.py) · [Library Checker · sum_of_exponential_times_polynomial_limit](../../../test/library_checker/sum_of_exponential_times_polynomial_limit.test.py)

有限な指数多項式和、またはその母関数を計算します。

この関数は以下の値を計算します：

- ``n`` が整数なら ``sum_{i=0}^{n-1} r^i i^d``。
- ``n is None`` の場合は ``i^d`` の有理母関数を ``r`` で評価した値。有限体上で収束する無限和を意味するものではありません。

```python
sum_of_exponential_times_polynomial(r: int, d: int, n: int | None = None) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `r` | `int` | 等比因子の公比。 |
| `d` | `int` | 単項式 ``i^d`` の非負指数 d。``0**0`` は 1 とします。 |
| `n` | `int \| None` | 項数（0 以上）。母関数を求める場合は ``None``。 |

**戻り値** — int 型の値。求めた和を ``FormalPowerSeriesMod._mod`` で割った余りです。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | d または指定された n が負の場合、あるいは n が None で r が現在の法の下で 1 と合同の場合。 |

**注意点**

- d > 0 なら指数を ``e = 1 + (d - 1) % (mod - 1)`` に短縮できます。d = 0 なら e = 0 です。
- e + 1 個のサンプルから、多項式の値の和を求めます。e = mod - 1 の場合は、mod で割り切れない添字を表す指示関数と等比数列の和を使い、法そのものでの除算を避けます。

**時間計算量**

有限の n では O((e + 1) log(e + 2) + log(n + 1)) 回の法演算を行い、n が None なら最後の項を省きます。e = mod - 1 の場合は、有限 n なら O(log(n + 1))、n が None なら O(1)（指数の整数剰余処理を除く）。

**空間計算量** — e = mod - 1 なら O(1)、それ以外は O(e + 1)。

**使用例**

```python
from cplib.mathematics import sum_of_exponential_times_polynomial

sum_of_exponential_times_polynomial(r=2, d=1, n=4)  # 0 + 2 + 8 + 24  => 34
```

## `polynomial_shift`

[ソース](../polynomial.py#L2551) · [Library Checker · polynomial_taylor_shift](../../../test/library_checker/polynomial_taylor_shift.test.py)

テイラーシフト P(x+c) を計算します。

```python
polynomial_shift(poly: FPS, c: int) -> FPS
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `poly` | `FPS` | 入力多項式 P(x)。 |
| `c` | `int` | シフト量 |

**戻り値**

FormalPowerSeriesMod: x の冪で展開した多項式 P(x+c)。
- len(poly) 個の係数を含みます。空入力には空の級数を返します。
- 入力多項式は変更されません。

**注意点**

- P(x+c) = Σ P^(k)(c)/k! * x^k を計算します。
- 可能なら NTT 畳み込みと階乗を使います。格納長が法を超える場合は、除算なしのホーナー展開を使います。
- 計算はすべて FormalPowerSeriesMod._mod を法として行います。

**時間計算量**

NTT の対応長が十分で階乗が可逆なら O(n log n)、それ以外は O(n**2)。シフト量が法の倍数なら O(n)。

**空間計算量** — ``O(n)`` です。ここで ``n = len(poly)`` です。

**使用例**

```python
from cplib.mathematics import FormalPowerSeriesMod, polynomial_shift

polynomial_shift(FormalPowerSeriesMod([1, 2]), 3).coef  # => [7, 2]
```

## `polynomial_roots`

[ソース](../polynomial.py#L2613) · [Library Checker · polynomial_root_finding](../../../test/library_checker/polynomial_root_finding.test.py)

F_p 上の多項式の根をすべて求めます。

```python
polynomial_roots(poly: FPS) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `poly` | `FPS` | ``FormalPowerSeriesMod.get_mod()`` を法とする零でない多項式。 |

**戻り値**

[0, mod) の整数として昇順に並べた相異なる根。非零定数多項式には根がないため [] を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | poly が法の下で零多項式の場合（すべての体の元が根になります）。 |

**時間計算量**

多項式の次数を ``n``、次数 ``n`` の多項式の乗算コストを ``M(n)`` として、期待 ``O(M(n) log(mod) log(n))``。標数が 2 の場合は 0 と 1 で評価するため O(n)。

**空間計算量**

多項式の剰余と、ランダムに分割する際のスタックに ``O(n log(n))`` の領域を使います。

**使用例**

```python
from cplib.mathematics import FormalPowerSeriesMod, polynomial_roots

polynomial_roots(FormalPowerSeriesMod([6, -5, 1]))  # => [2, 3]
```
