<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.bigint

[English](bigint.md)

[パッケージガイド](../README.ja.md) · [ソース](../bigint.py)

[`BigInt`](#bigint) · [`BigIntHex`](#biginthex)

## `BigInt`

[メソッド](#bigint-メソッド) · [ソース](../bigint.py#L6)

任意精度整数の実装。

任意のサイズの整数を基数表記で扱うためのクラスです。基本的な算術演算をサポートしており、精度管理も自動的に行います。

```python
BigInt(value: 'int | str | BigInt' = 0)
```

<details><summary>問題の解答例 (9)</summary>

- [AOJ · NTL_2_A](../../../test/aoj/NTL_2_A.test.py)
- [AOJ · NTL_2_B](../../../test/aoj/NTL_2_B.test.py)
- [AOJ · NTL_2_C](../../../test/aoj/NTL_2_C.test.py)
- [AOJ · NTL_2_D](../../../test/aoj/NTL_2_D.test.py)
- [AOJ · NTL_2_E](../../../test/aoj/NTL_2_E.test.py)
- [AOJ · NTL_2_F](../../../test/aoj/NTL_2_F.test.py)
- [Library Checker · addition_of_big_integers](../../../test/library_checker/addition_of_big_integers.test.py)
- [Library Checker · division_of_big_integers](../../../test/library_checker/division_of_big_integers.test.py)
- [Library Checker · multiplication_of_big_integers](../../../test/library_checker/multiplication_of_big_integers.test.py)

</details>

複数の入力型から BigInt を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `'int \| str \| BigInt'` | 初期化する値。整数、文字列表現、または別の BigInt を指定できます。既定値は 0 です。10 進整数文字列には前後の空白と任意の符号を含められ、その後に ASCII 数字が続きます。アンダースコアは使えません。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 文字列が有効な 10 進整数でない場合。 |

**構築時間** — O(n)

**初期化の例**

```python
from cplib.mathematics import BigInt

print(BigInt(123))  # => 123
print(BigInt("-456789"))  # => -456789
print(BigInt(BigInt(100)))  # => 100
```

| 属性 | 説明 |
| --- | --- |
| `sign` | 格納された整数の符号（``1`` または ``-1``）。 |
| `digits` | リトルエンディアン順の ``BASE`` 進数の桁。 |

**使用例**

```python
from cplib.mathematics import BigInt

a = BigInt("123456789012345678901234567890")
b = BigInt("987654321098765432109876543210")
c = a + b
print(c)  # => 1111111110111111111011111111100
d = a * b
print(str(d)[:20] + "...")  # First 20 digits  => 12193263113702179522...
```

**注意点**

内部表現には BASE_DIGITS（既定値 9）桁の基数を使います。乗算時に内部桁数の合計が 128 を超える数では、CRT の範囲内ですべての係数を復元できる場合に NTT 畳み込みを使います。独自設定で桁幅を広げた場合は、厳密な筆算にフォールバックします。桁幅はクラス全体の設定であり、変更しても既存オブジェクトは変換されません。sign や digits を直接変更しないでください。

**空間計算量** — ``O(n)``

**計算量の記号**

``n`` と ``m`` はそれぞれ被演算数を内部表現に用いる ``BASE`` 進数で表したときの桁数で、``N = max(n, m)``、``M(N)`` は ``N`` 桁の乗算コストです。

### `BigInt` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_base_digits`](#bigintset_base_digits) | 内部表現に使う基数の桁数を設定します。 | O(1) |
| [`from_digits`](#bigintfrom_digits) | 桁のリストと符号から直接 BigInt を構築します。 | O(n) |
| [`copy`](#bigintcopy) | この BigInt のディープコピーを作成します。 | O(n) |
| [`trunc_div`](#biginttrunc_div) | ``other`` で割り、商を 0 方向に丸めます。 | 小さい入力では O(nm)、大きい入力では O(M(N) log N)。桁幅は固定とみなします。 |
| [`__str__`](#bigint__str__) | BigInt を文字列表現に変換します。 | O(n) |
| [`__eq__`](#bigint__eq__) | 別の値との等価性をチェックします。 | O(max(n, m)) |
| [`__lt__`](#bigint__lt__) | この BigInt が別の値より小さいかを判定します。 | O(max(n, m)) |
| [`__neg__`](#bigint__neg__) | この BigInt の符号を反転した値を返します。 | O(n) |
| [`__abs__`](#bigint__abs__) | この BigInt の絶対値を返します。 | O(n) |
| [`__ne__`](#bigint__ne__) | — | — |
| [`__le__`](#bigint__le__) | — | — |
| [`__gt__`](#bigint__gt__) | — | — |
| [`__ge__`](#bigint__ge__) | — | — |
| [`__add__`](#bigint__add__) | この BigInt に別の値を加えます。 | O(max(n, m)) |
| [`__sub__`](#bigint__sub__) | この BigInt から別の値を引きます。 | O(max(n, m)) |
| [`__mul__`](#bigint__mul__) | この BigInt を別の値で乗算します。 | 被演算数が小さい場合や係数が CRT の範囲を超える場合は O(nm)。NTT 畳み込みを使える大きな積では O((n + m) log(n + m))。 |
| [`__divmod__`](#bigint__divmod__) | 除算の商と剰余を計算します。 | 小さい入力では O(nm)、大きい入力では O(M(N) log N)。桁幅は固定とみなします。 |
| [`__floordiv__`](#bigint__floordiv__) | 整数除算して切り下げます。 | 小さい入力では O(nm)、大きい入力では O(M(N) log N)。 |
| [`__mod__`](#bigint__mod__) | 床除算の剰余を返します。 | 小さい入力では O(nm)、大きい入力では O(M(N) log N)。 |

### `BigInt.set_base_digits`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L48)

```python
BigInt.set_base_digits(base: int) -> None
```

内部表現に使う基数の桁数を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `base` | `int` | 内部の各桁に使う 10 進数字の桁数。正の整数である必要があります。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | base が正の整数でない場合。 |

**注意点**

既存のインスタンスは変換されません。値を作る前に基数を変更し、再変更する前に古い値を破棄してください。既定では各桁 9 桁（基数 10^9）です。

**時間計算量** — O(1)

### `BigInt.from_digits`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L134)

```python
BigInt.from_digits(digits: list[int], sign: int = 1) -> 'BigInt'
```

桁のリストと符号から直接 BigInt を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `digits` | `list[int]` | 基数表記の桁を最下位から並べたリスト。各桁は [0, BASE) です。空リストは 0 を表します。 |
| `sign` | `int` | 数の符号（正なら 1、負なら -1）。既定値は 1。 |

**戻り値** — BigInt: 桁のコピーを保持する新しい値。0 の符号は 1 です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 桁の値または符号が指定可能な範囲外の場合。 |

**使用例**

```python
from cplib.mathematics import BigInt

print(BigInt.from_digits([456, 123], 1))  # 123 * BASE + 456  => 123000000456
print(BigInt.from_digits([789], -1))  # => -789
```

**時間計算量** — O(n)

### `BigInt.copy`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L168)

```python
copy() -> 'BigInt'
```

この BigInt のディープコピーを作成します。

**戻り値** — BigInt: 同じ値を持つ新しい BigInt オブジェクト。

**時間計算量** — O(n)

### `BigInt.trunc_div`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L726)

```python
trunc_div(other: 'int | str | BigInt') -> 'BigInt'
```

``other`` で割り、商を 0 方向に丸めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigInt'` | 除数。 |

**戻り値** — ゼロ方向に丸められた商。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | ``other`` が 0 の場合。 |

**時間計算量**

小さい入力では O(nm)、大きい入力では O(M(N) log N)。桁幅は固定とみなします。

**空間計算量** — O(N)

### `BigInt.__str__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L199)

```python
__str__()
```

BigInt を文字列表現に変換します。

**戻り値** — str: BigInt の 10 進表記。

**時間計算量** — O(n)

### `BigInt.__eq__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L213)

```python
__eq__(other: object) -> bool
```

別の値との等価性をチェックします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 比較する値。 |

**戻り値** — bool: 値が等しければ True、そうでなければ False。

**時間計算量** — O(max(n, m))

### `BigInt.__lt__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L232)

```python
__lt__(other: 'int | str | BigInt') -> bool
```

この BigInt が別の値より小さいかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigInt'` | 比較する値。 |

**戻り値** — bool: この値が other より小さければ True、そうでなければ False。

**時間計算量** — O(max(n, m))

### `BigInt.__neg__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L256)

```python
__neg__()
```

この BigInt の符号を反転した値を返します。

**戻り値** — BigInt: 符号が反転した新しい BigInt 値。

**時間計算量** — O(n)

### `BigInt.__abs__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L271)

```python
__abs__()
```

この BigInt の絶対値を返します。

**戻り値** — BigInt: 正の符号を持つ新しい BigInt。

**時間計算量** — O(n)

### `BigInt.__ne__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L285)

```python
__ne__(other: object) -> bool
```

### `BigInt.__le__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L287)

```python
__le__(other: 'int | str | BigInt') -> bool
```

### `BigInt.__gt__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L288)

```python
__gt__(other: 'int | str | BigInt')
```

### `BigInt.__ge__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L289)

```python
__ge__(other: 'int | str | BigInt')
```

### `BigInt.__add__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L291)

```python
__add__(other: 'int | str | BigInt') -> 'BigInt'
```

この BigInt に別の値を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigInt'` | 加算する値。 |

**戻り値** — BigInt: 加算結果を表す新しい BigInt 値。

**時間計算量** — O(max(n, m))

**使用例**

```python
from cplib.mathematics import BigInt

print(BigInt(123) + BigInt(456))  # => 579
print(BigInt("999999999999") + 1)  # => 1000000000000
```

### `BigInt.__sub__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L334)

```python
__sub__(other: 'int | str | BigInt') -> 'BigInt'
```

この BigInt から別の値を引きます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigInt'` | 減算する値。 |

**戻り値** — BigInt: 差分を表す新しい BigInt 値。

**時間計算量** — O(max(n, m))

**使用例**

```python
from cplib.mathematics import BigInt

print(BigInt(456) - BigInt(123))  # => 333
print(BigInt(100) - BigInt(200))  # => -100
```

### `BigInt.__mul__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L409)

```python
__mul__(other: 'int | str | BigInt') -> 'BigInt'
```

この BigInt を別の値で乗算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigInt'` | 乗算する値。 |

**戻り値** — BigInt: 積を表す新しい BigInt 値。

**時間計算量**

被演算数が小さい場合や係数が CRT の範囲を超える場合は O(nm)。NTT 畳み込みを使える大きな積では O((n + m) log(n + m))。

**使用例**

```python
from cplib.mathematics import BigInt

print(BigInt(123) * BigInt(456))  # => 56088
print(BigInt("123456789") * 2)  # => 246913578
```

**注意点**

内部桁の合計が 128 を超える数の乗算では、NTT 方式に自動で切り替えます。

### `BigInt.__divmod__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L547)

```python
__divmod__(other: 'int | str | BigInt') -> tuple['BigInt', 'BigInt']
```

除算の商と剰余を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigInt'` | 除数。 |

**戻り値**

self = other * q + r を満たす (q, r)。商 q は切り下げ、非零の余り r は other と同じ符号です。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | other が 0 の場合。 |

**時間計算量**

小さい入力では O(nm)、大きい入力では O(M(N) log N)。桁幅は固定とみなします。

### `BigInt.__floordiv__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L708)

```python
__floordiv__(other: 'int | str | BigInt') -> 'BigInt'
```

整数除算して切り下げます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigInt'` | 整数、BigInt、または有効な 10 進数の文字列。 |

**戻り値** — 床除算の商。0 方向への丸めには trunc_div を使います。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | other が 0 の場合。 |

**時間計算量** — 小さい入力では O(nm)、大きい入力では O(M(N) log N)。

### `BigInt.__mod__`

[BigInt のメソッド](#bigint-メソッド) · [ソース](../bigint.py#L757)

```python
__mod__(other: 'int | str | BigInt') -> 'BigInt'
```

床除算の剰余を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigInt'` | 整数、BigInt、または有効な 10 進数の文字列。 |

**戻り値** — self - other * (self // other) を返します。余りが 0 でなければ、その符号は other と同じです。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | other が 0 の場合。 |

**時間計算量** — 小さい入力では O(nm)、大きい入力では O(M(N) log N)。

## `BigIntHex`

[メソッド](#biginthex-メソッド) · [ソース](../bigint.py#L776) · [Library Checker · addition_of_hex_big_integers](../../../test/library_checker/addition_of_hex_big_integers.test.py) · [Library Checker · division_of_hex_big_integers](../../../test/library_checker/division_of_hex_big_integers.test.py) · [Library Checker · multiplication_of_hex_big_integers](../../../test/library_checker/multiplication_of_hex_big_integers.test.py)

16 進表現を使う任意精度整数の実装。

二進基数表記で任意精度整数を扱うクラスです。内部では効率的な演算のため、2^BASE_BITS を基数とする桁を保持します。

```python
BigIntHex(value: 'int | str | BigIntHex' = 0)
```

整数、16 進文字列、または BigIntHex から BigIntHex を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `'int \| str \| BigIntHex'` | 整数、BigIntHex、または 16 進文字列。文字列は前後に空白を含められ、ASCII の 16 進数字の前に符号と 0x 接頭辞を任意で付けられます。アンダースコアは使えません。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 文字列が有効な 16 進整数でない場合。 |

**構築時間** — O(n)

| 属性 | 説明 |
| --- | --- |
| `sign` | 格納された整数の符号（``1`` または ``-1``）。 |
| `digits` | リトルエンディアン順の ``BASE`` 進数の桁。 |

**使用例**

```python
from cplib.mathematics import BigIntHex

a = BigIntHex("0x1234567890abcdef")
b = BigIntHex("0xfedcba9876543210")
c = a + b
print(c)  # => 0x11111111106ffffff
d = a * BigIntHex(16)  # Multiply by 16 (0x10)
print(d)  # => 0x1234567890abcdef0
```

**注意点**

このクラスでは内部表現に BASE_BITS ビットを使います（既定値 32）。ビット演算（&、|、^、<<、>>）は実装されていません。乗算時に内部桁数の合計が 128 を超える場合、CRT の範囲内ですべての係数を復元できれば NTT 畳み込みを使います。桁幅を独自に広げた場合は厳密な筆算にフォールバックします。桁幅はクラス全体の設定であり、変更しても既存オブジェクトは変換されません。sign や digits を直接変更しないでください。

**空間計算量** — ``O(n)``

**計算量の記号**

``n`` と ``m`` はそれぞれ被演算数を内部表現に用いる ``BASE`` 進数で表したときの桁数で、``N = max(n, m)``、``M(N)`` は ``N`` 桁の乗算コストです。

### `BigIntHex` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_base_bits`](#biginthexset_base_bits) | 16 進表現で使う内部桁あたりのビット数を設定します。 | O(1) |
| [`from_digits`](#biginthexfrom_digits) | リトルエンディアンの内部桁から 16 進整数を構築します。 | O(n) |
| [`copy`](#biginthexcopy) | 同じ値を持つ独立したコピーを返します。 | O(n) |
| [`trunc_div`](#biginthextrunc_div) | ``other`` で割り、商を 0 方向に丸めます。 | 小さい入力では O(nm)、大きい入力では O(M(N) log N)。桁幅は固定とみなします。 |
| [`__str__`](#biginthex__str__) | — | — |
| [`__eq__`](#biginthex__eq__) | — | — |
| [`__lt__`](#biginthex__lt__) | — | — |
| [`__ne__`](#biginthex__ne__) | — | — |
| [`__le__`](#biginthex__le__) | — | — |
| [`__gt__`](#biginthex__gt__) | — | — |
| [`__ge__`](#biginthex__ge__) | — | — |
| [`__neg__`](#biginthex__neg__) | — | — |
| [`__abs__`](#biginthex__abs__) | — | — |
| [`__add__`](#biginthex__add__) | 別の整数を加えます。 | O(max(n, m)) |
| [`__sub__`](#biginthex__sub__) | 別の整数を引きます。 | O(max(n, m)) |
| [`__mul__`](#biginthex__mul__) | 別の整数で乗算します。 | 通常は O(nm)、NTT を使える積では O((n + m) log(n + m))。 |
| [`__divmod__`](#biginthex__divmod__) | 負の無限大の方向に切り下げた商と、それに対応する余りを求めます。 | 小さい入力では O(nm)、大きい入力では O(M(N) log N)。 |
| [`__floordiv__`](#biginthex__floordiv__) | 整数除算して切り下げます。 | 小さい入力では O(nm)、大きい入力では O(M(N) log N)。 |
| [`__mod__`](#biginthex__mod__) | 床除算の剰余を返します。 | 小さい入力では O(nm)、大きい入力では O(M(N) log N)。 |
| [`__int__`](#biginthex__int__) | — | — |

### `BigIntHex.set_base_bits`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L820)

```python
BigIntHex.set_base_bits(bits: int) -> None
```

16 進表現で使う内部桁あたりのビット数を設定します。

各内部桁が 16 進数の整数個の桁に対応するように、``bits`` は ``4`` の正の倍数にします。既存のインスタンスは変換されません。新しい桁幅で値を構築する前に、この関数を呼び出してください。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `bits` | `int` | 内部桁の幅（ビット数）。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``bits`` が ``4`` の正の倍数でない場合。 |

**時間計算量** — O(1)

### `BigIntHex.from_digits`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L904)

```python
BigIntHex.from_digits(digits: list[int], sign: int = 1) -> 'BigIntHex'
```

リトルエンディアンの内部桁から 16 進整数を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `digits` | `list[int]` | 各桁は [0, BASE) の範囲です。空のリストは 0 を表します。 |
| `sign` | `int` | 1 または -1。 |

**戻り値** — 桁のコピーを保持する新しい値。0 の符号は 1 です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 桁の値または符号が指定可能な範囲外の場合。 |

**時間計算量** — O(n)

### `BigIntHex.copy`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L929)

```python
copy() -> 'BigIntHex'
```

同じ値を持つ独立したコピーを返します。

**戻り値** — 独自の桁リストを持つ BigIntHex。

**時間計算量** — O(n)

### `BigIntHex.trunc_div`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L1301)

```python
trunc_div(other: 'int | str | BigIntHex') -> 'BigIntHex'
```

``other`` で割り、商を 0 方向に丸めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigIntHex'` | 除数。 |

**戻り値** — ゼロ方向に丸められた商。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | ``other`` が 0 の場合。 |

**時間計算量**

小さい入力では O(nm)、大きい入力では O(M(N) log N)。桁幅は固定とみなします。

**空間計算量** — O(N)

### `BigIntHex.__str__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L952)

```python
__str__()
```

### `BigIntHex.__eq__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L960)

```python
__eq__(other: object) -> bool
```

### `BigIntHex.__lt__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L967)

```python
__lt__(other: 'int | str | BigIntHex') -> bool
```

### `BigIntHex.__ne__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L979)

```python
__ne__(other: object) -> bool
```

### `BigIntHex.__le__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L981)

```python
__le__(other: 'int | str | BigIntHex') -> bool
```

### `BigIntHex.__gt__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L982)

```python
__gt__(other: 'int | str | BigIntHex') -> bool
```

### `BigIntHex.__ge__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L983)

```python
__ge__(other: 'int | str | BigIntHex') -> bool
```

### `BigIntHex.__neg__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L985)

```python
__neg__()
```

### `BigIntHex.__abs__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L991)

```python
__abs__()
```

### `BigIntHex.__add__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L996)

```python
__add__(other: 'int | str | BigIntHex') -> 'BigIntHex'
```

別の整数を加えます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigIntHex'` | 整数、BigIntHex、または有効な 16 進文字列。 |

**戻り値** — self + other。

**時間計算量** — O(max(n, m))

### `BigIntHex.__sub__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L1029)

```python
__sub__(other: 'int | str | BigIntHex') -> 'BigIntHex'
```

別の整数を引きます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigIntHex'` | 整数、BigIntHex、または有効な 16 進文字列。 |

**戻り値** — self - other。

**時間計算量** — O(max(n, m))

### `BigIntHex.__mul__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L1076)

```python
__mul__(other: 'int | str | BigIntHex') -> 'BigIntHex'
```

別の整数で乗算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigIntHex'` | 整数、BigIntHex、または有効な 16 進文字列。 |

**戻り値** — self * other。

**時間計算量** — 通常は O(nm)、NTT を使える積では O((n + m) log(n + m))。

### `BigIntHex.__divmod__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L1168)

```python
__divmod__(other: 'int | str | BigIntHex') -> tuple['BigIntHex', 'BigIntHex']
```

負の無限大の方向に切り下げた商と、それに対応する余りを求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigIntHex'` | 整数、BigIntHex、または有効な 16 進文字列。 |

**戻り値**

self = other * q + r を満たす (q, r)。商 q は切り下げ、非零の余り r は other と同じ符号です。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | other が 0 の場合。 |

**時間計算量** — 小さい入力では O(nm)、大きい入力では O(M(N) log N)。

### `BigIntHex.__floordiv__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L1283)

```python
__floordiv__(other: 'int | str | BigIntHex') -> 'BigIntHex'
```

整数除算して切り下げます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigIntHex'` | 整数、BigIntHex、または有効な 16 進文字列。 |

**戻り値** — 床除算の商。0 方向への丸めには trunc_div を使います。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | other が 0 の場合。 |

**時間計算量** — 小さい入力では O(nm)、大きい入力では O(M(N) log N)。

### `BigIntHex.__mod__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L1332)

```python
__mod__(other: 'int | str | BigIntHex') -> 'BigIntHex'
```

床除算の剰余を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'int \| str \| BigIntHex'` | 整数、BigIntHex、または有効な 16 進文字列。 |

**戻り値** — self - other * (self // other) を返します。余りが 0 でなければ、その符号は other と同じです。

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | other が 0 の場合。 |

**時間計算量** — 小さい入力では O(nm)、大きい入力では O(M(N) log N)。

### `BigIntHex.__int__`

[BigIntHex のメソッド](#biginthex-メソッド) · [ソース](../bigint.py#L1350)

```python
__int__()
```
