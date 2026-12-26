<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.finite_field

[English](finite_field.md)

[パッケージガイド](../README.ja.md) · [ソース](../finite_field.py)

[`PrimeField`](#primefield) · [`BinaryExtensionField`](#binaryextensionfield) · [`BinaryField8`](#binaryfield8) · [`BinaryField16`](#binaryfield16) · [`BinaryField64`](#binaryfield64) · [`frobenius_orbit`](#frobenius_orbit) · [`field_minimal_polynomial`](#field_minimal_polynomial)

## `PrimeField`

[メソッド](#primefield-メソッド) · [ソース](../finite_field.py#L14)

整数の剰余を使って素体 GF(p) 上の演算を行います。

入力を p で割った余りに簡約します。素数判定には `PrimeFactor.is_prime` を使い、2⁶⁴ 未満では決定的、それ以上では確率的に判定します。

```python
PrimeField(p: int)
```

**空間計算量** — 体の元 O(1) 個分。

**使用例**

```python
from cplib.mathematics import PrimeField

f = PrimeField(7)
f.add(6, 2), f.divide(3, 2), f.sqrt(2)  # => (1, 5, 3)
```

### `PrimeField` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#primefieldadd) | 剰余同士を加算します。 | 算術演算 O(1) 回。 |
| [`subtract`](#primefieldsubtract) | 体の上で a から b を引きます。 | 算術演算 O(1) 回。 |
| [`multiply`](#primefieldmultiply) | 剰余同士を乗算します。 | 算術演算 O(1) 回。 |
| [`square`](#primefieldsquare) | 体の元の二乗を求めます。 | 乗算 1 回。 |
| [`pow`](#primefieldpow) | a の非負整数乗を求めます。`0**0` は 1 とします。 | 体演算 O(log(n+2)) 回。 |
| [`inv`](#primefieldinv) | 0 以外の元の逆元を求めます。 | 算術演算 O(log p) 回。 |
| [`divide`](#primefielddivide) | a を 0 でない b で割ります。 | 逆元の計算と乗算を各 1 回。 |
| [`sqrt`](#primefieldsqrt) | 非負の平方根のうち小さい方を返します。存在しない場合は -1 を返します。 | `tonelli_shanks` と同じ。 |
| [`frobenius`](#primefieldfrobenius) | フロベニウス写像を k 回適用します。素体では恒等写像です。 | 算術演算 O(1) 回。 |
| [`trace`](#primefieldtrace) | 素体へのトレースを返します。ここでは元自身です。 | 算術演算 O(1) 回。 |
| [`norm`](#primefieldnorm) | 素体へのノルムを返します。ここでは元自身です。 | 算術演算 O(1) 回。 |

### `PrimeField.add`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L37)

```python
add(a: int, b: int) -> int
```

剰余同士を加算します。

**時間計算量** — 算術演算 O(1) 回。

### `PrimeField.subtract`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L45)

```python
subtract(a: int, b: int) -> int
```

体の上で a から b を引きます。

**時間計算量** — 算術演算 O(1) 回。

### `PrimeField.multiply`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L53)

```python
multiply(a: int, b: int) -> int
```

剰余同士を乗算します。

**時間計算量** — 算術演算 O(1) 回。

### `PrimeField.square`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L61)

```python
square(a: int) -> int
```

体の元の二乗を求めます。

**時間計算量** — 乗算 1 回。

### `PrimeField.pow`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L69)

```python
pow(a: int, n: int) -> int
```

a の非負整数乗を求めます。`0**0` は 1 とします。

**時間計算量** — 体演算 O(log(n+2)) 回。

### `PrimeField.inv`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L80)

```python
inv(a: int) -> int
```

0 以外の元の逆元を求めます。0 を渡すと `ZeroDivisionError` が発生します。

**時間計算量** — 算術演算 O(log p) 回。

### `PrimeField.divide`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L90)

```python
divide(a: int, b: int) -> int
```

a を 0 でない b で割ります。

**時間計算量** — 逆元の計算と乗算を各 1 回。

### `PrimeField.sqrt`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L98)

```python
sqrt(a: int) -> int
```

非負の平方根のうち小さい方を返します。存在しない場合は -1 を返します。

**時間計算量** — `tonelli_shanks` と同じ。

### `PrimeField.frobenius`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L107)

```python
frobenius(a: int, k: int = 1) -> int
```

フロベニウス写像を k 回適用します。素体では恒等写像です。

**時間計算量** — 算術演算 O(1) 回。

### `PrimeField.trace`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L116)

```python
trace(a: int) -> int
```

素体へのトレースを返します。ここでは元自身です。

**時間計算量** — 算術演算 O(1) 回。

### `PrimeField.norm`

[PrimeField のメソッド](#primefield-メソッド) · [ソース](../finite_field.py#L124)

```python
norm(a: int) -> int
```

素体へのノルムを返します。ここでは元自身です。

**時間計算量** — 算術演算 O(1) 回。

## `BinaryExtensionField`

[メソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L133)

2 元体上の既約多項式を指定して GF(2^degree) 上の演算を行います。

ビット i が X^i の係数を表します。法には最高次のビットを含めます。入力値は下位 degree ビットだけを使います。加算と減算はどちらも XOR です。可約な法を指定すると構築時に例外が発生します。

```python
BinaryExtensionField(degree: int, modulus: int)
```

**時間計算量** — 既約性の判定にシフトと XOR を O(degree²) 回。

**空間計算量** — O(degree) ビット。

**使用例**

```python
from cplib.mathematics import BinaryExtensionField

f = BinaryExtensionField(3, 0b1011)
f.multiply(4, 2), f.divide(3, 2)  # => (3, 4)
```

### `BinaryExtensionField` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#binaryextensionfieldadd) | 体の 2 元の和または差を求めます。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |
| [`multiply`](#binaryextensionfieldmultiply) | 多項式を法として簡約し、体の 2 元の積を求めます。 | シフトと XOR を O(degree) 回。 |
| [`square`](#binaryextensionfieldsquare) | 体の元の二乗を求めます。 | 乗算 1 回。 |
| [`pow`](#binaryextensionfieldpow) | a の非負整数乗を求めます。`0**0` は 1 とします。 | 体演算 O(log(n+2)) 回。 |
| [`inv`](#binaryextensionfieldinv) | 0 以外の元の逆元を求めます。 | シフトと XOR を O(degree) 回。 |
| [`divide`](#binaryextensionfielddivide) | a を 0 でない b で割ります。 | 逆元の計算と乗算を各 1 回。 |
| [`subtract`](#binaryextensionfieldsubtract) | 体の上で a から b を引きます。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |
| [`frobenius`](#binaryextensionfieldfrobenius) | 二乗を k 回繰り返します。 | 体演算 O(degree) 回。 |
| [`sqrt`](#binaryextensionfieldsqrt) | フロベニウス写像の逆写像で一意な平方根を求めます。 | 体演算 O(degree) 回。 |
| [`trace`](#binaryextensionfieldtrace) | すべての共役元の XOR を取り、GF(2) への絶対トレースを返します。 | 体演算 O(degree) 回。 |
| [`norm`](#binaryextensionfieldnorm) | GF(2) への絶対ノルムを返します。0 以外の元では 1 です。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |

### `BinaryExtensionField.add`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L174)

```python
add(a: int, b: int) -> int
```

体の 2 元の和または差を求めます。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

### `BinaryExtensionField.multiply`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L182)

```python
multiply(a: int, b: int) -> int
```

多項式を法として簡約し、体の 2 元の積を求めます。

**時間計算量** — シフトと XOR を O(degree) 回。

### `BinaryExtensionField.square`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L200)

```python
square(a: int) -> int
```

体の元の二乗を求めます。

**時間計算量** — 乗算 1 回。

### `BinaryExtensionField.pow`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L208)

```python
pow(a: int, n: int) -> int
```

a の非負整数乗を求めます。`0**0` は 1 とします。

**時間計算量** — 体演算 O(log(n+2)) 回。

### `BinaryExtensionField.inv`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L225)

```python
inv(a: int) -> int
```

0 以外の元の逆元を求めます。0 を渡すと `ZeroDivisionError` が発生します。

**時間計算量** — シフトと XOR を O(degree) 回。

### `BinaryExtensionField.divide`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L244)

```python
divide(a: int, b: int) -> int
```

a を 0 でない b で割ります。

**時間計算量** — 逆元の計算と乗算を各 1 回。

### `BinaryExtensionField.subtract`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L252)

```python
subtract(a: int, b: int) -> int
```

体の上で a から b を引きます。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

### `BinaryExtensionField.frobenius`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L260)

```python
frobenius(a: int, k: int = 1) -> int
```

二乗を k 回繰り返します。k が負のときは逆写像を適用します。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryExtensionField.sqrt`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L271)

```python
sqrt(a: int) -> int
```

フロベニウス写像の逆写像で一意な平方根を求めます。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryExtensionField.trace`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L279)

```python
trace(a: int) -> int
```

すべての共役元の XOR を取り、GF(2) への絶対トレースを返します。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryExtensionField.norm`

[BinaryExtensionField のメソッド](#binaryextensionfield-メソッド) · [ソース](../finite_field.py#L292)

```python
norm(a: int) -> int
```

GF(2) への絶対ノルムを返します。0 以外の元では 1 です。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

## `BinaryField8`

[メソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L460)

法を 0x11D とし、バイト単位の積の表を使う GF(2^8) です。

```python
class BinaryField8
```

**空間計算量** — 積の表に 64 KiB、対数表と冪の表に O(256) 要素。

**使用例**

```python
from cplib.mathematics import BinaryField8

BinaryField8.multiply(128, 2)  # => 29
```

### `BinaryField8` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`multiply`](#binaryfield8multiply) | 共有する積の表を使い、下位 1 バイト同士を乗算します。 | 初回のみ O(256²) の準備を行い、以降は O(1)。 |
| [`add`](#binaryfield8add) | 体の 2 元の和または差を求めます。 | O(1) |
| [`square`](#binaryfield8square) | 体の元の二乗を求めます。 | 表の初期化後は O(1)。 |
| [`inv`](#binaryfield8inv) | 0 以外の元の逆元を求めます。 | 表の初期化後は O(1)。 |
| [`divide`](#binaryfield8divide) | a を 0 でない b で割ります。 | 表の初期化後は O(1)。 |
| [`pow`](#binaryfield8pow) | a の非負整数乗を求めます。`0**0` は 1 とします。 | 初期化後、指数が機械語長に収まる場合は O(1)。 |
| [`subtract`](#binaryfield8subtract) | 体の上で a から b を引きます。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |
| [`frobenius`](#binaryfield8frobenius) | 二乗を k 回繰り返します。 | 体演算 O(degree) 回。 |
| [`sqrt`](#binaryfield8sqrt) | フロベニウス写像の逆写像で一意な平方根を求めます。 | 体演算 O(degree) 回。 |
| [`trace`](#binaryfield8trace) | すべての共役元の XOR を取り、GF(2) への絶対トレースを返します。 | 体演算 O(degree) 回。 |
| [`norm`](#binaryfield8norm) | GF(2) への絶対ノルムを返します。0 以外の元では 1 です。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |

### `BinaryField8.multiply`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L478)

```python
BinaryField8.multiply(a: int, b: int) -> int
```

共有する積の表を使い、下位 1 バイト同士を乗算します。

**時間計算量** — 初回のみ O(256²) の準備を行い、以降は O(1)。

### `BinaryField8.add`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L392)

```python
BinaryField8.add(a: int, b: int) -> int
```

体の 2 元の和または差を求めます。

**時間計算量** — O(1)

### `BinaryField8.square`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L413)

```python
BinaryField8.square(a: int) -> int
```

体の元の二乗を求めます。

**時間計算量** — 表の初期化後は O(1)。

### `BinaryField8.inv`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L422)

```python
BinaryField8.inv(a: int) -> int
```

0 以外の元の逆元を求めます。0 を渡すと `ZeroDivisionError` が発生します。

**時間計算量** — 表の初期化後は O(1)。

### `BinaryField8.divide`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L435)

```python
BinaryField8.divide(a: int, b: int) -> int
```

a を 0 でない b で割ります。

**時間計算量** — 表の初期化後は O(1)。

### `BinaryField8.pow`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L444)

```python
BinaryField8.pow(a: int, n: int) -> int
```

a の非負整数乗を求めます。`0**0` は 1 とします。

**時間計算量** — 初期化後、指数が機械語長に収まる場合は O(1)。

### `BinaryField8.subtract`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L313)

```python
BinaryField8.subtract(a: int, b: int) -> int
```

体の上で a から b を引きます。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

### `BinaryField8.frobenius`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L322)

```python
BinaryField8.frobenius(a: int, k: int = 1) -> int
```

二乗を k 回繰り返します。k が負のときは逆写像を適用します。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField8.sqrt`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L334)

```python
BinaryField8.sqrt(a: int) -> int
```

フロベニウス写像の逆写像で一意な平方根を求めます。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField8.trace`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L343)

```python
BinaryField8.trace(a: int) -> int
```

すべての共役元の XOR を取り、GF(2) への絶対トレースを返します。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField8.norm`

[BinaryField8 のメソッド](#binaryfield8-メソッド) · [ソース](../finite_field.py#L357)

```python
BinaryField8.norm(a: int) -> int
```

GF(2) への絶対ノルムを返します。0 以外の元では 1 です。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

## `BinaryField16`

[メソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L495)

法を 0x1100B とし、対数表を使う GF(2^16) です。

```python
class BinaryField16
```

**空間計算量** — O(65536) 要素。初回の使用時に構築します。

**使用例**

```python
from cplib.mathematics import BinaryField16

BinaryField16.multiply(32768, 2)  # => 4107
```

### `BinaryField16` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#binaryfield16add) | 体の 2 元の和または差を求めます。 | O(1) |
| [`multiply`](#binaryfield16multiply) | 対数表と冪の表を使って乗算します。 | 表の初期化後は O(1)。 |
| [`square`](#binaryfield16square) | 体の元の二乗を求めます。 | 表の初期化後は O(1)。 |
| [`inv`](#binaryfield16inv) | 0 以外の元の逆元を求めます。 | 表の初期化後は O(1)。 |
| [`divide`](#binaryfield16divide) | a を 0 でない b で割ります。 | 表の初期化後は O(1)。 |
| [`pow`](#binaryfield16pow) | a の非負整数乗を求めます。`0**0` は 1 とします。 | 初期化後、指数が機械語長に収まる場合は O(1)。 |
| [`subtract`](#binaryfield16subtract) | 体の上で a から b を引きます。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |
| [`frobenius`](#binaryfield16frobenius) | 二乗を k 回繰り返します。 | 体演算 O(degree) 回。 |
| [`sqrt`](#binaryfield16sqrt) | フロベニウス写像の逆写像で一意な平方根を求めます。 | 体演算 O(degree) 回。 |
| [`trace`](#binaryfield16trace) | すべての共役元の XOR を取り、GF(2) への絶対トレースを返します。 | 体演算 O(degree) 回。 |
| [`norm`](#binaryfield16norm) | GF(2) への絶対ノルムを返します。0 以外の元では 1 です。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |

### `BinaryField16.add`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L392)

```python
BinaryField16.add(a: int, b: int) -> int
```

体の 2 元の和または差を求めます。

**時間計算量** — O(1)

### `BinaryField16.multiply`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L401)

```python
BinaryField16.multiply(a: int, b: int) -> int
```

対数表と冪の表を使って乗算します。

**時間計算量** — 表の初期化後は O(1)。

### `BinaryField16.square`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L413)

```python
BinaryField16.square(a: int) -> int
```

体の元の二乗を求めます。

**時間計算量** — 表の初期化後は O(1)。

### `BinaryField16.inv`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L422)

```python
BinaryField16.inv(a: int) -> int
```

0 以外の元の逆元を求めます。0 を渡すと `ZeroDivisionError` が発生します。

**時間計算量** — 表の初期化後は O(1)。

### `BinaryField16.divide`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L435)

```python
BinaryField16.divide(a: int, b: int) -> int
```

a を 0 でない b で割ります。

**時間計算量** — 表の初期化後は O(1)。

### `BinaryField16.pow`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L444)

```python
BinaryField16.pow(a: int, n: int) -> int
```

a の非負整数乗を求めます。`0**0` は 1 とします。

**時間計算量** — 初期化後、指数が機械語長に収まる場合は O(1)。

### `BinaryField16.subtract`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L313)

```python
BinaryField16.subtract(a: int, b: int) -> int
```

体の上で a から b を引きます。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

### `BinaryField16.frobenius`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L322)

```python
BinaryField16.frobenius(a: int, k: int = 1) -> int
```

二乗を k 回繰り返します。k が負のときは逆写像を適用します。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField16.sqrt`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L334)

```python
BinaryField16.sqrt(a: int) -> int
```

フロベニウス写像の逆写像で一意な平方根を求めます。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField16.trace`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L343)

```python
BinaryField16.trace(a: int) -> int
```

すべての共役元の XOR を取り、GF(2) への絶対トレースを返します。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField16.norm`

[BinaryField16 のメソッド](#binaryfield16-メソッド) · [ソース](../finite_field.py#L357)

```python
BinaryField16.norm(a: int) -> int
```

GF(2) への絶対ノルムを返します。0 以外の元では 1 です。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

## `BinaryField64`

[メソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L512)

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
BinaryField64.multiply(3, 3)  # (1 + x)^2 = 1 + x^2  => 5
BinaryField64.multiply(1 << 63, 2)  # => 27
BinaryField64.multiply(2, BinaryField64.inv(2))  # => 1
```

### `BinaryField64` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`square`](#binaryfield64square) | 専用のバイト表を使い、下位 64 ビットの二乗を求めます。 | 初期化後は O(1)。 |
| [`divide`](#binaryfield64divide) | a を 0 でない b で割ります。 | 逆元の計算と乗算を各 1 回。 |
| [`add`](#binaryfield64add) | 2 つの体の元を加算します。 | ``O(1)``. |
| [`multiply`](#binaryfield64multiply) | 2 つの体の元を乗算します。 | 64 ビットの入力に対して O(1)。初回に 128 KiB の表を構築し、乗算ごとにこの表を 27 回参照します。 |
| [`pow`](#binaryfield64pow) | 体における ``a ** n`` を返します。 | 体の乗算を ``O(log n)`` 回行います。 |
| [`inv`](#binaryfield64inv) | ``a`` の乗法逆元を返します。 | シフトと XOR による多項式の次数の引き下げを O(64) 回行います。 |
| [`subtract`](#binaryfield64subtract) | 体の上で a から b を引きます。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |
| [`frobenius`](#binaryfield64frobenius) | 二乗を k 回繰り返します。 | 体演算 O(degree) 回。 |
| [`sqrt`](#binaryfield64sqrt) | フロベニウス写像の逆写像で一意な平方根を求めます。 | 体演算 O(degree) 回。 |
| [`trace`](#binaryfield64trace) | すべての共役元の XOR を取り、GF(2) への絶対トレースを返します。 | 体演算 O(degree) 回。 |
| [`norm`](#binaryfield64norm) | GF(2) への絶対ノルムを返します。0 以外の元では 1 です。 | 機械語長に収まる入力なら O(1) 回のワード演算。 |

### `BinaryField64.square`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L541)

```python
BinaryField64.square(a: int) -> int
```

専用のバイト表を使い、下位 64 ビットの二乗を求めます。

**時間計算量** — 初期化後は O(1)。

### `BinaryField64.divide`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L551)

```python
BinaryField64.divide(a: int, b: int) -> int
```

a を 0 でない b で割ります。

**時間計算量** — 逆元の計算と乗算を各 1 回。

### `BinaryField64.add`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L560)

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

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L577)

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

**時間計算量**

64 ビットの入力に対して O(1)。初回に 128 KiB の表を構築し、乗算ごとにこの表を 27 回参照します。

### `BinaryField64.pow`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L597)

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

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L632)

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

**時間計算量** — シフトと XOR による多項式の次数の引き下げを O(64) 回行います。

### `BinaryField64.subtract`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L313)

```python
BinaryField64.subtract(a: int, b: int) -> int
```

体の上で a から b を引きます。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

### `BinaryField64.frobenius`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L322)

```python
BinaryField64.frobenius(a: int, k: int = 1) -> int
```

二乗を k 回繰り返します。k が負のときは逆写像を適用します。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField64.sqrt`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L334)

```python
BinaryField64.sqrt(a: int) -> int
```

フロベニウス写像の逆写像で一意な平方根を求めます。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField64.trace`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L343)

```python
BinaryField64.trace(a: int) -> int
```

すべての共役元の XOR を取り、GF(2) への絶対トレースを返します。

**時間計算量** — 体演算 O(degree) 回。

### `BinaryField64.norm`

[BinaryField64 のメソッド](#binaryfield64-メソッド) · [ソース](../finite_field.py#L357)

```python
BinaryField64.norm(a: int) -> int
```

GF(2) への絶対ノルムを返します。0 以外の元では 1 です。

**時間計算量** — 機械語長に収まる入力なら O(1) 回のワード演算。

## `frobenius_orbit`

[ソース](../finite_field.py#L670)

a の標準表現から始めて、相異なる共役元を順に返します。

フロベニウス写像を繰り返し適用し、最初の元に戻る直前で止めます。軌道の長さは素体上の a の次数と一致します。

```python
frobenius_orbit(a: int, *, field: FiniteField = BinaryField64) -> list[int]
```

**時間計算量** — 軌道の長さを d として、フロベニウス写像の適用 O(d) 回。

**使用例**

```python
from cplib.mathematics import BinaryExtensionField, frobenius_orbit

frobenius_orbit(2, field=BinaryExtensionField(3, 0b1011))  # => [2, 4, 6]
```

## `field_minimal_polynomial`

[ソース](../finite_field.py#L692)

素体上の a のモニック最小多項式の係数を低次から順に返します。

フロベニウス写像による相異なる共役元ごとに一次因子を 1 つずつ掛け合わせます。

```python
field_minimal_polynomial(a: int, *, field: FiniteField = BinaryField64) -> list[int]
```

**時間計算量** — 軌道の長さを d として、体演算 O(d²) 回。

**使用例**

```python
from cplib.mathematics import BinaryExtensionField, PrimeField, field_minimal_polynomial

field_minimal_polynomial(2, field=BinaryExtensionField(3, 0b1011))  # => [1, 1, 0, 1]
field_minimal_polynomial(3, field=PrimeField(7))  # => [4, 1]
```
