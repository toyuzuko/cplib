<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.floating

[English](floating.md)

[パッケージガイド](../README.ja.md) · [ソース](../floating.py)

[`FloatDouble`](#floatdouble)

## `FloatDouble`

[メソッド](#floatdouble-メソッド) · [ソース](../floating.py#L49)

ダブルダブル精度の浮動小数点数。

値を ``hi + lo`` で表し、両成分には Python の float を使います。指数の範囲はおおむねそのままに、float 1 個で表すときより精度を高めます。オーバーフローやアンダーフローが起きにくい範囲では、およそ 106 ビットの仮数精度を目標とします。正しく丸められる保証はありません。結果が非正規化数になると、増えた精度が徐々に失われます。オーバーフロー時は符号付き無限大になります。NaN はどの値とも等しくなく、NaN との順序比較は常に偽です。0 で割るとエラーになります。

整数から構築する場合は、整数を丸めた上位成分と、その丸め誤差を丸めた下位成分を保持します。算術演算の整数オペランドも同様に変換します。整数との比較では、相手の整数を丸めず、保持した 2 成分の正確な和と比較します。float 2 個で表せる精度には限りがあるため、整数を常に厳密に表せるとは限りません。float() と str() の結果の精度は float 1 個分で、repr() は両成分を含めます。hi や lo を直接変更しないでください。

以下の計算量では固定幅の浮動小数点演算を数えます。任意精度整数の変換や比較はビット長にも依存します。

```python
FloatDouble(value: float | int | 'FloatDouble' = 0.0, lo: float = 0.0)
```

ダブルダブル精度の浮動小数点数を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `value` | `float \| int \| 'FloatDouble'` | 浮動小数点数、整数、または別の FloatDouble。整数の丸め誤差は float 2 個で表せる精度まで保持します。 |
| `lo` | `float` | 浮動小数点数値の下位部分。値が FloatDouble の場合は無視されます。無限大や NaN は浮動小数点加算規則に従います。 |

| 例外 | 説明 |
| --- | --- |
| `OverflowError` | 整数値が大きすぎて浮動小数点数に変換できない場合。 |

**構築時間** — 浮動小数点数の入力では O(1)。整数からの変換にはビット長に応じた時間がかかります。

| 属性 | 説明 |
| --- | --- |
| `hi` | 上位の浮動小数点成分。 |
| `lo` | 丸め誤差を補正する浮動小数点成分。 |

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import FloatDouble

float(FloatDouble(1) + 0.5)  # => 1.5
```

### `FloatDouble` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_parts`](#floatdoublefrom_parts) | 上位部と下位部から値を構築します。 | O(1) |
| [`from_string`](#floatdoublefrom_string) | 有限小数を解析し、厳密な残差を下位成分に丸めて格納します。 | — |
| [`as_integer_ratio`](#floatdoubleas_integer_ratio) | 2 つの成分の和を厳密に表す既約分数を返します。 | — |
| [`sqrt`](#floatdoublesqrt) | 平方根を返します。 | O(1) |
| [`__format__`](#floatdouble__format__) | .18f や .30g などの小数書式で両成分を整形します。 | — |
| [`__float__`](#floatdouble__float__) | 最も近い Python の浮動小数点数値を返します。 | — |
| [`__repr__`](#floatdouble__repr__) | 浮動小数点の両成分を表現します。 | — |
| [`__str__`](#floatdouble__str__) | 通常の浮動小数点精度で値を文字列にします。 | — |
| [`__bool__`](#floatdouble__bool__) | 値がゼロでないかどうかをテストします。 | — |
| [`__pos__`](#floatdouble__pos__) | — | — |
| [`__neg__`](#floatdouble__neg__) | — | — |
| [`__abs__`](#floatdouble__abs__) | — | — |
| [`__add__`](#floatdouble__add__) | 合計を返します。 | O(1) |
| [`__radd__`](#floatdouble__radd__) | — | — |
| [`__sub__`](#floatdouble__sub__) | 差を返します。 | O(1) |
| [`__rsub__`](#floatdouble__rsub__) | — | — |
| [`__mul__`](#floatdouble__mul__) | 積を返します。 | O(1) |
| [`__rmul__`](#floatdouble__rmul__) | — | — |
| [`__truediv__`](#floatdouble__truediv__) | 商を返します。 | O(1) |
| [`__rtruediv__`](#floatdouble__rtruediv__) | — | — |
| [`__pow__`](#floatdouble__pow__) | 整数乗を返します。 | O(log(abs(exponent) + 1)) |
| [`__eq__`](#floatdouble__eq__) | — | — |
| [`__lt__`](#floatdouble__lt__) | — | — |
| [`__le__`](#floatdouble__le__) | — | — |
| [`__gt__`](#floatdouble__gt__) | — | — |
| [`__ge__`](#floatdouble__ge__) | — | — |

### `FloatDouble.from_parts`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L115)

```python
FloatDouble.from_parts(hi: float, lo: float) -> 'FloatDouble'
```

上位部と下位部から値を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `hi` | `float` | 上位の浮動小数点成分。 |
| `lo` | `float` | 丸め誤差を補正する浮動小数点成分。 |

**戻り値** — 正規化済みのダブルダブル精度の値。

**時間計算量** — O(1)

**空間計算量** — O(1)

### `FloatDouble.from_string`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L134)

```python
FloatDouble.from_string(text: str) -> FloatDouble
```

有限小数を解析し、厳密な残差を下位成分に丸めて格納します。

### `FloatDouble.as_integer_ratio`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L146)

```python
as_integer_ratio() -> tuple[int, int]
```

2 つの成分の和を厳密に表す既約分数を返します。

### `FloatDouble.sqrt`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L394)

```python
sqrt() -> 'FloatDouble'
```

平方根を返します。

**戻り値**

この値の平方根。正の無限大と NaN は伝播し、符号付きゼロは保持されます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | この値が負の場合。 |

**時間計算量** — O(1)

### `FloatDouble.__format__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L156)

```python
__format__(spec: str) -> str
```

.18f や .30g などの小数書式で両成分を整形します。

### `FloatDouble.__float__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L168)

```python
__float__() -> float
```

最も近い Python の浮動小数点数値を返します。

**戻り値** — hi と lo の和を丸めて返します。ゼロの符号は保持します。

### `FloatDouble.__repr__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L179)

```python
__repr__() -> str
```

浮動小数点の両成分を表現します。

**戻り値** — 各成分の精度を保つ FloatDouble(hi, lo) 形式の文字列。

### `FloatDouble.__str__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L190)

```python
__str__() -> str
```

通常の浮動小数点精度で値を文字列にします。

**戻り値** — str(float(self))。両成分を確認するには repr(self) を使います。

### `FloatDouble.__bool__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L201)

```python
__bool__() -> bool
```

値がゼロでないかどうかをテストします。

**戻り値** — 符号付きゼロなら False、それ以外（NaN を含む）なら True。

### `FloatDouble.__pos__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L227)

```python
__pos__() -> 'FloatDouble'
```

### `FloatDouble.__neg__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L230)

```python
__neg__() -> 'FloatDouble'
```

### `FloatDouble.__abs__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L233)

```python
__abs__() -> 'FloatDouble'
```

### `FloatDouble.__add__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L236)

```python
__add__(other: float | int | 'FloatDouble') -> 'FloatDouble'
```

合計を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `float \| int \| 'FloatDouble'` | 加算する値。 |

**戻り値** — ``self + other``.

**時間計算量** — O(1)

### `FloatDouble.__radd__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L258)

```python
__radd__(other: float | int | 'FloatDouble') -> 'FloatDouble'
```

### `FloatDouble.__sub__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L261)

```python
__sub__(other: float | int | 'FloatDouble') -> 'FloatDouble'
```

差を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `float \| int \| 'FloatDouble'` | 減算する値。 |

**戻り値** — ``self - other``.

**時間計算量** — O(1)

### `FloatDouble.__rsub__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L283)

```python
__rsub__(other: float | int | 'FloatDouble') -> 'FloatDouble'
```

### `FloatDouble.__mul__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L289)

```python
__mul__(other: float | int | 'FloatDouble') -> 'FloatDouble'
```

積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `float \| int \| 'FloatDouble'` | 乗算する値。 |

**戻り値** — ``self * other``.

**時間計算量** — O(1)

### `FloatDouble.__rmul__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L316)

```python
__rmul__(other: float | int | 'FloatDouble') -> 'FloatDouble'
```

### `FloatDouble.__truediv__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L319)

```python
__truediv__(other: float | int | 'FloatDouble') -> 'FloatDouble'
```

商を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `float \| int \| 'FloatDouble'` | 除数。 |

**戻り値** — ``self / other``.

| 例外 | 説明 |
| --- | --- |
| `ZeroDivisionError` | ``other`` が 0 の場合。 |

**時間計算量** — O(1)

### `FloatDouble.__rtruediv__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L358)

```python
__rtruediv__(other: float | int | 'FloatDouble') -> 'FloatDouble'
```

### `FloatDouble.__pow__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L364)

```python
__pow__(exponent: int) -> 'FloatDouble'
```

整数乗を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `exponent` | `int` | 整数指数。 |

**戻り値** — ``self ** exponent``.

| 例外 | 説明 |
| --- | --- |
| `TypeError` | 指数が整数の添字として解釈できない場合。 |
| `ZeroDivisionError` | 底が 0 で指数が負の場合。 |

**時間計算量** — O(log(abs(exponent) + 1))

### `FloatDouble.__eq__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L452)

```python
__eq__(other: object) -> bool
```

### `FloatDouble.__lt__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L458)

```python
__lt__(other: float | int | FloatDouble) -> bool
```

### `FloatDouble.__le__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L464)

```python
__le__(other: float | int | FloatDouble) -> bool
```

### `FloatDouble.__gt__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L470)

```python
__gt__(other: float | int | FloatDouble) -> bool
```

### `FloatDouble.__ge__`

[FloatDouble のメソッド](#floatdouble-メソッド) · [ソース](../floating.py#L476)

```python
__ge__(other: float | int | FloatDouble) -> bool
```
