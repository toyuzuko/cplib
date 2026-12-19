<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.factorization

[English](factorization.md)

[パッケージガイド](../README.ja.md) · [ソース](../factorization.py)

[`PrimeFactor`](#primefactor)

## `PrimeFactor`

[メソッド](#primefactor-メソッド) · [ソース](../factorization.py#L10)

素因数分解、素数判定など、整数論に関するユーティリティを提供します。

先に ``set_max_value`` を呼ばなければ、初回利用時に 1,000,000 以下を対象とするテーブルを構築します。上限には 0 や 1 も指定でき、構築後のテーブルは拡張だけ行います。各メソッドの計算量は、初回の構築を除いた整数演算の回数で表します。

符号なし 64 ビット整数の素数判定は決定的です。この範囲を超えると、ミラー–ラビン素数判定で底を無作為に 20 個選ぶ確率的判定になります。素因数分解を使うメソッドの正しさも、この確率的な判定に依存します。

```python
class PrimeFactor
```

<details><summary>問題の解答例 (7)</summary>

- [AOJ · ALDS1_1_C](../../../test/aoj/ALDS1_1_C.test.py)
- [AOJ · NTL_1_A](../../../test/aoj/NTL_1_A.test.py)
- [AOJ · NTL_1_D](../../../test/aoj/NTL_1_D.test.py)
- [Library Checker · factorize](../../../test/library_checker/factorize.test.py)
- [Library Checker · primality_test](../../../test/library_checker/primality_test.test.py)
- [Library Checker · primitive_root](../../../test/library_checker/primitive_root.test.py)
- [Library Checker · tetration_mod](../../../test/library_checker/tetration_mod.test.py)

</details>

| 属性 | 説明 |
| --- | --- |
| `m` | 篩テーブルがカバーする最大値。 |
| `_built` | 篩テーブルが初期化済みかどうか。 |
| `_isprime` | ``m`` 以下の値に対する素数判定表。 |
| `_minfac` | ``m`` 以下の値に対する最小素因数表。 |
| `_mobius` | ``m`` までの値に対するメビウス関数の表。 |
| `_totient` | ``m`` 以下の値に対するオイラーのφ関数表。 |

**空間計算量** — ``O(m)``

**計算量の記号**

``m`` は篩テーブルでカバーされる最大値です。整数 ``n`` を引数とするメソッドの場合、``k`` は重複を考慮した素因数の数を表し、``d(n)`` は ``n`` の約数の総数、``omega(n)`` は ``n`` の異なる素因数の数を示します。

**使用例**

```python
from cplib.mathematics import PrimeFactor

PrimeFactor.set_max_value(100)
PrimeFactor.is_prime(97)  # => True
PrimeFactor.factorize(60)  # => [2, 2, 3, 5]
```

### `PrimeFactor` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_max_value`](#primefactorset_max_value) | 内部テーブルが ``max_val`` 以下のすべての整数をカバーするようにします。 | 既存のテーブルが ``max_val`` をカバーしていれば O(1)、そうでなければ O(max_val log log max_val)。 |
| [`is_prime`](#primefactoris_prime) | 数が素数かどうかを判定します。 | ``n <= m`` なら O(1)。それ以外は、固定個数の底ごとに O(log n) 回の法乗算を行います。 |
| [`factorize`](#primefactorfactorize) | 数を素因数分解します。 | ``n <= m`` なら O(k) です。より大きい ``n`` では、Pollard-Rho による素因数分解の期待計算量に、素因数のソートにかかる ``O(k log k)`` を加えます。 |
| [`divisors`](#primefactordivisors) | 数値の約数を計算します。 | 因数分解に加えて ``O(d(n) log d(n))``。 |
| [`mobius`](#primefactormobius) | 数値に対するメビウス関数を計算します。 | ``n <= m`` なら O(1)、それ以外は因数分解の計算量です。 |
| [`totient`](#primefactortotient) | 数のオイラーのφ関数を計算します。 | ``n <= m`` なら O(1)、それ以外は因数分解の計算量です。 |
| [`primitive_root`](#primefactorprimitive_root) | n を法とする原始根を見つけます。 | ``phi(n)`` の評価と因数分解に加え、最悪の場合 O(n omega(phi(n)) log n)。 |
| [`tetration`](#primefactortetration) | 基数 `base` のテトレーション（反復累乗）を高さ `height` で構成し、法 `mod` で計算します。 | ``O(L * C)``。``L <= height`` は法が ``1`` になるまでにオイラーの φ 関数を適用する回数で、``C`` は ``totient`` の計算と剰余累乗 1 回にかかるコストの和の最大値です。 |

### `PrimeFactor.set_max_value`

[PrimeFactor のメソッド](#primefactor-メソッド) · [ソース](../factorization.py#L56)

```python
PrimeFactor.set_max_value(max_val: int) -> None
```

内部テーブルが ``max_val`` 以下のすべての整数をカバーするようにします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `max_val` | `int` | 0 以上の上限（含む）。小さい値を指定しても、構築済みのテーブルは縮小されません。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``max_val`` が負の場合。 |

**時間計算量**

既存のテーブルが ``max_val`` をカバーしていれば O(1)、そうでなければ O(max_val log log max_val)。

### `PrimeFactor.is_prime`

[PrimeFactor のメソッド](#primefactor-メソッド) · [ソース](../factorization.py#L110)

```python
PrimeFactor.is_prime(n: int) -> bool
```

数が素数かどうかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 任意の整数。2 未満の値は素数ではありません。 |

**戻り値** — 素数なら True（64 ビットを超える場合は確率的素数）、それ以外なら False。

**時間計算量**

``n <= m`` なら O(1)。それ以外は、固定個数の底ごとに O(log n) 回の法乗算を行います。

### `PrimeFactor.factorize`

[PrimeFactor のメソッド](#primefactor-メソッド) · [ソース](../factorization.py#L164)

```python
PrimeFactor.factorize(n: int) -> 'list[int]'
```

数を素因数分解します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 因数分解する正の整数。 |

**戻り値** — 重複を含む素因数の昇順リスト。1 の場合は []。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が正でない場合。 |

**時間計算量**

``n <= m`` なら O(k) です。より大きい ``n`` では、Pollard-Rho による素因数分解の期待計算量に、素因数のソートにかかる ``O(k log k)`` を加えます。

**空間計算量** — O(k)

### `PrimeFactor.divisors`

[PrimeFactor のメソッド](#primefactor-メソッド) · [ソース](../factorization.py#L261)

```python
PrimeFactor.divisors(n: int) -> 'list[int]'
```

数値の約数を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 約数を求める正の整数。 |

**戻り値** — 昇順の正の約数。1 の場合は [1]。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が正でない場合。 |

**時間計算量** — 因数分解に加えて ``O(d(n) log d(n))``。

**空間計算量** — O(d(n))

### `PrimeFactor.mobius`

[PrimeFactor のメソッド](#primefactor-メソッド) · [ソース](../factorization.py#L296)

```python
PrimeFactor.mobius(n: int) -> int
```

数値に対するメビウス関数を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 関数を評価する正の整数値。 |

**戻り値** — メビウス関数の値。n=1 の場合は 1。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が正でない場合。 |

**時間計算量** — ``n <= m`` なら O(1)、それ以外は因数分解の計算量です。

### `PrimeFactor.totient`

[PrimeFactor のメソッド](#primefactor-メソッド) · [ソース](../factorization.py#L329)

```python
PrimeFactor.totient(n: int) -> int
```

数のオイラーのφ関数を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 関数を評価する正の整数値。 |

**戻り値** — [1, n] にある n と互いに素な整数の個数。n=1 なら 1。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``n`` が正でない場合。 |

**時間計算量** — ``n <= m`` なら O(1)、それ以外は因数分解の計算量です。

### `PrimeFactor.primitive_root`

[PrimeFactor のメソッド](#primefactor-メソッド) · [ソース](../factorization.py#L360)

```python
PrimeFactor.primitive_root(n: int) -> int
```

n を法とする原始根を見つけます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 法。1 以下の場合は -1 を返します。 |

**戻り値** — n を法とする原始根。存在しない場合は -1。

**時間計算量**

``phi(n)`` の評価と因数分解に加え、最悪の場合 O(n omega(phi(n)) log n)。

### `PrimeFactor.tetration`

[PrimeFactor のメソッド](#primefactor-メソッド) · [ソース](../factorization.py#L395)

```python
PrimeFactor.tetration(base: int, height: int, mod: int) -> int
```

基数 `base` のテトレーション（反復累乗）を高さ `height` で構成し、法 `mod` で計算します。

テトレーションは累乗を反復する演算です。``base`` を ``height`` 個並べ、右側から累乗を適用した値を求めます。底が 1 個もなければ値は 1 で、0**0 も 1 とします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `base` | `int` | 非負の基数。 |
| `height` | `int` | 冪塔における底の出現回数（0 以上）。 |
| `mod` | `int` | 正の法。 |

**戻り値** — ``mod`` を法とする塔の値。範囲は [0, mod)。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 底または高さが負、あるいは mod が正でない場合。 |

**時間計算量**

``O(L * C)``。``L <= height`` は法が ``1`` になるまでにオイラーの φ 関数を適用する回数で、``C`` は ``totient`` の計算と剰余累乗 1 回にかかるコストの和の最大値です。

**空間計算量** — 因数分解の作業領域を除き、明示的なスタックに O(L) 個の要素を使います。
