<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.convolution

[English](convolution.md)

[パッケージガイド](../README.ja.md) · [ソース](../convolution.py)

[`ConvolutionMod`](#convolutionmod) · [`set_convolution_mod`](#set_convolution_mod) · [`ConvolutionLargeIntegers`](#convolutionlargeintegers) · [`Convolution64bit`](#convolution64bit) · [`BinaryField64`](#binaryfield64) · [`ConvolutionBinaryField64`](#convolutionbinaryfield64) · [`CorrelationScores`](#correlationscores) · [`cross_correlation`](#cross_correlation)

## `ConvolutionMod`

[メソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L13) · [Library Checker · convolution_mod.middle_product](../../../test/library_checker/convolution_mod.middle_product.test.py) · [Library Checker · convolution_mod.two_dimensional](../../../test/library_checker/convolution_mod.two_dimensional.test.py) · [Library Checker · convolution_mod](../../../test/library_checker/convolution_mod.test.py) · [Library Checker · convolution_mod_large](../../../test/library_checker/convolution_mod_large.test.py)

NTT 形式の FFT を用いて、素数を法とする畳み込みを計算します。

このクラスは法とバタフライ変換に必要な事前計算済みの根を保持します。``convolution`` は 2 つの係数配列の通常の多項式積を返し、``autoconvolution`` は自己畳み込みを返します。``convolution2d`` は長方形の係数配列を扱い、``middle_product`` は 2 つの配列のスライド内積を返します。すべての演算は ``set_mod`` で設定した法を使います。

```python
class ConvolutionMod
```

| 属性 | 説明 |
| --- | --- |
| `_mod` | 現在の法。 |
| `_rank2` | ``mod - 1`` を割り切る最大の 2 冪の指数。 |
| `_root` | ``_mod`` を法とする原始根。 |
| `_imag` | 基数 4 のバタフライで使う主 4 乗根。長さ 1 または 2 の変換だけをサポートする場合は ``1``。 |
| `_iimag` | ``_imag`` の逆数。 |
| `_rate2` | 事前計算済みの基数 2 バタフライ係数。 |
| `_irate2` | 事前計算済みの基数 2 の逆バタフライ変換用係数。 |
| `_rate3` | 事前計算済みの基数 4 バタフライ係数。 |
| `_irate3` | 事前計算済みの基数 4 の逆バタフライ変換用係数。 |

**空間計算量** — パディングを加えた作業用配列に ``O(n + m)`` の領域を使います。

**注意点**

既定の法 ``998244353`` は PyPy での NTT を高速化するよう調整されています。``set_mod`` でほかの素数法も指定できますが、遅くなる場合があります。

**使用例**

```python
from cplib.mathematics import ConvolutionMod

ConvolutionMod.convolution([1, 2], [3, 4])  # => [3, 10, 8]
```

### `ConvolutionMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#convolutionmodset_mod) | 以降の変換で使う法を設定します。 | O(log mod) 回の法演算。変化のない組では O(1)。 |
| [`get_mod`](#convolutionmodget_mod) | 現在の法を返します。 | O(1) |
| [`butterfly`](#convolutionmodbutterfly) | 順方向のバタフライ変換をインプレースで適用します。 | O(n log(n + 1)). |
| [`butterfly_inv`](#convolutionmodbutterfly_inv) | 逆方向のバタフライ変換をインプレースで適用します。 | O(n log(n + 1)). |
| [`convolution`](#convolutionmodconvolution) | ``a`` と ``b`` の畳み込みを返します。 | ``O((n + m) log (n + m))`` |
| [`convolution2d`](#convolutionmodconvolution2d) | 現在の法における二次元畳み込みを返します。 | 出力の高さを H、幅を W として O(H W log(H W))。 |
| [`middle_product`](#convolutionmodmiddle_product) | 現在の法におけるスライディング内積を返します。 | right が空でなければ O(n log(n + 1))、空なら O(n + 1)。 |
| [`autoconvolution`](#convolutionmodautoconvolution) | ``a`` の自己畳み込みを返します。 | n = len(a) として O(n log(n + 1))。 |

### `ConvolutionMod.set_mod`

[ConvolutionMod のメソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L58)

```python
ConvolutionMod.set_mod(mod: int, primitive_root: int) -> None
```

以降の変換で使う法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 既知の素数法。サポートする変換長は mod - 1 を割り切る最大の 2 冪です。 |
| `primitive_root` | `int` | mod を法とする原始根。素数判定と原始根の探索には set_convolution_mod(mod) を使います。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod < 2、2 より大きい偶数、または必要な 2 冪根を生成できない根が指定された場合。 |

**時間計算量** — O(log mod) 回の法演算。変化のない組では O(1)。

### `ConvolutionMod.get_mod`

[ConvolutionMod のメソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L101)

```python
ConvolutionMod.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在、変換に使われている素数。

**時間計算量** — O(1)

### `ConvolutionMod.butterfly`

[ConvolutionMod のメソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L129)

```python
ConvolutionMod.butterfly(a: list[int]) -> None
```

順方向のバタフライ変換をインプレースで適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 係数配列。長さはサポートされる 2 の冪、または 0（何もしない）でなければなりません。要素には任意の整数を指定できます。 |

**戻り値** — None。a を変換結果で置き換え、get_mod() を法として剰余を取ります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 長さが 0 でなく、対応する 2 の冪でもない場合。 |

**注意点**

順変換は周波数成分をビット反転順で出力します。逆変換はその順序を入力として受け取り、正規化しません。順変換と逆変換を続けて適用すると、各要素は len(a) 倍になります。

**時間計算量** — O(n log(n + 1)).

**空間計算量** — O(1) の補助記憶領域。

### `ConvolutionMod.butterfly_inv`

[ConvolutionMod のメソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L209)

```python
ConvolutionMod.butterfly_inv(a: list[int]) -> None
```

逆方向のバタフライ変換をインプレースで適用します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 係数配列。長さはサポートされる 2 の冪、または 0（何もしない）でなければなりません。要素には任意の整数を指定できます。 |

**戻り値** — None。a を変換結果で置き換え、get_mod() を法として剰余を取ります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 長さが 0 でなく、対応する 2 の冪でもない場合。 |

**注意点**

順変換は周波数成分をビット反転順で出力します。逆変換はその順序を入力として受け取り、正規化しません。順変換と逆変換を続けて適用すると、各要素は len(a) 倍になります。

**時間計算量** — O(n log(n + 1)).

**空間計算量** — O(1) の補助記憶領域。

### `ConvolutionMod.convolution`

[ConvolutionMod のメソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L299)

```python
ConvolutionMod.convolution(a: list[int], b: list[int]) -> list[int]
```

``a`` と ``b`` の畳み込みを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 左辺係数配列。 |
| `b` | `list[int]` | 右側の係数配列。 |

**戻り値**

積の係数を get_mod() で剰余にした結果。どちらかの入力が空なら []。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 変換後のデータ長がサポートされている変換サイズを超える場合。 |

**時間計算量** — ``O((n + m) log (n + m))``

### `ConvolutionMod.convolution2d`

[ConvolutionMod のメソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L341)

```python
ConvolutionMod.convolution2d(left: list[list[int]], right: list[list[int]]) -> list[list[int]]
```

現在の法における二次元畳み込みを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `list[list[int]]` | 行と列で添字付けされた長方形の係数配列。 |
| `right` | `list[list[int]]` | 行と列で添字付けされた長方形の係数配列。 |

**戻り値**

``h_left + h_right - 1`` 行、``w_left + w_right - 1`` 列の矩形配列。各係数は ``get_mod()`` を法とする剰余です。どちらかの入力の行数または列数が 0 なら ``[]`` を返します。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの配列で行の長さが不揃い、または平坦化した結果が変換サイズの上限を超える場合。片方の入力が空でも両方の形状を検査します。 |

**時間計算量** — 出力の高さを H、幅を W として O(H W log(H W))。

**空間計算量** — O(H W).

**使用例**

```python
from cplib.mathematics import ConvolutionMod

ConvolutionMod.convolution2d([[1, 2], [3, 4]], [[1, 1]])  # => [[1, 3, 2], [3, 7, 4]]
```

### `ConvolutionMod.middle_product`

[ConvolutionMod のメソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L391)

```python
ConvolutionMod.middle_product(left: list[int], right: list[int]) -> list[int]
```

現在の法におけるスライディング内積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `list[int]` | 長さ n の係数配列。 |
| `right` | `list[int]` | 長さ m の係数配列で、m <= n を満たす。 |

**戻り値**

n - m + 1 個の値 ``sum(left[i+j] * right[j] for j in range(m))`` を、``get_mod()`` で指定された法で計算します。right が空の場合、n + 1 個のゼロを返します。どちらの入力も変更されません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | left が right より短い場合、または right が空でなく n + m - 1 が現在の法で扱える変換長を超える場合。 |

**時間計算量** — right が空でなければ O(n log(n + 1))、空なら O(n + 1)。

**空間計算量** — O(n + 1).

**使用例**

```python
from cplib.mathematics import ConvolutionMod

ConvolutionMod.middle_product([1, 2, 3, 4], [2, 1])  # => [4, 7, 10]
ConvolutionMod.middle_product([1, 2], [])  # => [0, 0, 0]
```

### `ConvolutionMod.autoconvolution`

[ConvolutionMod のメソッド](#convolutionmod-メソッド) · [ソース](../convolution.py#L431)

```python
ConvolutionMod.autoconvolution(a: list[int]) -> list[int]
```

``a`` の自己畳み込みを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 自己畳み込みを行う整数係数。入力は変更しません。 |

**戻り値** — a * a の係数列。長さは 2 * len(a) - 1。a が空なら []。

**使用例**

```python
from cplib.mathematics import ConvolutionMod

ConvolutionMod.autoconvolution([1, 2])  # => [1, 4, 4]
ConvolutionMod.autoconvolution([])  # => []
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 変換長が現在の法で対応できる上限を超える場合。 |

**時間計算量** — n = len(a) として O(n log(n + 1))。

**空間計算量** — O(n) の補助記憶領域。

## `set_convolution_mod`

[ソース](../convolution.py#L475)

素数法から原始根を求めて ConvolutionMod を設定します。

```python
set_convolution_mod(mod: int) -> None
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 素数法。64 ビットを超える場合、素数判定は確率的です。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 法が素数判定を通らなかった場合。 |

**時間計算量**

現在の法であれば O(1)。それ以外は根テーブル作成に O(log mod) 回の法演算を行い、さらに素数判定と根探索のコストが加わります。

**使用例**

```python
from cplib.mathematics import ConvolutionMod, set_convolution_mod

previous = ConvolutionMod.get_mod()
set_convolution_mod(17)
ConvolutionMod.convolution([3, 4], [5, 6])  # => [15, 4, 7]
set_convolution_mod(previous)
```

## `ConvolutionLargeIntegers`

[メソッド](#convolutionlargeintegers-メソッド) · [ソース](../convolution.py#L567) · [Library Checker · convolution_mod_1000000007](../../../test/library_checker/convolution_mod_1000000007.test.py)

複数の法による CRT 再構成を用いた大きな整数の畳み込み。

複数の NTT 向け法で畳み込みを行い、中国剰余定理で厳密な整数結果を復元します。

```python
class ConvolutionLargeIntegers
```

**空間計算量** — 変換後の一時配列に使う領域は ``O(k * n)``。

**使用例**

```python
from cplib.mathematics import ConvolutionLargeIntegers

ConvolutionLargeIntegers.convolution([1, 2], [3, 4])  # => [3, 10, 8]
```

### `ConvolutionLargeIntegers` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`middle_product`](#convolutionlargeintegersmiddle_product) | m <= n のとき、各位置の内積を符号付き整数で厳密に求めます。 | NTT を使えば O(n log(n+1))、直接計算では O(n + m(n-m+1))。 |
| [`convolution`](#convolutionlargeintegersconvolution) | 2 つの整数配列の畳み込みを、厳密な整数値または指定した法での剰余として返します。 | ``O(k * (n + m) log (n + m))``。``k`` は復元に使う法の個数です。係数の上界が CRT で復元できる範囲を超える場合は、厳密な O(nm) の乗算を使います。 |
| [`autoconvolution`](#convolutionlargeintegersautoconvolution) | ``a`` の自己畳み込みを、厳密な整数値または指定した法での剰余として返します。 | ``O(k * n log n)`` となります。ここで ``k`` は復元に使用される法の数です。係数の上限が利用可能な中国剰余定理の範囲を超える場合、正確な ``O(n**2)`` 乗算が使用されます。 |

### `ConvolutionLargeIntegers.middle_product`

[ConvolutionLargeIntegers のメソッド](#convolutionlargeintegers-メソッド) · [ソース](../convolution.py#L585)

```python
ConvolutionLargeIntegers.middle_product(left: list[int], right: list[int]) -> list[int]
```

m <= n のとき、各位置の内積を符号付き整数で厳密に求めます。

CRT で復元できる範囲や変換長の上限を超えるときは直接計算します。

**時間計算量** — NTT を使えば O(n log(n+1))、直接計算では O(n + m(n-m+1))。

**空間計算量** — O(n + 1)

**使用例**

```python
from cplib.mathematics import ConvolutionLargeIntegers

ConvolutionLargeIntegers.middle_product([-1, 2, 3], [4, -5])  # => [-14, -7]
```

### `ConvolutionLargeIntegers.convolution`

[ConvolutionLargeIntegers のメソッド](#convolutionlargeintegers-メソッド) · [ソース](../convolution.py#L641)

```python
ConvolutionLargeIntegers.convolution(a: list[int], b: list[int], mod: int = 0) -> list[int]
```

2 つの整数配列の畳み込みを、厳密な整数値または指定した法での剰余として返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 左辺係数配列。 |
| `b` | `list[int]` | 右側の係数配列。 |
| `mod` | `int` | 最終結果に使う任意の法。``0`` は厳密な整数復元を表します。 |

**戻り値** — ``a`` と ``b`` の畳み込み演算、またはどちらかの入力が空の場合は空の配列 [] を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が負、または結果が CRT 再構成に必要な法の NTT の対応長を超える場合。 |

**時間計算量**

``O(k * (n + m) log (n + m))``。``k`` は復元に使う法の個数です。係数の上界が CRT で復元できる範囲を超える場合は、厳密な O(nm) の乗算を使います。

### `ConvolutionLargeIntegers.autoconvolution`

[ConvolutionLargeIntegers のメソッド](#convolutionlargeintegers-メソッド) · [ソース](../convolution.py#L704)

```python
ConvolutionLargeIntegers.autoconvolution(a: list[int], mod: int = 0) -> list[int]
```

``a`` の自己畳み込みを、厳密な整数値または指定した法での剰余として返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 自己畳み込みに使用する符号付き整数係数。 |
| `mod` | `int` | 正の出力法。整数係数を厳密に求める場合は 0。 |

**戻り値** — a * a の係数列。長さは 2 * len(a) - 1。a が空なら []。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が負、または結果が CRT 再構成に必要な法の NTT の対応長を超える場合。 |

**時間計算量**

``O(k * n log n)`` となります。ここで ``k`` は復元に使用される法の数です。係数の上限が利用可能な中国剰余定理の範囲を超える場合、正確な ``O(n**2)`` 乗算が使用されます。

## `Convolution64bit`

[メソッド](#convolution64bit-メソッド) · [ソース](../convolution.py#L759) · [Library Checker · convolution_mod_2_64](../../../test/library_checker/convolution_mod_2_64.test.py)

Garner 法による復元を使う、``2**64`` を法とする畳み込み。

`ConvolutionLargeIntegers` と同じ NTT 変換を再利用し、固定幅演算で結果を復元します。

```python
class Convolution64bit
```

**空間計算量**

``O(n)``.

64 ビット整数の演算で桁あふれしたときと同じ結果を厳密に求めます。

**使用例**

```python
from cplib.mathematics import Convolution64bit

Convolution64bit.convolution([1, 2], [3, 4])  # => [3, 10, 8]
```

### `Convolution64bit` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`convolution`](#convolution64bitconvolution) | ``a`` と ``b`` の ``2**64`` を法とした畳み込みを返します。 | ``O((n + m) log (n + m))`` |
| [`autoconvolution`](#convolution64bitautoconvolution) | ``a`` の自己畳み込みを ``2**64`` を法として返します。 | ``O(n log n)`` |

### `Convolution64bit.convolution`

[Convolution64bit のメソッド](#convolution64bit-メソッド) · [ソース](../convolution.py#L797)

```python
Convolution64bit.convolution(a: list[int], b: list[int]) -> list[int]
```

``a`` と ``b`` の ``2**64`` を法とした畳み込みを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 左側の整数係数（各係数を 2**64 を法として剰余にします）。 |
| `b` | `list[int]` | 右側の整数係数（各係数を 2**64 を法として剰余にします）。 |

**戻り値**

積の係数は [0, 2**64) の範囲です。どちらかの入力が空なら []。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 非空結果の長さが 2**22（再構成に使う最小変換の容量）を超える場合。 |

**時間計算量** — ``O((n + m) log (n + m))``

### `Convolution64bit.autoconvolution`

[Convolution64bit のメソッド](#convolution64bit-メソッド) · [ソース](../convolution.py#L860)

```python
Convolution64bit.autoconvolution(a: list[int]) -> list[int]
```

``a`` の自己畳み込みを ``2**64`` を法として返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 整数係数。畳み込み前に 2**64 を法として剰余を取ります。 |

**戻り値** — a * a の係数列。長さは 2 * len(a) - 1。a が空なら []。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 非空の結果の長さが 2**22 を超える場合。 |

**時間計算量** — ``O(n log n)``

**空間計算量** — ``O(n)``

## `BinaryField64`

[メソッド](#binaryfield64-メソッド) · [ソース](../convolution.py#L991)

``F_2[x] / (x^64 + x^4 + x^3 + x + 1)`` 上の演算。

体の元は 64 ビットです。畳み込みルーチンは符号付き 2 の補数として再解釈して演算し、PyPy で値のボックス化を避けます。公開メソッドは整数オペランドを下位 64 ビットに切り詰め、``[0, 2^64)`` の符号なし整数を返します。

```python
class BinaryField64
```

**空間計算量** — 値ごとに O(1)。初期化後はモジュールで共有する固定サイズのテーブルが別途必要です。

**使用例**

```python
from cplib.mathematics import BinaryField64

BinaryField64.add(5, 3)  # => 6
```

### `BinaryField64` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#binaryfield64add) | 2 つの体の元を加算します。 | ``O(1)``. |
| [`multiply`](#binaryfield64multiply) | 2 つの体の元を乗算します。 | テーブル初期化後は ``O(64)``。 |
| [`pow`](#binaryfield64pow) | 体における ``a ** n`` を返します。 | 体の乗算を ``O(log n)`` 回行います。 |
| [`inv`](#binaryfield64inv) | ``a`` の乗法逆元を返します。 | ``O(log 2^64)`` 回の体の乗算。 |

### `BinaryField64.add`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../convolution.py#L1011)

```python
BinaryField64.add(a: int, b: int) -> int
```

2 つの体の元を加算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の体の元。 |
| `b` | `int` | 2 つ目の体の元。 |

**戻り値** — 体における ``a + b``。

**時間計算量** — ``O(1)``.

### `BinaryField64.multiply`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../convolution.py#L1028)

```python
BinaryField64.multiply(a: int, b: int) -> int
```

2 つの体の元を乗算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 最初の体の元。 |
| `b` | `int` | 2 つ目の体の元。 |

**戻り値**

``F_2[x] / (x^64 + x^4 + x^3 + x + 1)`` における ``a * b`` を ``[0, 2^64)`` の符号なし整数で表した値。

**時間計算量** — テーブル初期化後は ``O(64)``。

### `BinaryField64.pow`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../convolution.py#L1047)

```python
BinaryField64.pow(a: int, n: int) -> int
```

体における ``a ** n`` を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 底となる体の元。 |
| `n` | `int` | 非負の指数。 |

**戻り値** — ``a`` の冪。指数 0 は、a=0 の場合も含めて 1 とします。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合。 |

**時間計算量** — 体の乗算を ``O(log n)`` 回行います。

### `BinaryField64.inv`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../convolution.py#L1075)

```python
BinaryField64.inv(a: int) -> int
```

``a`` の乗法逆元を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 零でない体の元。 |

**戻り値** — 体における ``a^-1``。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | a の下位 64 ビットがすべて 0 の場合。 |

**時間計算量** — ``O(log 2^64)`` 回の体の乗算。

## `ConvolutionBinaryField64`

[メソッド](#convolutionbinaryfield64-メソッド) · [ソース](../convolution.py#L1097) · [Library Checker · convolution_F_2_64](../../../test/library_checker/convolution_F_2_64.test.py)

``F_2[x] / (x^64 + x^4 + x^3 + x + 1)`` 上の畳み込み。

```python
class ConvolutionBinaryField64
```

**空間計算量** — 畳み込みの入力配列と変換バッファに O(n + m) の空間を使います。

**使用例**

```python
from cplib.mathematics import ConvolutionBinaryField64

ConvolutionBinaryField64.convolution([1, 2], [3, 4])  # 4 XOR 6 = 2  => [3, 2, 8]
```

### `ConvolutionBinaryField64` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`convolution`](#convolutionbinaryfield64convolution) | ``F_{2^64}`` 上で ``a`` と ``b`` の畳み込みを返します。 | a == b の場合は交差項が相殺されるため、体上の乗算は O(len(a)) 回です。それ以外で入力が小さい場合は体上の乗算を O(len(a) * len(b)) 回行います。再帰的な変換では 2N >= len(a)+len(b)-1 を満たす最小の 3 の冪を N として、体上の演算を O(N log N log log N) 回行います。体上の乗算 1 回につきバイト単位の表引きを 64 回行います。 |
| [`autoconvolution`](#convolutionbinaryfield64autoconvolution) | ``a`` の ``F_{2^64}`` 上の自己畳み込みを返します。 | テーブル初期化後は O(len(a)) 回の体の乗算。 |

### `ConvolutionBinaryField64.convolution`

[ConvolutionBinaryField64 のメソッド](#convolutionbinaryfield64-メソッド) · [ソース](../convolution.py#L1274)

```python
ConvolutionBinaryField64.convolution(a: list[int], b: list[int]) -> list[int]
```

``F_{2^64}`` 上で ``a`` と ``b`` の畳み込みを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 左側の整数係数（下位 64 ビットだけを使用）。 |
| `b` | `list[int]` | 右側の整数係数（下位 64 ビットだけを使用）。 |

**戻り値**

積の係数（[0, 2**64)）。どちらかの入力が空なら []。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 再帰変換が必要で、結果の長さが 2 * 3**13 を超える場合。 |

**時間計算量**

a == b の場合は交差項が相殺されるため、体上の乗算は O(len(a)) 回です。それ以外で入力が小さい場合は体上の乗算を O(len(a) * len(b)) 回行います。再帰的な変換では 2N >= len(a)+len(b)-1 を満たす最小の 3 の冪を N として、体上の演算を O(N log N log log N) 回行います。体上の乗算 1 回につきバイト単位の表引きを 64 回行います。

**空間計算量** — 固定の体テーブルに加えて O(len(a) + len(b)) の空間を使います。

### `ConvolutionBinaryField64.autoconvolution`

[ConvolutionBinaryField64 のメソッド](#convolutionbinaryfield64-メソッド) · [ソース](../convolution.py#L1344)

```python
ConvolutionBinaryField64.autoconvolution(a: list[int]) -> list[int]
```

``a`` の ``F_{2^64}`` 上の自己畳み込みを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `list[int]` | 整数係数。下位 64 ビットだけを使います。 |

**戻り値**

積の係数。a が空なら []。標数 2 では奇数添字の係数は 0 です。

**時間計算量** — テーブル初期化後は O(len(a)) 回の体の乗算。

**空間計算量** — O(len(a)).

## `CorrelationScores`

[メソッド](#correlationscores-メソッド) · [ソース](../convolution.py#L1374)

開始位置順の正確な得点列と、選んだ手法および内積列の計算回数。

```python
CorrelationScores(values: list[int], method: str, products: int = 0)
```

**空間計算量** — O(n + 1)

### `CorrelationScores` メソッド

| メンバー | 概要 |
| --- | --- |
| [`report`](#correlationscoresreport) | 決定的な整数得点関数に対して選んだ計算方法を説明します。 |

### `CorrelationScores.report`

[CorrelationScores のメソッド](#correlationscores-メソッド) · [ソース](../convolution.py#L1388)

```python
report() -> str
```

決定的な整数得点関数に対して選んだ計算方法を説明します。

## `cross_correlation`

[ソース](../convolution.py#L1407)

ハッシュ可能な記号列で、パターン全体が収まる各位置 i の score(text[i+j], pattern[j]) を j について合計します。

score を省略すると、すべての値が異なる場合でも、整数列をずらしながら内積を計算します。得点関数を渡すと、計算量に見合う場合に出現した記号の得点表を作ります。空のパターンでは 0 を n+1 個返し、パターンが長すぎる場合は空のリストを返します。得点関数は出現した記号のすべての組に対して決定的な整数値を返してください。行と列の加算分は区間和の更新だけで求まります。残りの表を整数の外積に分解し、符号付き整数の畳み込みで正確に計算します。

```python
cross_correlation(
    text: Sequence[Any],
    pattern: Sequence[Any],
    score: Callable[[Any, Any], int] | None = None,
) -> CorrelationScores
```

**時間計算量**

アルファベットの大きさ a,b、外積数 k に対して O((k+1)ab + n + k n log(n+1))。直接計算は O(n + m(n-m+1)) で、CRT の限界を超えたときも外積 1 個あたりこの時間がかかります。

**空間計算量** — O(n + ab + 1)

**使用例**

```python
from cplib.mathematics import cross_correlation

cross_correlation([1, 2, 3], [2, 1])  # => [4, 7]
cross_correlation('ababc', 'abc', lambda x, y: x != y)  # => [1, 3, 0]
```
