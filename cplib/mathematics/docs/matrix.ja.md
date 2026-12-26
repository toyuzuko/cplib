<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.matrix

[English](matrix.md)

[パッケージガイド](../README.ja.md) · [ソース](../matrix.py)

[`LinearEquationResult`](#linearequationresult) · [`DiagonalizationResult`](#diagonalizationresult) · [`FrobeniusCyclicForm`](#frobeniuscyclicform) · [`FrobeniusForm`](#frobeniusform) · [`KrylovBlockForm`](#krylovblockform) · [`MatrixMod`](#matrixmod) · [`LinearAlgebraFp`](#linearalgebrafp) · [`LUFactorization`](#lufactorization) · [`SparseMatrixMod`](#sparsematrixmod) · [`BitSet`](#bitset) · [`MatrixBinaryField`](#matrixbinaryfield) · [`MatrixBit`](#matrixbit) · [`score_product`](#score_product) · [`score_power`](#score_power) · [`integer_outer_products`](#integer_outer_products)

## `LinearEquationResult`

[ソース](../matrix.py#L22)

連立一次方程式の解を表す型。

```python
LinearEquationResult(
    dimension: int,
    particular_solution: list[int],
    basis_vectors: list[list[int]],
)
```

| 属性 | 説明 |
| --- | --- |
| `dimension` | アフィン解空間の次元。 |
| `particular_solution` | 連立方程式に解がある場合の特解。 |
| `basis_vectors` | 同次解空間の基底。 |

解は ``particular_solution`` に ``basis_vectors`` の線形結合を加えた形で表せます。解がない場合は、呼び出し元が利用する API の仕様に従ってください。

**空間計算量** — 変数が m 個、解空間の次元が d のとき O(1 + m(d + 1))。

**使用例**

```python
from cplib.mathematics import LinearAlgebraFp

matrix = LinearAlgebraFp(1, 2, [[1, 0]])
result = matrix.linear_equations([2])
result.dimension, result.particular_solution, result.basis_vectors  # => (1, [2, 0], [[0, 1]])
```

## `DiagonalizationResult`

[ソース](../matrix.py#L50)

現在の有限体上での対角化。

```python
DiagonalizationResult(
    eigenvalues: list[int],
    transform: 'LinearAlgebraFp',
    diagonal: 'LinearAlgebraFp',
)
```

| 属性 | 説明 |
| --- | --- |
| `eigenvalues` | ``transform`` の列および ``diagonal`` の対角成分と同じ順に並ぶ固有値。 |
| `transform` | 列が固有ベクトルである行列。 |
| `diagonal` | ``transform^-1 A transform = diagonal`` を満たす対角行列。 |

**空間計算量** — ``O(n^2)``

**使用例**

```python
from cplib.mathematics import LinearAlgebraFp

matrix = LinearAlgebraFp(2, 2, [[3, 0], [0, 2]])
sorted(matrix.diagonalize().eigenvalues)  # => [2, 3]
```

## `FrobeniusCyclicForm`

[ソース](../matrix.py#L73)

巡回行列の 1 ブロックのフロベニウス標準形。

```python
FrobeniusCyclicForm(
    characteristic_polynomial: list[int],
    transform: 'LinearAlgebraFp',
    companion: 'LinearAlgebraFp',
)
```

| 属性 | 説明 |
| --- | --- |
| `characteristic_polynomial` | 次数の昇順で並んだモニックな特性多項式。 |
| `transform` | クリロフ基底行列 ``P``。 |
| `companion` | ``A P = P C`` を満たすコンパニオン行列 ``C``。 |

**空間計算量** — ``O(n^2)``

**使用例**

```python
from cplib.mathematics import LinearAlgebraFp

matrix = LinearAlgebraFp(2, 2, [[0, 0], [1, 0]])
matrix.cyclic_frobenius_form().characteristic_polynomial  # => [0, 0, 1]
```

## `FrobeniusForm`

[ソース](../matrix.py#L96)

コンパニオン行列のブロックで表すフロベニウス標準形。

```python
FrobeniusForm(
    polynomials: list[list[int]],
    transform: 'LinearAlgebraFp',
    frobenius: 'LinearAlgebraFp',
)
```

| 属性 | 説明 |
| --- | --- |
| `polynomials` | モニックな不変因子を次数の小さい順に並べた列。各因子の係数は定数項から昇べき順に並びます。各非定数因子は、それ以降のすべての因子を割り切ります。 |
| `transform` | 基底変換行列 ``P``。 |
| `frobenius` | ``A P = P F`` を満たすブロック対角コンパニオン行列 ``F``。 |

**空間計算量** — ``O(n^2)``

**使用例**

```python
from cplib.mathematics import LinearAlgebraFp

matrix = LinearAlgebraFp(2, 2, [[0, 0], [0, 0]])
matrix.frobenius_form().polynomials  # => [[0, 1], [0, 1]]
```

## `KrylovBlockForm`

[ソース](../matrix.py#L120)

行列のクリロフブロック分解。

```python
KrylovBlockForm(
    transform: 'LinearAlgebraFp',
    action: 'LinearAlgebraFp',
    block_ranges: list[tuple[int, int]],
)
```

| 属性 | 説明 |
| --- | --- |
| `transform` | 基底変換行列 ``P``。 |
| `action` | ``A P = P T`` を満たす行列 ``T``。 |
| `block_ranges` | 各クリロフブロックが占める添字の範囲を表す半開区間。 |

**空間計算量** — ``O(n^2)``

**使用例**

```python
from cplib.mathematics import LinearAlgebraFp

matrix = LinearAlgebraFp(2, 2, [[0, 0], [1, 0]])
matrix.krylov_block_decomposition(max_retry=0).block_ranges  # => [(0, 2)]
```

## `MatrixMod`

[メソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L142) · [Library Checker · matrix_det](../../../test/library_checker/matrix_det.test.py) · [Library Checker · matrix_det_arbitrary_mod](../../../test/library_checker/matrix_det_arbitrary_mod.test.py) · [Library Checker · matrix_product](../../../test/library_checker/matrix_product.test.py) · [Library Checker · pow_of_matrix](../../../test/library_checker/pow_of_matrix.test.py)

法演算を行う行列クラス。

行列演算を提供し、すべて指定された値を法として計算します。素数法向けに最適化されていますが、一部の演算では非素数法も使えます。

```python
MatrixMod(n: int, m: int, from_array: list[list[int]] | None = None)
```

n×m 行列を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 行数 |
| `m` | `int` | 列数 |
| `from_array` | `list[list[int]] \| None` | 省略可能な n 行 m 列の配列。要素を法で割った余りに置き換えず、そのままコピーします。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの次元が負の値である場合、または配列の形状が異なる場合。 |

**構築時間** — O(nm)

| 属性 | 説明 |
| --- | --- |
| `_mod` | 演算に使う法。 |
| `_is_prime` | 法が素数かどうか。 |
| `_n` | 行数。 |
| `_m` | 列数。 |
| `_matrix` | 密行列の要素。 |

**使用例**

```pycon
>>> from cplib.mathematics import MatrixMod
>>> MatrixMod.set_mod(1000000007)
>>> A = MatrixMod(2, 2, [[1, 2], [3, 4]])
>>> B = MatrixMod(2, 2, [[5, 6], [7, 8]])
>>> C = A * B
>>> print(C)  # Matrix multiplication mod 1000000007
19 22
43 50

>>> # Matrix power
>>> I = MatrixMod.identity(3)  # 3x3 identity matrix
>>> M = MatrixMod(3, 3, [[1, 1, 0], [1, 0, 1], [0, 1, 1]])
>>> print(M ** 10)  # M^10 mod 1000000007
342 341 341
341 342 341
341 341 342
```

**注意点**

法はこのクラスの全インスタンスで共有します。変更後は既存の行列にも新しい法を適用します。入力や代入で指定した要素はそのまま格納し、演算や消去では現在の法での剰余として扱います。

**空間計算量** — ``O(nm)``

**計算量の記号**

``n`` は行数、``m`` は列数、``p`` は行列積で左の行列の列数と右の行列の行数が一致する次元です。

### `MatrixMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_mod`](#matrixmodset_mod) | このクラスのインスタンスで共有する法を設定します。 | 素数を判定する場合は PrimeFactor.is_prime の計算コストがかかります。それ以外は O(1)。素数判定ヘルパーは初回に篩を初期化する場合があります。 |
| [`get_mod`](#matrixmodget_mod) | 現在の法を返します。 | O(1) |
| [`identity`](#matrixmodidentity) | n×n の単位行列を作成します。 | ``O(n^2)`` |
| [`shape`](#matrixmodshape) | 行数と列数を返します。 | O(1) |
| [`is_square`](#matrixmodis_square) | 行列が正方行列かどうかを判定します。 | O(1) |
| [`matvec`](#matrixmodmatvec) | この行列と列ベクトルの積を計算します。 | ``O(nm)`` |
| [`then`](#matrixmodthen) | セグメント木で使えるように、列ベクトルに対する遷移を時系列順に合成します。 | 行列積と同じです。 |
| [`transpose_matvec`](#matrixmodtranspose_matvec) | 転置行列と長さ n の列ベクトルの積を求めます。 | O(nm + n + m) |
| [`trace`](#matrixmodtrace) | 正方行列の対角成分の和を現在の法で求めます。 | O(n) |
| [`times`](#matrixmodtimes) | 行列をスカラー値で乗算します。 | ``O(nm)`` |
| [`pow_vec`](#matrixmodpow_vec) | 列ベクトルに行列の非負整数乗 Aᵏ を作用させます。 | k ≤ n なら O(n + k n²)、それ以外は O((n³+1) log(k+1))。 |
| [`pow_vec_many`](#matrixmodpow_vec_many) | 同じベクトルに対して、指定された順に複数の非負整数乗を作用させます。 | 指数の個数を Q、最大値を K として O((n³ + Q(n²+1)) log(K+2))。 |
| [`sum_vec_many`](#matrixmodsum_vec_many) | 指定された各長さ k について、同じベクトルに `A**t` を作用させた結果を 0 ≤ t < k の範囲で合計します。 | 長さの個数を Q、最大値を K として O((n³ + Q(n²+1)) log(K+2))。 |
| [`power_sum`](#matrixmodpower_sum) | Aᵏ と、指数が [0, k) に含まれる行列の冪の和を返します。 | O(n³ log(k+1) + n²) |
| [`permanent`](#matrixmodpermanent) | 正方行列で各置換に対応する積の総和（パーマネント）を求めます。 | O(n 2ⁿ) |
| [`determinant`](#matrixmoddeterminant) | 正方行列の行列式を計算します。 | 素数法では O(n³)、合成数法などで逆元を使わない場合は O(n³ + n² log(mod + 1))。 |
| [`transpose`](#matrixmodtranspose) | 行列の転置を計算します。 | ``O(nm)`` |
| [`__str__`](#matrixmod__str__) | 行列を改行で区切られた行として返します。 | — |
| [`__getitem__`](#matrixmod__getitem__) | 指定された添字位置の行列要素を取得します。 | — |
| [`__setitem__`](#matrixmod__setitem__) | 指定された添字位置の行列要素を設定します。 | — |
| [`__add__`](#matrixmod__add__) | — | — |
| [`__pos__`](#matrixmod__pos__) | 単項 + 演算子で行列のコピーを返します。 | O(nm). |
| [`__neg__`](#matrixmod__neg__) | — | — |
| [`__sub__`](#matrixmod__sub__) | — | — |
| [`__mul__`](#matrixmod__mul__) | 現在の法で行列積を求めます。 | O(n p m + n(p + m + 1)) |
| [`__pow__`](#matrixmod__pow__) | 二分累乗法で行列の冪乗を計算します。 | O(n**3 log(k + 1) + n**2) |
| [`__invert__`](#matrixmod__invert__) | 正方行列 A の逆行列を ~A で求めます。 | O(n³ + n² log(mod + 1)) |

### `MatrixMod.set_mod`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L218)

```python
MatrixMod.set_mod(mod: int, primality_check: bool = True) -> None
```

このクラスのインスタンスで共有する法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 正の法（1 や合成数も可）。 |
| `primality_check` | `bool` | 素数判定を行うかどうか。False かつ mod > 1 なら、素数であることを呼び出し側が保証し、体演算はその前提で動作します。 |

**戻り値** — None。既存の要素は書き換えません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | mod が正でない場合（以前の設定は維持されます）。 |

**注意点**

体演算には素数法が必要です。素数判定は 2**64 未満なら決定的、それ以上なら確率的です。

**時間計算量**

素数を判定する場合は PrimeFactor.is_prime の計算コストがかかります。それ以外は O(1)。素数判定ヘルパーは初回に篩を初期化する場合があります。

### `MatrixMod.get_mod`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L246)

```python
get_mod() -> int
```

現在の法を返します。

**戻り値** — このクラスのインスタンスで共有する法。

**時間計算量** — O(1)

### `MatrixMod.identity`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L259)

```python
MatrixMod.identity(n: int) -> _MatrixModT
```

n×n の単位行列を作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 単位行列のサイズ |

**戻り値** — n×n の単位行列

**時間計算量** — ``O(n^2)``

### `MatrixMod.shape`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L278)

```python
shape: tuple[int, int]
```

行数と列数を返します。

**時間計算量** — O(1)

### `MatrixMod.is_square`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L286)

```python
is_square() -> bool
```

行列が正方行列かどうかを判定します。

**戻り値** — 行数と列数が等しい場合は True を返します。0 行 0 列の場合も含みます。

**時間計算量** — O(1)

### `MatrixMod.matvec`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L412)

```python
matvec(vector: Sequence[int]) -> list[int]
```

この行列と列ベクトルの積を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vector` | `Sequence[int]` | 列数と同じ長さのベクトル。 |

**戻り値** — ``_mod`` を法とする積ベクトル ``A vector``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ベクトルの長さが行列の列数と一致しない場合。 |

**時間計算量** — ``O(nm)``

### `MatrixMod.then`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L443)

```python
then(following: _MatrixModT) -> _MatrixModT
```

セグメント木で使えるように、列ベクトルに対する遷移を時系列順に合成します。

`following * self` を返します。同じ法の行列を使い、セグメント木の使用中は法を固定してください。

**時間計算量** — 行列積と同じです。

### `MatrixMod.transpose_matvec`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L456)

```python
transpose_matvec(vector: Sequence[int]) -> list[int]
```

転置行列と長さ n の列ベクトルの積を求めます。

**時間計算量** — O(nm + n + m)

### `MatrixMod.trace`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L472)

```python
trace() -> int
```

正方行列の対角成分の和を現在の法で求めます。

**時間計算量** — O(n)

### `MatrixMod.times`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L482)

```python
times(k: int) -> _MatrixModT
```

行列をスカラー値で乗算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 乗算するスカラー値 |

**戻り値** — MatrixMod: すべての要素を k 倍して _mod を法として剰余を取った行列。

**時間計算量** — ``O(nm)``

### `MatrixMod.pow_vec`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L532)

```python
pow_vec(k: int, vector: Sequence[int]) -> list[int]
```

列ベクトルに行列の非負整数乗 Aᵏ を作用させます。

A は正方行列に限ります。指数が 0 のときは、入力ベクトルの各成分を指定した法で割った余りを返します。任意の正の整数を法にできます。

**時間計算量** — k ≤ n なら O(n + k n²)、それ以外は O((n³+1) log(k+1))。

**使用例**

```python
from cplib.mathematics import MatrixMod

MatrixMod(2, 2, [[1, 1], [1, 0]]).pow_vec(5, [1, 0])  # => [8, 5]
```

### `MatrixMod.pow_vec_many`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L561)

```python
pow_vec_many(exponents: Iterable[int], vector: Sequence[int]) -> list[list[int]]
```

同じベクトルに対して、指定された順に複数の非負整数乗を作用させます。

全ての問い合わせで行列の二乗計算を共有します。呼び出し後に行列のべきは保持しません。任意の正の法を使えます。

**時間計算量** — 指数の個数を Q、最大値を K として O((n³ + Q(n²+1)) log(K+2))。

**空間計算量** — 結果を含めて O(n² + Q(n+1))。

**使用例**

```python
from cplib.mathematics import MatrixMod

MatrixMod(1, 1, [[2]]).pow_vec_many([4, 0, 1], [3])  # => [[48], [3], [6]]
```

### `MatrixMod.sum_vec_many`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L579)

```python
sum_vec_many(lengths: Iterable[int], vector: Sequence[int]) -> list[list[int]]
```

指定された各長さ k について、同じベクトルに `A**t` を作用させた結果を 0 ≤ t < k の範囲で合計します。

長さは非負とします。入力の順序と重複を保って結果を返します。長さを 2 倍にするたびに、行列の二乗と行列ベクトル積を 1 回ずつ計算します。

**時間計算量** — 長さの個数を Q、最大値を K として O((n³ + Q(n²+1)) log(K+2))。

**空間計算量** — 結果を含めて O(n² + Q(n+1))。

**使用例**

```python
from cplib.mathematics import MatrixMod

MatrixMod(1, 1, [[2]]).sum_vec_many([4, 0, 1], [3])  # => [[45], [0], [3]]
```

### `MatrixMod.power_sum`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L626)

```python
power_sum(k: int) -> tuple[_MatrixModT, _MatrixModT]
```

Aᵏ と、指数が [0, k) に含まれる行列の冪の和を返します。

A は正方行列、k は非負整数です。空の和は零行列です。合成数法でも除算は不要です。

**時間計算量** — O(n³ log(k+1) + n²)

**使用例**

```python
from cplib.mathematics import MatrixMod

p, s = MatrixMod(1, 1, [[2]]).power_sum(4)
p[0, 0], s[0, 0]  # => (16, 15)
```

### `MatrixMod.permanent`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L654)

```python
permanent() -> int
```

正方行列で各置換に対応する積の総和（パーマネント）を求めます。

二部グラフの完全マッチングの重みの総和を求めます。空行列では 1 を現在の法で割った余りを返します。

**時間計算量** — O(n 2ⁿ)

**空間計算量** — O(n)

**使用例**

```python
from cplib.mathematics import MatrixMod

MatrixMod(2, 2, [[1, 2], [3, 4]]).permanent()  # => 10
```

### `MatrixMod.determinant`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L739)

```python
determinant() -> int
```

正方行列の行列式を計算します。

**戻り値**

現在の法を法とする行列式。0×0 行列の行列式は 1（法が 1 なら 0）。行列は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合 |

**注意点**

素数法にはガウス消去法を、非素数法には除算を使わないアルゴリズムを使います。

**時間計算量**

素数法では O(n³)、合成数法などで逆元を使わない場合は O(n³ + n² log(mod + 1))。

### `MatrixMod.transpose`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L914)

```python
transpose() -> _MatrixModT
```

行列の転置を計算します。

**戻り値** — 転置行列

**時間計算量** — ``O(nm)``

### `MatrixMod.__str__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L298)

```python
__str__() -> str
```

行列を改行で区切られた行として返します。

### `MatrixMod.__getitem__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L302)

```python
__getitem__(idxs: tuple[int, int]) -> int
```

指定された添字位置の行列要素を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `idxs` | `tuple[int, int]` | （行, 列）添字の組 |

**戻り値** — int: [row][column] の位置にある行列要素。

### `MatrixMod.__setitem__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L314)

```python
__setitem__(idxs: tuple[int, int], value: int) -> None
```

指定された添字位置の行列要素を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `idxs` | `tuple[int, int]` | （行, 列）添字の組 |
| `value` | `int` | [row][column] に設定する値 |

### `MatrixMod.__add__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L324)

```python
__add__(other: 'MatrixMod') -> _MatrixModT
```

### `MatrixMod.__pos__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L336)

```python
__pos__() -> _MatrixModT
```

単項 + 演算子で行列のコピーを返します。

**戻り値** — 同じ具象クラスと格納要素を持つ独立したコピー。

**時間計算量** — O(nm).

### `MatrixMod.__neg__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L348)

```python
__neg__() -> _MatrixModT
```

### `MatrixMod.__sub__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L357)

```python
__sub__(other: 'MatrixMod') -> _MatrixModT
```

### `MatrixMod.__mul__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L369)

```python
__mul__(other: 'MatrixMod') -> _MatrixModT
```

現在の法で行列積を求めます。

**時間計算量** — O(n p m + n(p + m + 1))

### `MatrixMod.__pow__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L503)

```python
__pow__(k: int) -> _MatrixModT
```

二分累乗法で行列の冪乗を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 指数（非負） |

**戻り値**

行列を k 乗し、要素を正規化して返します。指数 0 なら現在の法に対する単位行列です。self は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、または k が負の場合。 |

**時間計算量** — O(n**3 log(k + 1) + n**2)

### `MatrixMod.__invert__`

[MatrixMod のメソッド](#matrixmod-メソッド) · [ソース](../matrix.py#L809)

```python
__invert__() -> _MatrixModT
```

正方行列 A の逆行列を ~A で求めます。

任意の正の整数を法にできます。逆行列が存在する条件は行列式と法が互いに素であることです。法が 1 のときは零行列を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、または可逆でない場合。 |

**時間計算量** — O(n³ + n² log(mod + 1))

## `LinearAlgebraFp`

[メソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L931)

素数位数の有限体上の密行列。

`MatrixMod` を継承し、階数、連立一次方程式、特性多項式、対角化など、係数の除算が必要な演算を提供します。

```python
LinearAlgebraFp(n: int, m: int, from_array: list[list[int]] | None = None)
```

<details><summary>問題の解答例 (9)</summary>

- [Library Checker · adjugate_matrix](../../../test/library_checker/adjugate_matrix.test.py)
- [Library Checker · characteristic_polynomial](../../../test/library_checker/characteristic_polynomial.test.py)
- [Library Checker · hafnian_of_matrix](../../../test/library_checker/hafnian_of_matrix.test.py)
- [Library Checker · inverse_matrix](../../../test/library_checker/inverse_matrix.test.py)
- [Library Checker · matrix_rank](../../../test/library_checker/matrix_rank.test.py)
- [Library Checker · pfaffian_of_matrix](../../../test/library_checker/pfaffian_of_matrix.test.py)
- [Library Checker · pow_of_matrix.diagonalize](../../../test/library_checker/pow_of_matrix.diagonalize.test.py)
- [Library Checker · pow_of_matrix.frobenius](../../../test/library_checker/pow_of_matrix.frobenius.test.py)
- [Library Checker · system_of_linear_equations](../../../test/library_checker/system_of_linear_equations.test.py)

</details>

**空間計算量** — ``O(nm)``

**使用例**

```python
from cplib.mathematics import LinearAlgebraFp

matrix = LinearAlgebraFp(2, 2, [[1, 2], [1, 3]])
matrix.linear_equations([5, 7]).particular_solution  # => [1, 2]
```

### `LinearAlgebraFp` メソッド

[`MatrixMod`](#matrixmod) のメソッドを継承します。

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`rank`](#linearalgebrafprank) | 行列のランクを計算します。 | ``O(nm * min(n, m))`` |
| [`factorize`](#linearalgebrafpfactorize) | 右辺を変えて繰り返し解くために正則行列を分解します。 | O(n³) |
| [`rref`](#linearalgebrafprref) | 既約行階段形と、ピボット列の添字を昇順に並べたリストを返します。 | O(nm min(n,m) + n + m) |
| [`null_space`](#linearalgebrafpnull_space) | 右零空間の基底を自由列の昇順で返します。 | O(nm min(n,m) + n + m²) |
| [`solve_one`](#linearalgebrafpsolve_one) | 基底を構築せず、自由変数を 0 として A x = b を解きます。 | O(nm min(n,m) + n + m) |
| [`is_skew_symmetric`](#linearalgebrafpis_skew_symmetric) | 行列が歪対称（A^T = -A）かを判定します。 | ``O(n^2)`` |
| [`lgv`](#linearalgebrafplgv) | n 列を昇順に選ぶすべての方法について、できる正方行列の行列式を合計します。 | n 行 m 列に対して O(n² m + n³) 回の剰余演算。 |
| [`pfaffian`](#linearalgebrafppfaffian) | 交代行列のパフィアンを計算します。 | ``O(n^3)`` |
| [`linear_equations`](#linearalgebrafplinear_equations) | 連立一次方程式 Ax = b を解きます。 | O(nm min(n,m) + n + m²) |
| [`hessenberg_decomposition`](#linearalgebrafphessenberg_decomposition) | この行列と相似な上ヘッセンベルグ行列を返します。 | ``O(n^3)`` |
| [`characteristic_polynomial`](#linearalgebrafpcharacteristic_polynomial) | 行列の特性多項式を計算します。 | ``O(n^3)`` |
| [`diagonalize`](#linearalgebrafpdiagonalize) | 可能であれば、現在の有限体上で行列を対角化します。 | 期待計算量は ``O(n^3 + R(n))``。``R(n)`` は特性多項式の根探索コストです。 |
| [`pow_by_diagonalization`](#linearalgebrafppow_by_diagonalization) | 可能な場合は対角化を用いて行列のべき乗を計算します。 | 期待計算量は O(n**3 + R(n) + n log(k + 1))。R(n) は特性多項式の根探索コストです。 |
| [`companion_matrix`](#linearalgebrafpcompanion_matrix) | コンパニオン行列を構築します。 | 密行列の確保を含めて O(n**2)。 |
| [`companion_power`](#linearalgebrafpcompanion_power) | コンパニオン行列の冪を計算します。 | 多項式乗算の計算量を M(n) として O(M(n) log(k + 1) + n**2)。法が必要な NTT の変換長に対応していなければ、M(n) は最大 O(n**2) です。 |
| [`block_companion_matrix`](#linearalgebrafpblock_companion_matrix) | コンパニオンブロックからなるブロック対角行列を構築します。 | O(b + n**2)、ここで b はブロックの数、n はブロックの総次数を表します。定数ブロックは行も列も追加しません。 |
| [`block_companion_power`](#linearalgebrafpblock_companion_power) | ブロック対角コンパニオン行列の冪乗を計算します。 | O(b + n**2 + sum(M(deg(f_i)) log(k + 1)))。結果を格納する n 行 n 列の密行列の確保を含みます。b はブロック数です。 |
| [`cyclic_frobenius_form`](#linearalgebrafpcyclic_frobenius_form) | 行列が巡回行列の場合に、一ブロックのフロベニウス標準形を計算します。 | 最悪計算量は O((R + 2) n**3)。巡回ベクトルが見つかれば早期終了します。None が返っても A が非巡回とは限りません。 |
| [`pow_by_frobenius`](#linearalgebrafppow_by_frobenius) | フロベニウス形式を用いて行列のべき乗を計算します。 | frobenius_form の計算量に加えて、ブロックのべき乗と復元に O(n**3 + sum(M(deg(f_i)) log(k + 1)))。 |
| [`frobenius_form`](#linearalgebrafpfrobenius_form) | 不変因子を用いたフロベニウス分解を計算します。 | まず巡回ベクトルを 2 回試し、各試行に O(n**3) かかります。見つからなければ、先頭ベクトルと基底の順序の組を、n <= 64 の場合は最大 6 + R + n 通り、それ以外は最大 6 + R 通り試します。各試行ではクリロフ基底の構成に O(n**3) を要します。さらに多項式のスミス標準形を求める消去と生成元の復元を行い、その計算量は途中の多項式の次数に依存します。 |
| [`krylov_block_decomposition`](#linearalgebrafpkrylov_block_decomposition) | 空間をクリロフ生成ブロックに分解します。 | 最悪時 ``O(n**3 + R n**2)``。完全な基底が見つかれば、残りのシードを生成・簡約せずに終了します。 |
| [`vector_minimum_polynomial`](#linearalgebrafpvector_minimum_polynomial) | 指定したベクトルを零に写す最小次数のモニック多項式を返します。 | 次数 d に対して O(n + d n²)。 |
| [`minimum_polynomial`](#linearalgebrafpminimum_polynomial) | 最大の不変因子の係数を昇べき順で返します。 | `frobenius_form` と同じです。 |
| [`pow_vec`](#linearalgebrafppow_vec) | ベクトルに Aᵏ を作用させます。素数法で大きな冪を計算するときはクリロフ基底を利用します。 | 次数 d のクリロフ基底を使う場合は O(n + d n² + M(d) log(k+1))。それ以外は `MatrixMod.pow_vec` と同じです。 |
| [`bilinear_power`](#linearalgebrafpbilinear_power) | 階数の上限が分かっている線形漸化式を使い、leftᵀ Aᵏ right を求めます。 | 多項式積の計算量を M として O(n³ + M(n) log(k+2))。 |
| [`pow_by_frobenius_form`](#linearalgebrafppow_by_frobenius_form) | 与えられたフロベニウス形式から行列の冪乗を計算します。 | O(n**3 + sum(M(deg(f_i)) log(k + 1)))。 |
| [`submatrix`](#linearalgebrafpsubmatrix) | 行 i と列 j を削除して部分行列を抽出します。 | ``O(nm)`` |
| [`minor`](#linearalgebrafpminor) | 行 i と列 j を削除して小行列式を計算します。 | ``O(n^3)`` |
| [`cofactor`](#linearalgebrafpcofactor) | 余因子 C_ij = (-1)^(i+j) * M_ij を計算します。 | ``O(n^3)`` |
| [`adjugate`](#linearalgebrafpadjugate) | 余因子行列の転置（随伴行列）を計算します。 | ``O(n^3)`` |
| [`hafnian`](#linearalgebrafphafnian) | 対称行列の完全マッチングに対する重み付き和を計算します。 | 最悪時は計算量は ``O((n / 2)^4 2^{n/2})`` となります。 |

### `LinearAlgebraFp.rank`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L948)

```python
rank() -> int
```

行列のランクを計算します。

**戻り値** — 行列のランク

| 例外 | 説明 |
| --- | --- |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量** — ``O(nm * min(n, m))``

### `LinearAlgebraFp.factorize`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L963)

```python
factorize() -> LUFactorization
```

右辺を変えて繰り返し解くために正則行列を分解します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が特異または正方行列でない場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量** — O(n³)

### `LinearAlgebraFp.rref`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1012)

```python
rref() -> tuple[LinearAlgebraFp, list[int]]
```

既約行階段形と、ピボット列の添字を昇順に並べたリストを返します。

**時間計算量** — O(nm min(n,m) + n + m)

### `LinearAlgebraFp.null_space`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1021)

```python
null_space() -> list[list[int]]
```

右零空間の基底を自由列の昇順で返します。

**時間計算量** — O(nm min(n,m) + n + m²)

### `LinearAlgebraFp.solve_one`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1029)

```python
solve_one(b: Sequence[int]) -> list[int]
```

基底を構築せず、自由変数を 0 として A x = b を解きます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 解が存在しないか、次元が一致しない場合。 |

**時間計算量** — O(nm min(n,m) + n + m)

### `LinearAlgebraFp.is_skew_symmetric`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1044)

```python
is_skew_symmetric() -> bool
```

行列が歪対称（A^T = -A）かを判定します。

**戻り値** — bool: 行列が歪対称なら True、そうでなければ False。

**注意点**

歪対称行列はすべての i,j について A[i,j] = -A[j,i] を満たします。歪対称行列は正方行列に限ります。

**時間計算量** — ``O(n^2)``

### `LinearAlgebraFp.lgv`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1066)

```python
lgv() -> int
```

n 列を昇順に選ぶすべての方法について、できる正方行列の行列式を合計します。

LGV 公式では、有向閉路のないグラフで始点 i から終点候補 j への経路数を (i, j) 成分に入れます。頂点を共有しない経路の組を、終点の並べ替えに応じて符号を付けて数えます。経路が交わらないときに始点と終点の順序が必ず一致するなら、通常の個数になります。この条件は利用側で確認します。正方行列では終点は固定です。

| 例外 | 説明 |
| --- | --- |
| `NotImplementedError` | 列数が行数より多く、法が素数でない場合。 |

**時間計算量** — n 行 m 列に対して O(n² m + n³) 回の剰余演算。

**空間計算量** — O(n² + m)

**使用例**

```python
from cplib.mathematics import LinearAlgebraFp

LinearAlgebraFp(2, 2, [[1, 1], [0, 1]]).lgv()  # => 1
LinearAlgebraFp(2, 3, [[1, 1, 0], [0, 1, 1]]).lgv()  # => 3
```

### `LinearAlgebraFp.pfaffian`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1118)

```python
pfaffian() -> int
```

交代行列のパフィアンを計算します。

**戻り値** — _mod を法とするパフィアン。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合、歪対称行列でない場合、または対角成分が法による剰余において非零である場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**注意点**

A^T = -A かつ対角成分が 0 である必要があります。標数 2 の場合も対角成分は 0 でなければなりません。偶数サイズの交代行列 A では det(A) = pf(A)**2 です。奇数サイズの交代行列のパフィアンは 0、空行列のパフィアンは 1 です。

**時間計算量** — ``O(n^3)``

### `LinearAlgebraFp.linear_equations`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1173)

```python
linear_equations(b: list[int]) -> LinearEquationResult
```

連立一次方程式 Ax = b を解きます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `b` | `list[int]` | 右辺ベクトル |

**戻り値**

LinearEquationResult: 解空間の次元、特解ベクトル、基底ベクトルを保持します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 解がない場合、または次元が一致しない場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**注意点** — 一般解は x = particular + sum(c_i * basis[i]) です。

**時間計算量** — O(nm min(n,m) + n + m²)

### `LinearAlgebraFp.hessenberg_decomposition`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1237)

```python
hessenberg_decomposition() -> tuple['LinearAlgebraFp', 'LinearAlgebraFp']
```

この行列と相似な上ヘッセンベルグ行列を返します。

**戻り値**

次の条件を満たすペア ``(H, P)``：``H = P^-1 A P``。行列 ``H`` は上ヘッセンベルグ形式であり、``H[i][j] = 0`` が ``i > j + 1`` の場合に成立します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量** — ``O(n^3)``

### `LinearAlgebraFp.characteristic_polynomial`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1295)

```python
characteristic_polynomial() -> list[int]
```

行列の特性多項式を計算します。

**戻り値** — 次数 0 から n までの特性多項式の係数

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合 |
| `NotImplementedError` | 法が素数でない場合。 |

**注意点**

特性多項式は det(xI - A) で表されます。固有値は本多項式の根です。

**時間計算量** — ``O(n^3)``

### `LinearAlgebraFp.diagonalize`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1397)

```python
diagonalize() -> DiagonalizationResult | None
```

可能であれば、現在の有限体上で行列を対角化します。

**戻り値**

行列が ``F_mod`` 上で対角化可能なら ``DiagonalizationResult``、それ以外は ``None``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合 |
| `NotImplementedError` | 法が素数でない場合。 |

**注意点**

返される変換行列 ``P`` は固有ベクトルを列に並べたもので、返される対角行列 ``D`` に対して ``P^-1 A P = D`` を満たします。拡大体上での対角化は行いません。特性多項式が現在の体上で完全に一次式に分解できる場合、相似な上ヘッセンベルグ行列の固有空間を求め、相似変換で元の座標に戻します。

**時間計算量**

期待計算量は ``O(n^3 + R(n))``。``R(n)`` は特性多項式の根探索コストです。

### `LinearAlgebraFp.pow_by_diagonalization`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1457)

```python
pow_by_diagonalization(k: int) -> 'LinearAlgebraFp | None'
```

可能な場合は対角化を用いて行列のべき乗を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 指数（非負） |

**戻り値**

現在の法で定まる体上で行列を対角化できる場合は k 乗を返し、できない場合は ``None`` を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合、または k が負の場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量**

期待計算量は O(n**3 + R(n) + n log(k + 1))。R(n) は特性多項式の根探索コストです。

### `LinearAlgebraFp.companion_matrix`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1490)

```python
LinearAlgebraFp.companion_matrix(polynomial: Sequence[int]) -> 'LinearAlgebraFp'
```

コンパニオン行列を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `polynomial` | `Sequence[int]` | 次数の昇順で並んだモニック多項式 ``[c_0, c_1, ..., c_n]``。 |

**戻り値**

``C e_i = e_{i+1}`` (``i < n - 1``) および ``C e_{n-1} = -sum(c_i e_i)`` を満たすコンパニオン行列 ``C``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 係数列が空、または末尾係数が現在の法を法として 1 と合同でない場合。 |

**時間計算量** — 密行列の確保を含めて O(n**2)。

**空間計算量** — O(n**2)。定数多項式 [1] からは 0×0 行列が得られます。

### `LinearAlgebraFp.companion_power`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1523)

```python
LinearAlgebraFp.companion_power(characteristic_polynomial: Sequence[int], k: int) -> 'LinearAlgebraFp'
```

コンパニオン行列の冪を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `characteristic_polynomial` | `Sequence[int]` | 次数の昇順で並んだモニック多項式 ``[c_0, c_1, ..., c_n]``。 |
| `k` | `int` | 指数（非負） |

**戻り値**

``C^k``。ここで ``C`` は ``C e_i = e_{i+1}`` (``i < n - 1``) および ``C e_{n-1} = -sum(c_i e_i)`` を満たすコンパニオン行列です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 多項式が空、現在の法に対してモニックでない、または k が負の場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量**

多項式乗算の計算量を M(n) として O(M(n) log(k + 1) + n**2)。法が必要な NTT の変換長に対応していなければ、M(n) は最大 O(n**2) です。

**空間計算量** — O(n**2).

### `LinearAlgebraFp.block_companion_matrix`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1581)

```python
LinearAlgebraFp.block_companion_matrix(polynomials: Sequence[Sequence[int]]) -> 'LinearAlgebraFp'
```

コンパニオンブロックからなるブロック対角行列を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `polynomials` | `Sequence[Sequence[int]]` | 昇べき順に並んだモニックなブロック多項式。 |

**戻り値** — ブロック対角型コンパニオン行列。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ブロック多項式が空、または現在の法に対してモニックでない場合。空のブロックリストは許容されます。 |

**時間計算量**

O(b + n**2)、ここで b はブロックの数、n はブロックの総次数を表します。定数ブロックは行も列も追加しません。

**空間計算量** — O(n**2).

### `LinearAlgebraFp.block_companion_power`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1619)

```python
LinearAlgebraFp.block_companion_power(polynomials: Sequence[Sequence[int]], k: int) -> 'LinearAlgebraFp'
```

ブロック対角コンパニオン行列の冪乗を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `polynomials` | `Sequence[Sequence[int]]` | 昇べき順に並んだモニックなブロック多項式。 |
| `k` | `int` | 指数（非負） |

**戻り値** — ``diag(C(f_1)^k, C(f_2)^k, ...)``.

| 例外 | 説明 |
| --- | --- |
| `ValueError` | k が負、またはいずれかのブロック多項式が空か、現在の法に対してモニックでない場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量**

O(b + n**2 + sum(M(deg(f_i)) log(k + 1)))。結果を格納する n 行 n 列の密行列の確保を含みます。b はブロック数です。

**空間計算量** — O(n**2).

### `LinearAlgebraFp.cyclic_frobenius_form`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1662)

```python
cyclic_frobenius_form(*, max_retry: int = 8) -> FrobeniusCyclicForm | None
```

行列が巡回行列の場合に、一ブロックのフロベニウス標準形を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `max_retry` | `int` | 最初の座標ベクトルと全要素が 1 のベクトルの後に試すランダム候補数（0 以上）。 |

**戻り値**

巡回ベクトルが見つかれば ``FrobeniusCyclicForm``、見つからなければ ``None`` を返します。返す標準形は ``A P = P C`` を満たし、``P`` は基底変換行列、``C`` はコンパニオン行列です。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合、または max_retry が負の場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量**

最悪計算量は O((R + 2) n**3)。巡回ベクトルが見つかれば早期終了します。None が返っても A が非巡回とは限りません。

**空間計算量** — O(n**2)。候補は必要になったときだけ生成します。

### `LinearAlgebraFp.pow_by_frobenius`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1710)

```python
pow_by_frobenius(k: int, *, max_retry: int = 0) -> 'LinearAlgebraFp'
```

フロベニウス形式を用いて行列のべき乗を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 指数（非負） |
| `max_retry` | `int` | 決定論的な形式探索候補の後に行う、任意のランダム試行回数。 |

**戻り値** — 行列を k 乗した値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、k が負、または max_retry が負の場合。 |
| `RuntimeError` | すべての候補でフロベニウス形式を構成できない場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量**

frobenius_form の計算量に加えて、ブロックのべき乗と復元に O(n**3 + sum(M(deg(f_i)) log(k + 1)))。

### `LinearAlgebraFp.frobenius_form`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L1737)

```python
frobenius_form(*, max_retry: int = 0) -> FrobeniusForm
```

不変因子を用いたフロベニウス分解を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `max_retry` | `int` | 決定論的な先頭ベクトル候補の後に追加で試すランダムな先頭ベクトル数（0 以上）。 |

**戻り値**

``FrobeniusForm``。返すブロック多項式は不変因子で、各非定数因子は次の因子を割り切ります。まずクリロフブロック分解を求め、次に表示行列を多項式環上でスミス標準形に変換して不変因子を求めます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合、または max_retry が負の場合。 |
| `RuntimeError` | すべての候補分解で条件を確認できない場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量**

まず巡回ベクトルを 2 回試し、各試行に O(n**3) かかります。見つからなければ、先頭ベクトルと基底の順序の組を、n <= 64 の場合は最大 6 + R + n 通り、それ以外は最大 6 + R 通り試します。各試行ではクリロフ基底の構成に O(n**3) を要します。さらに多項式のスミス標準形を求める消去と生成元の復元を行い、その計算量は途中の多項式の次数に依存します。

**注意点**

返す前に候補の変換行列の可逆性と A P = P F を検証します。入力要素は変更しません。

### `LinearAlgebraFp.krylov_block_decomposition`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2096)

```python
krylov_block_decomposition(
    *,
    max_retry: int = 8,
    reverse_basis: bool = False,
    leading_vector: Sequence[int] | None = None,
) -> KrylovBlockForm
```

空間をクリロフ生成ブロックに分解します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `max_retry` | `int` | leading_vector の後、標準基底ベクトルの前に試すランダムな初期ベクトルの最大数（0 以上）。 |
| `reverse_basis` | `bool` | 標準基底ベクトルを逆順に試すかどうか。 |
| `leading_vector` | `Sequence[int] \| None` | 標準基底ベクトルより先に試す任意の初期ベクトル。 |

**戻り値**

``A P = P T`` を満たす基底行列 ``P`` と作用行列 ``T`` を持つ ``KrylovBlockForm``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、max_retry が負、または leading_vector の長さが不適合の場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**注意点**

現在の素数体上の正方行列で使えますが、``T`` がブロック対角とは限りません。完全なフロベニウス分解の中間形式です。

**時間計算量**

最悪時 ``O(n**3 + R n**2)``。完全な基底が見つかれば、残りのシードを生成・簡約せずに終了します。

**空間計算量** — O(n**2).

### `LinearAlgebraFp.vector_minimum_polynomial`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2211)

```python
vector_minimum_polynomial(vector: Sequence[int]) -> list[int]
```

指定したベクトルを零に写す最小次数のモニック多項式を返します。

係数は昇べき順です。零ベクトルでは [1] を返します。素数体上の正方行列と、次元が一致するベクトルを指定します。

**時間計算量** — 次数 d に対して O(n + d n²)。

**空間計算量** — O(n(d+1))

### `LinearAlgebraFp.minimum_polynomial`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2229)

```python
minimum_polynomial(*, max_retry: int = 0) -> list[int]
```

最大の不変因子の係数を昇べき順で返します。

空行列では [1] を返します。入力の検査と再試行は `frobenius_form` と同じです。

**時間計算量** — `frobenius_form` と同じです。

### `LinearAlgebraFp.pow_vec`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2240)

```python
pow_vec(k: int, vector: Sequence[int]) -> list[int]
```

ベクトルに Aᵏ を作用させます。素数法で大きな冪を計算するときはクリロフ基底を利用します。

`MatrixMod.pow_vec` と同様に k は非負で、A は正方行列に限ります。クリロフ基底を使う場合は FPS が共有する法を行列の法に合わせます。

**時間計算量**

次数 d のクリロフ基底を使う場合は O(n + d n² + M(d) log(k+1))。それ以外は `MatrixMod.pow_vec` と同じです。

### `LinearAlgebraFp.bilinear_power`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2266)

```python
bilinear_power(k: int, left: Sequence[int], right: Sequence[int]) -> int
```

階数の上限が分かっている線形漸化式を使い、leftᵀ Aᵏ right を求めます。

素数体上の正方行列、次元が一致するベクトル、k >= 0 が必要です。空行列以外では FPS が共有する法を行列の法に合わせます。

**時間計算量** — 多項式積の計算量を M として O(n³ + M(n) log(k+2))。

### `LinearAlgebraFp.pow_by_frobenius_form`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2296)

```python
pow_by_frobenius_form(form: FrobeniusForm, k: int) -> 'LinearAlgebraFp'
```

与えられたフロベニウス形式から行列の冪乗を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `form` | `FrobeniusForm` | 現在の法におけるこの行列のフロベニウス形式。呼び出し側が A P = P F と、ブロック多項式が F を表すことを保証します。これらの等式はここでは再計算しません。 |
| `k` | `int` | 指数（非負） |

**戻り値** — 行列を k 乗した値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、形式の次元が不一致、k が負、ブロック多項式が不正、または変換が特異な場合。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量** — O(n**3 + sum(M(deg(f_i)) log(k + 1)))。

### `LinearAlgebraFp.submatrix`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2333)

```python
submatrix(i: int, j: int) -> 'LinearAlgebraFp'
```

行 i と列 j を削除して部分行列を抽出します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 削除する行の添字 |
| `j` | `int` | 削除する列の添字 |

**戻り値** — LinearAlgebraFp: (n-1) × (m-1) 部分行列

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 添字が範囲外の場合。 |

**時間計算量** — ``O(nm)``

### `LinearAlgebraFp.minor`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2355)

```python
minor(i: int, j: int) -> int
```

行 i と列 j を削除して小行列式を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 削除する行の添字 |
| `j` | `int` | 削除する列の添字 |

**戻り値** — int: (n-1) × (n-1) 部分行列の行列式。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 添字が範囲外の場合、または行列が正方行列でない場合。 |

**注意点**

小行列式 M_ij は、行 i と列 j を削除した部分行列の行列式です。

**時間計算量** — ``O(n^3)``

### `LinearAlgebraFp.cofactor`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2378)

```python
cofactor(i: int, j: int) -> int
```

余因子 C_ij = (-1)^(i+j) * M_ij を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 行添字 |
| `j` | `int` | 列添字 |

**戻り値** — int: _mod を法とする余因子の値。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 添字が範囲外の場合、または行列が正方行列でない場合。 |

**注意点**

余因子は符号付き小行列式です：C_ij = (-1)^(i+j) * M_ij。M_ij は小行列式です。

**時間計算量** — ``O(n^3)``

### `LinearAlgebraFp.adjugate`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2402)

```python
adjugate() -> 'LinearAlgebraFp'
```

余因子行列の転置（随伴行列）を計算します。

**戻り値** — A * adj(A) = det(A) * I を満たす随伴行列 adj(A)。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合 |
| `NotImplementedError` | 法が素数でない場合。 |

**注意点** — すべての余因子を計算せずに済む効率的なアルゴリズム。

**時間計算量** — ``O(n^3)``

### `LinearAlgebraFp.hafnian`

[LinearAlgebraFp のメソッド](#linearalgebrafp-メソッド) · [ソース](../matrix.py#L2425)

```python
hafnian() -> int
```

対称行列の完全マッチングに対する重み付き和を計算します。

**時間計算量**

- 最悪時は計算量は ``O((n / 2)^4 2^{n/2})`` となります。

**戻り値**

現在の法を法とするハフニアン。奇数サイズの行列では 0、空行列では法を法として 1 を返します。マッチングは異なる添字を組にするため、対角成分は無視します。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、または現在の法で対称でない場合。 |

**空間計算量** — 多項式行列を格納する明示的なスタックに、最悪時 O(n**4) の領域を使います。

**注意点**

この除算を使わない手法は合成数法でも動作します。多項式に持ち上げた下三角表現に Björklund のアルゴリズムを適用します。PyPy での再帰呼び出しを避けるため、走査には明示的なスタックを使います。

## `LUFactorization`

[メソッド](#lufactorization-メソッド) · [ソース](../matrix.py#L2552)

素数体上の正則行列に対する行交換付き LU 分解。

分解時の係数と法を保存します。後から入力行列を変更しても求解には影響しません。

```python
LUFactorization(lu: list[list[int]], order: list[int], determinant: int, mod: int)
```

まとめて格納した LU 因子、行の順序、行列式、素数法を受け取り、内部で保持します。

有効な分解は `LinearAlgebraFp.factorize()` で構築してください。

**構築時間** — O(n log mod)

**空間計算量** — O(n²)

**使用例**

```python
from cplib.mathematics import LinearAlgebraFp

lu = LinearAlgebraFp(2, 2, [[0, 1], [1, 2]]).factorize()
lu.solve([3, 7])  # => [1, 3]
```

### `LUFactorization` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`determinant`](#lufactorizationdeterminant) | 行交換の符号を含めた行列式を返します。 | O(1) |
| [`solve`](#lufactorizationsolve) | 分解時の法で、長さ n のベクトルを右辺とする A x = b を解きます。 | O(n²) |
| [`solve_many`](#lufactorizationsolve_many) | n 行 t 列の行列 B の各列を右辺として A X = B を解きます。 | O(n² t + n + t) |

### `LUFactorization.determinant`

[LUFactorization のメソッド](#lufactorization-メソッド) · [ソース](../matrix.py#L2581)

```python
determinant() -> int
```

行交換の符号を含めた行列式を返します。

**時間計算量** — O(1)

### `LUFactorization.solve`

[LUFactorization のメソッド](#lufactorization-メソッド) · [ソース](../matrix.py#L2589)

```python
solve(b: Sequence[int]) -> list[int]
```

分解時の法で、長さ n のベクトルを右辺とする A x = b を解きます。

**時間計算量** — O(n²)

### `LUFactorization.solve_many`

[LUFactorization のメソッド](#lufactorization-メソッド) · [ソース](../matrix.py#L2609)

```python
solve_many(b: _MatrixModT) -> _MatrixModT
```

n 行 t 列の行列 B の各列を右辺として A X = B を解きます。

B の法は分解時の法と一致する必要があります。結果の型は B と同じです。

**時間計算量** — O(n² t + n + t)

## `SparseMatrixMod`

[メソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2629) · [Library Checker · sparse_matrix_det](../../../test/library_checker/sparse_matrix_det.test.py)

法演算を行う疎行列。

行データは昇順にソートされた ``(column, value)`` のペアとして格納されるため、本クラスは大規模な疎行列に対するブラックボックス型の線形代数演算に適しています。

```python
SparseMatrixMod(n: int, m: int, entries: Sequence[tuple[int, int, int]] | None = None)
```

``n`` 行 ``m`` 列の疎行列を作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 行数。 |
| `m` | `int` | 列数。 |
| `entries` | `Sequence[tuple[int, int, int]] \| None` | 初期値として指定できる ``(row, column, value)`` の三つ組。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 次元が負、または要素の添字が範囲外の場合。 |

**構築時間** — ``entries`` がなければ ``O(n)``、ある場合は ``O(n + e log e)``。

| 属性 | 説明 |
| --- | --- |
| `_mod` | 演算に使う法。 |
| `_is_prime` | 法が素数かどうか。 |
| `_n` | 行数。 |
| `_m` | 列数。 |
| `_rows` | 各行の非零要素を、ソート済みの ``(column, value)`` の組として格納します。 |
| `_nnz` | 非ゼロ要素の数。 |

**注意点**

素数法のみをサポートします。``determinant`` と多項式関連のルーチンはランダム化アルゴリズムを使います。

**空間計算量** — ``O(n + nnz)``

**計算量の記号**

``n`` は行数、``m`` は列数、``nnz`` は非零要素数、``e`` は座標形式で与えた要素数、``R`` はランダム化アルゴリズムの ``max_retry`` です。

**使用例**

```python
from cplib.mathematics import SparseMatrixMod

matrix = SparseMatrixMod(2, 2, [(0, 1, 7)])
matrix.matvec([1, 2])  # => [14, 0]
```

### `SparseMatrixMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_edges`](#sparsematrixmodfrom_edges) | 座標形式の要素から疎行列を構築します。 | ``O(n + e log e)`` となります。ここで ``e = len(entries)`` です。 |
| [`set_mod`](#sparsematrixmodset_mod) | このクラスの全インスタンスで共有する素数法を設定します。 | 素数判定に加え、法が変わった場合は FPS の法も初期化します。2**64 未満では決定的、それ以上では確率的に素数を判定します。 |
| [`get_mod`](#sparsematrixmodget_mod) | 現在の法を返します。 | O(1) |
| [`shape`](#sparsematrixmodshape) | 行数と列数を返します。 | O(1) |
| [`is_square`](#sparsematrixmodis_square) | 疎行列が正方行列かどうかを判定します。 | O(1) |
| [`nnz`](#sparsematrixmodnnz) | 現在格納されている非零要素の個数を返します。 | O(1) |
| [`to_dense`](#sparsematrixmodto_dense) | 疎行列を同じ要素と法を持つ密な ``MatrixMod`` に変換します。 | ``O(nm + nnz)`` |
| [`matvec`](#sparsematrixmodmatvec) | 行列とベクトルの積 ``A @ vector`` を計算します。 | ``O(nnz + n)`` |
| [`transpose_matvec`](#sparsematrixmodtranspose_matvec) | 転置行列とベクトルの積 ``A^T @ vector`` を計算します。 | ``O(nnz + n + m)`` |
| [`scalar_sequence`](#sparsematrixmodscalar_sequence) | スカラーのクリロフ列 ``left^T (B^i) right`` を列挙します。 | O(length * (nnz + n + 1) + 1)。 |
| [`bilinear_power`](#sparsematrixmodbilinear_power) | 階数の上限が分かっている線形漸化式を使い、leftᵀ Aᵏ right を求めます。 | 多項式積の計算量を M として O(n(nnz + n) + M(n) log(k+2))。 |
| [`solve`](#sparsematrixmodsolve) | 疎な正則行列を係数とする A x = b を解きます。 | `vector_minimum_polynomial` の計算量に O(n(nnz + n)) を加えたものです。 |
| [`annihilating_polynomial`](#sparsematrixmodannihilating_polynomial) | ``vector`` から生成されるクリロフ列を零化するモニック多項式（最高次係数が 1 の多項式）を求めます。 | 最悪時は O(R n (nnz + n) + R M(n) log(n + 1)) の計算量となり、成功時には早期に処理を終了します。M(n) は多項式乗算のコストを表します。 |
| [`vector_minimum_polynomial`](#sparsematrixmodvector_minimum_polynomial) | ``vector`` が生成するクリロフ列の最小多項式を計算します。 | `annihilating_polynomial` と同じです。 |
| [`minimum_polynomial`](#sparsematrixmodminimum_polynomial) | 行列全体の最小多項式を計算します。 | 候補生成は O(R n (nnz + n) + R M(n) log(n + 1))。M(n) は多項式乗算のコストです。候補次数が 1 < d < n の場合、検証に O(n d (nnz + n)) を追加します。d = 1 では O(nnz + n)、d = n では追加の検証は不要です。 |
| [`apply_polynomial_to_vector`](#sparsematrixmodapply_polynomial_to_vector) | 多項式 ``f`` に対して ``f(A) @ vector`` を計算します。 | 次数 d の関係式と L 個の入力係数を指定した場合、検証を含めて O(M(max(L, d)) + d (nnz + n))。関係式を省略し L <= 2n+1 なら O(L(nnz+n) + n)。それより長い場合は関係式を指定した場合に `vector_minimum_polynomial` の計算量を加えます。 |
| [`pow_vec`](#sparsematrixmodpow_vec) | 密行列の冪を構築せずに ``A^k @ vector`` を計算します。 | 次数 d の関係式を指定し k > 0 の場合、検証を含めて O(M(d) log(k+1) + d (nnz + n))。関係式を省略し k <= 2n なら直接計算で O(n + k(nnz + n))。それより大きい k では関係式を指定した場合に `annihilating_polynomial` の計算量を加えます。指数 0 は O(n)。 |
| [`determinant`](#sparsematrixmoddeterminant) | 疎な正方行列の行列式を計算します。 | ``O(R n (nnz + n))`` |

### `SparseMatrixMod.from_edges`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2710)

```python
SparseMatrixMod.from_edges(n: int, m: int, entries: Sequence[tuple[int, int, int]]) -> SparseMatrixMod
```

座標形式の要素から疎行列を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 行数。 |
| `m` | `int` | 列数。 |
| `entries` | `Sequence[tuple[int, int, int]]` | 疎行列の要素。 |

**戻り値**

新しい n×m 行列。重複要素は現在の法で加算し、和が 0 の要素は除外します。

**時間計算量** — ``O(n + e log e)`` となります。ここで ``e = len(entries)`` です。

### `SparseMatrixMod.set_mod`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2729)

```python
SparseMatrixMod.set_mod(mod: int, primality_check: bool = True) -> None
```

このクラスの全インスタンスで共有する素数法を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `mod` | `int` | 1 より大きい素数。 |
| `primality_check` | `bool` | 素数判定を明示的に行うかどうか。False の場合、素数であることは呼び出し元が保証し、FPS ヘルパーも検証する場合があります。 |

**戻り値** — None。共有の FormalPowerSeriesMod の設定も同期します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 法が無効な場合。検証または FPS の初期化に失敗した場合は、このクラスの以前の設定を保持します。 |

**時間計算量**

素数判定に加え、法が変わった場合は FPS の法も初期化します。2**64 未満では決定的、それ以上では確率的に素数を判定します。

### `SparseMatrixMod.get_mod`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2755)

```python
get_mod() -> int
```

現在の法を返します。

**戻り値** — このクラスのインスタンスで共有する法。

**時間計算量** — O(1)

### `SparseMatrixMod.shape`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2768)

```python
shape: tuple[int, int]
```

行数と列数を返します。

**時間計算量** — O(1)

### `SparseMatrixMod.is_square`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2776)

```python
is_square() -> bool
```

疎行列が正方行列かどうかを判定します。

**戻り値** — 行数と列数が等しい場合は True、それ以外の場合は False を返します。

**時間計算量** — O(1)

### `SparseMatrixMod.nnz`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2788)

```python
nnz() -> int
```

現在格納されている非零要素の個数を返します。

**戻り値** — 重複を統合した後に格納されている非零要素の数。

**時間計算量** — O(1)

### `SparseMatrixMod.to_dense`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2800)

```python
to_dense() -> MatrixMod
```

疎行列を同じ要素と法を持つ密な ``MatrixMod`` に変換します。

**戻り値** — 同じ要素と法を持つ密行列。

**注意点**

この行列と MatrixMod の共有法を揃えます。MatrixMod.set_mod() と同様、既存の MatrixMod インスタンスにも影響します。

**時間計算量** — ``O(nm + nnz)``

### `SparseMatrixMod.matvec`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2822)

```python
matvec(vector: Sequence[int], row_scale: Sequence[int] | None = None) -> list[int]
```

行列とベクトルの積 ``A @ vector`` を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vector` | `Sequence[int]` | 右から乗算する列ベクトル。 |
| `row_scale` | `Sequence[int] \| None` | 行ごとの倍率。指定した場合は ``diag(row_scale) @ A @ vector`` を計算します。 |

**戻り値** — ``_mod`` を法とするベクトル ``A @ vector``。

**時間計算量** — ``O(nnz + n)``

### `SparseMatrixMod.transpose_matvec`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2851)

```python
transpose_matvec(vector: Sequence[int]) -> list[int]
```

転置行列とベクトルの積 ``A^T @ vector`` を計算します。

Wiedemann 法や Lanczos 法のソルバーなど、行列と転置行列の作用が必要なブラックボックス線形代数に有用です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vector` | `Sequence[int]` | ``A^T`` と乗算する列ベクトル。 |

**戻り値** — ``_mod`` を法とするベクトル ``A^T @ vector``。

**時間計算量** — ``O(nnz + n + m)``

### `SparseMatrixMod.scalar_sequence`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2884)

```python
scalar_sequence(
    left: Sequence[int],
    right: Sequence[int],
    length: int,
    row_scale: Sequence[int] | None = None,
) -> list[int]
```

スカラーのクリロフ列 ``left^T (B^i) right`` を列挙します。

ここで ``B`` は行列自体です。``row_scale`` が指定されている場合は、行スケーリング後の ``diag(row_scale) @ A`` です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `left` | `Sequence[int]` | 左側から使う行ベクトル。 |
| `right` | `Sequence[int]` | 初期の列ベクトル。 |
| `length` | `int` | 生成する項数（0 以上）。 |
| `row_scale` | `Sequence[int] \| None` | 各行列・ベクトル積の前に適用する任意の対角行スケーリング。 |

**戻り値**

数列 ``[left^T right, left^T B right, ..., left^T B^(length-1) right]``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 次元が異なる、行列が正方でない、または length が負の場合。length が 0 でも行スケーリングを検証します。 |

**時間計算量** — O(length * (nnz + n + 1) + 1)。

**空間計算量** — O(length + n)。

### `SparseMatrixMod.bilinear_power`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2946)

```python
bilinear_power(k: int, left: Sequence[int], right: Sequence[int]) -> int
```

階数の上限が分かっている線形漸化式を使い、leftᵀ Aᵏ right を求めます。

素数体上の正方行列、次元が一致するベクトル、k >= 0 が必要です。空行列以外では FPS が共有する法を行列の法に合わせます。

**時間計算量** — 多項式積の計算量を M として O(n(nnz + n) + M(n) log(k+2))。

### `SparseMatrixMod.solve`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L2964)

```python
solve(b: Sequence[int], *, max_retry: int = 8) -> list[int]
```

疎な正則行列を係数とする A x = b を解きます。

ベクトルの最小多項式を使い、求めた解を検算します。特異行列でも解が得られることがありますが、一意性は保証しません。入力が不正な場合、乱択射影が失敗した場合、関係式の定数項が 0 の場合は ValueError を送出します。

**時間計算量** — `vector_minimum_polynomial` の計算量に O(n(nnz + n)) を加えたものです。

### `SparseMatrixMod.annihilating_polynomial`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L3004)

```python
annihilating_polynomial(vector: Sequence[int], *, max_retry: int = 8) -> list[int]
```

``vector`` から生成されるクリロフ列を零化するモニック多項式（最高次係数が 1 の多項式）を求めます。

係数は次数の降順で返されます：

``[1, c_1, ..., c_d]``

これらは次を満たします：

``A^d v + c_1 A^(d-1) v + ... + c_d v = 0``.

この係数順は Berlekamp–Massey の出力と一致し、内部のブラックボックス線形代数ルーチンで使いやすい形式です。通常の多項式係数順 ``[c_0, c_1, ..., c_d]``（``c_0 + c_1 x + ... + c_d x^d``）が必要な場合は、`vector_minimum_polynomial` を使ってください。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vector` | `Sequence[int]` | クリロフ軌道の開始ベクトル。 |
| `max_retry` | `int` | 試行するランダム射影の最大数（0 以上）。 |

**戻り値**

ベクトルの最小多項式を最高次係数が 1 になるように正規化し、係数を次数の降順で返します。零ベクトルの場合は `[1]` を返します。入力は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 次元不一致、行列が非正方、max_retry が負、または条件を確認できる多項式を復元できない場合。試行回数が 0 で成功するのは vector が零の場合だけです。 |

**注意点**

射影因子を最小公倍数でまとめ、vector 上で候補を検証できた時点で終了します。ランダム射影に失敗しても誤った多項式は返しません。

**時間計算量**

最悪時は O(R n (nnz + n) + R M(n) log(n + 1)) の計算量となり、成功時には早期に処理を終了します。M(n) は多項式乗算のコストを表します。

**空間計算量** — 多項式 GCD の作業領域を含めて O(n log(n + 1)) の空間。

### `SparseMatrixMod.vector_minimum_polynomial`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L3102)

```python
vector_minimum_polynomial(vector: Sequence[int], *, max_retry: int = 8) -> list[int]
```

``vector`` が生成するクリロフ列の最小多項式を計算します。

``m(A) @ vector = 0`` を満たす、最小次数のモニック多項式 ``m(x)`` を返します。

係数は定数項から次数の昇順で返します。

``[c_0, c_1, ..., c_d]`` は ``c_0 + c_1 x + ... + c_d x^d`` を表します。

例えば、``[0, 1]`` は ``m(x) = x`` を意味します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `vector` | `Sequence[int]` | クリロフ軌道の開始ベクトル。 |
| `max_retry` | `int` | 試すランダム射影の回数。 |

**戻り値** — 正規化した係数の昇順リスト。零ベクトルなら [1]。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | annihilating_polynomial と同じ条件です。 |

**時間計算量** — `annihilating_polynomial` と同じです。

### `SparseMatrixMod.minimum_polynomial`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L3135)

```python
minimum_polynomial(*, max_retry: int = 8) -> list[int]
```

行列全体の最小多項式を計算します。

線形作用素として ``m(A) = 0`` を満たす最小次数のモニック多項式 ``m(x)`` を返します。

係数は次数の昇順に返されます：

``[c_0, c_1, ..., c_d]`` は ``c_0 + c_1 x + ... + c_d x^d`` を表します。

内部ではランダム化ブラックボックスアルゴリズムを使います。各ランダム射影から真の最小多項式の因子を得て、それらの最小公倍数を取ります。次数 n の候補はすでに検証済みです。次数が n 未満の候補は、返す前にすべての座標ベクトルで検証します。次数 1 の候補は疎行列の要素を直接調べます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `max_retry` | `int` | 試行するランダム射影の最大数（0 以上）。 |

**戻り値**

行列の最小多項式を最高次係数が 1 になるように正規化し、係数を次数の昇順で返します。空行列の場合は `[1]` を返します。入力の行列は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、max_retry が負、または試行で A を零化する候補を復元できない場合。試行回数 0 で成功するのは空行列だけです。 |

**時間計算量**

候補生成は O(R n (nnz + n) + R M(n) log(n + 1))。M(n) は多項式乗算のコストです。候補次数が 1 < d < n の場合、検証に O(n d (nnz + n)) を追加します。d = 1 では O(nnz + n)、d = n では追加の検証は不要です。

**空間計算量** — 多項式 GCD の作業領域を含めて O(n log(n + 1)) の空間。

### `SparseMatrixMod.apply_polynomial_to_vector`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L3227)

```python
apply_polynomial_to_vector(
    polynomial: Sequence[int],
    vector: Sequence[int],
    *,
    vector_minimum_polynomial: Sequence[int] | None = None,
) -> list[int]
```

多項式 ``f`` に対して ``f(A) @ vector`` を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `polynomial` | `Sequence[int]` | 係数 ``[c_0, c_1, ..., c_d]`` は、関数 ``f(x) = c_0 + c_1 x + ... + c_d x^d`` を表す。 |
| `vector` | `Sequence[int]` | 行列多項式を適用する列ベクトル。 |
| `vector_minimum_polynomial` | `Sequence[int] \| None` | ``vector`` から生成したクリロフ列の最小多項式を、係数の昇べき順で指定します（省略可）。同じベクトルに複数の多項式を適用する場合に再計算を省けます。0 でない定数倍や、ほかの零化多項式でも構いません。使用前に正規化し、vector を零化することを確認します。 |

**戻り値** — ベクトル ``f(A) @ vector`` を ``_mod`` で割った余り。

**注意点**

関係式を省略した場合、次数が 2n 以下ならホーナー法を使います。それより高次ならベクトルの関係式で剰余を取ります。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 次元が異なる、行列が正方でない、指定関係式が零または vector を零化しない場合。内部で関係式を復元できない場合もあります。 |

**時間計算量**

次数 d の関係式と L 個の入力係数を指定した場合、検証を含めて O(M(max(L, d)) + d (nnz + n))。関係式を省略し L <= 2n+1 なら O(L(nnz+n) + n)。それより長い場合は関係式を指定した場合に `vector_minimum_polynomial` の計算量を加えます。

**空間計算量** — 関係式を指定した場合に使う空間は O(n + L + d)。クリロフ基底は保持しません。

### `SparseMatrixMod.pow_vec`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L3295)

```python
pow_vec(
    k: int,
    vector: Sequence[int],
    *,
    annihilating_polynomial: Sequence[int] | None = None,
) -> list[int]
```

密行列の冪を構築せずに ``A^k @ vector`` を計算します。

指数が大きい場合、`vector, A vector, A² vector, ...` の多項式関係式を求め、それを法として xᵏ を簡約します。指数が大きいほど行列を繰り返し掛ける方法に比べて有利です。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `k` | `int` | 非負の指数。 |
| `vector` | `Sequence[int]` | ``A^k`` を列ベクトルに作用させた結果。 |
| `annihilating_polynomial` | `Sequence[int] \| None` | 任意の降順係数 ``[1, c_1, ..., c_d]`` で、``A^d v + c_1 A^(d-1) v + ... + c_d v = 0`` を満たすもの。同じベクトルについて繰り返し呼ぶ場合、指定すると再計算を省けます。先頭係数の法による剰余は 1 でなければなりません。k > 0 の場合に関係式を検証し、k = 0 では無視します。 |

**戻り値** — ``_mod`` を法とするベクトル ``A^k @ vector``。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 次元が不一致、行列が正方でない、k が負、指定関係式がモニックでない、または vector を零化しない場合。ランダムな関係式の復元も失敗する場合があります。 |

**時間計算量**

次数 d の関係式を指定し k > 0 の場合、検証を含めて O(M(d) log(k+1) + d (nnz + n))。関係式を省略し k <= 2n なら直接計算で O(n + k(nnz + n))。それより大きい k では関係式を指定した場合に `annihilating_polynomial` の計算量を加えます。指数 0 は O(n)。

**空間計算量** — 関係式を指定した場合は O(n + d)。クリロフ基底は保存しません。

### `SparseMatrixMod.determinant`

[SparseMatrixMod のメソッド](#sparsematrixmod-メソッド) · [ソース](../matrix.py#L3363)

```python
determinant(*, max_retry: int = 8) -> int
```

疎な正方行列の行列式を計算します。

ランダム化ブラックボックスアルゴリズムです。無作為に選んだ可逆な対角行列を掛け、スカラーのクリロフ列に Berlekamp–Massey 法を適用して、前処理後の行列の特性多項式を復元します。最後に対角行列を掛けた影響を取り除きます。

**戻り値** — ``_mod`` を法とする ``det(A)``。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `max_retry` | `int` | 試行するランダム射影の最大数（0 以上）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、max_retry が負、または試行で行列式を復元できない場合。小さい体では、対角前処理がすべての試行で失敗することがあります。 |
| `NotImplementedError` | 法が素数でない場合。 |

**時間計算量** — ``O(R n (nnz + n))``

## `BitSet`

[メソッド](#bitset-メソッド) · [ソース](../matrix.py#L3421) · [Library Checker · matrix_rank_mod_2](../../../test/library_checker/matrix_rank_mod_2.test.py)

固定幅の整数にビットを詰めて保持するビット集合。

``n`` 個の真偽値をコンパクトな整数配列に格納し、集合のような所属判定・追加・削除・ビット演算を提供します。

```python
BitSet(n: int, bit_size: int = 63)
```

論理長 n の空のビットセットを作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 添字の集合のサイズ（0 以上）。 |
| `bit_size` | `int` | 各格納ブロックのビット数（正の値、既定値は 63）。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | n が負、または bit_size が正でない場合。 |

**構築時間** — O(ceil(n / bit_size) + 1)。

| 属性 | 説明 |
| --- | --- |
| `bit_size` | ワードあたりのビット数。 |
| `n` | 管理するビットの総数。 |
| `data` | ビットを詰めて格納したワード列。 |

**注意点**

使える添字は整数 0 <= x < n です。len(bits) は 1 が立っているビットの個数を数え、bits.n は全体の長さを表します。負の添字を末尾からの位置として扱いません。ビット演算では、ブロック幅が異なっていても n は一致する必要があります。

**空間計算量** — ビットを詰めた O(ceil(n / word_size) + 1) ワード。

**計算量の記号** — ``word_size`` は、各パック済みワードのビット数です。

**使用例**

```python
from cplib.mathematics import BitSet

bits = BitSet(8)
bits.add(3)
3 in bits  # => True
```

### `BitSet` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`add`](#bitsetadd) | ビット ``x`` を 1 にします。 | O(1) |
| [`discard`](#bitsetdiscard) | ビット ``x`` をクリアします。 | O(1) |
| [`repacked`](#bitsetrepacked) | 指定した正のブロック幅で独立したコピーを返します。 | O(ceil(n / bit_size) + ceil(n / self.bit_size) + 1) 回のブロック演算。 |
| [`__setitem__`](#bitset__setitem__) | 添字を指定してビットに値を代入します。 | 固定ブロック幅の場合、O(1) |
| [`__copy__`](#bitset__copy__) | 同じ論理長とブロック幅を持つ独立したコピーを返します。 | O(ceil(n / bit_size) + 1)。 |
| [`__contains__`](#bitset__contains__) | 指定した添字のビットが立っているかを判定します。 | 固定ブロック幅の場合、O(1) |
| [`__getitem__`](#bitset__getitem__) | 添字を指定してビットを読み取ります。 | 固定ブロック幅の場合、O(1) |
| [`__len__`](#bitset__len__) | 設定されているビットの数を返します。 | 固定ワードサイズの場合、O(n / bit_size + 1) |
| [`__xor__`](#bitset__xor__) | 2 つのビットセットの対称差を返します。 | O(ceil(n / bit_size) + ceil(n / other.bit_size) + 1) 回のブロック演算。 |
| [`__and__`](#bitset__and__) | 2 つのビットセットの共通部分を返します。 | O(ceil(n / bit_size) + ceil(n / other.bit_size) + 1) 回のブロック演算。 |
| [`__str__`](#bitset__str__) | ビットセットを ``0``/``1`` の文字列として返します。 | — |

### `BitSet.add`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3473)

```python
add(x: int) -> None
```

ビット ``x`` を 1 にします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | [0, n) に含まれる添字。 |

**戻り値** — None。すでに立っているビットを設定しても変化しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | x が [0, n) の範囲外にある場合。 |

**時間計算量** — O(1)

### `BitSet.discard`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3493)

```python
discard(x: int) -> None
```

ビット ``x`` をクリアします。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 消す添字。[0, n) の範囲外なら、存在しないものとして扱います。 |

**戻り値** — None。立っていないビットを消しても変化しません。

**時間計算量** — O(1)

### `BitSet.repacked`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3645)

```python
repacked(bit_size: int) -> BitSet
```

指定した正のブロック幅で独立したコピーを返します。

**時間計算量** — O(ceil(n / bit_size) + ceil(n / self.bit_size) + 1) 回のブロック演算。

### `BitSet.__setitem__`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3509)

```python
__setitem__(x: int, v: bool) -> None
```

添字を指定してビットに値を代入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | [0, n) の範囲の添字。負の添字を末尾からの位置として扱いません。 |
| `v` | `bool` | ビットを立てるかどうか。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | x が [0, n) の範囲外にある場合。 |

**時間計算量** — 固定ブロック幅の場合、O(1)

### `BitSet.__copy__`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3532)

```python
__copy__() -> 'BitSet'
```

同じ論理長とブロック幅を持つ独立したコピーを返します。

**戻り値** — このビットセットのコピー。

**時間計算量** — O(ceil(n / bit_size) + 1)。

### `BitSet.__contains__`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3545)

```python
__contains__(x: int) -> bool
```

指定した添字のビットが立っているかを判定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | クエリ対象の整数添字。 |

**戻り値** — x が立っていれば True。立っていない場合や [0, n) の範囲外なら False。

**時間計算量** — 固定ブロック幅の場合、O(1)

### `BitSet.__getitem__`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3559)

```python
__getitem__(x: int) -> bool
```

添字を指定してビットを読み取ります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | [0, n) の範囲の添字。負の添字を末尾からの位置として扱いません。 |

**戻り値** — ビットが設定されているかどうか。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | x が [0, n) の範囲外にある場合。 |

**時間計算量** — 固定ブロック幅の場合、O(1)

### `BitSet.__len__`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3578)

```python
__len__() -> int
```

設定されているビットの数を返します。

**戻り値** — 現在ビットが立っている添字の個数。

**時間計算量** — 固定ワードサイズの場合、O(n / bit_size + 1)

**使用例**

```python
from cplib.mathematics import BitSet

bits = BitSet(64)
bits.add(8)
len(bits)  # => 1
```

### `BitSet.__xor__`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3595)

```python
__xor__(other: 'BitSet') -> 'BitSet'
```

2 つのビットセットの対称差を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'BitSet'` | 論理長が同じビットセット。ブロック幅が異なる場合があります。 |

**戻り値** — このビットセットと同じブロック幅の新しいビットセット。どちらの入力も変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ビットセットの論理長が異なる場合。 |

**時間計算量** — O(ceil(n / bit_size) + ceil(n / other.bit_size) + 1) 回のブロック演算。

### `BitSet.__and__`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3618)

```python
__and__(other: 'BitSet') -> 'BitSet'
```

2 つのビットセットの共通部分を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `'BitSet'` | 論理長が同じビットセット。ブロック幅が異なる場合があります。 |

**戻り値** — このビットセットと同じブロック幅の新しいビットセット。どちらの入力も変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ビットセットの論理長が異なる場合。 |

**時間計算量** — O(ceil(n / bit_size) + ceil(n / other.bit_size) + 1) 回のブロック演算。

### `BitSet.__str__`

[BitSet のメソッド](#bitset-メソッド) · [ソース](../matrix.py#L3641)

```python
__str__() -> str
```

ビットセットを ``0``/``1`` の文字列として返します。

## `MatrixBinaryField`

[メソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3670)

2 元体の拡大体上の密行列です。既定の体は BinaryField64 です。

すべての演算はインスタンスに指定した体の上で行います。添字は 0 始まりです。行基本変形は元の行列を変更しません。

```python
MatrixBinaryField(
    n: int,
    m: int,
    from_array: Sequence[Sequence[int]] | None = None,
    *,
    field: BinaryField = BinaryField64,
)
```

**空間計算量** — n 行 m 列に対して O(n(m+1))。

**使用例**

```python
from cplib.mathematics import MatrixBinaryField

a = MatrixBinaryField(2, 2, [[0, 1], [1, 2]])
a.pow_vec(4, [1, 2])  # => [21, 34]
(~a).matvec(a.matvec([3, 7]))  # => [3, 7]
```

### `MatrixBinaryField` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`shape`](#matrixbinaryfieldshape) | 行数と列数を返します。 | O(1) |
| [`identity`](#matrixbinaryfieldidentity) | 単位行列を作ります。 | O(n²) |
| [`matvec`](#matrixbinaryfieldmatvec) | 列ベクトルを右から掛けます。 | O(n(m+1)) |
| [`pow_vec`](#matrixbinaryfieldpow_vec) | 列ベクトルに行列の非負整数乗 Aᵏ を作用させます。 | O(n³ log(k+2)) |
| [`bilinear_power`](#matrixbinaryfieldbilinear_power) | 高々 2n 項と Berlekamp–Massey 法を使い u^T A^k v を求めます。 | 多項式積の計算量を M として O(n³ + M(n) log(k+2))。 |
| [`rref`](#matrixbinaryfieldrref) | 簡約行階段形と昇順のピボット列番号を返します。 | O(nm min(n,m) + n + m) |
| [`rank`](#matrixbinaryfieldrank) | この体上での階数を返します。 | O(nm min(n,m) + n + m) |
| [`determinant`](#matrixbinaryfielddeterminant) | 正方行列の行列式を返します。 | O(n³) |
| [`linear_equations`](#matrixbinaryfieldlinear_equations) | Ax=b を解き、核の基底も返します。 | O(nm min(n,m) + n + m²) |
| [`solve_one`](#matrixbinaryfieldsolve_one) | 自由変数をすべて 0 として Ax=b を解きます。 | O(nm min(n,m) + n + m) |
| [`null_space`](#matrixbinaryfieldnull_space) | 右零空間の基底を自由列の昇順で返します。 | O(nm min(n,m) + n + m²) |
| [`__getitem__`](#matrixbinaryfield__getitem__) | — | — |
| [`__setitem__`](#matrixbinaryfield__setitem__) | — | — |
| [`__add__`](#matrixbinaryfield__add__) | — | — |
| [`__mul__`](#matrixbinaryfield__mul__) | — | — |
| [`__pow__`](#matrixbinaryfield__pow__) | — | — |
| [`__invert__`](#matrixbinaryfield__invert__) | 正方行列の逆行列を求めます。 | O(n³) |

### `MatrixBinaryField.shape`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3701)

```python
shape: tuple[int, int]
```

行数と列数を返します。

**時間計算量** — O(1)

### `MatrixBinaryField.identity`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3716)

```python
MatrixBinaryField.identity(n: int, *, field: BinaryField = BinaryField64) -> MatrixBinaryField
```

単位行列を作ります。

**時間計算量** — O(n²)

### `MatrixBinaryField.matvec`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3752)

```python
matvec(vector: Sequence[int]) -> list[int]
```

列ベクトルを右から掛けます。

**時間計算量** — O(n(m+1))

### `MatrixBinaryField.pow_vec`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3782)

```python
pow_vec(k: int, vector: Sequence[int]) -> list[int]
```

列ベクトルに行列の非負整数乗 Aᵏ を作用させます。

**時間計算量** — O(n³ log(k+2))

### `MatrixBinaryField.bilinear_power`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3800)

```python
bilinear_power(u: Sequence[int], v: Sequence[int], k: int) -> int
```

高々 2n 項と Berlekamp–Massey 法を使い u^T A^k v を求めます。

**時間計算量** — 多項式積の計算量を M として O(n³ + M(n) log(k+2))。

### `MatrixBinaryField.rref`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3855)

```python
rref() -> tuple[MatrixBinaryField, list[int]]
```

簡約行階段形と昇順のピボット列番号を返します。

**時間計算量** — O(nm min(n,m) + n + m)

### `MatrixBinaryField.rank`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3864)

```python
rank() -> int
```

この体上での階数を返します。

**時間計算量** — O(nm min(n,m) + n + m)

### `MatrixBinaryField.determinant`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3872)

```python
determinant() -> int
```

正方行列の行列式を返します。

**時間計算量** — O(n³)

### `MatrixBinaryField.linear_equations`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3912)

```python
linear_equations(b: Sequence[int]) -> LinearEquationResult
```

Ax=b を解き、核の基底も返します。解がない場合は `ValueError` が発生します。

**時間計算量** — O(nm min(n,m) + n + m²)

### `MatrixBinaryField.solve_one`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3920)

```python
solve_one(b: Sequence[int]) -> list[int]
```

自由変数をすべて 0 として Ax=b を解きます。解がない場合は `ValueError` が発生します。

**時間計算量** — O(nm min(n,m) + n + m)

### `MatrixBinaryField.null_space`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3928)

```python
null_space() -> list[list[int]]
```

右零空間の基底を自由列の昇順で返します。

**時間計算量** — O(nm min(n,m) + n + m²)

### `MatrixBinaryField.__getitem__`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3709)

```python
__getitem__(idxs: tuple[int, int]) -> int
```

### `MatrixBinaryField.__setitem__`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3712)

```python
__setitem__(idxs: tuple[int, int], value: int) -> None
```

### `MatrixBinaryField.__add__`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3732)

```python
__add__(other: MatrixBinaryField) -> MatrixBinaryField
```

### `MatrixBinaryField.__mul__`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3740)

```python
__mul__(other: MatrixBinaryField) -> MatrixBinaryField
```

### `MatrixBinaryField.__pow__`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3769)

```python
__pow__(k: int) -> MatrixBinaryField
```

### `MatrixBinaryField.__invert__`

[MatrixBinaryField のメソッド](#matrixbinaryfield-メソッド) · [ソース](../matrix.py#L3881)

```python
__invert__() -> MatrixBinaryField
```

正方行列の逆行列を求めます。特異行列では `ValueError` が発生します。

**時間計算量** — O(n³)

## `MatrixBit`

[メソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L3940)

ビット演算で mod 2 の演算を行う行列クラス。

BitSet による効率的なビット演算を使い、PyPy 上での実行を最適化します。各行を BitSet で保持し、XOR で高速に行操作します。

```python
MatrixBit(
    n: int,
    m: int,
    from_array: Sequence[Sequence[int]] | None = None,
    transposed: bool = False,
)
```

<details><summary>問題の解答例 (5)</summary>

- [Library Checker · inverse_matrix_mod_2](../../../test/library_checker/inverse_matrix_mod_2.test.py)
- [Library Checker · matrix_det_mod_2](../../../test/library_checker/matrix_det_mod_2.test.py)
- [Library Checker · matrix_product_mod_2](../../../test/library_checker/matrix_product_mod_2.test.py)
- [Library Checker · matrix_rank_mod_2](../../../test/library_checker/matrix_rank_mod_2.test.py)
- [Library Checker · system_of_linear_equations_mod_2](../../../test/library_checker/system_of_linear_equations_mod_2.test.py)

</details>

GF(2) 上の n×m 行列を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 行数 |
| `m` | `int` | 列数 |
| `from_array` | `Sequence[Sequence[int]] \| None` | 行列の初期化に使う任意の 2 次元配列（値は 2 を法とします）。 |
| `transposed` | `bool` | True の場合、from_array を転置済みの配列として扱います。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの次元が負、または配列の形状が不正の場合（transposed=True なら m×n である必要があります）。 |

**構築時間** — 入力配列がある場合は O(nm + n)、それ以外は O(n * (ceil(m / 63) + 1))。

| 属性 | 説明 |
| --- | --- |
| `_n` | 行数。 |
| `_m` | 列数。 |
| `_rows` | 論理長 m、63 ビットブロックの独立した BitSet 行。 |

**注意点**

演算はすべて 2 を法として行います（GF(2)）。PyPy の JIT 向けに 63 ビット単位で最適化されています。

**使用例**

```pycon
>>> from cplib.mathematics import MatrixBit
>>> A = MatrixBit(3, 3, [[1, 0, 1], [0, 1, 1], [1, 1, 0]])
>>> B = MatrixBit(3, 3, [[1, 1, 0], [0, 1, 0], [1, 0, 1]])
>>> C = A * B  # Matrix multiplication in GF(2)
>>> print(C)
011
111
100

>>> # Solving linear equations Ax = b in GF(2)
>>> A = MatrixBit(3, 3, [[1, 0, 1], [0, 1, 1], [1, 1, 0]])
>>> b = [1, 0, 1]
>>> dim, sol, basis = A.linear_equations(b)
```

**空間計算量** — ビットを詰めたワードと行オブジェクトに O(n * (ceil(m / word_size) + 1))。

**計算量の記号**

``word_size`` はパックされた行ブロックのビット幅です。行列積における ``p`` は共有次元です。

### `MatrixBit` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`from_bitset`](#matrixbitfrom_bitset) | BitSet の行リストから MatrixBit を作成します。 | O(n + sum(ceil(m / row.bit_size)) + n * ceil(m / 63)) 回のブロック演算。 |
| [`transpose`](#matrixbittranspose) | 行列の転置を計算します。 | ``O(nm)`` |
| [`shape`](#matrixbitshape) | 行数と列数を返します。 | O(1) |
| [`is_square`](#matrixbitis_square) | 行列が正方行列（n = m）かどうかを調べます。 | O(1) |
| [`identity`](#matrixbitidentity) | GF(2) 上の n 次単位行列を返します。 | O(n(ceil(n/63)+1)) |
| [`matvec`](#matrixbitmatvec) | GF(2) 上で長さ m の列ベクトルを掛けます。 | O(m + n(ceil(m/63)+1)) |
| [`boolean_product`](#matrixbitboolean_product) | 次元が適合するビット行列のブール積（OR と AND）を求めます。 | O(n(p+1)(ceil(m/63)+1)) |
| [`boolean_power`](#matrixbitboolean_power) | 正方の隣接行列から、ちょうど k 歩での到達可能性を返します。 | O(n(n+1)(ceil(n/63)+1) log(k+2)) |
| [`rref`](#matrixbitrref) | 既約行階段形と、ピボット列の添字を昇順に並べたリストを返します。 | 階数 r に対して O(nm + n + r n ceil(m/63))。 |
| [`null_space`](#matrixbitnull_space) | 右零空間の基底を自由列の昇順で返します。 | 階数 r に対して O(nm + n + r n ceil(m/63) + m²)。 |
| [`solve_one`](#matrixbitsolve_one) | 基底を構築せず、自由変数を 0 として A x = b を解きます。 | 階数 r に対して O(nm + n + m + r n ceil(m/63))。 |
| [`rank`](#matrixbitrank) | GF(2) における行列のランクを計算します。 | ``O(nm + r n ceil(m / word_size))``。``r`` はランクです。 |
| [`determinant`](#matrixbitdeterminant) | GF(2) における正方行列の行列式を計算します。 | `rank` と同じです。 |
| [`linear_equations`](#matrixbitlinear_equations) | GF(2) 上の連立一次方程式 Ax = b を解きます。 | O(n * (m + 1) + r n ceil((m + 1) / word_size) + (m - r) * m) で表されます。ここで r は行列のランクを表します。最終項は基底ベクトルの寄与分を加算したものです。 |
| [`__str__`](#matrixbit__str__) | 行列の文字列表現。 | — |
| [`__getitem__`](#matrixbit__getitem__) | 指定された添字位置の行列要素を取得します。 | O(1). |
| [`__setitem__`](#matrixbit__setitem__) | 指定された添字位置の行列要素を設定します。 | O(1). |
| [`__mul__`](#matrixbit__mul__) | 選択した行を XOR で合成して GF(2) 上の行列積を求めます。 | O(n(p+1)(ceil(m/63)+1)) |
| [`__pow__`](#matrixbit__pow__) | GF(2) 上の正方行列の非負整数乗を求めます。 | O(n(n+1)(ceil(n/63)+1) log(k+2)) |
| [`__invert__`](#matrixbit__invert__) | GF(2) における行列の逆行列を計算します。 | O(n**2 * (ceil(2 * n / word_size) + 1)). |

### `MatrixBit.from_bitset`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4021)

```python
MatrixBit.from_bitset(n: int, m: int, bitsets: Sequence[BitSet]) -> 'MatrixBit'
```

BitSet の行リストから MatrixBit を作成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `n` | `int` | 行数 |
| `m` | `int` | 列数 |
| `bitsets` | `Sequence[BitSet]` | 論理長 m の BitSet 行。ブロック幅が異なる場合があります。 |

**戻り値** — 同じビットを持ち、63 ビットブロックに詰め直した独立の行列。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 次元が負、または行数・行の長さが一致しない場合。 |

**時間計算量** — O(n + sum(ceil(m / row.bit_size)) + n * ceil(m / 63)) 回のブロック演算。

### `MatrixBit.transpose`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4090)

```python
transpose() -> 'MatrixBit'
```

行列の転置を計算します。

**戻り値** — MatrixBit: 転置行列。

**時間計算量** — ``O(nm)``

### `MatrixBit.shape`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4107)

```python
shape: tuple[int, int]
```

行数と列数を返します。

**時間計算量** — O(1)

### `MatrixBit.is_square`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4115)

```python
is_square() -> bool
```

行列が正方行列（n = m）かどうかを調べます。

**戻り値** — bool: 行列が正方行列なら True、それ以外なら False。

**時間計算量** — O(1)

### `MatrixBit.identity`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4128)

```python
MatrixBit.identity(n: int) -> MatrixBit
```

GF(2) 上の n 次単位行列を返します。

**時間計算量** — O(n(ceil(n/63)+1))

### `MatrixBit.matvec`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4139)

```python
matvec(vector: Sequence[int]) -> list[int]
```

GF(2) 上で長さ m の列ベクトルを掛けます。

**時間計算量** — O(m + n(ceil(m/63)+1))

### `MatrixBit.boolean_product`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4167)

```python
boolean_product(other: MatrixBit) -> MatrixBit
```

次元が適合するビット行列のブール積（OR と AND）を求めます。

条件を満たす中間状態が複数あっても 1 を返します。通常の積は個数の偶奇を返します。

**時間計算量** — O(n(p+1)(ceil(m/63)+1))

**使用例**

```python
from cplib.mathematics import MatrixBit

a = MatrixBit(1, 2, [[1, 1]])
b = a.transpose()
(a * b)[0, 0], a.boolean_product(b)[0, 0]  # => (0, 1)
```

### `MatrixBit.boolean_power`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4236)

```python
boolean_power(k: int) -> MatrixBit
```

正方の隣接行列から、ちょうど k 歩での到達可能性を返します。

ブール積を使います。指数 0 では単位行列を返します。

**時間計算量** — O(n(n+1)(ceil(n/63)+1) log(k+2))

### `MatrixBit.rref`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4299)

```python
rref() -> tuple[MatrixBit, list[int]]
```

既約行階段形と、ピボット列の添字を昇順に並べたリストを返します。

**時間計算量** — 階数 r に対して O(nm + n + r n ceil(m/63))。

### `MatrixBit.null_space`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4311)

```python
null_space() -> list[list[int]]
```

右零空間の基底を自由列の昇順で返します。

**時間計算量** — 階数 r に対して O(nm + n + r n ceil(m/63) + m²)。

### `MatrixBit.solve_one`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4319)

```python
solve_one(b: Sequence[int]) -> list[int]
```

基底を構築せず、自由変数を 0 として A x = b を解きます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 解が存在しないか、次元が一致しない場合。 |

**時間計算量** — 階数 r に対して O(nm + n + m + r n ceil(m/63))。

### `MatrixBit.rank`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4334)

```python
rank() -> int
```

GF(2) における行列のランクを計算します。

**戻り値** — int: 行列のランク

**時間計算量** — ``O(nm + r n ceil(m / word_size))``。``r`` はランクです。

### `MatrixBit.determinant`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4346)

```python
determinant() -> int
```

GF(2) における正方行列の行列式を計算します。

**戻り値** — int: 行列式（GF(2) 上では 0 または 1）。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方行列でない場合 |

**時間計算量** — `rank` と同じです。

### `MatrixBit.linear_equations`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4388)

```python
linear_equations(b: list[int]) -> LinearEquationResult
```

GF(2) 上の連立一次方程式 Ax = b を解きます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `b` | `list[int]` | 右辺ベクトル（値は 2 を法として扱います）。 |

**戻り値**

解空間の次元、特解 1 つ、同次解空間の基底を保持する LinearEquationResult。ベクトルの各成分は 0 または 1 です。(dimension, solution, basis) にアンパックすることもできます。行列と b は変更しません。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 解がない場合、または次元が一致しない場合。 |

**注意点** — 一般解は x = particular + sum(c_i * basis[i])。各 c_i は {0, 1} のいずれかです。

**時間計算量**

O(n * (m + 1) + r n ceil((m + 1) / word_size) + (m - r) * m) で表されます。ここで r は行列のランクを表します。最終項は基底ベクトルの寄与分を加算したものです。

**空間計算量** — O(n * (ceil((m + 1) / word_size) + 1) + (m - r + 1) * m)。

### `MatrixBit.__str__`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4045)

```python
__str__() -> str
```

行列の文字列表現。

### `MatrixBit.__getitem__`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4049)

```python
__getitem__(idxs: tuple[int, int]) -> int
```

指定された添字位置の行列要素を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `idxs` | `tuple[int, int]` | （行, 列）の添字。負の添字は Python のリストと同様に末尾から数えます。 |

**戻り値** — int 型の行列要素 [row][column]（0 または 1）。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 負の添字を末尾から数え直したうえで、いずれかの添字が対応する次元の範囲外の場合。 |

**時間計算量** — O(1).

### `MatrixBit.__setitem__`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4069)

```python
__setitem__(idxs: tuple[int, int], value: int) -> None
```

指定された添字位置の行列要素を設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `idxs` | `tuple[int, int]` | （行, 列）の添字。負の添字は Python のリストと同様に末尾から数えます。 |
| `value` | `int` | [row][column] に設定する値（2 を法とする剰余を格納します）。 |

**戻り値** — なし。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 負の添字を末尾から数え直したうえで、いずれかの添字が対応する次元の範囲外の場合。 |

**時間計算量** — O(1).

### `MatrixBit.__mul__`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4159)

```python
__mul__(other: MatrixBit) -> MatrixBit
```

選択した行を XOR で合成して GF(2) 上の行列積を求めます。

**時間計算量** — O(n(p+1)(ceil(m/63)+1))

### `MatrixBit.__pow__`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4228)

```python
__pow__(k: int) -> MatrixBit
```

GF(2) 上の正方行列の非負整数乗を求めます。

**時間計算量** — O(n(n+1)(ceil(n/63)+1) log(k+2))

### `MatrixBit.__invert__`

[MatrixBit のメソッド](#matrixbit-メソッド) · [ソース](../matrix.py#L4365)

```python
__invert__() -> 'MatrixBit'
```

GF(2) における行列の逆行列を計算します。

**戻り値** — MatrixBit: GF(2) 上で A * A^(-1) = I を満たす逆行列。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 行列が正方でない、または可逆でない場合。 |

**時間計算量** — O(n**2 * (ceil(2 * n / word_size) + 1)).

## `score_product`

[ソース](../matrix.py#L4431)

整数の min-plus または max-plus 演算で状態遷移を合成します。

`None` は到達不能を表します。各成分では中間状態を経由する費用の和を最小化し、`maximize=True` なら最大化します。行が始点です。積を取れる長方形の行列を渡します。空の入力は (0, 0) と扱います。

```python
score_product(
    left: Sequence[Sequence[int | None]],
    right: Sequence[Sequence[int | None]],
    *,
    maximize: bool = False,
) -> list[list[int | None]]
```

**時間計算量** — n 行 p 列と p 行 m 列の行列に対して O(n p m + n(p + m + 1) + p)。

**使用例**

```python
from cplib.mathematics import score_product

score_product([[2, None, -1]], [[3], [0], [4]])  # => [[3]]
```

## `score_power`

[ソース](../matrix.py#L4468)

ちょうど k 歩の歩道の最小費用または最大費用を求めます。

正方の費用行列と k >= 0 を指定し、辺がない箇所は `None` とします。指数 0 のとき対角成分は 0、その他は `None` になります。

```python
score_power(
    matrix: Sequence[Sequence[int | None]],
    k: int,
    *,
    maximize: bool = False,
) -> list[list[int | None]]
```

**時間計算量** — O(n³ log(k+1) + n²)

**使用例**

```python
from cplib.mathematics import score_power

score_power([[None, 2], [-3, None]], 2)  # => [[-1, None], [None, -1]]
```

## `integer_outer_products`

[ソース](../matrix.py#L4496)

整数行列を高々 min(n,m) 個の整数ベクトルの外積の和に分解します。

出力する各組 (u,v) は (i,j) 成分に u[i]*v[j] を加えます。整数で消去できる場合は項数を減らせますが、最小個数は保証しません。

```python
integer_outer_products(matrix: Sequence[Sequence[int]]) -> Iterator[tuple[list[int], list[int]]]
```

**時間計算量** — 項数 k に対して O((k+1)nm) 回の算術演算。

**空間計算量** — O(nm)

**使用例**

```python
from cplib.mathematics import integer_outer_products

list(integer_outer_products([[2, 4], [3, 6]]))  # => [([2, 3], [1, 2])]
```
