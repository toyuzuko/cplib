<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.arithmetic

[English](arithmetic.md)

[パッケージガイド](../README.ja.md) · [ソース](../arithmetic.py)

[`GaussianInteger`](#gaussianinteger) · [`NimProduct64`](#nimproduct64) · [`two_square_sum`](#two_square_sum) · [`linear_indeterminate_equation`](#linear_indeterminate_equation) · [`linear_indeterminate_equation_min_abs_sum`](#linear_indeterminate_equation_min_abs_sum) · [`linear_indeterminate_equation_with_limits`](#linear_indeterminate_equation_with_limits) · [`linear_congruence`](#linear_congruence) · [`DivisibilityTable`](#divisibilitytable) · [`divisor_sum`](#divisor_sum) · [`multiple_sum`](#multiple_sum) · [`divisor_max`](#divisor_max) · [`multiple_max`](#multiple_max) · [`coprime_candidates`](#coprime_candidates) · [`GcdConvolution`](#gcdconvolution) · [`LcmConvolution`](#lcmconvolution) · [`QuadraticInteger`](#quadraticinteger) · [`PellEquation`](#pellequation) · [`PlaneConic`](#planeconic) · [`BinaryQuadraticForm`](#binaryquadraticform) · [`pythagorean_triples`](#pythagorean_triples) · [`DivisorLattice`](#divisorlattice) · [`EisensteinInteger`](#eisensteininteger) · [`NumericalSemigroup`](#numericalsemigroup) · [`reduced_forms`](#reduced_forms) · [`linear_lattice_sums`](#linear_lattice_sums) · [`ramanujan_sum`](#ramanujan_sum) · [`DirichletCharacter`](#dirichletcharacter)

## `GaussianInteger`

[メソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L27) · [Library Checker · gcd_of_gaussian_integers](../../../test/library_checker/gcd_of_gaussian_integers.test.py)

ガウス整数 ``real + imag * i``。

```python
GaussianInteger(real: int, imag: int = 0)
```

ガウス整数を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `real` | `int` | 整数の実部。 |
| `imag` | `int` | 整数の虚部。既定値は 0 です。 |

**構築時間** — O(1) 回の整数演算。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import GaussianInteger

(GaussianInteger(1, 2) * GaussianInteger(3, 1)).to_tuple()  # => (1, 7)
```

### `GaussianInteger` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`norm`](#gaussianintegernorm) | ``real^2 + imag^2`` を返します。 | O(1) |
| [`conjugate`](#gaussianintegerconjugate) | 複素数の共役を返します。 | O(1) |
| [`rotate_first_quadrant`](#gaussianintegerrotate_first_quadrant) | 両方の座標が非負になるまで単元を掛けます。 | O(1) |
| [`to_tuple`](#gaussianintegerto_tuple) | ``(real, imag)`` に変換します。 | O(1) |
| [`divmod`](#gaussianintegerdivmod) | ``a`` を ``b`` で割り、最も近いガウス整数を商として選びます。 | O(1) |
| [`gcd`](#gaussianintegergcd) | ``Z[i]`` で最大公約数を計算します。 | O(log(max(norm(a), norm(b)))) |
| [`__mul__`](#gaussianinteger__mul__) | 2 つのガウス整数を掛け合わせます。 | O(1) 回の整数演算。 |
| [`__pow__`](#gaussianinteger__pow__) | このガウス整数を非負整数の冪乗にします。 | O(log(n + 1)) の整数演算。 |

### `GaussianInteger.norm`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L61)

```python
norm() -> int
```

``real^2 + imag^2`` を返します。

**戻り値** — このガウス整数のノルム。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.conjugate`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L76)

```python
conjugate() -> 'GaussianInteger'
```

複素数の共役を返します。

**戻り値** — ``real - imag * i``.

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.rotate_first_quadrant`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L91)

```python
rotate_first_quadrant() -> 'GaussianInteger'
```

両方の座標が非負になるまで単元を掛けます。

**戻り値** — 第一象限にある同伴元。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.to_tuple`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L109)

```python
to_tuple() -> tuple[int, int]
```

``(real, imag)`` に変換します。

**戻り値** — 実部と虚部の組。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.divmod`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L171)

```python
GaussianInteger.divmod(
    a: 'GaussianInteger',
    b: 'GaussianInteger',
) -> tuple['GaussianInteger', 'GaussianInteger']
```

``a`` を ``b`` で割り、最も近いガウス整数を商として選びます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `'GaussianInteger'` | 被除数。 |
| `b` | `'GaussianInteger'` | 0 でない除数。 |

**戻り値** — ``a = b*q + r`` かつ ``norm(r) < norm(b)`` を満たす組 ``(q, r)``。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | b が 0 の場合。 |

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.gcd`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L199)

```python
GaussianInteger.gcd(a: 'GaussianInteger', b: 'GaussianInteger') -> 'GaussianInteger'
```

``Z[i]`` で最大公約数を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `'GaussianInteger'` | 最初のガウス整数。 |
| `b` | `'GaussianInteger'` | 第二のガウス整数。 |

**戻り値** — 単元倍の違いを除いた最大公約数。

**時間計算量** — O(log(max(norm(a), norm(b))))

**空間計算量** — O(1)

### `GaussianInteger.__mul__`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L124)

```python
__mul__(other: 'GaussianInteger') -> 'GaussianInteger'
```

2 つのガウス整数を掛け合わせます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'GaussianInteger'` | もう一方の因子。 |

**戻り値** — 積を含む新しいガウス整数。

**時間計算量** — O(1) 回の整数演算。

### `GaussianInteger.__pow__`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L138)

```python
__pow__(n: int) -> 'GaussianInteger'
```

このガウス整数を非負整数の冪乗にします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 非負の指数。指数 0 なら、0**0 を含めて 1 を返します。 |

**戻り値** — そのべき乗を含む新しいガウス整数。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**時間計算量** — O(log(n + 1)) の整数演算。

## `NimProduct64`

[メソッド](#nimproduct64-メソッド) · [ソース](../arithmetic.py#L222) · [Library Checker · nim_product_64](../../../test/library_checker/nim_product_64.test.py)

符号なし 64 ビット整数のニム積を計算します。

XOR に関する双線形性を利用し、8 ビットブロックの積を事前計算します。

```python
class NimProduct64
```

**空間計算量** — 値ごとに O(1)。初期化後はクラスで共有する固定サイズのテーブルが別途必要です。

**使用例**

```python
from cplib.mathematics import NimProduct64

