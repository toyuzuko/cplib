<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.modular

[English](modular.md)

[パッケージガイド](../README.ja.md) · [ソース](../modular.py)

[`batch_inverse_mod`](#batch_inverse_mod) · [`discrete_logarithm`](#discrete_logarithm) · [`tonelli_shanks`](#tonelli_shanks) · [`extended_gcd`](#extended_gcd) · [`chinese_remainder_theorem`](#chinese_remainder_theorem) · [`sqrt_mod`](#sqrt_mod) · [`kth_root_mod`](#kth_root_mod) · [`min_mod_linear`](#min_mod_linear) · [`argmin_mod_linear`](#argmin_mod_linear) · [`count_mod_less`](#count_mod_less) · [`kth_mod_linear`](#kth_mod_linear) · [`count_mod_increases`](#count_mod_increases)

## `batch_inverse_mod`

[ソース](../modular.py#L14)

積の逆元を 1 回求めて、複数の法逆元を計算します。

```python
batch_inverse_mod(values: Sequence[int], mod: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `values` | `Sequence[int]` | 逆元を求める整数を出力順に並べた列。負の値や、あらかじめ剰余を取っていない値も指定できます。どの値も ``mod`` と互いに素である必要があります。 |
| `mod` | `int` | 1 より大きい法（素数である必要はありません）。 |

**戻り値**

``[0, mod)`` の逆元リスト。入力が空なら ``[]``。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``mod <= 1``、または要素が法の逆元を持たない場合。 |

**時間計算量** — n 個の入力値に対して O(n + log mod) 回の算術演算。

**空間計算量** — O(n).

**使用例**

```python
from cplib.mathematics import batch_inverse_mod

batch_inverse_mod([2, 3, 4], 7)  # => [4, 5, 2]
batch_inverse_mod([2, 4], 15)  # => [8, 4]
batch_inverse_mod([], 7)  # => []
```

## `discrete_logarithm`

[ソース](../modular.py#L59) · [Library Checker · discrete_logarithm_mod](../../../test/library_checker/discrete_logarithm_mod.test.py)

base**exponent == value (mod mod) を満たす最小の非負指数を求めます。

base と value は mod で剰余を取ります。合成数法や、法と互いに素でない底にも対応します。0**0 は 1 とします。

```python
discrete_logarithm(base: int, value: int, mod: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `base` | `int` | 底。 |
| `value` | `int` | 指数を求めたい数値。 |
| `mod` | `int` | 正の法。mod=1 の場合は 0 を返します。 |

**戻り値**

合同式を満たす最小の非負整数指数、またはそのような指数が存在しない場合は -1。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正でない場合。 |

**時間計算量** — O(sqrt(mod) log mod)

**空間計算量** — O(sqrt(mod))

**使用例**

```python
from cplib.mathematics import discrete_logarithm

discrete_logarithm(2, 8, 13)  # => 3
```

## `tonelli_shanks`

[ソース](../modular.py#L119)

トネリ・シャンクス法で素数を法とする平方根を計算します。

整数 square に対して x^2 ≡ square (mod mod) を満たす x を求めます。mod は素数である必要があります。

```python
tonelli_shanks(square: int, mod: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `square` | `int` | 平方根を求める数値。 |
| `mod` | `int` | 法（素数である必要があります）。 |

**戻り値**

int: square の mod を法とする平方根 x（0 <= x < mod）。存在しない場合は -1。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod < 2 の場合。mod が素数であることは呼び出し側の前提条件で、検査しません。 |

**時間計算量** — O(log^2 mod) - Tonelli-Shanks アルゴリズムの平均ケース計算量。

**使用例**

```python
from cplib.mathematics import tonelli_shanks

# 2^2 ≡ 4 (mod 7)
pow(tonelli_shanks(4, 7), 2, 7)  # => 4

# 5 is not a quadratic residue modulo 7
tonelli_shanks(5, 7)  # => -1

# 1^2 ≡ 1 (mod 13)
pow(tonelli_shanks(1, 13), 2, 13)  # => 1

# 6^2 ≡ 36 ≡ 10 (mod 13)
pow(tonelli_shanks(10, 13), 2, 13)  # => 10

# 4^2 ≡ 16 ≡ 2 (mod 7)
pow(tonelli_shanks(2, 7), 2, 7)  # => 2
```

**注意点**

- mod は素数でなければなりません。
- 2 つの平方根のうち 1 つを返します（もう一方は mod - x です）。
- square が mod を法とする平方剰余でない場合は -1 を返します。
- 合成数を法とする場合は、代わりに sqrt_mod() を使います。

**空間計算量** — O(1)

## `extended_gcd`

[ソース](../modular.py#L199)

拡張ユークリッドの互除法から最大公約数と正規化した係数を返します。

```python
extended_gcd(a: int, mod: int) -> tuple[int, int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `a` | `int` | 係数を求める整数。 |
| `mod` | `int` | 正の法。 |

**戻り値**

``g = gcd(a, mod)``、``a * x % mod == g % mod``、``0 <= x < mod // g`` を満たす組 ``(g, x)``。``g == 1`` なら ``x`` は ``a`` の逆元です。それ以外では ``mod // g`` を法とする ``a // g`` の逆元です。法が 1 の場合は 0 を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正でない場合。 |

**時間計算量** — ``a`` を ``mod`` で剰余にした後、O(log(mod + 1)) 回の算術演算を行います。

**空間計算量** — 補助変数として O(1) 個の整数を使います。

**使用例**

```python
from cplib.mathematics import extended_gcd

extended_gcd(3, 7)  # => (1, 5)
extended_gcd(6, 15)  # => (3, 3)
```

## `chinese_remainder_theorem`

[ソース](../modular.py#L247)

中国剰余定理（CRT）で連立合同式を解きます。

```python
chinese_remainder_theorem(rems: Sequence[int], mods: Sequence[int]) -> 'tuple[int, int]'
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `rems` | `Sequence[int]` | 剰余の一覧。 |
| `mods` | `Sequence[int]` | 正の法（互いに素である必要はありません）。 |

**戻り値**

``(solution, period)``。solution は最小の非負解、period は各法の最小公倍数です。合同式が両立しない場合は ``(0, 0)``、入力が空の場合は ``(0, 1)`` を返します。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 長さが異なる、またはいずれかの法が正でない場合。 |

**時間計算量** — ``k = len(rems)``、最終的な合成法を M として O(k log M)。

**空間計算量** — O(1)

**使用例**

```python
from cplib.mathematics import chinese_remainder_theorem

chinese_remainder_theorem([2, 3], [3, 5])  # => (8, 15)
```

## `sqrt_mod`

[ソース](../modular.py#L301) · [Library Checker · sqrt_mod](../../../test/library_checker/sqrt_mod.test.py)

任意の正の整数を法とする平方根を計算します。

任意の正の法で x^2 ≡ square (mod mod) を満たす x を求めます。合成数法には因数分解と中国剰余定理を使います。

```python
sqrt_mod(square: int, mod: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `square` | `int` | 平方根を求める数値。 |
| `mod` | `int` | 法（任意の正の整数）。 |

**戻り値**

int: square の mod を法とする平方根 x（0 <= x < mod）。存在しない場合は -1。

**時間計算量**

``mod`` に対する因数分解時間に加え、各素数冪因子に対する根の探索時間、および CRT 統合処理の時間を含みます。

**使用例**

```python
from cplib.mathematics import sqrt_mod

# 13^2 ≡ 169 ≡ 4 (mod 15)
pow(sqrt_mod(4, 15), 2, 15)  # => 4

# 5^2 ≡ 25 ≡ 9 (mod 16)
pow(sqrt_mod(9, 16), 2, 16)  # => 9

# 1^2 ≡ 1 (mod 8)
pow(sqrt_mod(1, 8), 2, 8)  # => 1

# 4^2 ≡ 16 ≡ 2 (mod 7)
pow(sqrt_mod(2, 7), 2, 7)  # => 2

# 3 is not a quadratic residue modulo 7
sqrt_mod(3, 7)  # => -1
```

**注意点**

- 任意の正の法（素数、合成数、素数冪）で使えます。
- 複数の平方根が存在する場合、そのうち 1 つだけを返します。
- 素数法の場合、内部でトネリ・シャンクス法を使います。
- 合成数を法とする場合は因数分解と CRT を使います。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正でない場合。 |

**空間計算量** — O(omega(mod))

## `kth_root_mod`

[ソース](../modular.py#L478) · [Library Checker · kth_root_mod](../../../test/library_checker/kth_root_mod.test.py)

素数を法とする k 乗根を計算します。

```python
kth_root_mod(k: int, y: int, mod: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 非負の指数。 |
| `y` | `int` | 目標とする剰余。 |
| `mod` | `int` | 素数法。 |

**戻り値**

``x^k == y (mod mod)`` を満たす ``x``。そのような ``x`` が存在しない場合は ``-1``。``0^0 == 1`` と定めます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | k が負、または mod < 2 の場合。mod が素数であることは呼び出し側の前提条件であり、関数では検査しません。 |

**時間計算量**

``gcd(k, mod - 1)`` の因数分解に加え、一般化トネリ・シャンクス法の処理が必要です。

**空間計算量**

素数冪の根を 1 回求める処理で扱う最大素因数を q として ``O(sqrt(q))``。

**使用例**

```python
from cplib.mathematics import kth_root_mod

root = kth_root_mod(2, 4, 7)
pow(root, 2, 7)  # => 4
```

## `min_mod_linear`

[ソース](../modular.py#L599)

0 <= i < n における (a*i+b) mod m の最小値を返します。

```python
min_mod_linear(n: int, m: int, a: int, b: int) -> int
```

**時間計算量** — 整数演算 O(log(m + 1)) 回。

## `argmin_mod_linear`

[ソース](../modular.py#L622)

min_mod_linear の最小値を達成する最初の添字を返します。

```python
argmin_mod_linear(n: int, m: int, a: int, b: int) -> int
```

**時間計算量** — 整数演算 O(log(m + 1)) 回。

## `count_mod_less`

[ソース](../modular.py#L634)

0 <= i < n のうち、(a*i+b) mod m が c 未満になる添字の個数を返します。

```python
count_mod_less(n: int, m: int, a: int, b: int, c: int) -> int
```

**時間計算量** — 整数演算 O(log(m + 1)) 回。

## `kth_mod_linear`

[ソース](../modular.py#L648)

重複を含めて小さい順に 0 始まりで k 番目の剰余を返します。

```python
kth_mod_linear(n: int, m: int, a: int, b: int, k: int) -> int
```

**時間計算量** — 整数演算 O(log²(m + 1)) 回。

**使用例**

```python
from cplib.mathematics import kth_mod_linear

[kth_mod_linear(4, 6, 3, 1, k) for k in range(4)]  # => [1, 1, 4, 4]
```

## `count_mod_increases`

[ソース](../modular.py#L671)

start から周期的に増分を加えた n 項の剰余数列で、前項より大きくなる回数を数えます。

```python
count_mod_increases(n: int, m: int, start: int, steps: Sequence[int]) -> int
```

**時間計算量** — 整数演算 O(len(steps)) 回。

**使用例**

```python
from cplib.mathematics import count_mod_increases

count_mod_increases(5, 2, 3, [3, 1, 4])  # => 1
```
