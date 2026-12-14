<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.rational

[English](rational.md)

[パッケージガイド](../README.ja.md) · [ソース](../rational.py)

[`Rational`](#rational) · [`SternBrocotTree`](#sternbrocottree)

## `Rational`

[メソッド](#rational-メソッド) · [ソース](../rational.py#L11) · [Library Checker · rational_approximation](../../../test/library_checker/rational_approximation.test.py)

正確な有理数（正規化は遅延されます）。

分子と分母を保持し、ハッシュ計算や表示、中間値の増大を抑えるために必要になるまで正規化を遅延させます。分母が 0 のときは符号付き無限大を表します。分母の符号と無限大は直ちに正規化しますが、最大公約数での約分は遅延することがあります。正規化とハッシュの整合性を保つため、num と den は読み取り専用として扱ってください。Python の整数は任意精度です。内部のサイズのしきい値は約分のタイミングを決めるもので、数値の上限ではありません。

```python
Rational(num: int, den: int = 1, _should_normalize: bool = True)
```

有理数を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `num` | `int` | 分子。 |
| `den` | `int` | 分母。``0`` は符号付き無限大を表します。 |
| `_should_normalize` | `bool` | 即時正規化を行うかどうか。 |

**構築時間**

正規化する場合は ``O(log min(abs(num), abs(den)))``、それ以外は ``O(1)``。

| 属性 | 説明 |
| --- | --- |
| `num` | 分子。 |
| `den` | 分母。``0`` は符号付き無限大を表します。 |
| `_normalized` | ``num`` と ``den`` が正準形かどうか。 |

**空間計算量**

- ``O(1)``

**計算量の記号**

算術演算の計算量では Python の整数演算を定数時間とみなします。正規化には GCD 計算を 1 回使います。

**使用例**

```python
from cplib.mathematics import Rational

Rational(1, 2) + Rational(1, 3)  # => Rational(5, 6)
str(Rational(6, 8))  # => '3/4'
```

### `Rational` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`ensure_normalized`](#rationalensure_normalized) | 必要なら正規化し、この有理数が正規化済みであることを確認します。 | 正規化が必要なら ``O(log min(abs(num), abs(den)))``、それ以外は ``O(1)``。 |
| [`sign`](#rationalsign) | 有理数の符号を取得します。 | O(1) |
| [`bounded_floor`](#rationalbounded_floor) | 分子と分母の絶対値に上限を設けて、この値以下で最大の有理数を求めます。 | ``O(log max(abs(num), den))`` |
| [`bounded_ceil`](#rationalbounded_ceil) | 分子と分母の絶対値に上限を設けて、この値以上で最小の有理数を求めます。 | ``O(log max(abs(num), den))`` |
| [`reciprocal`](#rationalreciprocal) | 1/self を返します。self が 0 なら正の無限大、無限大なら 0 です。 | — |
| [`is_integer`](#rationalis_integer) | 値が有限の整数であるかどうかを判定します。 | — |
| [`is_finite`](#rationalis_finite) | 分母がゼロでないかどうかを判定します。 | — |
| [`from_string`](#rationalfrom_string) | 指数表記を含む有限小数を、浮動小数点数への丸めなしで解析します。 | — |
| [`to_decimal`](#rationalto_decimal) | 指定された有効桁数に丸めます。 | — |
| [`from_finite`](#rationalfrom_finite) | 有限の数を厳密に変換します。float の場合は 2 進浮動小数点数として格納された値を使います。 | 既存の Rational なら O(1)。それ以外は整数の比への変換と最大公約数の計算が 1 回ずつ必要です。 |
| [`as_integer_ratio`](#rationalas_integer_ratio) | 有限値を既約分数にしたときの分子と正の分母を返します。 | — |
| [`is_inf`](#rationalis_inf) | この値が符号付き無限大であるかどうかを判定します。 | O(1) |
| [`is_zero`](#rationalis_zero) | この値がゼロかどうかを判定して返します。 | O(1) |
| [`__add__`](#rational__add__) | 厳密な合計を返します。 | O(1) 回の整数演算に加え、途中の分子または分母の大きさがしきい値を超えた場合は最大公約数を 1 回計算します。 |
| [`__sub__`](#rational__sub__) | 正確な差を返します。 | O(1) 回の整数演算に加え、途中の分子または分母の大きさがしきい値を超えた場合は最大公約数を 1 回計算します。 |
| [`__mul__`](#rational__mul__) | 厳密な積を返します。 | O(1) 回の整数演算に加え、途中の分子または分母の大きさがしきい値を超えた場合は最大公約数を 1 回計算します。 |
| [`__truediv__`](#rational__truediv__) | 厳密な商を返します。 | O(1) 回の整数演算に加え、途中の分子または分母の大きさがしきい値を超えた場合は最大公約数を 1 回計算します。 |
| [`__rsub__`](#rational__rsub__) | — | — |
| [`__rtruediv__`](#rational__rtruediv__) | — | — |
| [`__floor__`](#rational__floor__) | — | — |
| [`__ceil__`](#rational__ceil__) | — | — |
| [`__int__`](#rational__int__) | — | — |
| [`__pow__`](#rational__pow__) | 負の指数の場合は逆数を用いて整数乗を計算します。 | — |
| [`__bool__`](#rational__bool__) | — | — |
| [`__abs__`](#rational__abs__) | — | — |
| [`__float__`](#rational__float__) | — | — |
| [`__eq__`](#rational__eq__) | — | — |
| [`__lt__`](#rational__lt__) | — | — |
| [`__le__`](#rational__le__) | — | — |
| [`__gt__`](#rational__gt__) | — | — |
| [`__ge__`](#rational__ge__) | — | — |
| [`__neg__`](#rational__neg__) | この値の符号を反転します。 | O(1) 回の整数演算。 |
| [`__str__`](#rational__str__) | 正規化された有理数の値をフォーマットします。 | O(1) の整数演算に加え、必要に応じて最大公約数（gcd）による正規化を実施。テキスト整形処理では、桁数に応じて追加の処理が発生します。 |
| [`__repr__`](#rational__repr__) | 正規のコンストラクタ表現をフォーマットします。 | O(1) の整数演算に加え、必要に応じて最大公約数（gcd）による正規化を実施。テキスト整形処理では、桁数に応じて追加の処理が発生します。 |
| [`__hash__`](#rational__hash__) | 正規化された有理数の値をハッシュ化します。 | 必要に応じた GCD 正規化を除き、O(1) 回の整数演算。 |

### `Rational.ensure_normalized`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L97)

```python
ensure_normalized() -> None
```

必要なら正規化し、この有理数が正規化済みであることを確認します。

有理数が正規化済みかを確認し、必要な場合だけ正規化します。正規化が必要か不明な場合、内部ルーチンを直接呼び出すより効率的です。

次の場合にこのメソッドを使います：
- num/den 属性に確実にアクセスしたい場合。
- 比較の前に正準形を保証したい場合。
- 有理数がすでに正規化されているか不明な場合。

**戻り値** — None。num と den は正準形に正規化されます。

**時間計算量**

正規化が必要なら ``O(log min(abs(num), abs(den)))``、それ以外は ``O(1)``。

### `Rational.sign`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L130)

```python
sign() -> int
```

有理数の符号を取得します。

**戻り値** — 負なら -1、0 なら 0、正なら 1。

**時間計算量** — O(1)

### `Rational.bounded_floor`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L186)

```python
bounded_floor(bound: int) -> 'Rational'
```

分子と分母の絶対値に上限を設けて、この値以下で最大の有理数を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `bound` | `int` | 解答の ``abs(num)`` および ``abs(den)`` に対する上限値。 |

**戻り値**

``r <= self`` かつ ``abs(r.num), abs(r.den) <= bound`` を満たす最大の有理数 ``r``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | bound < 1 の場合。符号付き無限大も有効な答えです。 |

**時間計算量** — ``O(log max(abs(num), den))``

### `Rational.bounded_ceil`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L211)

```python
bounded_ceil(bound: int) -> 'Rational'
```

分子と分母の絶対値に上限を設けて、この値以上で最小の有理数を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `bound` | `int` | 解答の ``abs(num)`` および ``abs(den)`` に対する上限値。 |

**戻り値**

``self <= r`` かつ ``abs(r.num), abs(r.den) <= bound`` を満たす最小の有理数 ``r``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | bound < 1 の場合。符号付き無限大も有効な答えです。 |

**時間計算量** — ``O(log max(abs(num), den))``

### `Rational.reciprocal`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L400)

```python
reciprocal() -> Rational
```

1/self を返します。self が 0 なら正の無限大、無限大なら 0 です。

### `Rational.is_integer`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L412)

```python
is_integer() -> bool
```

値が有限の整数であるかどうかを判定します。

### `Rational.is_finite`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L416)

```python
is_finite() -> bool
```

分母がゼロでないかどうかを判定します。

### `Rational.from_string`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L421)

```python
Rational.from_string(text: str) -> Rational
```

指数表記を含む有限小数を、浮動小数点数への丸めなしで解析します。

### `Rational.to_decimal`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L428)

```python
to_decimal(precision: int = 28) -> Decimal
```

指定された有効桁数に丸めます。

### `Rational.from_finite`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L448)

```python
Rational.from_finite(value: int | float | Rational) -> Rational
```

有限の数を厳密に変換します。float の場合は 2 進浮動小数点数として格納された値を使います。

**時間計算量** — 既存の Rational なら O(1)。それ以外は整数の比への変換と最大公約数の計算が 1 回ずつ必要です。

### `Rational.as_integer_ratio`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L462)

```python
as_integer_ratio() -> tuple[int, int]
```

有限値を既約分数にしたときの分子と正の分母を返します。

### `Rational.is_inf`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L555)

```python
is_inf() -> bool
```

この値が符号付き無限大であるかどうかを判定します。

**戻り値** — 正または負の無限大なら True を返します。

**時間計算量** — O(1)

### `Rational.is_zero`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L567)

```python
is_zero() -> bool
```

この値がゼロかどうかを判定して返します。

**戻り値** — 値が有限で 0 に等しければ True を返します。

**時間計算量** — O(1)

### `Rational.__add__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L236)

```python
__add__(other: object) -> 'Rational'
```

厳密な合計を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 有理数または整数のオペランド。 |

**戻り値** — 新しい有理数（符号付きの無限大の可能性あり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 符号が反対の無限大を加算した場合。 |

**時間計算量**

O(1) 回の整数演算に加え、途中の分子または分母の大きさがしきい値を超えた場合は最大公約数を 1 回計算します。

### `Rational.__sub__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L271)

```python
__sub__(other: object) -> 'Rational'
```

正確な差を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 有理数または整数のオペランド。 |

**戻り値** — 新しい有理数（符号付きの無限大の可能性あり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 同符号の無限大同士を減算した場合。 |

**時間計算量**

O(1) 回の整数演算に加え、途中の分子または分母の大きさがしきい値を超えた場合は最大公約数を 1 回計算します。

### `Rational.__mul__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L306)

```python
__mul__(other: object) -> 'Rational'
```

厳密な積を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 有理数または整数のオペランド。 |

**戻り値** — 新しい有理数（符号付きの無限大の可能性あり）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ゼロに無限大を乗じた場合。 |

**時間計算量**

O(1) 回の整数演算に加え、途中の分子または分母の大きさがしきい値を超えた場合は最大公約数を 1 回計算します。

### `Rational.__truediv__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L334)

```python
__truediv__(other: object) -> 'Rational'
```

厳密な商を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `object` | 有理数または整数のオペランド。 |

**戻り値**

新しい Rational を返します。有限非零値を 0 で割ると符号付き無限大になります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 演算が 0/0、inf/0、または inf/inf の場合。 |

**時間計算量**

O(1) 回の整数演算に加え、途中の分子または分母の大きさがしきい値を超えた場合は最大公約数を 1 回計算します。

### `Rational.__rsub__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L377)

```python
__rsub__(other: object) -> Rational
```

### `Rational.__rtruediv__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L382)

```python
__rtruediv__(other: object) -> Rational
```

### `Rational.__floor__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L387)

```python
__floor__() -> int
```

### `Rational.__ceil__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L392)

```python
__ceil__() -> int
```

### `Rational.__int__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L397)

```python
__int__() -> int
```

### `Rational.__pow__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L404)

```python
__pow__(exponent: int) -> Rational
```

負の指数の場合は逆数を用いて整数乗を計算します。

### `Rational.__bool__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L436)

```python
__bool__() -> bool
```

### `Rational.__abs__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L439)

```python
__abs__() -> Rational
```

### `Rational.__float__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L442)

```python
__float__() -> float
```

### `Rational.__eq__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L469)

```python
__eq__(other: object) -> bool
```

### `Rational.__lt__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L478)

```python
__lt__(other: object) -> bool
```

### `Rational.__le__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L487)

```python
__le__(other: object) -> bool
```

### `Rational.__gt__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L496)

```python
__gt__(other: object) -> bool
```

### `Rational.__ge__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L505)

```python
__ge__(other: object) -> bool
```

### `Rational.__neg__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L514)

```python
__neg__() -> 'Rational'
```

この値の符号を反転します。

**戻り値** — 符号を反転した新しい有理数。

**時間計算量** — O(1) 回の整数演算。

### `Rational.__str__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L525)

```python
__str__() -> str
```

正規化された有理数の値をフォーマットします。

**戻り値** — 整数、分子/分母、または inf / -inf の文字列表現。

**時間計算量**

O(1) の整数演算に加え、必要に応じて最大公約数（gcd）による正規化を実施。テキスト整形処理では、桁数に応じて追加の処理が発生します。

### `Rational.__repr__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L542)

```python
__repr__() -> str
```

正規のコンストラクタ表現をフォーマットします。

**戻り値** — Rational(numerator, denominator) 形式の文字列。

**時間計算量**

O(1) の整数演算に加え、必要に応じて最大公約数（gcd）による正規化を実施。テキスト整形処理では、桁数に応じて追加の処理が発生します。

### `Rational.__hash__`

[Rational のメソッド](#rational-メソッド) · [ソース](../rational.py#L579)

```python
__hash__() -> int
```

正規化された有理数の値をハッシュ化します。

**戻り値** — 整数のハッシュ値。等しい Rational 値は同じハッシュ値になります。

**時間計算量** — 必要に応じた GCD 正規化を除き、O(1) 回の整数演算。

## `SternBrocotTree`

[メソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L597) · [Library Checker · stern_brocot_tree](../../../test/library_checker/stern_brocot_tree.test.py)

正の有理数からなるシュテルン・ブロコット木におけるノード。

根は ``1/1`` です。各ノードは部分木が占める開区間と、根からの経路をランレングス符号化した列を保持します。

```python
SternBrocotTree(num: int | Rational = 1, den: int = 1)
```

正の有限有理数からシュテルン・ブロコット木のノードを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `num` | `int \| Rational` | 分子、または ``Rational`` 型の値。 |
| `den` | `int` | ``num`` が整数の場合の分母。 |

**構築時間** — ``O(log max(num, den))``

| 属性 | 説明 |
| --- | --- |
| `_left` | 部分木の開区間の左端。 |
| `_right` | 部分木の開区間の右端。 |
| `_path` | 根からの経路をランレングス圧縮したもの。 |
| `_depth` | 根からの総経路長。 |

**空間計算量** — 経路内で同じ向きが連続する区間の個数を ``k`` として ``O(k)``。

**計算量の記号**

``k`` は経路内で同じ向きが連続する区間の個数、``d`` は根からの深さです。

**使用例**

```python
from cplib.mathematics import SternBrocotTree

tree = SternBrocotTree(3, 2)
tree.value()  # => Rational(3, 2)
```

### `SternBrocotTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_path`](#sternbrocottreefrom_path) | ランレングス符号化された経路からノードを作成します。 | ``O(len(path))`` |
| [`value`](#sternbrocottreevalue) | このノードに対応する有理数を返します。 | ``O(1)`` |
| [`range`](#sternbrocottreerange) | このノードの部分木が占める開区間を返します。 | ``O(1)`` |
| [`path`](#sternbrocottreepath) | 根からのランレングス符号化された経路を返します。 | ``O(k)``。``k`` は方向の連続区間の個数です。 |
| [`depth`](#sternbrocottreedepth) | 根 ``1/1`` からの距離を返します。 | ``O(1)`` |
| [`move_down`](#sternbrocottreemove_down) | 同じ方向への移動を繰り返し、このノードを下へ移動します。 | ``O(1)`` |
| [`move_up`](#sternbrocottreemove_up) | このノードを根方向に移動します。 | ``O(k)``。``k`` は削除した連続方向区間の個数です。 |
| [`ancestor`](#sternbrocottreeancestor) | 根から指定した深さにある祖先を返します。 | この経路内で同じ向きが連続する区間の個数を ``k`` として ``O(k)``。 |
| [`lca`](#sternbrocottreelca) | シュテルン・ブロコット木の 2 ノードの最近共通祖先を求めます。 | ``O(k)``。``k`` は共通経路の連続方向区間の個数です。 |
| [`is_ancestor_of`](#sternbrocottreeis_ancestor_of) | このノードが ``other`` の祖先かを判定します。 | ``O(1)`` |
| [`is_descendant_of`](#sternbrocottreeis_descendant_of) | このノードが ``other`` の子孫かを調べます。 | ``O(1)`` |
| [`hops`](#sternbrocottreehops) | 2 つのノード間の木上の距離を返します。 | ``O(k)``。``k`` は共通経路の連続方向区間の個数です。 |

### `SternBrocotTree.from_path`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L648)

```python
SternBrocotTree.from_path(path: Sequence[tuple[str, int]]) -> 'SternBrocotTree'
```

ランレングス符号化された経路からノードを作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `path` | `Sequence[tuple[str, int]]` | 根からの移動を表す ``('L' or 'R', count)`` のリスト。 |

**戻り値** — ``path`` に従って到達したノード。

**時間計算量** — ``O(len(path))``

### `SternBrocotTree.value`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L679)

```python
value() -> Rational
```

このノードに対応する有理数を返します。

**戻り値** — 部分木の区間の両端から求めたメディアント（分子同士、分母同士を足して得られる分数）。

**時間計算量** — ``O(1)``

### `SternBrocotTree.range`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L691)

```python
range() -> tuple[Rational, Rational]
```

このノードの部分木が占める開区間を返します。

**戻り値** — 部分木の区間の左端と右端。

**時間計算量** — ``O(1)``

### `SternBrocotTree.path`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L703)

```python
path() -> list[tuple[str, int]]
```

根からのランレングス符号化された経路を返します。

**戻り値** — ``1/1`` からの移動を表す ``('L' or 'R', count)`` のリスト。

**時間計算量** — ``O(k)``。``k`` は方向の連続区間の個数です。

### `SternBrocotTree.depth`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L715)

```python
depth() -> int
```

根 ``1/1`` からの距離を返します。

**戻り値** — 根からの辺移動回数。

**時間計算量** — ``O(1)``

### `SternBrocotTree.move_down`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L727)

```python
move_down(direction: str, count: int = 1) -> None
```

同じ方向への移動を繰り返し、このノードを下へ移動します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `direction` | `str` | ``'L'`` は左の子、``'R'`` は右の子です。 |
| `count` | `int` | 繰り返し移動する回数。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 方向が L または R でない場合、またはカウントが負の場合。 |

**時間計算量** — ``O(1)``

### `SternBrocotTree.move_up`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L774)

```python
move_up(count: int = 1) -> bool
```

このノードを根方向に移動します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `count` | `int` | 上方向への移動回数。 |

**戻り値**

移動が有効だった場合は ``True``、無効だった場合は ``False`` となり、このノードはそのまま変更されません。

**時間計算量** — ``O(k)``。``k`` は削除した連続方向区間の個数です。

### `SternBrocotTree.ancestor`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L817)

```python
ancestor(depth: int) -> 'SternBrocotTree | None'
```

根から指定した深さにある祖先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `depth` | `int` | 目標の深さ。根 ``1/1`` の深さは ``0`` です。 |

**戻り値** — 祖先ノード、または ``depth`` がこのパスの範囲外の場合は ``None``。

**時間計算量** — この経路内で同じ向きが連続する区間の個数を ``k`` として ``O(k)``。

### `SternBrocotTree.lca`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L836)

```python
SternBrocotTree.lca(a: 'SternBrocotTree', b: 'SternBrocotTree') -> 'SternBrocotTree'
```

シュテルン・ブロコット木の 2 ノードの最近共通祖先を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `'SternBrocotTree'` | 最初のノード。 |
| `b` | `'SternBrocotTree'` | 第 2 ノード。 |

**戻り値** — ``a`` と ``b`` の最近共通祖先。

**時間計算量** — ``O(k)``。``k`` は共通経路の連続方向区間の個数です。

### `SternBrocotTree.is_ancestor_of`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L860)

```python
is_ancestor_of(other: 'SternBrocotTree') -> bool
```

このノードが ``other`` の祖先かを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'SternBrocotTree'` | 子孫候補。 |

**戻り値** — ``other`` がこのノードの部分木にある場合に ``True``。

**時間計算量** — ``O(1)``

### `SternBrocotTree.is_descendant_of`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L876)

```python
is_descendant_of(other: 'SternBrocotTree') -> bool
```

このノードが ``other`` の子孫かを調べます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'SternBrocotTree'` | 祖先候補。 |

**戻り値** — このノードが ``other`` の部分木にある場合に ``True``。

**時間計算量** — ``O(1)``

### `SternBrocotTree.hops`

[SternBrocotTree のメソッド](#sternbrocottree-メソッド) · [ソース](../rational.py#L892)

```python
SternBrocotTree.hops(a: 'SternBrocotTree', b: 'SternBrocotTree') -> int
```

2 つのノード間の木上の距離を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `'SternBrocotTree'` | 最初のノード。 |
| `b` | `'SternBrocotTree'` | 第 2 ノード。 |

**戻り値** — ``a`` と ``b`` の間の経路上にある辺の数。

**時間計算量** — ``O(k)``。``k`` は共通経路の連続方向区間の個数です。
