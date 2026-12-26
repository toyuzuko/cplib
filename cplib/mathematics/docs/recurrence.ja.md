<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.recurrence

[English](recurrence.md)

[パッケージガイド](../README.ja.md) · [ソース](../recurrence.py)

[`evaluate_linear_recurrence`](#evaluate_linear_recurrence) · [`enumerate_linear_recurrence`](#enumerate_linear_recurrence) · [`berlekamp_massey`](#berlekamp_massey) · [`extrapolate_linear_recurrence`](#extrapolate_linear_recurrence) · [`find_linear_recurrence`](#find_linear_recurrence) · [`berlekamp_massey_binary`](#berlekamp_massey_binary) · [`evaluate_linear_recurrence_binary`](#evaluate_linear_recurrence_binary) · [`extrapolate_linear_recurrence_binary`](#extrapolate_linear_recurrence_binary)

## `evaluate_linear_recurrence`

[ソース](../recurrence.py#L9) · [Library Checker · kth_term_of_linearly_recurrent_sequence](../../../test/library_checker/kth_term_of_linearly_recurrent_sequence.test.py)

形式的冪級数を使う Bostan–Mori 法で、線形漸化式の添字 k の項を求めます。

n = len(coef)、init = [a_0, ..., a_{n-1}]、coef = [c_0, ..., c_{n-1}] とすると、数列は a_i = c_0 * a_{i-1} + c_1 * a_{i-2} + ... + c_{n-1} * a_{i-n} で定義されます。

```python
evaluate_linear_recurrence(coef: list[int], init: list[int], k: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coef` | `list[int]` | 漸化式の係数 [c_0, c_1, ..., c_{n-1}]。 |
| `init` | `list[int]` | 初期項 [a_0, a_1, ..., a_{n-1}] です。 |
| `k` | `int` | 計算する項の添字（0 始まり）。 |

**戻り値**

int: a_k を FormalPowerSeriesMod.get_mod() で法剰余にした値。空の漸化式は恒等的に 0 の数列を定めます。

**使用例**

```python
from cplib.mathematics import evaluate_linear_recurrence

# Sequence defined by a_n = 2*a_{n-1} + 3*a_{n-2}
coef = [2, 3]
init = [1, 2]  # a_0=1, a_1=2
# Then a_2 = 2*2 + 3*1 = 7, a_3 = 2*7 + 3*2 = 20, a_4 = 2*20 + 3*7 = 61
evaluate_linear_recurrence(coef, init, 4)  # => 61
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 長さが異なる、または k が負の場合。 |

**注意点**

設定した素数の法で必要な変換長を扱える場合は NTT を使い、それ以外は多項式を二次時間で乗算します。法には 998244353 を推奨します。

**時間計算量** — NTT 使用時は O(n log(n + 1) log(k + 2))、それ以外は O(n**2 log(k + 2))。

**空間計算量** — ``O(n)``

**計算量の記号** — ``n = len(coef) = len(init)``.

## `enumerate_linear_recurrence`

[ソース](../recurrence.py#L64) · [Library Checker · consecutive_terms_of_linear_recurrent_sequence](../../../test/library_checker/consecutive_terms_of_linear_recurrent_sequence.test.py)

線形漸化式の連続する項を列挙します。

``n = len(coef)``、``init = [a_0, ..., a_{n-1}]``、``coef = [c_0, ..., c_{n-1}]`` とすると、数列は a_i = c_0 * a_{i-1} + c_1 * a_{i-2} + ... + c_{n-1} * a_{i-n} で定義されます。

```python
enumerate_linear_recurrence(coef: list[int], init: list[int], k: int, m: int) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `coef` | `list[int]` | 漸化式の係数 [c_0, c_1, ..., c_{n-1}]。 |
| `init` | `list[int]` | 初期項 [a_0, a_1, ..., a_{n-1}] です。 |
| `k` | `int` | 開始添字（0 始まり）。 |
| `m` | `int` | 列挙する連続項の数。 |

**戻り値**

list[int]: ``FormalPowerSeriesMod.get_mod()`` を法とする漸化式の連続項。空の漸化式は恒等的に 0 の数列を定めます。m が 0 なら空リストを返します。

**使用例**

```python
from cplib.mathematics import enumerate_linear_recurrence

enumerate_linear_recurrence([1, 1], [0, 1], 3, 5)  # => [2, 3, 5, 8, 13]
```

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 長さが異なる、k が負、または m が負の場合。 |

**注意点**

設定した素数の法で必要な変換長を扱える場合は NTT を使い、それ以外は多項式を二次時間で乗算します。法には 998244353 を推奨します。

**時間計算量**

``d = len(coef)`` とします。現在の実装では NTT を使う場合は O((d + m) log(d + m + 1) log(k + 2))、二次時間の多項式演算を使う場合は最大 O((d + m)**2 log(k + 2)) です。

**空間計算量**

``O(d log(k + 2) + m)``。半減ステップの分母は復元段階まで保持します。

**計算量の記号** — ``d = len(coef) = len(init)`` であり、``m`` は出力項の数を表します。

## `berlekamp_massey`

[ソース](../recurrence.py#L153)

Berlekamp–Massey 法で、与えられた整数列が満たす線形漸化式のうち、階数が最小のものの係数を求めます。`FormalPowerSeriesMod._mod`（既定値は 998244353）を法とする有限体上で計算します。

戻り値の係数列 `coeffs` は次の関係式を満たします。

a_n = -sum_{i=1}^L coeffs[i] * a_{n-i} (mod M)

ここで `M = FormalPowerSeriesMod._mod` かつ `coeffs[0] == 1` です。

```python
berlekamp_massey(sequence: list[int]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `sequence` | `list[int]` | 数列の既知の項 [a_0, a_1, ..., a_{n-1}]。 |

**戻り値**

list[int] 型の係数列 `coeffs`。長さは L+1 で、`coeffs[0] == 1` を満たします。入力が空またはすべて 0 なら [1] を返します。

**注意点**

設定した法は素数でなければなりません。求めた漸化式は与えられた先頭の項には一致しますが、後続項の予測には、数列が実際に推定した階数の漸化式に従うことが必要です。階数が高々 L と分かっている場合は、先頭から 2L 項以上あれば十分です。

**使用例**

```python
from cplib.mathematics import berlekamp_massey

sequence = [1, 2, 7, 20, 61]  # from a_n = 2*a_{n-1} + 3*a_{n-2}
coeffs = berlekamp_massey(sequence)
# Returns [1, M-2, M-3] because a_n = -(-2)*a_{n-1} - (-3)*a_{n-2}
print(coeffs)  # => [1, 998244351, 998244350]
```

**時間計算量** — O(n^2)

**空間計算量** — O(n)

**計算量の記号** — ``n = len(sequence)``.

## `extrapolate_linear_recurrence`

[ソース](../recurrence.py#L237)

与えた先頭の項や、DP の結果を順に生成するジェネレータから、添字 k の項を求めます。

```python
extrapolate_linear_recurrence(
    sequence: Iterable[int],
    k: int,
    *,
    order_bound: int | None = None,
) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `sequence` | `Iterable[int]` | 添字 0 から始まる数列の項。FPS に設定した素数を法とする有限体上で扱います。 |
| `k` | `int` | 求める項の添字（非負整数）。 |
| `order_bound` | `int \| None` | 漸化式の階数の上界 D が証明できている場合に指定します。 |

**戻り値** — 目標に到達できればその項を返し、そうでなければボストン・モリ法による予測を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | k が負、上限が正でない、読み取った先頭の項が不足するか条件と整合しない、または FPS の法が素数でない場合。 |

**注意点**

リストなどの Sequence を使うと既知の項を直接指定できます。予測する場合は Sequence 全体が指定した上界と整合する必要があります。上界を指定してイテレータを渡すと、階数 d の漸化式に対して D 個の残差が 0 になった時点で読み取りを止めます。残差列も元の漸化式に従うため D+d 項で十分です。イテレータの残りは検査しません。上界を指定しない場合は有限の接頭辞を渡してください。この場合は少なくとも 2d 項が必要で、外挿の正しさは保証されません。

**使用例**

```python
from cplib.mathematics import extrapolate_linear_recurrence

extrapolate_linear_recurrence([0, 1, 1, 2], 10, order_bound=2)  # => 55
extrapolate_linear_recurrence((i*i for i in range(100)), 1000, order_bound=3)  # => 1000000
```

**時間計算量** — 読み取った項が L 個、多項式乗算の計算量を M として O(L(d+1) + M(d) log(k+2))。

**空間計算量** — O(L).

## `find_linear_recurrence`

[ソース](../recurrence.py#L288) · [Library Checker · find_linear_recurrence](../../../test/library_checker/find_linear_recurrence.test.py)

与えられた数列から、線形漸化式を直接評価する係数を求めます。

berlekamp_massey を使い、次の形の最小階数の漸化式を求めます。

a_n = -sum_{i=1..L} bm[i] * a_{n-i} (mod M)

次に、次式に対応する共通の係数順に変換します。

a_n = c_0 * a_{n-1} + c_1 * a_{n-2} + ... + c_{L-1} * a_{n-L}

```python
find_linear_recurrence(sequence: list[int]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `sequence` | `list[int]` | 数列の既知の項 [a_0, a_1, ..., a_{n-1}]。 |

**戻り値**

list[int] 型の係数列 [c_0, c_1, ..., c_{L-1}]。漸化式から項を直接計算するのに使います。入力が空またはすべて 0 なら [] を返します。

**注意点**

FormalPowerSeriesMod に設定した素数を法とします。得られた漸化式は入力した項に一致します。それ以降の項も定まる条件は berlekamp_massey を参照してください。

**使用例**

```python
from cplib.mathematics import find_linear_recurrence

seq = [1, 2, 7, 20, 61]
# Recurrence a_n = 2*a_{n-1} + 3*a_{n-2}
find_linear_recurrence(seq)  # => [2, 3]
```

**時間計算量** — ``O(n^2)``

**空間計算量** — ``O(n)``

**計算量の記号** — ``n = len(sequence)``.

## `berlekamp_massey_binary`

[ソース](../recurrence.py#L333)

2 元体の拡大体上で最短の線形漸化式を求め、[1, c1, ..., cd] を返します。

各項は、j 項前の値に cj を掛けたものの XOR です。初期部分だけに影響する項を表現できるように、末尾の係数が 0 でも保持します。

```python
berlekamp_massey_binary(
    sequence: Iterable[int],
    *,
    field: BinaryField = BinaryField64,
) -> list[int]
```

**時間計算量** — 入力 n 項に対して体演算 O(n²) 回。

**空間計算量** — O(n)

**使用例**

```python
from cplib.mathematics import berlekamp_massey_binary

berlekamp_massey_binary([1, 2, 5, 8, 21, 34])  # => [1, 2, 1]
```

## `evaluate_linear_recurrence_binary`

[ソース](../recurrence.py#L374)

直前の項から順に並べた係数と初期値を使って第 k 項を返します。

`berlekamp_massey_binary` の戻り値から先頭の 1 を除いた係数列を渡します。空の漸化式はすべての項が 0 の数列を表します。

```python
evaluate_linear_recurrence_binary(
    coef: Sequence[int],
    init: Sequence[int],
    k: int,
    *,
    field: BinaryField = BinaryField64,
) -> int
```

**時間計算量** — 次数 d、乗算の計算量 M に対して O(M(d) log(k+2))。

**使用例**

```python
from cplib.mathematics import evaluate_linear_recurrence_binary

evaluate_linear_recurrence_binary([2, 1], [1, 2], 5)  # => 34
```

## `extrapolate_linear_recurrence_binary`

[ソース](../recurrence.py#L401)

2 元体の拡大体上の数列の先頭部分から第 k 項を予測します。

次数の上限 D が既知なら、イテレータからは高々 2D 項を読みます。添字で参照できる列を外挿するときは列全体を検査します。上限を指定しない場合は有限の入力が必要で、与えた範囲を超える予測は保証されません。

```python
extrapolate_linear_recurrence_binary(
    sequence: Iterable[int],
    k: int,
    *,
    order_bound: int | None = None,
    field: BinaryField = BinaryField64,
) -> int
```

**時間計算量** — 読み取った項数 n、推定した次数 d に対して O(n² + M(d) log(k+2))。

**使用例**

```python
from cplib.mathematics import extrapolate_linear_recurrence_binary

extrapolate_linear_recurrence_binary([1, 2, 5, 8], 5, order_bound=2)  # => 34
```