NimProduct64.multiply(2, 3)  # => 1
```

### `NimProduct64` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`multiply`](#nimproduct64multiply) | ニム積 ``a ⊗ b`` を返します。 | 事前計算後：``O(64)`` |

### `NimProduct64.multiply`

[NimProduct64 のメソッド](#nimproduct64-メソッド) · [ソース](../arithmetic.py#L298)

```python
NimProduct64.multiply(a: int, b: int) -> int
```

ニム積 ``a ⊗ b`` を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の符号なし 64 ビット整数。 |
| `b` | `int` | 2 番目の符号なし 64 ビット整数。 |

**戻り値** — ``a`` と ``b`` のニム積。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | オペランドが [0, 2**64) の範囲外の場合。 |

**時間計算量** — 事前計算後：``O(64)``

**空間計算量** — 8 ビットブロックの積を格納するテーブルに ``O(2^22)``。

## `two_square_sum`

[ソース](../arithmetic.py#L330) · [Library Checker · two_square_sum](../../../test/library_checker/two_square_sum.test.py)

``n`` を 2 つの平方数の和として表す方法をすべて列挙します。

``x^2 + y^2 = n`` を満たす非負整数の組 ``(x, y)`` をすべて返します。``x != y`` かつ両方が 0 でなければ、``(x, y)`` と ``(y, x)`` の両方を含みます。

```python
two_square_sum(n: int) -> list[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 表現する整数。 |

**戻り値** — ``x^2 + y^2 = n`` を満たす組 ``(x, y)`` のリスト。

**時間計算量** — ``n`` の因数分解に加えて、出力サイズに応じた多項式演算が必要です。

**空間計算量** — O(R + omega(n)) です。ここで ``R`` は返されるペアの数を表します。

**使用例**

```python
from cplib.mathematics import two_square_sum

two_square_sum(5)  # => [(1, 2), (2, 1)]
```

## `linear_indeterminate_equation`

[ソース](../arithmetic.py#L405)

一次不定方程式 ax + by = c を解きます。

方程式 ax + by = c に整数解 (x, y) がある場合、その 1 つを求めます。

```python
linear_indeterminate_equation(a: int, b: int, c: int) -> 'tuple[bool, int, int]'
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | x の係数。 |
| `b` | `int` | y の係数。 |
| `c` | `int` | 定数項。 |

**戻り値** — 解が 1 つあれば (True, x, y)、なければ (False, 0, 0) を返します。

**注意点**

拡張ユークリッドの互除法を使います。gcd(a, b) が c を割り切るときに解が存在します。1 つの解を (x, y) とすると、任意の整数 t に対する x = x + (b/gcd(a,b))*t と y = y - (a/gcd(a,b))*t で、すべての解を表せます。

**時間計算量** — O(log(min(abs(a), abs(b)) + 1)) 回の整数演算。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import linear_indeterminate_equation

found, x, y = linear_indeterminate_equation(2, 3, 7)
found and 2*x + 3*y == 7  # => True
```

## `linear_indeterminate_equation_min_abs_sum`

[ソース](../arithmetic.py#L452) · [AOJ · NTL_1_E](../../../test/aoj/NTL_1_E.test.py)

``a * x + b * y = c`` を解き、``abs(x) + abs(y)`` を最小化します。

```python
linear_indeterminate_equation_min_abs_sum(a: int, b: int, c: int) -> 'tuple[bool, int, int]'
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | x の係数。 |
| `b` | `int` | y の係数。 |
| `c` | `int` | 定数項。 |

**戻り値**

最小解の場合は (True, x, y)、解が存在しない場合は (False, 0, 0) を返します。

``abs(x) + abs(y)`` が同じ最小値となる解の中では、可能なら ``x <= y`` の解を優先します。

**時間計算量** — O(log(min(abs(a), abs(b)) + 1)) 回の整数演算。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import linear_indeterminate_equation_min_abs_sum

linear_indeterminate_equation_min_abs_sum(2, 3, 7)  # => (True, 2, 1)
```

## `linear_indeterminate_equation_with_limits`

[ソース](../arithmetic.py#L535)

解に制約を設けて、一次不定方程式 ax + by = c を解きます。

方程式 `ax + by = c` の整数解のうち、`x_min <= x <= x_max` と `y_min <= y <= y_max` をともに満たす解 `(x, y)` があれば、その 1 つを求めます。

```python
linear_indeterminate_equation_with_limits(
    a: int,
    b: int,
    c: int,
    x_min: int,
    x_max: int,
    y_min: int,
    y_max: int,
) -> 'tuple[bool, int, int]'
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | x の係数。 |
| `b` | `int` | y の係数。 |
| `c` | `int` | 定数項。 |
| `x_min` | `int` | x の最小値。 |
| `x_max` | `int` | x の最大値。 |
| `y_min` | `int` | y の最小値。 |
| `y_max` | `int` | y の最大値。 |

**戻り値** — 解が 1 つあれば (True, x, y)、なければ (False, 0, 0) を返します。

**注意点**

拡張ユークリッドの互除法を使います。gcd(a, b) が c を割り切るときに解が存在します。1 つの解を (x, y) とすると、任意の整数 t に対する x = x + (b/gcd(a,b))*t と y = y - (a/gcd(a,b))*t で、すべての解を表せます。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``x_min <= x_max and y_min <= y_max`` が偽の場合。 |

**時間計算量** — O(log(min(abs(a), abs(b)) + 1)) 回の整数演算。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import linear_indeterminate_equation_with_limits

linear_indeterminate_equation_with_limits(2, 3, 7, 0, 5, 0, 5)  # => (True, 2, 1)
```

## `linear_congruence`

[ソース](../arithmetic.py#L605)

一次合同式 a * x ≡ b (mod m) を解きます。

合同式 a * x ≡ b (mod m) に整数解 x がある場合、その 1 つを求めます。

```python
linear_congruence(a: int, b: int, m: int) -> 'tuple[bool, int]'
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 係数。 |
| `b` | `int` | 余り。 |
| `m` | `int` | 法。 |

**戻り値**

最小の非負解の場合は (True, x)、解が存在しない場合は (False, 0) を返します。

**注意点**

拡張ユークリッドの互除法を使います。gcd(a, m) が b を割り切ることが解の存在の必要十分条件です。1 つの解を x_0 とすると、任意の整数 t に対する x = x_0 + (m/gcd(a,m))*t で、すべての解を表せます。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``m > 0`` が偽の場合。 |

**時間計算量** — O(log(min(abs(a), m) + 1)) 回の整数演算。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import linear_congruence

linear_congruence(4, 2, 6)  # => (True, 2)
```

## `DivisibilityTable`

[メソッド](#divisibilitytable-メソッド) · [ソース](../arithmetic.py#L647)

limit 以下の正整数の出現頻度を管理します。既定の上限は入力の最大値です。

ベクトルは 1 始まりで添字 0 は未使用です。値が同じでも添字が異なる場合は区別します。上限を超える最小公倍数は結果に含めません。

```python
DivisibilityTable(values: Sequence[int], limit: int | None = None)
```

**空間計算量** — 入力数を N、上限を M として O(N + M)。

**使用例**

```python
from cplib.mathematics import DivisibilityTable

t = DivisibilityTable([2, 3, 6])
t.gcd_pair_counts()  # => [0, 1, 1, 1, 0, 0, 0]
t.max_gcd_with(2)  # => [0, 1, 2, 3, 2, 1, 3]
```

### `DivisibilityTable` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`transform`](#divisibilitytabletransform) | 約数または倍数にわたる総和、その逆変換、最大値のいずれかを求めます。 | O(N log log(N + 3)). |
| [`max_gcd_with`](#divisibilitytablemax_gcd_with) | 入力に現れる各 x に対し、x を含む k 個を選んだときの最大公約数の最大値を求めます。 | O(M log log(M + 3)). |
| [`gcd_pair_counts`](#divisibilitytablegcd_pair_counts) | 添字の組 i < j を最大公約数ごとに数えます。 | O(M log log(M + 3)). |
| [`gcd_subset_counts`](#divisibilitytablegcd_subset_counts) | 空でない添字の部分集合を最大公約数ごとに数えます。サイズを k に限定できます。 | O(M log log(M + 3)) に加え、二項係数または累乗を M 回計算します。 |
| [`lcm_subset_counts`](#divisibilitytablelcm_subset_counts) | 空でない添字の部分集合を limit 以下の最小公倍数ごとに数えます。サイズを k に限定できます。 | O(M log log(M + 3)) に加え、二項係数または累乗を M 回計算します。 |

### `DivisibilityTable.transform`

[DivisibilityTable のメソッド](#divisibilitytable-メソッド) · [ソース](../arithmetic.py#L676)

```python
DivisibilityTable.transform(
    values: Sequence[int],
    multiples: bool,
    inverse: bool = False,
    maximum: bool = False,
    mod: int | None = None,
) -> list[int]
```

約数または倍数にわたる総和、その逆変換、最大値のいずれかを求めます。

**時間計算量** — O(N log log(N + 3)).

### `DivisibilityTable.max_gcd_with`

[DivisibilityTable のメソッド](#divisibilitytable-メソッド) · [ソース](../arithmetic.py#L704)

```python
max_gcd_with(k: int) -> list[int]
```

入力に現れる各 x に対し、x を含む k 個を選んだときの最大公約数の最大値を求めます。

各添字 x には、入力の少なくとも k 個を割り切る x の約数の最大値が入ります。

**時間計算量** — O(M log log(M + 3)).

### `DivisibilityTable.gcd_pair_counts`

[DivisibilityTable のメソッド](#divisibilitytable-メソッド) · [ソース](../arithmetic.py#L717)

```python
gcd_pair_counts(*, mod: int | None = None) -> list[int]
```

添字の組 i < j を最大公約数ごとに数えます。

**時間計算量** — O(M log log(M + 3)).

### `DivisibilityTable.gcd_subset_counts`

[DivisibilityTable のメソッド](#divisibilitytable-メソッド) · [ソース](../arithmetic.py#L737)

```python
gcd_subset_counts(k: int | None = None, *, mod: int | None = None) -> list[int]
```

空でない添字の部分集合を最大公約数ごとに数えます。サイズを k に限定できます。

**時間計算量** — O(M log log(M + 3)) に加え、二項係数または累乗を M 回計算します。

### `DivisibilityTable.lcm_subset_counts`

[DivisibilityTable のメソッド](#divisibilitytable-メソッド) · [ソース](../arithmetic.py#L745)

```python
lcm_subset_counts(k: int | None = None, *, mod: int | None = None) -> list[int]
```

空でない添字の部分集合を limit 以下の最小公倍数ごとに数えます。サイズを k に限定できます。

**時間計算量** — O(M log log(M + 3)) に加え、二項係数または累乗を M 回計算します。

## `divisor_sum`

[ソース](../arithmetic.py#L754)

各正の添字の約数にわたって成分を合計します。添字 0 の成分は保持します。

```python
divisor_sum(values: Sequence[int], *, mod: int | None = None) -> list[int]
```

**時間計算量** — O(N log log(N + 3)).

## `multiple_sum`

[ソース](../arithmetic.py#L763)

各正の添字の倍数にわたって成分を合計します。添字 0 の成分は保持します。

```python
multiple_sum(values: Sequence[int], *, mod: int | None = None) -> list[int]
```

**時間計算量** — O(N log log(N + 3)).

## `divisor_max`

[ソース](../arithmetic.py#L772)

各正の添字の約数に対応する成分の最大値を求めます。添字 0 の成分は保持します。

```python
divisor_max(values: Sequence[int]) -> list[int]
```

**時間計算量** — O(N log log(N + 3)).

## `multiple_max`

[ソース](../arithmetic.py#L781)

各正の添字の倍数に対応する成分の最大値を求めます。添字 0 の成分は保持します。

```python
multiple_max(values: Sequence[int]) -> list[int]
```

**時間計算量** — O(N log log(N + 3)).

## `coprime_candidates`

[ソース](../arithmetic.py#L790)

すべての入力値と互いに素な limit 以下の正整数を列挙します。

```python
coprime_candidates(values: Sequence[int], limit: int) -> list[int]
```

**時間計算量** — 素因数分解に加えて O(limit log log(limit + 3))。

## `GcdConvolution`

[メソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L809)

最大公約数（GCD）畳み込みを計算するクラス。

メビウス反転を使って GCD 畳み込みを計算します。既定の法は、競技プログラミングでよく使われる素数 998244353 です。

2 つの数列 a と b の最大公約数畳み込みは c[k] = Σ{gcd(i,j)=k} a[i] * b[j] で定義されます。和は最大公約数が k のすべての組 (i,j) にわたります。

```python
class GcdConvolution
```

**メソッド**

`zeta` は数列のゼータ変換、`mobius` はメビウス変換、`convolution` は 2 つの数列の GCD 畳み込みを計算します。

**使用例**

```python
from cplib.mathematics import GcdConvolution

a = [0, 1, 1]  # 1-indexed array
b = [0, 1, 1]
# c[1] = 3 because there are 3 pairs with gcd=1:
#   - gcd(1,1) = 1
#   - gcd(1,2) = 1
#   - gcd(2,1) = 1
# c[2] = 1 because there is 1 pair with gcd=2:
#   - gcd(2,2) = 2
GcdConvolution.convolution(a, b)  # => [0, 3, 1]
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 畳み込みの入力列の長さが異なる場合。 |

**空間計算量**

- ``O(N)``

**計算量の記号**

``N`` は、1 から始まる添字表記で未使用の添字 ``0`` を含む入力列の長さです。

### `GcdConvolution` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#gcdconvolutionset_mod) | この畳み込みクラスで使う法を設定します。 | O(1) |
| [`get_mod`](#gcdconvolutionget_mod) | 現在の法を返します。 | O(1) |
| [`zeta`](#gcdconvolutionzeta) | 数列のゼータ変換を計算します。 | O(N log log N) |
| [`mobius`](#gcdconvolutionmobius) | 数列のメビウス変換（ゼータ変換の逆変換）を計算します。 | O(N log log N) |
| [`convolution`](#gcdconvolutionconvolution) | 2 つの数列の最大公約数畳み込みを計算します。 | O(N log log N) |

### `GcdConvolution.set_mod`

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L850)

```python
GcdConvolution.set_mod(mod: int) -> None
```

この畳み込みクラスで使う法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 演算に使う法。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正でない場合、現在の法は変更されません。 |

**時間計算量** — O(1)

### `GcdConvolution.get_mod`

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L871)

```python
GcdConvolution.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在の正の法。

**時間計算量** — O(1)

### `GcdConvolution.zeta`

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L884)

```python
GcdConvolution.zeta(arr: list[int]) -> list[int]
```

数列のゼータ変換を計算します。

ゼータ変換では、zeta(f)[n] = Σ{n|m} f[m] により、入力列の範囲にある n の倍数 m について f[m] を合計します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | 入力数列（添字は 1 始まり）。0 番目は未使用ですが、現在の法で剰余を取って出力に渡します。入力は変更しません。 |

**戻り値** — 入力列のゼータ変換。

**時間計算量** — O(N log log N)

**空間計算量** — O(N)

### `GcdConvolution.mobius`

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L908)

```python
GcdConvolution.mobius(arr: list[int]) -> list[int]
```

数列のメビウス変換（ゼータ変換の逆変換）を計算します。

この変換では、メビウス反転公式を用いてゼータ変換を反転させます：f[n] = Σ{n|m} μ(m/n) * g[m]。ここで、g は f のゼータ変換、μはメビウス関数を表します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | 入力数列（添字は 1 始まり）。0 番目は未使用ですが、現在の法で剰余を取って出力に渡します。入力は変更しません。 |

**戻り値** — 入力列のメビウス変換。

**時間計算量** — O(N log log N)

**空間計算量** — O(N)

### `GcdConvolution.convolution`

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L932)

```python
GcdConvolution.convolution(a: list[int], b: list[int]) -> list[int]
```

2 つの数列の最大公約数畳み込みを計算します。

2 つの数列 a と b から c[k] = Σ{gcd(i,j)=k} a[i] * b[j] で数列 c を求めます。和は最大公約数が k のすべての組 (i,j) にわたります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 1 始まりの添字を使う 1 つ目の数列。 |
| `b` | `list[int]` | 1 始まりの添字を使う 2 つ目の数列。 |

**戻り値** — 入力列の最大公約数畳み込み。

**使用例**

```python
from cplib.mathematics import GcdConvolution

a = [0, 1, 1]  # 1-indexed array
b = [0, 1, 1]
# Result explanation:
# c[1] = 3: from pairs (1,1), (1,2), (2,1) where gcd=1
# c[2] = 1: from pair (2,2) where gcd=2
GcdConvolution.convolution(a, b)  # => [0, 3, 1]
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``len(a) == len(b)`` が偽の場合。 |

**時間計算量** — O(N log log N)

**空間計算量** — O(N)

## `LcmConvolution`

[メソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L975)

最小公倍数（LCM）畳み込みを計算するクラス。

メビウス反転を使って LCM 畳み込みを計算します。既定の法は、競技プログラミングでよく使われる素数 998244353 です。

2 つの数列 a と b の最小公倍数（LCM）畳み込みは次のように定義されます：c[k] = Σ{lcm(i,j)=k} a[i] * b[j]。和は最小公倍数が k となるすべての組 (i, j) にわたります。

```python
class LcmConvolution
```

**メソッド**

`zeta` は数列のゼータ変換、`mobius` はメビウス変換、`convolution` は 2 つの数列の LCM 畳み込みを計算します。

**使用例**

```python
from cplib.mathematics import LcmConvolution

a = [0, 1, 1]  # 1-indexed array
b = [0, 1, 1]
# c[1] = 1 because there is 1 pair with lcm=1:
#   - lcm(1,1) = 1
# c[2] = 3 because there are 3 pairs with lcm=2:
#   - lcm(1,2) = 2
#   - lcm(2,1) = 2
#   - lcm(2,2) = 2
LcmConvolution.convolution(a, b)  # => [0, 1, 3]
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 畳み込みの入力列の長さが異なる場合。 |

**空間計算量**

- ``O(N)``

**計算量の記号**

``N`` は、1 から始まる添字表記で未使用の添字 ``0`` を含む入力列の長さです。

### `LcmConvolution` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#lcmconvolutionset_mod) | この畳み込みクラスで使う法を設定します。 | O(1) |
| [`get_mod`](#lcmconvolutionget_mod) | 現在の法を返します。 | O(1) |
| [`zeta`](#lcmconvolutionzeta) | 数列のゼータ変換を計算します。 | O(N log log N) |
| [`mobius`](#lcmconvolutionmobius) | 数列のメビウス変換（ゼータ変換の逆変換）を計算します。 | O(N log log N) |
| [`convolution`](#lcmconvolutionconvolution) | 2 つの数列の最小公倍数畳み込みを計算します。 | O(N log log N) |

### `LcmConvolution.set_mod`

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L1016)

```python
LcmConvolution.set_mod(mod: int) -> None
```

この畳み込みクラスで使う法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 演算に使う法。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正でない場合、現在の法は変更されません。 |

**時間計算量** — O(1)

### `LcmConvolution.get_mod`

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L1037)

```python
LcmConvolution.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在の正の法。

**時間計算量** — O(1)

### `LcmConvolution.zeta`

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L1050)

```python
LcmConvolution.zeta(arr: list[int]) -> list[int]
```

数列のゼータ変換を計算します。

ゼータ変換では、zeta(f)[n] = Σ{d|n} f[d] により、n の正の約数 d について f[d] を合計します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | 入力数列（添字は 1 始まり）。0 番目は未使用ですが、現在の法で剰余を取って出力に渡します。入力は変更しません。 |

**戻り値** — 入力列のゼータ変換。

**時間計算量** — O(N log log N)

**空間計算量** — O(N)

### `LcmConvolution.mobius`

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L1074)

```python
LcmConvolution.mobius(arr: list[int]) -> list[int]
```

数列のメビウス変換（ゼータ変換の逆変換）を計算します。

f のゼータ変換を g、メビウス関数を μ とすると、メビウス反転公式 f[n] = Σ{d|n} μ(n/d) * g[d] で元の数列を復元できます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | 入力数列（添字は 1 始まり）。0 番目は未使用ですが、現在の法で剰余を取って出力に渡します。入力は変更しません。 |

**戻り値** — 入力列のメビウス変換。

**時間計算量** — O(N log log N)

**空間計算量** — O(N)

### `LcmConvolution.convolution`

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L1098)

```python
LcmConvolution.convolution(a: list[int], b: list[int]) -> list[int]
```

2 つの数列の最小公倍数畳み込みを計算します。

2 つの列 a と b に対して、以下の条件を満たす列 c を計算します：c[k] = Σ{lcm(i,j)=k} a[i] * b[j] この和は、LCM が k となるすべてのペア (i,j) について総和されます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 1 始まりの添字を使う 1 つ目の数列。 |
| `b` | `list[int]` | 1 始まりの添字を使う 2 つ目の数列。 |

**戻り値** — 入力列の最小公倍数畳み込み。

**使用例**

```python
from cplib.mathematics import LcmConvolution

a = [0, 1, 1]  # 1-indexed array
b = [0, 1, 1]
# Result explanation:
# c[1] = 1: from pair (1,1) where lcm=1
# c[2] = 3: from pairs (1,2), (2,1), (2,2) where lcm=2
LcmConvolution.convolution(a, b)  # => [0, 1, 3]
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``len(a) == len(b)`` が偽の場合。 |

**時間計算量** — O(N log log N)

**空間計算量** — O(N)

## `QuadraticInteger`

[メソッド](#quadraticinteger-メソッド) · [ソース](../arithmetic.py#L1142)

環 Z[√D] の元 a + b√D を表します。負の D にも対応します。

```python
QuadraticInteger(a: int, b: int, D: int)
```

**空間計算量** — 整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import QuadraticInteger

u = QuadraticInteger(3, 2, D=2)
(u**2).to_tuple(), u.norm()  # => ((17, 12), 1)
```

### `QuadraticInteger` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`to_tuple`](#quadraticintegerto_tuple) | 2 つの係数を返します。 | O(1). |
| [`norm`](#quadraticintegernorm) | a² - D b² を返します。 | O(1). |
| [`conjugate`](#quadraticintegerconjugate) | 平方根に掛かる係数の符号を反転します。 | O(1). |
| [`__add__`](#quadraticinteger__add__) | 2 つの値を加算します。 | O(1) 回の整数演算。 |
| [`__sub__`](#quadraticinteger__sub__) | 2 つの値を減算します。 | O(1) 回の整数演算。 |
| [`__mul__`](#quadraticinteger__mul__) | 2 つの値を乗算します。 | O(1) 回の整数演算。 |
| [`__pow__`](#quadraticinteger__pow__) | 非負整数乗を求めます。mod を指定すると両係数を mod で割った余りを使います。 | 整数演算 O(log(abs(n) + 2)) 回。 |

### `QuadraticInteger.to_tuple`

[QuadraticInteger のメソッド](#quadraticinteger-メソッド) · [ソース](../arithmetic.py#L1168)

```python
to_tuple() -> tuple[int, int]
```

2 つの係数を返します。

**時間計算量** — O(1).

### `QuadraticInteger.norm`

[QuadraticInteger のメソッド](#quadraticinteger-メソッド) · [ソース](../arithmetic.py#L1176)

```python
norm() -> int
```

a² - D b² を返します。

**時間計算量** — O(1).

### `QuadraticInteger.conjugate`

[QuadraticInteger のメソッド](#quadraticinteger-メソッド) · [ソース](../arithmetic.py#L1184)

```python
conjugate() -> QuadraticInteger
```

平方根に掛かる係数の符号を反転します。

**時間計算量** — O(1).

### `QuadraticInteger.__add__`

[QuadraticInteger のメソッド](#quadraticinteger-メソッド) · [ソース](../arithmetic.py#L1196)

```python
__add__(other: QuadraticInteger) -> QuadraticInteger
```

2 つの値を加算します。

**時間計算量** — O(1) 回の整数演算。

### `QuadraticInteger.__sub__`

[QuadraticInteger のメソッド](#quadraticinteger-メソッド) · [ソース](../arithmetic.py#L1205)

```python
__sub__(other: QuadraticInteger) -> QuadraticInteger
```

2 つの値を減算します。

**時間計算量** — O(1) 回の整数演算。

### `QuadraticInteger.__mul__`

[QuadraticInteger のメソッド](#quadraticinteger-メソッド) · [ソース](../arithmetic.py#L1214)

```python
__mul__(other: QuadraticInteger) -> QuadraticInteger
```

2 つの値を乗算します。

**時間計算量** — O(1) 回の整数演算。

### `QuadraticInteger.__pow__`

[QuadraticInteger のメソッド](#quadraticinteger-メソッド) · [ソース](../arithmetic.py#L1224)

```python
__pow__(n: int, mod: int | None = None) -> QuadraticInteger
```

非負整数乗を求めます。mod を指定すると両係数を mod で割った余りを使います。

**時間計算量** — 整数演算 O(log(abs(n) + 2)) 回。

## `PellEquation`

[メソッド](#pellequation-メソッド) · [ソース](../arithmetic.py#L1249)

平方数でない正整数 D に対する x² - D y² = ±1 の正の解を扱います。

√D の連分数の周期から両方の最小解を求めます。整数演算の回数には、巨大な数の保持や乗算に伴う桁数の影響を含めません。

```python
PellEquation(D: int)
```

**時間計算量** — 周期の長さを L として O(L)。

**空間計算量** — 整数 O(L) 個。

**使用例**

```python
from cplib.mathematics import PellEquation

p = PellEquation(2)
p.fundamental_solution(), p.negative_solution(), p.nth_solution(3)  # => ((3, 2), (1, 1), (99, 70))
p.nth_solution(3, mod=11)  # => (0, 4)
```

### `PellEquation` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`continued_fraction`](#pellequationcontinued_fraction) | √D の整数部分と循環節のコピーを返します。 | O(L). |
| [`fundamental_solution`](#pellequationfundamental_solution) | ノルム 1 の最小の正の解を返します。 | O(1). |
| [`negative_solution`](#pellequationnegative_solution) | ノルム -1 の最小の正の解を返します。存在しない場合は None を返します。 | O(1). |
| [`nth_solution`](#pellequationnth_solution) | ノルム 1 の n 番目の正の解を返します。mod を指定すると各成分の剰余を返します。 | 整数演算 O(log(n + 2)) 回。 |
| [`solutions`](#pellequationsolutions) | ノルム 1 または -1 の正の解を x の昇順に返します。 | 1 解につき整数演算 O(1) 回。 |
| [`solutions_below`](#pellequationsolutions_below) | x² - D y² = norm の正の解のうち、x が limit 未満のものを順に返します。 | ±1 では 1 解につき O(1)、それ以外では O(1 + sqrt(max(0, limit² - norm) / D))。 |

### `PellEquation.continued_fraction`

[PellEquation のメソッド](#pellequation-メソッド) · [ソース](../arithmetic.py#L1284)

```python
continued_fraction() -> tuple[int, list[int]]
```

√D の整数部分と循環節のコピーを返します。

**時間計算量** — O(L).

### `PellEquation.fundamental_solution`

[PellEquation のメソッド](#pellequation-メソッド) · [ソース](../arithmetic.py#L1292)

```python
fundamental_solution() -> tuple[int, int]
```

ノルム 1 の最小の正の解を返します。

**時間計算量** — O(1).

### `PellEquation.negative_solution`

[PellEquation のメソッド](#pellequation-メソッド) · [ソース](../arithmetic.py#L1300)

```python
negative_solution() -> tuple[int, int] | None
```

ノルム -1 の最小の正の解を返します。存在しない場合は None を返します。

**時間計算量** — O(1).

### `PellEquation.nth_solution`

[PellEquation のメソッド](#pellequation-メソッド) · [ソース](../arithmetic.py#L1308)

```python
nth_solution(n: int, *, mod: int | None = None) -> tuple[int, int]
```

ノルム 1 の n 番目の正の解を返します。mod を指定すると各成分の剰余を返します。

添字 0 は単位元 (1, 0) に対応します。

**時間計算量** — 整数演算 O(log(n + 2)) 回。

### `PellEquation.solutions`

[PellEquation のメソッド](#pellequation-メソッド) · [ソース](../arithmetic.py#L1318)

```python
solutions(*, negative: bool = False) -> Iterator[tuple[int, int]]
```

ノルム 1 または -1 の正の解を x の昇順に返します。

**時間計算量** — 1 解につき整数演算 O(1) 回。

### `PellEquation.solutions_below`

[PellEquation のメソッド](#pellequation-メソッド) · [ソース](../arithmetic.py#L1331)

```python
solutions_below(limit: int, *, norm: int = 1) -> Iterator[tuple[int, int]]
```

x² - D y² = norm の正の解のうち、x が limit 未満のものを順に返します。

一般のノルムでは y の有限範囲を探索します。±1 では解だけをたどります。

**時間計算量** — ±1 では 1 解につき O(1)、それ以外では O(1 + sqrt(max(0, limit² - norm) / D))。

## `PlaneConic`

[メソッド](#planeconic-メソッド) · [ソース](../arithmetic.py#L1357)

整数係数の二次曲線 ax² + bxy + cy² + dx + ey + f = 0 を表します。

有理点は共通因子を取り除いた整数の組 (X,Y,Z) で表します。アフィン座標は (X/Z,Y/Z) で、Z = 0 は無限遠点を表します。

```python
PlaneConic(a: int, b: int, c: int, d: int = 0, e: int = 0, f: int = 0)
```

**空間計算量** — 整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import PlaneConic

circle = PlaneConic(1, 0, 1, f=-1)
circle.parametrize((-1, 0), 2, 1)  # => (3, 4, 5)
```

### `PlaneConic` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`evaluate`](#planeconicevaluate) | 斉次二次式の (x,y,z) における値を求めます。 | O(1). |
| [`point`](#planeconicpoint) | 点が曲線上にあるかを確認し、可能なら Z が正になるように正規化します。 | 最大公約数の計算を含む整数演算 O(1) 回。 |
| [`parametrize`](#planeconicparametrize) | base を通る直線と二次曲線のもう 1 つの交点を返します。 | 最大公約数の計算を含む整数演算 O(1) 回。 |
| [`integer_points`](#planeconicinteger_points) | lo <= x <= hi を満たす整数点を (x,y) の辞書順に返します。 | x ごとに isqrt を含む整数演算 O(1) 回に加え、出力に比例する時間がかかります。 |
| [`integer_slices`](#planeconicinteger_slices) | F <= 0 または F < 0 を満たす y の空でない閉区間を (x, low_y, high_y) で順に返します。 | isqrt を含む整数演算 O(1 + 横幅) 回。 |
| [`count_integer_points_inside`](#planeconiccount_integer_points_inside) | integer_slices の点の個数を求めます。既定では境界を含めます。 | isqrt を含む整数演算 O(1 + 横幅) 回。 |
| [`rational_points`](#planeconicrational_points) | 各座標の絶対値が bound 以下で、共通因子を取り除いた整数の組を順に返します。 | gcd と isqrt を含む整数演算 O(bound²) 回。 |

### `PlaneConic.evaluate`

[PlaneConic のメソッド](#planeconic-メソッド) · [ソース](../arithmetic.py#L1378)

```python
evaluate(x: int, y: int, z: int = 1) -> int
```

斉次二次式の (x,y,z) における値を求めます。

**時間計算量** — O(1).

### `PlaneConic.point`

[PlaneConic のメソッド](#planeconic-メソッド) · [ソース](../arithmetic.py#L1387)

```python
point(x: int, y: int, z: int = 1) -> tuple[int, int, int]
```

点が曲線上にあるかを確認し、可能なら Z が正になるように正規化します。

**時間計算量** — 最大公約数の計算を含む整数演算 O(1) 回。

### `PlaneConic.parametrize`

[PlaneConic のメソッド](#planeconic-メソッド) · [ソース](../arithmetic.py#L1399)

```python
parametrize(
    base: tuple[int, int] | tuple[int, int, int],
    u: int,
    v: int,
) -> tuple[int, int, int]
```

base を通る直線と二次曲線のもう 1 つの交点を返します。

base が有限点なら方向 (u,v,0) を使います。無限遠点の場合は base の最初の非零成分の位置に 0 を置き、残りの位置に u, v を順に置いた方向を使います。接線では base を返します。直線全体が曲線に含まれる場合や方向が零の場合は ValueError を送出します。

**時間計算量** — 最大公約数の計算を含む整数演算 O(1) 回。

### `PlaneConic.integer_points`

[PlaneConic のメソッド](#planeconic-メソッド) · [ソース](../arithmetic.py#L1441)

```python
integer_points(lo: int, hi: int, *, y_bound: int | None = None) -> Iterator[tuple[int, int]]
```

lo <= x <= hi を満たす整数点を (x,y) の辞書順に返します。

垂直な直線成分がある場合は、y_bound で abs(y) を制限しない限り ValueError を送出します。

**時間計算量** — x ごとに isqrt を含む整数演算 O(1) 回に加え、出力に比例する時間がかかります。

### `PlaneConic.integer_slices`

[PlaneConic のメソッド](#planeconic-メソッド) · [ソース](../arithmetic.py#L1456)

```python
integer_slices(
    *,
    strict: bool = False,
    x_min: int | None = None,
    x_max: int | None = None,
    y_min: int | None = None,
    y_max: int | None = None,
) -> Iterator[tuple[int, int, int]]
```

F <= 0 または F < 0 を満たす y の空でない閉区間を (x, low_y, high_y) で順に返します。

二次部分は正定値とします。任意指定の座標範囲は両端を含みます。整数格子上で F < 0 は F <= -1 として扱います。

**時間計算量** — isqrt を含む整数演算 O(1 + 横幅) 回。

### `PlaneConic.count_integer_points_inside`

[PlaneConic のメソッド](#planeconic-メソッド) · [ソース](../arithmetic.py#L1492)

```python
count_integer_points_inside(
    *,
    strict: bool = False,
    x_min: int | None = None,
    x_max: int | None = None,
    y_min: int | None = None,
    y_max: int | None = None,
) -> int
```

integer_slices の点の個数を求めます。既定では境界を含めます。

**時間計算量** — isqrt を含む整数演算 O(1 + 横幅) 回。

**使用例**

```python
from cplib.mathematics import PlaneConic

disk = PlaneConic(1, 0, 1, f=-25)
disk.count_integer_points_inside(), disk.count_integer_points_inside(strict=True)  # => (81, 69)
```

### `PlaneConic.rational_points`

[PlaneConic のメソッド](#planeconic-メソッド) · [ソース](../arithmetic.py#L1508)

```python
rational_points(bound: int, *, include_infinity: bool = True) -> Iterator[tuple[int, int, int]]
```

各座標の絶対値が bound 以下で、共通因子を取り除いた整数の組を順に返します。

**時間計算量** — gcd と isqrt を含む整数演算 O(bound²) 回。

## `BinaryQuadraticForm`

[メソッド](#binaryquadraticform-メソッド) · [ソース](../arithmetic.py#L1526)

判別式 b² - 4ac の整数係数二元二次形式 ax² + bxy + cy² を表します。

表現は符号と順序を区別して数えます。判別式が負なら全表現を列挙できます。判別式が正のときは、判別式が平方数かつ n が非零の場合、または判別式が平方数でなく n が 0 の場合に上限なしで列挙できます。それ以外の場合は座標の上限を指定します。

```python
BinaryQuadraticForm(a: int, b: int, c: int)
```

**空間計算量** — 列挙開始前に整数 O(1) 個。

**使用例**

```python
from cplib.mathematics import BinaryQuadraticForm

q = BinaryQuadraticForm(1, 1, 1)
q.evaluate(2, 3), q.discriminant, q.representation_count(19)  # => (19, -3, 12)
```

### `BinaryQuadraticForm` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`evaluate`](#binaryquadraticformevaluate) | 整数座標における二次形式の値を求めます。 | O(1). |
| [`count_below`](#binaryquadraticformcount_below) | 正定値二次形式の値が n 以下または n 未満となる整数の組を数えます。 | isqrt を含む整数演算 O(1 + 横幅) 回。 |
| [`reduced`](#binaryquadraticformreduced) | 正定値二次形式のガウス簡約形を返します。 | 整数演算 O(log(2 + a + c)) 回。 |
| [`representations`](#binaryquadraticformrepresentations) | すべての表現を順に返します。上限を指定すると両座標の絶対値を制限します。 | 上限指定時は O(bound)、定値形式では O(1 + sqrt(abs(4cn / discriminant)))、一次式の積に分解できる場合は約数列挙の計算量です。 |
| [`representation_count`](#binaryquadraticformrepresentation_count) | representations と同じ条件で表現の個数を数えます。 | representations と同じです。 |
| [`is_representable`](#binaryquadraticformis_representable) | 表現の存在を判定します。最初の 1 つが見つかると終了します。 | 最悪計算量は representations と同じです。 |

### `BinaryQuadraticForm.evaluate`

[BinaryQuadraticForm のメソッド](#binaryquadraticform-メソッド) · [ソース](../arithmetic.py#L1549)

```python
evaluate(x: int, y: int) -> int
```

整数座標における二次形式の値を求めます。

**時間計算量** — O(1).

### `BinaryQuadraticForm.count_below`

[BinaryQuadraticForm のメソッド](#binaryquadraticform-メソッド) · [ソース](../arithmetic.py#L1558)

```python
count_below(n: int, *, strict: bool = False) -> int
```

正定値二次形式の値が n 以下または n 未満となる整数の組を数えます。

**時間計算量** — isqrt を含む整数演算 O(1 + 横幅) 回。

### `BinaryQuadraticForm.reduced`

[BinaryQuadraticForm のメソッド](#binaryquadraticform-メソッド) · [ソース](../arithmetic.py#L1566)

```python
reduced() -> BinaryQuadraticForm
```

正定値二次形式のガウス簡約形を返します。

**時間計算量** — 整数演算 O(log(2 + a + c)) 回。

### `BinaryQuadraticForm.representations`

[BinaryQuadraticForm のメソッド](#binaryquadraticform-メソッド) · [ソース](../arithmetic.py#L1583)

```python
representations(n: int, *, bound: int | None = None) -> Iterator[tuple[int, int]]
```

すべての表現を順に返します。上限を指定すると両座標の絶対値を制限します。

**時間計算量**

上限指定時は O(bound)、定値形式では O(1 + sqrt(abs(4cn / discriminant)))、一次式の積に分解できる場合は約数列挙の計算量です。

### `BinaryQuadraticForm.representation_count`

[BinaryQuadraticForm のメソッド](#binaryquadraticform-メソッド) · [ソース](../arithmetic.py#L1624)

```python
representation_count(n: int, *, bound: int | None = None) -> int
```

representations と同じ条件で表現の個数を数えます。

**時間計算量** — representations と同じです。

### `BinaryQuadraticForm.is_representable`

[BinaryQuadraticForm のメソッド](#binaryquadraticform-メソッド) · [ソース](../arithmetic.py#L1632)

```python
is_representable(n: int, *, bound: int | None = None) -> bool
```

表現の存在を判定します。最初の 1 つが見つかると終了します。

**時間計算量** — 最悪計算量は representations と同じです。

## `pythagorean_triples`

[ソース](../arithmetic.py#L1641)

a < b < c <= limit を満たす正のピタゴラス数を順に返します。倍数も含められます。

```python
pythagorean_triples(limit: int, *, primitive: bool = True) -> Iterator[tuple[int, int, int]]
```

**時間計算量** — gcd を含む整数演算 O(limit + 出力数) 回。

**使用例**

```python
from cplib.mathematics import pythagorean_triples

sorted(pythagorean_triples(15, primitive=False))  # => [(3, 4, 5), (5, 12, 13), (6, 8, 10), (9, 12, 15)]
```

## `DivisorLattice`

[メソッド](#divisorlattice-メソッド) · [ソース](../arithmetic.py#L1663)

指定した整数の正の約数上でゼータ変換とメビウス変換を行います。

すべてのベクトルの要素は約数の昇順に対応します。ゼータ変換は既定で約数にわたる和を求めます。n を割り切る倍数にわたる和には multiples=True を使います。正の法を指定しない限り、すべて整数で厳密に計算します。

```python
DivisorLattice(n: int)
```

**空間計算量** — 約数の個数を t として O(t)。

**使用例**

```python
from cplib.mathematics import DivisorLattice

lattice = DivisorLattice(12)
lattice.divisors()  # => [1, 2, 3, 4, 6, 12]
lattice.zeta([1]*6)  # => [1, 2, 2, 3, 4, 6]
```

### `DivisorLattice` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`divisors`](#divisorlatticedivisors) | 昇順に並べた正の約数のリストのコピーを返します。 | O(t). |
| [`index`](#divisorlatticeindex) | 約数の位置を 0 始まりで返します。約数でない場合は KeyError を送出します。 | 期待 O(1)。 |
| [`zeta`](#divisorlatticezeta) | 約数束上で各要素の約数または倍数に対応する成分の和を求めます。 | 異なる素因数の個数を ω(n) として O(t (1 + ω(n)))。 |
| [`mobius`](#divisorlatticemobius) | 対応するゼータ変換の逆変換を行います。 | 異なる素因数の個数を ω(n) として O(t (1 + ω(n)))。 |
| [`gcd_convolution`](#divisorlatticegcd_convolution) | 要素の積を、対応する約数の最大公約数ごとに合計します。 | 異なる素因数の個数を ω(n) として O(t (1 + ω(n)))。 |
| [`lcm_convolution`](#divisorlatticelcm_convolution) | 要素の積を、対応する約数の最小公倍数ごとに合計します。 | 異なる素因数の個数を ω(n) として O(t (1 + ω(n)))。 |

### `DivisorLattice.divisors`

[DivisorLattice のメソッド](#divisorlattice-メソッド) · [ソース](../arithmetic.py#L1696)

```python
divisors() -> list[int]
```

昇順に並べた正の約数のリストのコピーを返します。

**時間計算量** — O(t).

### `DivisorLattice.index`

[DivisorLattice のメソッド](#divisorlattice-メソッド) · [ソース](../arithmetic.py#L1704)

```python
index(divisor: int) -> int
```

約数の位置を 0 始まりで返します。約数でない場合は KeyError を送出します。

**時間計算量** — 期待 O(1)。

### `DivisorLattice.zeta`

[DivisorLattice のメソッド](#divisorlattice-メソッド) · [ソース](../arithmetic.py#L1733)

```python
zeta(values: Sequence[int], *, multiples: bool = False, mod: int | None = None) -> list[int]
```

約数束上で各要素の約数または倍数に対応する成分の和を求めます。

**時間計算量** — 異なる素因数の個数を ω(n) として O(t (1 + ω(n)))。

### `DivisorLattice.mobius`

[DivisorLattice のメソッド](#divisorlattice-メソッド) · [ソース](../arithmetic.py#L1741)

```python
mobius(values: Sequence[int], *, multiples: bool = False, mod: int | None = None) -> list[int]
```

対応するゼータ変換の逆変換を行います。

**時間計算量** — 異なる素因数の個数を ω(n) として O(t (1 + ω(n)))。

### `DivisorLattice.gcd_convolution`

[DivisorLattice のメソッド](#divisorlattice-メソッド) · [ソース](../arithmetic.py#L1754)

```python
gcd_convolution(a: Sequence[int], b: Sequence[int], *, mod: int | None = None) -> list[int]
```

要素の積を、対応する約数の最大公約数ごとに合計します。

**時間計算量** — 異なる素因数の個数を ω(n) として O(t (1 + ω(n)))。

### `DivisorLattice.lcm_convolution`

[DivisorLattice のメソッド](#divisorlattice-メソッド) · [ソース](../arithmetic.py#L1762)

```python
lcm_convolution(a: Sequence[int], b: Sequence[int], *, mod: int | None = None) -> list[int]
```

要素の積を、対応する約数の最小公倍数ごとに合計します。

**時間計算量** — 異なる素因数の個数を ω(n) として O(t (1 + ω(n)))。

## `EisensteinInteger`

[メソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1772)

ω² + ω + 1 = 0 を満たす ω を用いてアイゼンシュタイン整数 a + bω を表します。

```python
EisensteinInteger(a: int, b: int)
```

**空間計算量** — 整数 O(1) 個分。

**使用例**

```python
from cplib.mathematics import EisensteinInteger

w = EisensteinInteger(0, 1)
w**3  # => EisensteinInteger(a=1, b=0)
EisensteinInteger(3, 1).norm()  # => 7
```

### `EisensteinInteger` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`to_tuple`](#eisensteinintegerto_tuple) | 2 つの係数を返します。 | O(1). |
| [`conjugate`](#eisensteinintegerconjugate) | ω を ω² に置き換えます。 | O(1). |
| [`norm`](#eisensteinintegernorm) | a² - ab + b² を返します。 | O(1). |
| [`divmod`](#eisensteinintegerdivmod) | 商と、除数よりノルムが真に小さい余りを返します。 | O(1) 回の整数演算。 |
| [`gcd`](#eisensteinintegergcd) | a > b >= 0 となるよう正規化した最大公約数を返します。両方が 0 の場合は 0 を返します。 | 整数演算 O(log(2 + norm(other))) 回。 |
| [`__add__`](#eisensteininteger__add__) | 2 つの値を加算します。 | O(1) 回の整数演算。 |
| [`__sub__`](#eisensteininteger__sub__) | 2 つの値を減算します。 | O(1) 回の整数演算。 |
| [`__mul__`](#eisensteininteger__mul__) | 2 つの値を乗算します。 | O(1) 回の整数演算。 |
| [`__pow__`](#eisensteininteger__pow__) | 非負整数乗を求めます。 | 整数演算 O(log(abs(n) + 2)) 回。 |

### `EisensteinInteger.to_tuple`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1797)

```python
to_tuple() -> tuple[int, int]
```

2 つの係数を返します。

**時間計算量** — O(1).

### `EisensteinInteger.conjugate`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1805)

```python
conjugate() -> EisensteinInteger
```

ω を ω² に置き換えます。

**時間計算量** — O(1).

### `EisensteinInteger.norm`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1813)

```python
norm() -> int
```

a² - ab + b² を返します。

**時間計算量** — O(1).

### `EisensteinInteger.divmod`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1865)

```python
divmod(other: EisensteinInteger) -> tuple[EisensteinInteger, EisensteinInteger]
```

商と、除数よりノルムが真に小さい余りを返します。

**時間計算量** — O(1) 回の整数演算。

### `EisensteinInteger.gcd`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1881)

```python
gcd(other: EisensteinInteger) -> EisensteinInteger
```

a > b >= 0 となるよう正規化した最大公約数を返します。両方が 0 の場合は 0 を返します。

**時間計算量** — 整数演算 O(log(2 + norm(other))) 回。

### `EisensteinInteger.__add__`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1821)

```python
__add__(other: EisensteinInteger) -> EisensteinInteger
```

2 つの値を加算します。

**時間計算量** — O(1) 回の整数演算。

### `EisensteinInteger.__sub__`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1829)

```python
__sub__(other: EisensteinInteger) -> EisensteinInteger
```

2 つの値を減算します。

**時間計算量** — O(1) 回の整数演算。

### `EisensteinInteger.__mul__`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1837)

```python
__mul__(other: EisensteinInteger) -> EisensteinInteger
```

2 つの値を乗算します。

**時間計算量** — O(1) 回の整数演算。

### `EisensteinInteger.__pow__`

[EisensteinInteger のメソッド](#eisensteininteger-メソッド) · [ソース](../arithmetic.py#L1846)

```python
__pow__(n: int) -> EisensteinInteger
```

非負整数乗を求めます。

**時間計算量** — 整数演算 O(log(abs(n) + 2)) 回。

## `NumericalSemigroup`

[メソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L1896)

正の生成元を非負整数個ずつ足して作れる値を、0 も含めて扱います。

全体の最大公約数 g で割り、必要になった時点でアペリー集合の表を構築します。m は最小の生成元を g で割った値、t は生成元の個数です。初回の表の参照時に剰余を頂点とするダイクストラ法を O(mt log(mt + 2)) で実行します。

```python
NumericalSemigroup(generators: Sequence[int])
```

**空間計算量** — 保持する領域は O(m + t) で、一時的なヒープの要素数は最大 O(mt) です。

**使用例**

```python
from cplib.mathematics import NumericalSemigroup

s = NumericalSemigroup([6, 9, 20])
s.apery_set(), s.frobenius_number(), s.conductor()  # => ([0, 49, 20, 9, 40, 29], 43, 44)
s.contains(43), s.contains(44)  # => (False, True)
```

### `NumericalSemigroup` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`apery_set`](#numericalsemigroupapery_set) | 和を g で割った後の剰余ごとに、割る前の最小の和を返します。 | 前処理後 O(m)。 |
| [`contains`](#numericalsemigroupcontains) | 0 を含め、指定した値を表現できるか判定します。 | 前処理後 O(1)。 |
| [`representation`](#numericalsemigrouprepresentation) | 各生成元の使用回数を入力順に返します。表現できない場合は None を返します。 | 前処理後 O(m + t)。 |
| [`frobenius_number`](#numericalsemigroupfrobenius_number) | 表現できない最大の正整数を返します。該当する整数がなければ -1、無限にあれば None を返します。 | 前処理後 O(m)。 |
| [`conductor`](#numericalsemigroupconductor) | その値以上のすべての整数を表現できる最小の非負整数を返します。存在しなければ None を返します。 | 前処理後 O(m)。 |
| [`genus`](#numericalsemigroupgenus) | 表現できない正整数の個数を返します。無限にある場合は None を返します。 | 前処理後 O(m)。 |
| [`gaps`](#numericalsemigroupgaps) | 表現できない正整数を昇順で返します。生成元全体の最大公約数が 1 の場合に使えます。 | 前処理後 O(m + genus)。 |
| [`count`](#numericalsemigroupcount) | n 以下で表現できる正整数を重複なく数えます。0 を含めることもできます。 | 前処理後 O(m)。 |
| [`positive_sums`](#numericalsemigrouppositive_sums) | 数列に各生成元を加えた列を併合し、相異なる正の和を昇順で返します。 | アペリー集合の表を作らずに k 項まで O(kt log(t + 1))。 |
| [`kth`](#numericalsemigroupkth) | 表現できる相異なる正整数のうち、小さい方から 1 始まりで k 番目の値を返します。 | 表が未構築で k < m の場合は positive_sums を使い、それ以外では前処理後 O(m log(k*m + 1)) です。 |

### `NumericalSemigroup.apery_set`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L1948)

```python
apery_set() -> list[int]
```

和を g で割った後の剰余ごとに、割る前の最小の和を返します。

**時間計算量** — 前処理後 O(m)。

### `NumericalSemigroup.contains`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L1956)

```python
contains(n: int) -> bool
```

0 を含め、指定した値を表現できるか判定します。

**時間計算量** — 前処理後 O(1)。

### `NumericalSemigroup.representation`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L1965)

```python
representation(n: int) -> list[int] | None
```

各生成元の使用回数を入力順に返します。表現できない場合は None を返します。

**時間計算量** — 前処理後 O(m + t)。

### `NumericalSemigroup.frobenius_number`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L1983)

```python
frobenius_number() -> int | None
```

表現できない最大の正整数を返します。該当する整数がなければ -1、無限にあれば None を返します。

**時間計算量** — 前処理後 O(m)。

### `NumericalSemigroup.conductor`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L1991)

```python
conductor() -> int | None
```

その値以上のすべての整数を表現できる最小の非負整数を返します。存在しなければ None を返します。

**時間計算量** — 前処理後 O(m)。

### `NumericalSemigroup.genus`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L2000)

```python
genus() -> int | None
```

表現できない正整数の個数を返します。無限にある場合は None を返します。

**時間計算量** — 前処理後 O(m)。

### `NumericalSemigroup.gaps`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L2008)

```python
gaps() -> Iterator[int]
```

表現できない正整数を昇順で返します。生成元全体の最大公約数が 1 の場合に使えます。

**時間計算量** — 前処理後 O(m + genus)。

### `NumericalSemigroup.count`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L2021)

```python
count(n: int, *, include_zero: bool = False) -> int
```

n 以下で表現できる正整数を重複なく数えます。0 を含めることもできます。

**時間計算量** — 前処理後 O(m)。

### `NumericalSemigroup.positive_sums`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L2032)

```python
positive_sums() -> Iterator[int]
```

数列に各生成元を加えた列を併合し、相異なる正の和を昇順で返します。

**時間計算量** — アペリー集合の表を作らずに k 項まで O(kt log(t + 1))。

### `NumericalSemigroup.kth`

[NumericalSemigroup のメソッド](#numericalsemigroup-メソッド) · [ソース](../arithmetic.py#L2051)

```python
kth(k: int) -> int
```

表現できる相異なる正整数のうち、小さい方から 1 始まりで k 番目の値を返します。

**時間計算量** — 表が未構築で k < m の場合は positive_sums を使い、それ以外では前処理後 O(m log(k*m + 1)) です。

## `reduced_forms`

[ソース](../arithmetic.py#L2074)

指定した負の判別式を持つ正定値二次形式の簡約形を順に返します。

|b| <= a <= c を満たし、いずれかが等号のときは b >= 0 とします。既定では gcd(a,b,c) = 1 を要求します。

```python
reduced_forms(discriminant: int, *, primitive: bool = True) -> Iterator[BinaryQuadraticForm]
```

**時間計算量** — gcd を含む整数演算 O(abs(discriminant)) 回。

**使用例**

```python
from cplib.mathematics import reduced_forms

[(q.a, q.b, q.c) for q in reduced_forms(-23)]  # => [(1, 1, 6), (2, -1, 3), (2, 1, 3)]
```

## `linear_lattice_sums`

[ソース](../arithmetic.py#L2098)

正の a, b に対し、x,y >= 0 かつ ax+by <= c を満たす整数組の個数、x の総和、y の総和を返します。

```python
linear_lattice_sums(a: int, b: int, c: int) -> tuple[int, int, int]
```

**時間計算量** — 整数演算 O(log(b + 1)) 回。

## `ramanujan_sum`

[ソース](../arithmetic.py#L2114)

法 q の既約剰余類にわたるラマヌジャン和 c_q(n) を整数で求めます。

```python
ramanujan_sum(q: int, n: int) -> int
```

**時間計算量** — q と q/gcd(q,n) の素因数分解。

**使用例**

```python
from cplib.mathematics import ramanujan_sum

[ramanujan_sum(4, i) for i in range(4)]  # => [2, 0, -2, 0]
```

## `DirichletCharacter`

[メソッド](#dirichletcharacter-メソッド) · [ソース](../arithmetic.py#L2131)

剰余類ごとの値を指定し、周期的な乗法的指標を厳密に扱います。

実指標は {0,1,-1} の値で指定します。一般の 1 の冪根には from_exponents を使います。非実数の値は exp(2πi a/b) を表す互いに素な整数の組 (a,b) で返します。

```python
DirichletCharacter(values: Sequence[int])
```

**時間計算量** — 周期を q として整数演算 O(q log(q + 1)) 回。

**空間計算量** — O(q).

**使用例**

```python
from cplib.mathematics import DirichletCharacter

chi = DirichletCharacter([0, 1, 0, -1])
chi(7), chi(8), chi(9)  # => (-1, 0, 1)
DirichletCharacter.from_exponents([None, 0, 1, 3, 2], 4)(2)  # => (1, 4)
```

### `DirichletCharacter` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_exponents`](#dirichletcharacterfrom_exponents) | 値が 0 の位置には None、単元の位置には exp(2πi/order) に対する整数の指数を指定します。 | 周期を q として整数演算 O(q log(q + 1)) 回。 |
| [`principal`](#dirichletcharacterprincipal) | modulus と互いに素な剰余類でのみ 1 となる主指標を返します。 | 周期を q として整数演算 O(q log(q + 1)) 回。 |
| [`conjugate`](#dirichletcharacterconjugate) | 位相の符号を反転した共役指標を返します。 | 周期を q として整数演算 O(q log(q + 1)) 回。 |
| [`__call__`](#dirichletcharacter__call__) | 整数での値を 0、±1、または位相を表す既約な整数の組で返します。 | 最大公約数の計算を含む整数演算 O(1) 回。 |

### `DirichletCharacter.from_exponents`

[DirichletCharacter のメソッド](#dirichletcharacter-メソッド) · [ソース](../arithmetic.py#L2182)

```python
DirichletCharacter.from_exponents(exponents: Sequence[int | None], order: int) -> DirichletCharacter
```

値が 0 の位置には None、単元の位置には exp(2πi/order) に対する整数の指数を指定します。

**時間計算量** — 周期を q として整数演算 O(q log(q + 1)) 回。

### `DirichletCharacter.principal`

[DirichletCharacter のメソッド](#dirichletcharacter-メソッド) · [ソース](../arithmetic.py#L2193)

```python
DirichletCharacter.principal(modulus: int) -> DirichletCharacter
```

modulus と互いに素な剰余類でのみ 1 となる主指標を返します。

**時間計算量** — 周期を q として整数演算 O(q log(q + 1)) 回。

### `DirichletCharacter.conjugate`

[DirichletCharacter のメソッド](#dirichletcharacter-メソッド) · [ソース](../arithmetic.py#L2217)

```python
conjugate() -> DirichletCharacter
```

位相の符号を反転した共役指標を返します。

**時間計算量** — 周期を q として整数演算 O(q log(q + 1)) 回。

### `DirichletCharacter.__call__`

[DirichletCharacter のメソッド](#dirichletcharacter-メソッド) · [ソース](../arithmetic.py#L2201)

```python
__call__(n: int) -> int | tuple[int, int]
```

整数での値を 0、±1、または位相を表す既約な整数の組で返します。

**時間計算量** — 最大公約数の計算を含む整数演算 O(1) 回。
