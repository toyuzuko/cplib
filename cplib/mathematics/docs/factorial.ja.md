<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.factorial

[English](factorial.md)

[パッケージガイド](../README.ja.md) · [ソース](../factorial.py)

[`FactorialMod`](#factorialmod) · [`QFactorialMod`](#qfactorialmod) · [`LargeFactorialMod`](#largefactorialmod) · [`PowMod`](#powmod) · [`BinomialCoefficient`](#binomialcoefficient) · [`factorial_valuation`](#factorial_valuation) · [`binomial_valuation`](#binomial_valuation) · [`min_factorial_multiple`](#min_factorial_multiple) · [`factorial_trailing_zeros`](#factorial_trailing_zeros) · [`binomial_factorization`](#binomial_factorization) · [`binomial_row_mod`](#binomial_row_mod) · [`binomial_nonzero_count`](#binomial_nonzero_count) · [`binomial_valuation_counts`](#binomial_valuation_counts) · [`factorial_unit_part`](#factorial_unit_part) · [`multinomial_valuation`](#multinomial_valuation) · [`multinomial_mod`](#multinomial_mod)

## `FactorialMod`

[メソッド](#factorialmod-メソッド) · [ソース](../factorial.py#L15)

法演算で階乗、順列、組合せを計算するクラス。

このクラスは max_n までの階乗、逆階乗、逆元を事前計算し、法の下で組合せや順列を高速に計算します。各インスタンスは構築時に選択した法を保持します。後から ``set_mod`` を呼び出しても、既定値が変わるのは新しいインスタンスだけです。

```python
FactorialMod(max_n: int)
```

max_n までの値を事前計算して FactorialMod を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `max_n` | `int` | 事前計算する値の最大値。設定した法 ``p`` は素数で、``0 <= max_n < p`` を満たす必要があります。素数であることは呼び出し側の前提条件であり、ここでは検査しません。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | max_n が [0, p) の範囲外の場合。 |

**構築時間** — O(max_n)

| 属性 | 説明 |
| --- | --- |
| `_mod` | 演算に使う法。 |
| `_max_n` | 計算が可能な最大の n の値。 |
| `_fact` | p を法とする事前計算済みの階乗剰余の一覧。 |
| `_invf` | p を法とする逆階乗の事前計算済みリスト。 |
| `_inv` | p を法とする事前計算済みの逆元の一覧。 |

**使用例**

```python
from cplib.mathematics import FactorialMod

# Using default modulus 998244353
f = FactorialMod(10)
f.factorial(5)  # computes 5! mod 998244353  => 120
f.comb(5, 2)   # computes 5C2 mod 998244353  => 10
f.perm(5, 2)   # computes 5P2 mod 998244353  => 20

# Using custom modulus
FactorialMod.set_mod(1000000007)
f2 = FactorialMod(10)
f2.factorial(5)  # computes 5! mod 1000000007  => 120
```

**空間計算量** — ``O(max_n)``

**計算量の記号** — ``max_n`` は、事前計算済みテーブルがサポートする最大の引数値です。

### `FactorialMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#factorialmodset_mod) | 以降のインスタンスで使う既定の法を設定します。 | O(1) |
| [`get_mod`](#factorialmodget_mod) | 以降のインスタンスで使う既定の法を取得します。 | O(1) |
| [`factorial`](#factorialmodfactorial) | n! を p を法として計算します。 | O(1) |
| [`factorial_inv`](#factorialmodfactorial_inv) | n! の逆元を p を法として計算します。 | O(1) |
| [`perm`](#factorialmodperm) | P(n,k) = n!/(n-k)! を p を法として計算します。 | O(1) |
| [`comb`](#factorialmodcomb) | C(n,k) = n!/(k!(n-k)!) を p を法として計算します。 | O(1) |
| [`inv`](#factorialmodinv) | n の乗法逆元を p を法として計算します。 | O(1) |

### `FactorialMod.set_mod`

[FactorialMod のメソッド](#factorialmod-メソッド) · [ソース](../factorial.py#L92)

```python
FactorialMod.set_mod(mod: int) -> None
```

以降のインスタンスで使う既定の法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 新しいインスタンスに使う素数法 >= 2。素数判定は行いません。 |

**戻り値** — None。既存のインスタンスは事前計算時の法を保持します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod < 2 の場合。 |

**時間計算量** — O(1)

### `FactorialMod.get_mod`

[FactorialMod のメソッド](#factorialmod-メソッド) · [ソース](../factorial.py#L113)

```python
FactorialMod.get_mod() -> int
```

以降のインスタンスで使う既定の法を取得します。

**戻り値** — インスタンス経由の呼び出しでも、現在のクラスの既定値を使います。

**時間計算量** — O(1)

### `FactorialMod.factorial`

[FactorialMod のメソッド](#factorialmod-メソッド) · [ソース](../factorial.py#L125)

```python
factorial(n: int) -> int
```

n! を p を法として計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 階乗を計算する非負整数。 |

**戻り値** — n! mod p

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | n が負の値、または max_n より大きい場合。 |

**時間計算量** — O(1)

### `FactorialMod.factorial_inv`

[FactorialMod のメソッド](#factorialmod-メソッド) · [ソース](../factorial.py#L144)

```python
factorial_inv(n: int) -> int
```

n! の逆元を p を法として計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 逆階乗を計算するための非負整数。 |

**戻り値** — (n!)^(-1) mod p

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | n が負の値、または max_n より大きい場合。 |

**時間計算量** — O(1)

### `FactorialMod.perm`

[FactorialMod のメソッド](#factorialmod-メソッド) · [ソース](../factorial.py#L163)

```python
perm(n: int, k: int) -> int
```

P(n,k) = n!/(n-k)! を p を法として計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 選択可能な要素の数。 |
| `k` | `int` | 選んで並べる要素の個数。 |

**戻り値** — P(n,k) mod p。k > n の場合は 0。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | n が負、max_n より大きい、または k が負の場合。 |

**使用例**

```python
from cplib.mathematics import FactorialMod

FactorialMod.set_mod(7)
f = FactorialMod(5)
f.perm(5, 2)  # 5P2 = 20 ≡ 6 (mod 7)  => 6
```

**時間計算量** — O(1)

### `FactorialMod.comb`

[FactorialMod のメソッド](#factorialmod-メソッド) · [ソース](../factorial.py#L190)

```python
comb(n: int, k: int) -> int
```

C(n,k) = n!/(k!(n-k)!) を p を法として計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 選択可能な要素の数。 |
| `k` | `int` | 選択する要素の数。 |

**戻り値** — C(n,k) mod p。k > n の場合は 0。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | n が負、max_n より大きい、または k が負の場合。 |

**使用例**

```python
from cplib.mathematics import FactorialMod

FactorialMod.set_mod(7)
f = FactorialMod(5)
f.comb(5, 2)  # 5C2 = 10 ≡ 3 (mod 7)  => 3
```

**時間計算量** — O(1)

### `FactorialMod.inv`

[FactorialMod のメソッド](#factorialmod-メソッド) · [ソース](../factorial.py#L217)

```python
inv(n: int) -> int
```

n の乗法逆元を p を法として計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 逆元を求める数。 |

**戻り値** — n の乗法逆元（法 p）。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | n が負の値、または max_n より大きい場合。 |
| `ZeroDivisionError` | n が 0 の場合。 |

**使用例**

```python
from cplib.mathematics import FactorialMod

FactorialMod.set_mod(7)
f = FactorialMod(5)
f.inv(3)  # 3 * 5 ≡ 1 (mod 7)  => 5
```

**時間計算量** — O(1)

## `QFactorialMod`

[メソッド](#qfactorialmod-メソッド) · [ソース](../factorial.py#L245)

q 階乗とガウスの二項係数を mod を法として前計算します。

n! の各因子 i を ``1 + q + ... + q**(i-1)`` に置き換えます。q が素数のべき乗なら、ガウスの二項係数は、要素数 q の有限体上の n 次元ベクトル空間に含まれる k 次元部分空間の個数です。q = 1 なら通常の階乗と二項係数になります。

```python
QFactorialMod(max_n: int, q: int, mod: int = 998244353)
```

逆元を 1 回求め、max_n までの 2 つの表を構築します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | max_n が負の場合、mod が 2 未満の場合、または最後の q 階乗が mod を法として逆元を持たない場合。 |

**構築時間** — O(max_n + log mod)

**空間計算量** — O(max_n + 1)

**使用例**

```python
from cplib.mathematics import QFactorialMod

f = QFactorialMod(4, 2)
f.factorial(3), f.comb(4, 2)  # => (21, 35)
QFactorialMod(4, 1).comb(4, 2)  # => 6
```

### `QFactorialMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`factorial`](#qfactorialmodfactorial) | n の q 階乗を返します。 | O(1) |
| [`factorial_inv`](#qfactorialmodfactorial_inv) | n の q 階乗の逆元を返します。 | O(1) |
| [`comb`](#qfactorialmodcomb) | ガウスの二項係数を返します。k が [0, n] の範囲外なら 0 を返します。 | O(1) |

### `QFactorialMod.factorial`

[QFactorialMod のメソッド](#qfactorialmod-メソッド) · [ソース](../factorial.py#L290)

```python
factorial(n: int) -> int
```

n の q 階乗を返します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | n が表の範囲外の場合。 |

**時間計算量** — O(1)

### `QFactorialMod.factorial_inv`

[QFactorialMod のメソッド](#qfactorialmod-メソッド) · [ソース](../factorial.py#L303)

```python
factorial_inv(n: int) -> int
```

n の q 階乗の逆元を返します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | n が表の範囲外の場合。 |

**時間計算量** — O(1)

### `QFactorialMod.comb`

[QFactorialMod のメソッド](#qfactorialmod-メソッド) · [ソース](../factorial.py#L316)

```python
comb(n: int, k: int) -> int
```

ガウスの二項係数を返します。k が [0, n] の範囲外なら 0 を返します。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | n が表の範囲外の場合。 |

**時間計算量** — O(1)

## `LargeFactorialMod`

[メソッド](#largefactorialmod-メソッド) · [ソース](../factorial.py#L331) · [Library Checker · factorial](../../../test/library_checker/factorial.test.py) · [Library Checker · many_factorials](../../../test/library_checker/many_factorials.test.py)

階乗表全体を作らずに、素数を法とする大きな階乗を計算します。

法が ``998244353`` のように大きく、``mod - 1`` までの階乗をすべて前計算するのが難しい場合に使います。複数の階乗をまとめて求めるには `factorials`、1 つだけ求めるには `factorial` を使います。

```python
LargeFactorialMod(block_size: int | None = None)
```

大きな階乗を計算するオブジェクトを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `block_size` | `int \| None` | 任意のブロックサイズ。省略時は `factorials` に渡したクエリ数から選びます。正でなければならず、有効なクエリの最大値を上限とします。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | block_size が正でない場合。 |

**構築時間** — O(1)

| 属性 | 説明 |
| --- | --- |
| `_mod` | 計算に使う素数。 |
| `_block_size` | 一括評価に使うブロックサイズ。指定すると構築時の設定より優先します。 |

**空間計算量** — ``O(B + M / B + Q)``

**計算量の記号**

``B`` は選択されたブロックサイズ、``M`` は法未満の最大有効クエリ値、``Q`` は有効なクエリ数です。

**使用例**

```python
from cplib.mathematics import LargeFactorialMod

f = LargeFactorialMod()
f.factorial(5)  # => 120
```

### `LargeFactorialMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#largefactorialmodset_mod) | 大きな階乗の計算で使う素数を法に設定します。 | O(1) |
| [`get_mod`](#largefactorialmodget_mod) | 現在の法を取得します。 | O(1) |
| [`factorial`](#largefactorialmodfactorial) | ``n!`` を現在の素数法で計算します。 | 単一クエリで `factorials` と同等の漸近的計算コスト。 |
| [`factorials`](#largefactorialmodfactorials) | 現在の素数法で複数の階乗を計算します。 | ``O(B^2 + (B + M / B) log(B + M / B) + Q log Q + QB)`` |

### `LargeFactorialMod.set_mod`

[LargeFactorialMod のメソッド](#largefactorialmod-メソッド) · [ソース](../factorial.py#L381)

```python
LargeFactorialMod.set_mod(mod: int) -> None
```

大きな階乗の計算で使う素数を法に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 素数法 >= 2（素数であることは呼び出し側の前提条件です）。 |

**戻り値** — None。既存・今後のすべてのヘルパーがこの法を使います。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod < 2 の場合。 |

**時間計算量** — O(1)

### `LargeFactorialMod.get_mod`

[LargeFactorialMod のメソッド](#largefactorialmod-メソッド) · [ソース](../factorial.py#L402)

```python
LargeFactorialMod.get_mod() -> int
```

現在の法を取得します。

**戻り値** — 現在の素数法。

**時間計算量** — O(1)

### `LargeFactorialMod.factorial`

[LargeFactorialMod のメソッド](#largefactorialmod-メソッド) · [ソース](../factorial.py#L489)

```python
factorial(n: int) -> int
```

``n!`` を現在の素数法で計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 非負の整数。 |

**戻り値** — ``n! mod p``.

**時間計算量** — 単一クエリで `factorials` と同等の漸近的計算コスト。

### `LargeFactorialMod.factorials`

[LargeFactorialMod のメソッド](#largefactorialmod-メソッド) · [ソース](../factorial.py#L504)

```python
factorials(ns: list[int]) -> list[int]
```

現在の素数法で複数の階乗を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `ns` | `list[int]` | クエリ値。 |

**戻り値** — ``[n! mod p for n in ns]`` の値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | クエリ値のいずれかが負の場合。 |

**時間計算量** — ``O(B^2 + (B + M / B) log(B + M / B) + Q log Q + QB)``

**空間計算量** — ``O(B + M / B + Q)``

## `PowMod`

[メソッド](#powmod-メソッド) · [ソース](../factorial.py#L569)

固定した底の冪を法の下で効率よく計算するクラス。

このクラスは指定した底の max_n 乗までを事前計算し、正の法（合成数でも可）の下で正負の冪を高速に計算します。max_n > 0 なら底は可逆でなければなりません。``set_mod`` を呼び出しても各インスタンスは構築時の法を保持します。

```python
PowMod(base: int, max_n: int)
```

max_n までの冪を事前計算して PowMod を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `base` | `int` | 底（max_n > 0 の場合、法と互いに素である必要があります）。 |
| `max_n` | `int` | 事前計算する指数の絶対値の上限（非負）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | max_n が負、または必要な逆元が存在しない場合。 |

**構築時間** — O(max_n + log mod) 回の算術演算。

| 属性 | 説明 |
| --- | --- |
| `_mod` | 演算に使う法。 |
| `_base` | べき乗計算の底。 |
| `_max_n` | 計算可能な指数の絶対値の最大値。 |
| `_pow` | p を法とする正の冪乗の事前計算結果一覧。 |
| `_invp` | p を法とする事前計算済みの負の冪（逆元）のリスト。 |

**使用例**

```python
from cplib.mathematics import PowMod

# Using default modulus
p = PowMod(3, 5)  # compute powers of 3 mod 998244353
p.pow(4)   # 3^4 = 81

# Using custom modulus
PowMod.set_mod(7)
p = PowMod(3, 5)  # compute powers of 3 mod 7
p.pow(4)   # 3^4 = 81 ≡ 4 (mod 7)  => 4
p.pow(-2)  # 3^(-2) = (1/3)^2 = 5^2 = 25 ≡ 4 (mod 7)  => 4
```

**空間計算量** — ``O(max_n)``

**計算量の記号**

``max_n`` は、事前計算テーブルで扱える指数の絶対値の上限です。

### `PowMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`pow`](#powmodpow) | base^n を p を法として計算します。 | O(1) |
| [`set_mod`](#powmodset_mod) | 以降のインスタンスで使う既定の法を設定します。 | O(1) |
| [`get_mod`](#powmodget_mod) | 以降のインスタンスで使う既定の法を取得します。 | O(1) |

### `PowMod.pow`

[PowMod のメソッド](#powmod-メソッド) · [ソース](../factorial.py#L637)

```python
pow(n: int) -> int
```

base^n を p を法として計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | [-max_n, max_n] の範囲の整数指数。 |

**戻り値** — base^n mod p。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | もし \|n\| > max_n ならば。 |

**使用例**

```python
from cplib.mathematics import PowMod

PowMod.set_mod(7)
p = PowMod(3, 5)
p.pow(4)   # 3^4 = 81 ≡ 4 (mod 7)  => 4
p.pow(-2)  # 3^(-2) = (1/3)^2 = 5^2 = 25 ≡ 4 (mod 7)  => 4
```

**時間計算量** — O(1)

### `PowMod.set_mod`

[PowMod のメソッド](#powmod-メソッド) · [ソース](../factorial.py#L668)

```python
PowMod.set_mod(mod: int) -> None
```

以降のインスタンスで使う既定の法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 正の法（素数とは限りません）。 |

**戻り値** — None。既存のインスタンスの法は変わりません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — O(1)

### `PowMod.get_mod`

[PowMod のメソッド](#powmod-メソッド) · [ソース](../factorial.py#L689)

```python
PowMod.get_mod() -> int
```

以降のインスタンスで使う既定の法を取得します。

**戻り値** — 既存のインスタンス経由の呼び出しでも、クラスの既定値を使います。

**時間計算量** — O(1)

## `BinomialCoefficient`

[メソッド](#binomialcoefficient-メソッド) · [ソース](../factorial.py#L702) · [Library Checker · binomial_coefficient](../../../test/library_checker/binomial_coefficient.test.py)

素数冪を使い、正の整数を法とする二項係数を計算します。

合成数を含む任意の法で二項係数を求めます。法を素因数分解し、各素因数の冪を法として、その素因数を取り除いた階乗を使って計算します。最後に中国剰余定理で結果をまとめます。

FactorialMod との主な違い：
- 素数に限らず、任意の法で使えます。
- n と k の値に制限なし（FactorialMod では max_n までの事前計算が必要です）
- 階乗法を素数冪に一般化した方法を使います。
- 大きな n に対してメモリ効率が高い
- 因子分解に伴うオーバーヘッドのため、小さな値では処理速度が低下する

各インスタンスは構築時の法を保持します。set_mod は今後のインスタンスの既定値だけを変更します。法が 1 なら常に 0 です。

```python
BinomialCoefficient()
```

現在のクラスの既定の法に対するテーブルを初期化します。

**構築時間** — ``mod`` の因数分解にかかる時間に ``O(S)`` を加えた時間。

| 属性 | 説明 |
| --- | --- |
| `_mod` | 演算に使う法。 |
| `factorization` | 法の素因数分解。 |
| `facs` | 各素数冪を法とする事前計算済みの階乗。 |
| `invs` | 各素数冪を法とする事前計算済みの逆階乗。 |
| `pows` | 各素因数に対する素数の冪。 |

**使用例**

```python
from cplib.mathematics import BinomialCoefficient

BinomialCoefficient.set_mod(12)
bc = BinomialCoefficient()
bc.binom(10, 3)  # C(10, 3) = 120 ≡ 0 (mod 12)  => 0
```

**注意点**

この実装は合計サイズ ``S`` の配列を事前計算します。大きな素数法では、``n`` に上限がある場合は `FactorialMod` を使います。

**空間計算量** — ``O(S)``

**計算量の記号**

``P`` は ``mod`` の相異なる素因数の個数、``S = sum p_i^{q_i}`` は ``mod`` の素数冪因子 ``p_i^{q_i}`` の総和です。

### `BinomialCoefficient` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`binom`](#binomialcoefficientbinom) | 構築時に選択した法の下で二項係数 C(n, k) を計算します。 | ``O(P log n + P log mod)`` |
| [`set_mod`](#binomialcoefficientset_mod) | 以降のインスタンスで使う既定の法を設定します。 | O(1) |

### `BinomialCoefficient.binom`

[BinomialCoefficient のメソッド](#binomialcoefficient-メソッド) · [ソース](../factorial.py#L831)

```python
binom(n: int, k: int) -> int
```

構築時に選択した法の下で二項係数 C(n, k) を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 二項係数の上側の引数。 |
| `k` | `int` | 二項係数の下側の引数。 |

**戻り値**

構築時の法を法とする C(n, k)。n < 0、k < 0、または k > n なら 0。法が 1 の場合も 0。

**注意点**

FactorialMod と異なり、n や k に事前計算範囲の上限はありません。

**時間計算量** — ``O(P log n + P log mod)``

**空間計算量** — ``O(P)``

### `BinomialCoefficient.set_mod`

[BinomialCoefficient のメソッド](#binomialcoefficient-メソッド) · [ソース](../factorial.py#L865)

```python
BinomialCoefficient.set_mod(mod: int) -> None
```

以降のインスタンスで使う既定の法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 正の法（素数とは限りません）。 |

**戻り値** — None。既存のインスタンスの法は変わりません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正の数でない場合。 |

**時間計算量** — O(1)

## `factorial_valuation`

[ソース](../factorial.py#L886)

n >= 0 に対して n! に含まれる素数 p の指数を返します。p には素数を指定してください。

```python
factorial_valuation(n: int, p: int) -> int
```

**時間計算量** — O(1 + log_p(n + 1))。

## `binomial_valuation`

[ソース](../factorial.py#L902)

0 <= k <= n に対し、C(n,k) に含まれる素数 p の指数を返します。

```python
binomial_valuation(n: int, k: int, p: int) -> int
```

**時間計算量** — O(1 + log_p(n + 1))。

## `min_factorial_multiple`

[ソース](../factorial.py#L911)

正の整数 k に対し、n! が k の倍数になる最小の正整数 n を返します。

```python
min_factorial_multiple(k: int) -> int
```

**時間計算量** — 素因数分解と O(log²(k + 1)) 回の除算。

**使用例**

```python
from cplib.mathematics import min_factorial_multiple

min_factorial_multiple(280)  # => 7
```

## `factorial_trailing_zeros`

[ソース](../factorial.py#L934)

2 以上の整数を基数として n! を表したとき、末尾に連続する 0 の個数を返します。

```python
factorial_trailing_zeros(n: int, base: int = 10) -> int
```

**時間計算量** — 基数の素因数分解と、異なる素因数ごとに 1 回の階乗中の指数計算。

## `binomial_factorization`

[ソース](../factorial.py#L946)

分子に対応する区間をふるい、C(n,k) の各素因数の指数を返します。

```python
binomial_factorization(n: int, k: int) -> dict[int, int]
```

**時間計算量** — r = min(k, n-k) として O((sqrt(n) + r) log log(n + 3)) 回の演算。

**空間計算量** — O(sqrt(n) + r).

**使用例**

```python
from cplib.mathematics import binomial_factorization

binomial_factorization(10, 3)  # => {2: 3, 3: 1, 5: 1}
```

## `binomial_row_mod`

[ソース](../factorial.py#L986)

k が 0 から n までの C(n,k) を mod で割った余りを返します。合成数にも対応します。

```python
binomial_row_mod(n: int, mod: int) -> list[int]
```

**時間計算量** — 素因数分解と整数演算 O(n (1 + omega(mod)) log(mod + n + 1)) 回。

**使用例**

```python
from cplib.mathematics import binomial_row_mod

binomial_row_mod(5, 6)  # => [1, 5, 4, 4, 5, 1]
```

## `binomial_nonzero_count`

[ソース](../factorial.py#L1024)

素数 p を法として二項係数の第 n 行の非零要素数を返します。

```python
binomial_nonzero_count(n: int, p: int) -> int
```

**時間計算量** — O(1 + log_p(n + 1))。

## `binomial_valuation_counts`

[ソース](../factorial.py#L1040)

二項係数の第 n 行を、指定した素数 p に対する付値が 0、1、… の順に集計します。

```python
binomial_valuation_counts(n: int, p: int) -> list[int]
```

**時間計算量** — O((1 + log_p(n + 1))²)。

**使用例**

```python
from cplib.mathematics import binomial_valuation_counts

binomial_valuation_counts(4, 2)  # => [2, 1, 2]
```

## `factorial_unit_part`

[ソース](../factorial.py#L1067)

n! から指定した素数 p の因子をすべて取り除いた値を返します。法も指定できます。

```python
factorial_unit_part(n: int, p: int, mod: int | None = None) -> int
```

**時間計算量** — 乗算 O(n + 1) 回。mod が p の倍数の場合は O(mod + log²(n + 2))。

## `multinomial_valuation`

[ソース](../factorial.py#L1100)

指定した素数 p に対する多項係数の付値を返します。

```python
multinomial_valuation(counts: Sequence[int], p: int) -> int
```

**時間計算量** — O((1 + len(counts)) (1 + log_p(sum(counts) + 1)))。

## `multinomial_mod`

[ソース](../factorial.py#L1109)

任意の正整数を法として多項係数を計算します。

```python
multinomial_mod(counts: Sequence[int], mod: int) -> int
```

**時間計算量** — 素因数分解に加え、各個数と各素数冪に対して階乗の単元部分を計算します。

**使用例**

```python
from cplib.mathematics import multinomial_mod

multinomial_mod([2, 2, 1], 12)  # => 6
```
