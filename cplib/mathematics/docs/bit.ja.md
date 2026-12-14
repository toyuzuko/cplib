<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.mathematics.bit

[English](bit.md)

[パッケージガイド](../README.ja.md) · [ソース](../bit.py)

[`sum_of_all_pairs_of_xor`](#sum_of_all_pairs_of_xor) · [`popcount`](#popcount) · [`bit_reverse`](#bit_reverse) · [`tzcount`](#tzcount) · [`lzcount`](#lzcount) · [`rmbit`](#rmbit) · [`lmbit`](#lmbit) · [`filllower`](#filllower) · [`fillupper`](#fillupper)

## `sum_of_all_pairs_of_xor`

[ソース](../bit.py#L4)

すべての添字の組 `i < j` について、`arr[i]` と `arr[j]` の XOR を合計します。

```python
sum_of_all_pairs_of_xor(arr: list[int]) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `arr` | `list[int]` | 負の値を含む任意の大きさの整数列。XOR は Python の仕様に従い、符号を無限に拡張した 2 の補数表現で計算します。 |

**戻り値** — sum(arr[i] ^ arr[j] for 0 <= i < j < len(arr)) を返します。

**時間計算量** — O(n W) の整数演算。ここで W は最大ビット長に 1 を加えた値です。

**空間計算量** — 補助整数データ用に O(W + log(n)) ビットのメモリを使用します。

**使用例**

```python
from cplib.mathematics import sum_of_all_pairs_of_xor

sum_of_all_pairs_of_xor([1, 2, 3])  # => 6
```

## `popcount`

[ソース](../bit.py#L37)

下位 32 ビットに含まれる 1 の個数を数えます。

```python
popcount(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 2**32 を法として扱う入力整数。 |

**戻り値** — 1 の個数（0 以上 32 以下）。

**使用例**

```python
from cplib.mathematics import popcount

popcount(5)  # => 2
```

**時間計算量** — 固定幅整数の場合、O(1)。

**空間計算量** — O(1).

## `bit_reverse`

[ソース](../bit.py#L59)

下位 32 ビットの並びを逆順にします。

```python
bit_reverse(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 2**32 を法として扱う入力整数。 |

**戻り値** — ビットを逆順に並べた符号なし 32 ビット整数。

**使用例**

```python
from cplib.mathematics import bit_reverse

bit_reverse(2)  # => 1073741824
```

**時間計算量** — 固定幅整数の場合、O(1)。

**空間計算量** — O(1).

## `tzcount`

[ソース](../bit.py#L86)

下位 32 ビットを最下位から見て、0 が何個続くかを数えます。

```python
tzcount(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 2**32 を法として扱う入力整数。 |

**戻り値** — 末尾の 0 の個数。下位 32 ビットがすべて 0 なら 32。

**使用例**

```python
from cplib.mathematics import tzcount

tzcount(8)  # => 3
```

**時間計算量** — 固定幅整数の場合、O(1)。

**空間計算量** — O(1).

## `lzcount`

[ソース](../bit.py#L109)

下位 32 ビットを最上位から見て、0 が何個続くかを数えます。

```python
lzcount(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 2**32 を法として扱う入力整数。 |

**戻り値** — 先頭の 0 の個数。下位 32 ビットがすべて 0 なら 32。

**使用例**

```python
from cplib.mathematics import lzcount

lzcount(2)  # => 30
```

**時間計算量** — 固定幅整数の場合、O(1)。

**空間計算量** — O(1).

## `rmbit`

[ソース](../bit.py#L131)

Python の整数ビット演算で、最下位の 1 のビットだけを取り出します。

```python
rmbit(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 任意の大きさの整数。負数では符号が無限に拡張されます。 |

**戻り値** — x & -x。x が 0 なら 0。

**使用例**

```python
from cplib.mathematics import rmbit

rmbit(10)  # => 2
```

**時間計算量** — O(W)。W は x のビット長です。

**空間計算量** — O(W) ビット。

## `lmbit`

[ソース](../bit.py#L153)

下位 32 ビットのうち、最も上位にある 1 のビットだけを残します。

```python
lmbit(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 2**32 を法として扱う入力整数。 |

**戻り値** — そのビットに対応する 2 の冪。下位 32 ビットがすべて 0 なら 0。

**使用例**

```python
from cplib.mathematics import lmbit

lmbit(10)  # => 8
```

**時間計算量** — 固定幅整数の場合、O(1)。

**空間計算量** — O(1).

## `filllower`

[ソース](../bit.py#L176)

下位 32 ビットのうち、最も上位にある 1 から最下位ビットまでをすべて 1 にします。

```python
filllower(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 2**32 を法として扱う入力整数。 |

**戻り値** — 操作後の符号なし 32 ビット整数。入力の下位 32 ビットがすべて 0 なら 0。

**使用例**

```python
from cplib.mathematics import filllower

filllower(10)  # => 15
```

**時間計算量** — 固定幅整数の場合、O(1)。

**空間計算量** — O(1).

## `fillupper`

[ソース](../bit.py#L198)

下位 32 ビットのうち、最も下位にある 1 から最上位ビットまでをすべて 1 にします。

```python
fillupper(x: int) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 2**32 を法として扱う入力整数。 |

**戻り値** — 操作後の符号なし 32 ビット整数。入力の下位 32 ビットがすべて 0 なら 0。

**使用例**

```python
from cplib.mathematics import fillupper

fillupper(10)  # => 4294967294
```

**時間計算量** — 固定幅整数の場合、O(1)。

**空間計算量** — O(1).
