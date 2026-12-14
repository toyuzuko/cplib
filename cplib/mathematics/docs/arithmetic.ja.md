<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.arithmetic

[English](arithmetic.md)

[パッケージガイド](../README.ja.md) · [ソース](../arithmetic.py)

[`GaussianInteger`](#gaussianinteger) · [`NimProduct64`](#nimproduct64) · [`two_square_sum`](#two_square_sum) · [`linear_indeterminate_equation`](#linear_indeterminate_equation) · [`linear_indeterminate_equation_min_abs_sum`](#linear_indeterminate_equation_min_abs_sum) · [`linear_indeterminate_equation_with_limits`](#linear_indeterminate_equation_with_limits) · [`linear_congruence`](#linear_congruence) · [`GcdConvolution`](#gcdconvolution) · [`LcmConvolution`](#lcmconvolution)

## `GaussianInteger`

[メソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L21) · [Library Checker · gcd_of_gaussian_integers](../../../test/library_checker/gcd_of_gaussian_integers.test.py)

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

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L55)

```python
norm() -> int
```

``real^2 + imag^2`` を返します。

**戻り値** — このガウス整数のノルム。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.conjugate`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L70)

```python
conjugate() -> 'GaussianInteger'
```

複素数の共役を返します。

**戻り値** — ``real - imag * i``.

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.rotate_first_quadrant`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L85)

```python
rotate_first_quadrant() -> 'GaussianInteger'
```

両方の座標が非負になるまで単元を掛けます。

**戻り値** — 第一象限にある同伴元。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.to_tuple`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L103)

```python
to_tuple() -> tuple[int, int]
```

``(real, imag)`` に変換します。

**戻り値** — 実部と虚部の組。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `GaussianInteger.divmod`

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L165)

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

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L193)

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

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L118)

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

[GaussianInteger のメソッド](#gaussianinteger-メソッド) · [ソース](../arithmetic.py#L132)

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

[メソッド](#nimproduct64-メソッド) · [ソース](../arithmetic.py#L216) · [Library Checker · nim_product_64](../../../test/library_checker/nim_product_64.test.py)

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

[NimProduct64 のメソッド](#nimproduct64-メソッド) · [ソース](../arithmetic.py#L292)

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

[ソース](../arithmetic.py#L335) · [Library Checker · two_square_sum](../../../test/library_checker/two_square_sum.test.py)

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

[ソース](../arithmetic.py#L399)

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

[ソース](../arithmetic.py#L446) · [AOJ · NTL_1_E](../../../test/aoj/NTL_1_E.test.py)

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

[ソース](../arithmetic.py#L529)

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

[ソース](../arithmetic.py#L599)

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

## `GcdConvolution`

[メソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L641)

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

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L682)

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

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L703)

```python
GcdConvolution.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在の正の法。

**時間計算量** — O(1)

### `GcdConvolution.zeta`

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L716)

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

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L746)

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

[GcdConvolution のメソッド](#gcdconvolution-メソッド) · [ソース](../arithmetic.py#L776)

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

[メソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L819)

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

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L860)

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

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L881)

```python
LcmConvolution.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在の正の法。

**時間計算量** — O(1)

### `LcmConvolution.zeta`

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L894)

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

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L924)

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

[LcmConvolution のメソッド](#lcmconvolution-メソッド) · [ソース](../arithmetic.py#L954)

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
