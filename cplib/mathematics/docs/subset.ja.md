<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.subset

[English](subset.md)

[パッケージガイド](../README.ja.md) · [ソース](../subset.py)

[`bitmask_from_indices`](#bitmask_from_indices) · [`bitmask_indices`](#bitmask_indices) · [`format_bitmask`](#format_bitmask) · [`enumerate_bitmasks`](#enumerate_bitmasks) · [`enumerate_subsets_ascending`](#enumerate_subsets_ascending) · [`enumerate_supersets`](#enumerate_supersets) · [`enumerate_combinations`](#enumerate_combinations) · [`BitFlagSet`](#bitflagset) · [`BitwiseAndConvolution`](#bitwiseandconvolution) · [`BitwiseOrConvolution`](#bitwiseorconvolution) · [`BitwiseXorConvolution`](#bitwisexorconvolution) · [`enumerate_subsets_descending`](#enumerate_subsets_descending) · [`SubsetConvolution`](#subsetconvolution)

## `bitmask_from_indices`

[ソース](../subset.py#L19) · [AOJ · ITP2_10_D](../../../test/aoj/ITP2_10_D.test.py) · [AOJ · ITP2_11_B](../../../test/aoj/ITP2_11_B.test.py) · [AOJ · ITP2_11_C](../../../test/aoj/ITP2_11_C.test.py)

指定されたビット位置を立てたビットマスクを作ります。

```python
bitmask_from_indices(indices: Iterable[int]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `indices` | `Iterable[int]` | ビットを立てる位置。 |

**戻り値** — 整数ビットマスク。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 添字が負の場合。 |

**時間計算量** — O(k)。``k`` は添字の個数です。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import bitmask_from_indices

bitmask_from_indices([0, 2, 4])  # => 21
```

## `bitmask_indices`

[ソース](../subset.py#L50) · [AOJ · ITP2_11_A](../../../test/aoj/ITP2_11_A.test.py) · [AOJ · ITP2_11_B](../../../test/aoj/ITP2_11_B.test.py) · [AOJ · ITP2_11_C](../../../test/aoj/ITP2_11_C.test.py) · [AOJ · ITP2_11_D](../../../test/aoj/ITP2_11_D.test.py)

立っているビットの位置を昇順で列挙します。

```python
bitmask_indices(mask: int) -> Iterator[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int` | 入力ビットマスク。 |

**生成する値** — 立っているビット位置を下位から昇順に列挙します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``mask`` が負の場合。 |

**時間計算量** — O(k)。``k`` は立っているビットの数です。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import bitmask_indices

list(bitmask_indices(21))  # => [0, 2, 4]
```

## `format_bitmask`

[ソース](../subset.py#L81) · [AOJ · ITP2_10_A](../../../test/aoj/ITP2_10_A.test.py) · [AOJ · ITP2_10_B](../../../test/aoj/ITP2_10_B.test.py)

``value`` の下位 ``width`` ビットを固定幅のバイナリ文字列としてフォーマットします。

```python
format_bitmask(value: int, width: int) -> str
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `int` | 入力整数。 |
| `width` | `int` | 出力するビット数。 |

**戻り値**

先頭にゼロを付加して ``width`` 桁に揃えたバイナリ表現。幅が 0 の場合は空文字列となります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``width`` が負の場合。 |

**時間計算量** — O(width)

**空間計算量** — O(width)

**使用例**

```python
from cplib.mathematics import format_bitmask

format_bitmask(5, 4)  # => '0101'
```

## `enumerate_bitmasks`

[ソース](../subset.py#L110) · [AOJ · ITP2_11_A](../../../test/aoj/ITP2_11_A.test.py)

``width`` ビットのすべてのマスクを整数値の昇順に列挙します。

```python
enumerate_bitmasks(width: int) -> Iterator[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `width` | `int` | 利用可能なビット位置の数。 |

**生成する値** — マスクは ``0`` から ``2^width - 1`` までの範囲です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``width`` が負の場合。 |

**時間計算量** — O(2^width)

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import enumerate_bitmasks

list(enumerate_bitmasks(2))  # => [0, 1, 2, 3]
```

## `enumerate_subsets_ascending`

[ソース](../subset.py#L139) · [AOJ · ITP2_11_C](../../../test/aoj/ITP2_11_C.test.py)

ビットマスクの部分集合を整数値の昇順にすべて列挙します。

```python
enumerate_subsets_ascending(mask: int) -> Iterator[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int` | 入力ビットマスク。 |

**生成する値** — ``mask`` の部分マスクを整数値の昇順に列挙します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``mask`` が負の場合。 |

**時間計算量** — O(2^k)。``k`` は立っているビットの個数です。

**空間計算量** — O(1) 個の整数マスクだけを使い、すべての部分集合を保存しません。

**使用例**

```python
from cplib.mathematics import enumerate_subsets_ascending

list(enumerate_subsets_ascending(5))  # => [0, 1, 4, 5]
```

## `enumerate_supersets`

[ソース](../subset.py#L172) · [AOJ · ITP2_11_B](../../../test/aoj/ITP2_11_B.test.py)

``width`` ビットの範囲で ``mask`` のすべての上位集合を昇順に列挙します。

```python
enumerate_supersets(mask: int, width: int) -> Iterator[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int` | 必ず立てるビット。 |
| `width` | `int` | 利用可能なビット位置の数。 |

**生成する値**

``mask`` が ``x`` の部分集合で、``0 <= x < 2^width`` を満たす ``x`` のマスク。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``width`` が負の場合、または ``mask`` のビットが ``width`` の範囲外にある場合。 |

**時間計算量** — O(2^(width-k))。``k`` は ``mask`` の立っているビット数です。

**空間計算量** — すべての上位集合を保存せず、整数マスクを O(1) 個だけ使います。

**使用例**

```python
from cplib.mathematics import enumerate_supersets

list(enumerate_supersets(1, 2))  # => [1, 3]
```

## `enumerate_combinations`

[ソース](../subset.py#L206) · [AOJ · ITP2_11_D](../../../test/aoj/ITP2_11_D.test.py)

要素数が ``size`` の組合せをビットマスクで表し、整数値の昇順に列挙します。

```python
enumerate_combinations(width: int, size: int) -> Iterator[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `width` | `int` | 利用可能なビット位置の数。 |
| `size` | `int` | 選択する位置の数。 |

**生成する値**

立っているビットがちょうど ``size`` 個のマスク。size が [0, width] の範囲外なら何も生成せず、0 ならマスク 0 だけを生成します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``width`` が負の場合。 |

**時間計算量** — O(C(width, size))

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import enumerate_combinations

list(enumerate_combinations(4, 2))  # => [3, 5, 6, 9, 10, 12]
```

## `BitFlagSet`

[メソッド](#bitflagset-メソッド) · [ソース](../subset.py#L247) · [AOJ · ITP2_10_A](../../../test/aoj/ITP2_10_A.test.py) · [AOJ · ITP2_10_C](../../../test/aoj/ITP2_10_C.test.py) · [AOJ · ITP2_10_D](../../../test/aoj/ITP2_10_D.test.py)

1 個の Python 整数を内部表現に使う、可変の固定幅ビットフラグ集合。

```python
BitFlagSet(width: int, value: int = 0)
```

固定幅のフラグセットを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `width` | `int` | 管理対象のビット位置の数。 |
| `value` | `int` | 初期状態。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``width`` が負、または ``value`` が固定幅の範囲外の場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `width` | 管理するビット位置数。構築後に変更しないでください。 |
| `value` | 現在の状態を表す整数。width ビットに収まる必要があります。 |

**空間計算量** — O(ceil(width / word_size)) 個のワード。

**注意点**

O(1) と記載したメソッドは、幅が 1 ワードに収まることを前提とします。それより幅の広いマスクでは、整数のビット演算に O(ceil(width / word_size)) 時間かかります。メソッドを通じて値を変更する限り、指定したビット幅は保たれます。

**使用例**

```python
from cplib.mathematics import BitFlagSet

flags = BitFlagSet(5)
flags.set_bit(2)
flags.test(2), flags.value  # => (True, 4)
```

### `BitFlagSet` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`test`](#bitflagsettest) | ビットが設定されているかどうかを判定します。 | O(1) |
| [`set_bit`](#bitflagsetset_bit) | ビットを 1 つ立てます。 | O(1) |
| [`clear_bit`](#bitflagsetclear_bit) | ビットを 1 つ消します。 | O(1) |
| [`flip_bit`](#bitflagsetflip_bit) | ビットを反転します。 | O(1) |
| [`set_mask`](#bitflagsetset_mask) | ``mask`` に含まれるすべてのビットを立てます。 | O(1) |
| [`clear_mask`](#bitflagsetclear_mask) | ``mask`` に含まれるすべてのビットを消します。 | O(1) |
| [`flip_mask`](#bitflagsetflip_mask) | ``mask`` に含まれるすべてのビットを反転します。 | O(1) |
| [`all`](#bitflagsetall) | 選択したすべてのビットが立っているかを返します。 | O(1) |
| [`any`](#bitflagsetany) | 選択したビットに立っているものがあるかを返します。 | O(1) |
| [`none`](#bitflagsetnone) | 選択したビットに立っているものがないかを返します。 | O(1) |
| [`count`](#bitflagsetcount) | 選択したビットのうち、立っているビット数を数えます。 | O(width / word_size) |
| [`val`](#bitflagsetval) | 選択したビットを整数値として返します。 | O(1) |
| [`complement_value`](#bitflagsetcomplement_value) | 固定幅の範囲内でビット単位の補数を返します。 | O(1) |
| [`logical_left_shift_value`](#bitflagsetlogical_left_shift_value) | 固定幅の論理左シフト演算の結果を返します。 | O(1) |
| [`logical_right_shift_value`](#bitflagsetlogical_right_shift_value) | 論理右シフト演算の結果を返します。 | O(1) |
| [`to_binary`](#bitflagsetto_binary) | 現在の状態を固定幅のバイナリ文字列として返します。 | O(width) |

### `BitFlagSet.test`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L304)

```python
test(index: int) -> bool
```

ビットが設定されているかどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | ビット位置。 |

**戻り値** — ビットが立っていれば True、そうでなければ False。

**時間計算量** — O(1)

### `BitFlagSet.set_bit`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L320)

```python
set_bit(index: int) -> None
```

ビットを 1 つ立てます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | ビット位置。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 添字が固定幅の範囲外の場合。 |

**時間計算量** — O(1)

### `BitFlagSet.clear_bit`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L339)

```python
clear_bit(index: int) -> None
```

ビットを 1 つ消します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | ビット位置。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 添字が固定幅の範囲外の場合。 |

**時間計算量** — O(1)

### `BitFlagSet.flip_bit`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L358)

```python
flip_bit(index: int) -> None
```

ビットを反転します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `index` | `int` | ビット位置。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 添字が固定幅の範囲外の場合。 |

**時間計算量** — O(1)

### `BitFlagSet.set_mask`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L377)

```python
set_mask(mask: int) -> None
```

``mask`` に含まれるすべてのビットを立てます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int` | 立てるビットマスク。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | マスクが固定幅の範囲外にある場合。 |

**時間計算量** — O(1)

### `BitFlagSet.clear_mask`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L396)

```python
clear_mask(mask: int) -> None
```

``mask`` に含まれるすべてのビットを消します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int` | 消すビットマスク。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | マスクが固定幅の範囲外にある場合。 |

**時間計算量** — O(1)

### `BitFlagSet.flip_mask`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L415)

```python
flip_mask(mask: int) -> None
```

``mask`` に含まれるすべてのビットを反転します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int` | 反転するビットマスク。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | マスクが固定幅の範囲外にある場合。 |

**時間計算量** — O(1)

### `BitFlagSet.all`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L434)

```python
all(mask: int | None = None) -> bool
```

選択したすべてのビットが立っているかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int \| None` | 選択するビット。省略時は管理対象の全ビットを選択します。 |

**戻り値** — 選択したビットがすべて 1 なら True を返します。

**時間計算量** — O(1)

### `BitFlagSet.any`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L452)

```python
any(mask: int | None = None) -> bool
```

選択したビットに立っているものがあるかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int \| None` | 選択するビット。省略時は管理対象の全ビットを選択します。 |

**戻り値** — 選択したビットのうち少なくとも 1 つが 1 なら True を返します。

**時間計算量** — O(1)

### `BitFlagSet.none`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L470)

```python
none(mask: int | None = None) -> bool
```

選択したビットに立っているものがないかを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int \| None` | 選択するビット。省略時は管理対象の全ビットを選択します。 |

**戻り値** — 選択したビットがすべて 0 なら True を返します。

**時間計算量** — O(1)

### `BitFlagSet.count`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L488)

```python
count(mask: int | None = None) -> int
```

選択したビットのうち、立っているビット数を数えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int \| None` | 選択するビット。省略時は管理対象の全ビットを選択します。 |

**戻り値** — 選択したビットのうち、値が 1 のビットの個数。

**時間計算量** — O(width / word_size)

### `BitFlagSet.val`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L506)

```python
val(mask: int | None = None) -> int
```

選択したビットを整数値として返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mask` | `int \| None` | 選択するビット。省略時は管理対象の全ビットを選択します。 |

**戻り値** — ``value & mask``.

**時間計算量** — O(1)

### `BitFlagSet.complement_value`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L524)

```python
complement_value() -> int
```

固定幅の範囲内でビット単位の補数を返します。

**戻り値** — ``~value`` を ``width`` ビットに制限した値。

**時間計算量** — O(1)

### `BitFlagSet.logical_left_shift_value`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L536)

```python
logical_left_shift_value(shift: int = 1) -> int
```

固定幅の論理左シフト演算の結果を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `shift` | `int` | シフトする位置の数。 |

**戻り値** — ``(value << shift)`` を ``width`` ビット幅にマスク処理します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``shift`` が負の場合。 |

**時間計算量** — O(1)

### `BitFlagSet.logical_right_shift_value`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L558)

```python
logical_right_shift_value(shift: int = 1) -> int
```

論理右シフト演算の結果を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `shift` | `int` | シフトする位置の数。 |

**戻り値** — ``value >> shift``.

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``shift`` が負の場合。 |

**時間計算量** — O(1)

### `BitFlagSet.to_binary`

[BitFlagSet のメソッド](#bitflagset-メソッド) · [ソース](../subset.py#L578)

```python
to_binary() -> str
```

現在の状態を固定幅のバイナリ文字列として返します。

**戻り値** — ``width`` 桁にゼロ埋めした二進表記。

**時間計算量** — O(width)

**空間計算量** — O(width)

## `BitwiseAndConvolution`

[メソッド](#bitwiseandconvolution-メソッド) · [ソース](../subset.py#L594)

ゼータ変換とメビウス変換によるビット単位 AND 畳み込み。

ビット単位の AND に関する畳み込みを計算します。`j & k = i` を満たすすべての組 (j, k) に対する `arr1[j] * arr2[k]` の総和を result[i] とします。

```python
class BitwiseAndConvolution
```

| 属性 | 説明 |
| --- | --- |
| `_mod` | 変換に使う法。 |

**空間計算量** — ``O(1)``

**計算量の記号**

n はビット数です。各入力配列と出力配列の長さは ``2^n`` です。

**使用例**

```python
from cplib.mathematics import BitwiseAndConvolution

BitwiseAndConvolution.convolution(2, [1, 2, 3, 4], [0, 1, 0, 0])  # => [4, 6, 0, 0]
```

### `BitwiseAndConvolution` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#bitwiseandconvolutionset_mod) | すべての部分集合畳み込み演算で使う法を設定します。 | O(1) |
| [`get_mod`](#bitwiseandconvolutionget_mod) | 現在の法を返します。 | O(1) |
| [`zeta`](#bitwiseandconvolutionzeta) | AND 畳み込みのゼータ変換を計算します。 | ``O(n 2^n)`` |
| [`mobius`](#bitwiseandconvolutionmobius) | メビウス変換（ゼータ変換の逆変換）を計算します。 | ``O(n 2^n)`` |
| [`convolution`](#bitwiseandconvolutionconvolution) | 2 つの配列のビット単位 AND 畳み込みを計算します。 | ``O(n 2^n)`` |

### `BitwiseAndConvolution.set_mod`

[BitwiseAndConvolution のメソッド](#bitwiseandconvolution-メソッド) · [ソース](../subset.py#L618)

```python
BitwiseAndConvolution.set_mod(mod: int) -> None
```

すべての部分集合畳み込み演算で使う法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 算術演算に使う正の法。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — O(1)

### `BitwiseAndConvolution.get_mod`

[BitwiseAndConvolution のメソッド](#bitwiseandconvolution-メソッド) · [ソース](../subset.py#L639)

```python
BitwiseAndConvolution.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在の算術演算に使われている正の法。

**時間計算量** — O(1)

### `BitwiseAndConvolution.zeta`

[BitwiseAndConvolution のメソッド](#bitwiseandconvolution-メソッド) · [ソース](../subset.py#L652)

```python
BitwiseAndConvolution.zeta(n: int, arr: list[int]) -> list[int]
```

AND 畳み込みのゼータ変換を計算します。

i ⊆ j を満たすすべての j に対する arr[j] の総和を zeta[i] とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr` | `list[int]` | 長さ 2^n の配列を入力します。 |

**戻り値** — 入力配列のゼータ変換。get_mod() を法として剰余を取ります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または入力の長さが 2**n と異なる場合。 |

**使用例**

```python
from cplib.mathematics import BitwiseAndConvolution

# zeta[00] = arr[00] + arr[01] + arr[10] + arr[11] = 1 + 2 + 3 + 4 = 10
# zeta[01] = arr[01] + arr[11] = 2 + 4 = 6
# zeta[10] = arr[10] + arr[11] = 3 + 4 = 7
# zeta[11] = arr[11] = 4
BitwiseAndConvolution.zeta(2, [1, 2, 3, 4])  # => [10, 6, 7, 4]
```

**時間計算量** — ``O(n 2^n)``

**空間計算量** — O(2^n)

### `BitwiseAndConvolution.mobius`

[BitwiseAndConvolution のメソッド](#bitwiseandconvolution-メソッド) · [ソース](../subset.py#L694)

```python
BitwiseAndConvolution.mobius(n: int, arr: list[int]) -> list[int]
```

メビウス変換（ゼータ変換の逆変換）を計算します。

i ⊆ j を満たすすべての j に対する `(-1)^(|j| - |i|) * arr[j]` の総和を mobius[i] とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr` | `list[int]` | 長さ 2^n の配列を入力します。 |

**戻り値** — 入力配列のメビウス変換結果。結果は get_mod() で指定された法で計算されます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または入力の長さが 2**n と異なる場合。 |

**使用例**

```python
from cplib.mathematics import BitwiseAndConvolution

# Inverse of the zeta transform example
BitwiseAndConvolution.mobius(2, [10, 6, 7, 4])  # => [1, 2, 3, 4]
```

**時間計算量** — ``O(n 2^n)``

**空間計算量** — O(2^n)

### `BitwiseAndConvolution.convolution`

[BitwiseAndConvolution のメソッド](#bitwiseandconvolution-メソッド) · [ソース](../subset.py#L733)

```python
BitwiseAndConvolution.convolution(n: int, arr1: list[int], arr2: list[int]) -> list[int]
```

2 つの配列のビット単位 AND 畳み込みを計算します。

`j & k = i` を満たすすべての組 (j, k) に対する `arr1[j] * arr2[k]` の総和を result[i] とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr1` | `list[int]` | 長さ 2^n の 1 つ目の入力配列。 |
| `arr2` | `list[int]` | 長さ 2^n の 2 つ目の入力配列。 |

**戻り値** — arr1 と arr2 の AND 畳み込み。get_mod() を法として剰余を取ります。

**注意点**

ゼータ変換とメビウス変換を使い、次の手順で計算します。
1. 両方の配列にゼータ変換を適用します。
2. 要素ごとの積
3. メビウス変換を適用して結果を得ます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または入力の長さが 2**n と異なる場合。 |

**使用例**

```python
from cplib.mathematics import BitwiseAndConvolution

BitwiseAndConvolution.convolution(2, [1, 2, 3, 4], [5, 6, 7, 8])  # => [103, 52, 73, 32]
```

**時間計算量** — ``O(n 2^n)``

**空間計算量** — O(2^n)

## `BitwiseOrConvolution`

[メソッド](#bitwiseorconvolution-メソッド) · [ソース](../subset.py#L774)

ゼータ変換とメビウス変換によるビット単位 OR 畳み込み。

ビット単位の OR に関する畳み込みを計算します。`j | k = i` を満たすすべての組 (j, k) に対する `arr1[j] * arr2[k]` の総和を result[i] とします。

```python
class BitwiseOrConvolution
```

| 属性 | 説明 |
| --- | --- |
| `_mod` | 変換に使う法。 |

**空間計算量** — ``O(1)``

**計算量の記号**

n はビット数です。各入力配列と出力配列の長さは ``2^n`` です。

**使用例**

```python
from cplib.mathematics import BitwiseOrConvolution

BitwiseOrConvolution.convolution(2, [1, 2, 3, 4], [0, 1, 0, 0])  # => [0, 3, 0, 7]
```

### `BitwiseOrConvolution` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#bitwiseorconvolutionset_mod) | すべての部分集合畳み込み演算で使う法を設定します。 | O(1) |
| [`get_mod`](#bitwiseorconvolutionget_mod) | 現在の法を返します。 | O(1) |
| [`zeta`](#bitwiseorconvolutionzeta) | OR 畳み込みのゼータ変換を計算します。 | ``O(n 2^n)`` |
| [`mobius`](#bitwiseorconvolutionmobius) | メビウス変換（ゼータ変換の逆変換）を計算します。 | ``O(n 2^n)`` |
| [`convolution`](#bitwiseorconvolutionconvolution) | 2 つの配列のビット単位 OR 畳み込みを計算します。 | ``O(n 2^n)`` |

### `BitwiseOrConvolution.set_mod`

[BitwiseOrConvolution のメソッド](#bitwiseorconvolution-メソッド) · [ソース](../subset.py#L798)

```python
BitwiseOrConvolution.set_mod(mod: int) -> None
```

すべての部分集合畳み込み演算で使う法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 算術演算に使う正の法。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — O(1)

### `BitwiseOrConvolution.get_mod`

[BitwiseOrConvolution のメソッド](#bitwiseorconvolution-メソッド) · [ソース](../subset.py#L819)

```python
BitwiseOrConvolution.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在の算術演算に使われている正の法。

**時間計算量** — O(1)

### `BitwiseOrConvolution.zeta`

[BitwiseOrConvolution のメソッド](#bitwiseorconvolution-メソッド) · [ソース](../subset.py#L832)

```python
BitwiseOrConvolution.zeta(n: int, arr: list[int]) -> list[int]
```

OR 畳み込みのゼータ変換を計算します。

j ⊆ i を満たすすべての j に対する arr[j] の総和を zeta[i] とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr` | `list[int]` | 長さ 2^n の配列を入力します。 |

**戻り値** — 入力配列のゼータ変換。get_mod() を法として剰余を取ります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または入力の長さが 2**n と異なる場合。 |

**使用例**

```python
from cplib.mathematics import BitwiseOrConvolution

# zeta[00] = arr[00] = 1
# zeta[01] = arr[00] + arr[01] = 1 + 2 = 3
# zeta[10] = arr[00] + arr[10] = 1 + 3 = 4
# zeta[11] = arr[00] + arr[01] + arr[10] + arr[11] = 1 + 2 + 3 + 4 = 10
BitwiseOrConvolution.zeta(2, [1, 2, 3, 4])  # => [1, 3, 4, 10]
```

**時間計算量** — ``O(n 2^n)``

**空間計算量** — O(2^n)

### `BitwiseOrConvolution.mobius`

[BitwiseOrConvolution のメソッド](#bitwiseorconvolution-メソッド) · [ソース](../subset.py#L874)

```python
BitwiseOrConvolution.mobius(n: int, arr: list[int]) -> list[int]
```

メビウス変換（ゼータ変換の逆変換）を計算します。

j ⊆ i を満たすすべての j に対する `(-1)^(|i| - |j|) * arr[j]` の総和を mobius[i] とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr` | `list[int]` | 長さ 2^n の配列を入力します。 |

**戻り値** — 入力配列のメビウス変換結果。結果は get_mod() で指定された法で計算されます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または入力の長さが 2**n と異なる場合。 |

**使用例**

```python
from cplib.mathematics import BitwiseOrConvolution

# mobius[00] = arr[00] = 1
# mobius[01] = arr[01] - arr[00] = 3 - 1 = 2
# mobius[10] = arr[10] - arr[00] = 4 - 1 = 3
# mobius[11] = arr[11] - arr[01] - arr[10] + arr[00] = 10 - 3 - 4 + 1 = 4
BitwiseOrConvolution.mobius(2, [1, 3, 4, 10])  # => [1, 2, 3, 4]
```

**時間計算量** — ``O(n 2^n)``

**空間計算量** — O(2^n)

### `BitwiseOrConvolution.convolution`

[BitwiseOrConvolution のメソッド](#bitwiseorconvolution-メソッド) · [ソース](../subset.py#L916)

```python
BitwiseOrConvolution.convolution(n: int, arr1: list[int], arr2: list[int]) -> list[int]
```

2 つの配列のビット単位 OR 畳み込みを計算します。

`j | k = i` を満たすすべての組 (j, k) に対する `arr1[j] * arr2[k]` の総和を result[i] とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr1` | `list[int]` | 長さ 2^n の 1 つ目の入力配列。 |
| `arr2` | `list[int]` | 長さ 2^n の 2 つ目の入力配列。 |

**戻り値** — arr1 と arr2 の OR 畳み込み。get_mod() を法として剰余を取ります。

**注意点**

ゼータ変換とメビウス変換を使い、次の手順で計算します。
1. 両方の配列にゼータ変換を適用します。
2. 要素ごとの積
3. メビウス変換を適用して結果を得ます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または入力の長さが 2**n と異なる場合。 |

**使用例**

```python
from cplib.mathematics import BitwiseOrConvolution

BitwiseOrConvolution.convolution(2, [1, 2, 3, 4], [5, 6, 7, 8])  # => [5, 28, 43, 184]
```

**時間計算量** — ``O(n 2^n)``

**空間計算量** — O(2^n)

## `BitwiseXorConvolution`

[メソッド](#bitwisexorconvolution-メソッド) · [ソース](../subset.py#L957) · [Library Checker · bitwise_xor_convolution](../../../test/library_checker/bitwise_xor_convolution.test.py)

ウォルシュ・アダマール変換によるビット単位 XOR 畳み込み。

ビット単位の XOR に関する畳み込みを計算します。`j ^ k = i` を満たすすべての組 (j, k) に対する `arr1[j] * arr2[k]` の総和を result[i] とします。

```python
class BitwiseXorConvolution
```

| 属性 | 説明 |
| --- | --- |
| `_mod` | 変換に使う法。 |

**空間計算量** — ``O(1)``

**計算量の記号**

n はビット数です。各入力配列と出力配列の長さは ``2^n`` です。

**使用例**

```python
from cplib.mathematics import BitwiseXorConvolution

BitwiseXorConvolution.convolution(2, [1, 2, 3, 4], [0, 1, 0, 0])  # => [2, 1, 4, 3]
```

### `BitwiseXorConvolution` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#bitwisexorconvolutionset_mod) | すべての部分集合畳み込み演算で使う法を設定します。 | O(1) |
| [`get_mod`](#bitwisexorconvolutionget_mod) | 現在の法を返します。 | O(1) |
| [`hadamard`](#bitwisexorconvolutionhadamard) | ウォルシュ・アダマール変換を計算します。 | ``O(n 2^n)`` |
| [`convolution`](#bitwisexorconvolutionconvolution) | 2 つの配列の XOR 畳み込みを計算します。 | ``O(n 2^n)`` |

### `BitwiseXorConvolution.set_mod`

[BitwiseXorConvolution のメソッド](#bitwisexorconvolution-メソッド) · [ソース](../subset.py#L981)

```python
BitwiseXorConvolution.set_mod(mod: int) -> None
```

すべての部分集合畳み込み演算で使う法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 算術演算に使う正の法。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — O(1)

### `BitwiseXorConvolution.get_mod`

[BitwiseXorConvolution のメソッド](#bitwisexorconvolution-メソッド) · [ソース](../subset.py#L1002)

```python
BitwiseXorConvolution.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在の算術演算に使われている正の法。

**時間計算量** — O(1)

### `BitwiseXorConvolution.hadamard`

[BitwiseXorConvolution のメソッド](#bitwisexorconvolution-メソッド) · [ソース](../subset.py#L1015)

```python
BitwiseXorConvolution.hadamard(n: int, arr: list[int], *, mod: int | None = None) -> list[int]
```

ウォルシュ・アダマール変換を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr` | `list[int]` | 長さ 2^n の配列を入力します。 |
| `mod` | `int \| None` | この呼び出しだけで使う正の法。省略可能です。 |

**戻り値** — mod を法とするウォルシュ・アダマール変換の結果。既定の法は get_mod() です。

**注意点**

変換行列 H_n を次のように再帰的に定義します：H_0 = [1]、H_1 = [[1, 1], [1, -1]]、H_n = [[H_{n-1}, H_{n-1}], [H_{n-1}, -H_{n-1}]]。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負の場合、長さが 2**n と異なる場合、または mod が正でない場合。 |

**使用例**

```python
from cplib.mathematics import BitwiseXorConvolution

BitwiseXorConvolution.hadamard(2, [1, 2, 3, 4])  # => [10, 998244351, 998244349, 0]
```

**時間計算量** — ``O(n 2^n)``

**空間計算量** — O(2^n)

### `BitwiseXorConvolution.convolution`

[BitwiseXorConvolution のメソッド](#bitwisexorconvolution-メソッド) · [ソース](../subset.py#L1060)

```python
BitwiseXorConvolution.convolution(n: int, arr1: list[int], arr2: list[int]) -> list[int]
```

2 つの配列の XOR 畳み込みを計算します。

`j ^ k = i` を満たすすべての組 (j, k) に対する `arr1[j] * arr2[k]` の総和を result[i] とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr1` | `list[int]` | 長さ 2^n の 1 つ目の入力配列。 |
| `arr2` | `list[int]` | 長さ 2^n の 2 つ目の入力配列。 |

**戻り値** — arr1 と arr2 の XOR 畳み込み。get_mod() を法として剰余を取ります。

**注意点**

ウォルシュ・アダマール変換を使用します：
1. 両方の配列にアダマール変換を適用します。
2. 要素ごとの積
3. アダマール変換を適用し、正規化して結果を求めます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、入力長が 2**n と異なる、または入力長が法の下で可逆でない場合。n > 0 なら法は奇数でなければなりません。 |

**使用例**

```python
from cplib.mathematics import BitwiseXorConvolution

BitwiseXorConvolution.convolution(2, [1, 2, 3, 4], [5, 6, 7, 8])  # => [70, 68, 62, 60]
```

**時間計算量** — ``O(n 2^n)``

**空間計算量** — O(2^n)

## `enumerate_subsets_descending`

[ソース](../subset.py#L1107)

ビットマスクの部分集合を整数値の降順に列挙します。

```python
enumerate_subsets_descending(bit: int) -> Iterator[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `bit` | `int` | ビットマスク。 |

**生成する値** — ビットマスクのすべての部分集合を**降順**に列挙します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | bit が負の場合。 |

**使用例**

```python
from cplib.mathematics import enumerate_subsets_descending

# Subsets: 101, 100, 001, 000
list(enumerate_subsets_descending(5))  # 5 = 0b101  => [5, 4, 1, 0]
```

**戻り値** — ``bit`` のすべての部分集合を降順に列挙します。

**時間計算量** — ``O(2^k)``。``k = popcount(bit)``。

**空間計算量** — ``O(1)``

## `SubsetConvolution`

[メソッド](#subsetconvolution-メソッド) · [ソース](../subset.py#L1143) · [Library Checker · exp_of_set_power_series](../../../test/library_checker/exp_of_set_power_series.test.py) · [Library Checker · log_of_set_power_series](../../../test/library_checker/log_of_set_power_series.test.py) · [Library Checker · subset_convolution](../../../test/library_checker/subset_convolution.test.py)

部分集合畳み込みと集合冪級数の指数関数・対数関数を計算します。

互いに素な集合の和集合に関する畳み込みを計算します。result[i] は、j ∩ k = ∅ かつ j ∪ k = i を満たすすべての組 (j, k) について arr1[j] * arr2[k] を合計した値です。

```python
class SubsetConvolution
```

| 属性 | 説明 |
| --- | --- |
| `_mod` | 変換に使う法。 |

**空間計算量** — ``O(1)``

**計算量の記号**

n はビット数です。各入力配列と出力配列の長さは ``2^n`` です。

**使用例**

```python
from cplib.mathematics import SubsetConvolution

SubsetConvolution.convolution(2, [1, 2, 3, 4], [0, 1, 0, 0])  # => [0, 1, 0, 3]
```

### `SubsetConvolution` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#subsetconvolutionset_mod) | すべての部分集合畳み込み演算で使う法を設定します。 | O(1) |
| [`get_mod`](#subsetconvolutionget_mod) | 現在の法を返します。 | O(1) |
| [`convolution`](#subsetconvolutionconvolution) | 2 つの配列の部分集合畳み込みを計算します。 | ``O(n^2 2^n)`` |
| [`exp`](#subsetconvolutionexp) | 各マスクが表す集合のすべての分割について、ブロックの重みの積を合計します。 | O((n + 1)^2 2^n) |
| [`log`](#subsetconvolutionlog) | exp の逆変換で、分割の重みの総和からブロックの重みを復元します。 | O((n + 1)^2 2^n) |

### `SubsetConvolution.set_mod`

[SubsetConvolution のメソッド](#subsetconvolution-メソッド) · [ソース](../subset.py#L1167)

```python
SubsetConvolution.set_mod(mod: int) -> None
```

すべての部分集合畳み込み演算で使う法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 算術演算に使う正の法。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — O(1)

### `SubsetConvolution.get_mod`

[SubsetConvolution のメソッド](#subsetconvolution-メソッド) · [ソース](../subset.py#L1188)

```python
SubsetConvolution.get_mod() -> int
```

現在の法を返します。

**戻り値** — 現在の算術演算に使われている正の法。

**時間計算量** — O(1)

### `SubsetConvolution.convolution`

[SubsetConvolution のメソッド](#subsetconvolution-メソッド) · [ソース](../subset.py#L1264)

```python
SubsetConvolution.convolution(n: int, arr1: list[int], arr2: list[int]) -> list[int]
```

2 つの配列の部分集合畳み込みを計算します。

`j ∩ k = ∅ かつ j ∪ k = i` を満たすすべての組 (j, k) に対する `arr1[j] * arr2[k]` の総和を result[i] とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr1` | `list[int]` | 長さ 2^n の 1 つ目の入力配列。 |
| `arr2` | `list[int]` | 長さ 2^n の 2 つ目の入力配列。 |

**戻り値** — arr1 と arr2 の部分集合畳み込み。get_mod() を法として剰余を取ります。

**注意点**

要素数別のゼータ変換とメビウス変換を使い、次の手順で計算します。
1. 両方の配列に要素数別のゼータ変換を適用します。
2. 同じ添字の値同士を掛け、要素数の和が同じ項を足し合わせます。
3. 要素数別のメビウス変換を適用して結果を求めます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または入力の長さが 2**n と異なる場合。 |

**使用例**

```python
from cplib.mathematics import SubsetConvolution

SubsetConvolution.convolution(2, [1, 2, 3, 4], [5, 6, 7, 8])  # => [5, 16, 22, 60]
```

**時間計算量** — ``O(n^2 2^n)``

**空間計算量** — O((n + 1) 2^n)

### `SubsetConvolution.exp`

[SubsetConvolution のメソッド](#subsetconvolution-メソッド) · [ソース](../subset.py#L1303)

```python
SubsetConvolution.exp(n: int, arr: list[int]) -> list[int]
```

各マスクが表す集合のすべての分割について、ブロックの重みの積を合計します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr` | `list[int]` | マスクを添字とし、空集合の係数が 0 のブロックの重み。 |

**戻り値** — get_mod() を法とする集合冪級数の指数関数。空分割の寄与は 1 です。

**注意点** — 階乗の逆元を使わず、合成数を法とする場合にも対応します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、長さが 2**n と異なる、または get_mod() を法として arr[0] が 0 でない場合。 |

**時間計算量** — O((n + 1)^2 2^n)

**空間計算量** — O((n + 1) 2^n)

**使用例**

```python
from cplib.mathematics import SubsetConvolution

SubsetConvolution.exp(2, [0, 2, 3, 5])  # => [1, 2, 3, 11]
```

### `SubsetConvolution.log`

[SubsetConvolution のメソッド](#subsetconvolution-メソッド) · [ソース](../subset.py#L1340)

```python
SubsetConvolution.log(n: int, arr: list[int]) -> list[int]
```

exp の逆変換で、分割の重みの総和からブロックの重みを復元します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | ビット数。 |
| `arr` | `list[int]` | マスクを添字とし、空集合の係数が 1 の分割の重みの総和。 |

**戻り値** — get_mod() を法とする集合冪級数の対数関数。空集合の係数は 0 です。

**注意点** — 階乗の逆元を使わず、合成数を法とする場合にも対応します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、長さが 2**n と異なる、または get_mod() を法として arr[0] が 1 でない場合。 |

**時間計算量** — O((n + 1)^2 2^n)

**空間計算量** — O((n + 1) 2^n)

**使用例**

```python
from cplib.mathematics import SubsetConvolution

SubsetConvolution.log(2, [1, 2, 3, 11])  # => [0, 2, 3, 5]
```
