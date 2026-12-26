<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.hashing

[English](hashing.md)

[パッケージガイド](../README.ja.md) · [ソース](../hashing.py)

[`RollingHashMersenneMod`](#rollinghashmersennemod) · [`DynamicRollingHashMersenneMod`](#dynamicrollinghashmersennemod) · [`find_2d_pattern`](#find_2d_pattern) · [`EditableRollingHash`](#editablerollinghash) · [`RollingHashBinaryField64`](#rollinghashbinaryfield64) · [`DynamicRollingHashBinaryField64`](#dynamicrollinghashbinaryfield64)

## `RollingHashMersenneMod`

[メソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L166) · [AOJ · ALDS1_14_B](../../../test/aoj/ALDS1_14_B.test.py)

Mersenne 素数を法とするローリングハッシュを実装したクラスです（法は 2^61 - 1）。ハッシュ値の等価性判定では衝突が発生する可能性があります。``search_substring`` メソッドは文字列の文字内容を厳密に比較しますが、``get_hash`` および ``search_hash`` メソッドはテキストの等価性を保証しません。

```python
RollingHashMersenneMod(string: str, base: int = 911382323)
```

文字列に対するハッシュ値と累乗を事前に計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `string` | `str` | 入力文字列。 |
| `base` | `int` | ハッシュの基数は ``[1, mod)`` の範囲内です。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 基数が ``[1, mod)`` の範囲外の場合。 |

**構築時間** — O(n)、ここで n は文字列の長さです。

**構築時の空間計算量** — O(n).

| 属性 | 説明 |
| --- | --- |
| `mod (int)` | メルセンヌ素数の法（2^61 - 1） |
| `mask30 (int)` | 30 ビット用ビットマスク |
| `mask31 (int)` | 31 ビットのビットマスク |
| `str (str)` | 入力文字列 |
| `n (int)` | 入力文字列の長さ |
| `base (int)` | ハッシュ計算の基数 |
| `inv (int)` | 基数の法に関する乗法逆元 |
| `pow (list[int])` | p を法とする基数の累乗 |
| `ipow (list[int])` | p を法とする基数の逆元の累乗 |
| `hash (list[int])` | 各接頭辞のハッシュ値。 |

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod("abcabc")
rh.search_substring("abc")  # Find first occurrence of "abc"  => 0
rh.search_substring("abc", 1)  # Find "abc" starting from index 1  => 3
```

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

### `RollingHashMersenneMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`get_reverse_hash`](#rollinghashmersennemodget_reverse_hash) | 反転したスライス string[l:r][::-1] のハッシュ値を計算します。 | O(1) |
| [`search_substring`](#rollinghashmersennemodsearch_substring) | ハッシュ値が一致する候補の文字を照合し、部分文字列が完全に一致する位置を探します。 | O(m + w + c * m)。ここで、m はパターンの長さ、w = max(0, r - l - m + 1)、c は返却前にチェックしたハッシュ候補の数です。ハッシュ衝突が発生する場合、この計算量は O(w * m + m) となります。 |
| [`get_hash`](#rollinghashmersennemodget_hash) | 部分文字列 [l,r) のハッシュ値を取得します。 | O(1) |
| [`search_hash`](#rollinghashmersennemodsearch_hash) | 文字の等価性をチェックせずにハッシュ値で検索します。 | O(1 + max(0, r - l - substring_length + 1)) |
| [`mul`](#rollinghashmersennemodmul) | 任意の整数を 2**61 - 1 を法として乗算します。 | 被演算数が 1 ワードに収まる場合は O(1)。それより大きい整数の入力を法で縮約するコストは、そのビット長に依存します。 |
| [`concat`](#rollinghashmersennemodconcat) | 同じ基数で計算した 2 つのハッシュ値から、対応する文字列を左、右の順に連結したときのハッシュ値を求めます。 | O(1) |
| [`is_palindrome`](#rollinghashmersennemodis_palindrome) | [l, r) の範囲における順方向と逆方向のハッシュ値を比較します。 | 静的ハッシュでは O(1)、動的ハッシュでは O(log(n + 1))。 |
| [`lcp`](#rollinghashmersennemodlcp) | 位置 `i` と `j` から始まる文字列の最長共通接頭辞の長さをハッシュで求めます。`limit` を指定すると、その長さで打ち切ります。 | 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n) |
| [`lcs`](#rollinghashmersennemodlcs) | self[:i] と other[:j] の共通接尾辞の長さをハッシュで求め、limit を上限とします。 | 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n) |

### `RollingHashMersenneMod.get_reverse_hash`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L238)

```python
get_reverse_hash(l: int, r: int) -> int
```

反転したスライス string[l:r][::-1] のハッシュ値を計算します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod('abba')
rh.get_reverse_hash(0, 2) == rh.get_hash(2, 4)  # => True
```

### `RollingHashMersenneMod.search_substring`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L259)

```python
search_substring(substring: str, l: int = 0, r: int | None = None) -> int
```

ハッシュ値が一致する候補の文字を照合し、部分文字列が完全に一致する位置を探します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `substring` | `str` | 検索する部分文字列 |
| `l` | `int` | 検索範囲の左境界。既定値は 0。 |
| `r` | `int \| None` | 検索範囲の右境界。既定値は None。 |

**戻り値**

int: [l, r) に完全に収まる最初の出現位置。見つからない場合は -1。空の部分文字列は l で一致します。

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod("abcabc")
rh.search_substring("abc")  # => 0
rh.search_substring("abc", 1)  # => 3
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が成立しない場合。 |

**時間計算量**

O(m + w + c * m)。ここで、m はパターンの長さ、w = max(0, r - l - m + 1)、c は返却前にチェックしたハッシュ候補の数です。ハッシュ衝突が発生する場合、この計算量は O(w * m + m) となります。

**空間計算量** — O(1) の補助記憶領域

### `RollingHashMersenneMod.get_hash`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L306)

```python
get_hash(l: int, r: int) -> int
```

部分文字列 [l,r) のハッシュ値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界（含む） |
| `r` | `int` | 右端（含まない）。 |

**戻り値** — int: 部分文字列 [l,r) のハッシュ値

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod("abcabc")
h1 = rh.get_hash(0, 3)  # hash of "abc"
h2 = rh.get_hash(3, 6)  # hash of "abc"
h1 == h2  # => True
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量** — O(1)

### `RollingHashMersenneMod.search_hash`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L333)

```python
search_hash(substring_length: int, substring_hash: int, l: int = 0, r: int | None = None) -> int
```

文字の等価性をチェックせずにハッシュ値で検索します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `substring_length` | `int` | 部分文字列の非負の長さ |
| `substring_hash` | `int` | 部分文字列のハッシュ値 |
| `l` | `int` | 検索範囲の左境界。既定値は 0。 |
| `r` | `int \| None` | 検索範囲の右境界。既定値は None。 |

**戻り値** — int: 指定されたハッシュ値を持つ部分文字列が範囲 [l,r) 内で最初に出現する位置の添字、または見つからなかった場合は -1

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod("abcabc")
h = rh.get_hash(0, 3)  # hash of "abc"
rh.search_hash(3, h, 1)  # find "abc" by hash starting from index 1  => 3
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 長さが負の値であるか、または ``0 <= l <= r <= n`` が成立しない場合。 |

**時間計算量** — O(1 + max(0, r - l - substring_length + 1))

**空間計算量** — O(1) の補助記憶領域

### `RollingHashMersenneMod.mul`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L128)

```python
RollingHashMersenneMod.mul(x: int, y: int) -> int
```

任意の整数を 2**61 - 1 を法として乗算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 最初の整数（負の値になる可能性あり）。 |
| `y` | `int` | 2 番目の整数（負の値になる可能性があります）。 |

**戻り値** — [0, mod) における x * y の正準剰余。

**時間計算量**

被演算数が 1 ワードに収まる場合は O(1)。それより大きい整数の入力を法で縮約するコストは、そのビット長に依存します。

**使用例**

```python
from cplib.string import RollingHashMersenneMod

RollingHashMersenneMod.mul(-1, -2)  # => 2
```

### `RollingHashMersenneMod.concat`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L148)

```python
concat(left: int, right: int, left_length: int) -> int
```

同じ基数で計算した 2 つのハッシュ値から、対応する文字列を左、右の順に連結したときのハッシュ値を求めます。

left_length は 0 から事前に計算された容量 n の範囲内である必要があります。

**時間計算量** — O(1)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod('abc')
rh.concat(rh.get_hash(0, 1), rh.get_hash(1, 3), 1) == rh.get_hash(0, 3)  # => True
```

### `RollingHashMersenneMod.is_palindrome`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L26)

```python
is_palindrome(l: int, r: int) -> bool
```

[l, r) の範囲における前方ハッシュと後方ハッシュを比較します。衝突が発生する可能性があります。

**時間計算量** — 静的ハッシュでは O(1)、動的ハッシュでは O(log(n + 1))。

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

rh = DynamicRollingHashMersenneMod('abc')
rh.set_char(2, 'a')
rh.is_palindrome(0, 3)  # => True
```

### `RollingHashMersenneMod.lcp`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L63)

```python
lcp(i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int
```

位置 `i` と `j` から始まる文字列の最長共通接頭辞の長さをハッシュで求めます。`limit` を指定すると、その長さで打ち切ります。

位置 j は other（既定では self）における位置です。基数は一致している必要があります。ハッシュ衝突により結果が過大になることがあります。厳密な静的クエリには SuffixArray を使ってください。

**時間計算量** — 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod('banana')
rh.lcp(1, 3)  # => 3
rh.lcp(1, 0, RollingHashMersenneMod('ananas'), limit=4)  # => 4
```

### `RollingHashMersenneMod.lcs`

[RollingHashMersenneMod のメソッド](#rollinghashmersennemod-メソッド) · [ソース](../hashing.py#L81)

```python
lcs(i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int
```

self[:i] と other[:j] の共通接尾辞の長さをハッシュで求め、limit を上限とします。

どちらも比較する範囲に含めない右端の位置を指定します。other の既定値は self です。基数は一致する必要があります。ハッシュが衝突すると、実際より長く一致したと判定することがあります。

**時間計算量** — 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

RollingHashMersenneMod('banana').lcs(4, 6)  # => 3
```

## `DynamicRollingHashMersenneMod`

[メソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L378)

メルセンヌ素数 2^61 - 1 を法とする動的ローリングハッシュです。セグメント木を使って文字の変更と区間クエリを効率よく処理します。RollingHashMersenneMod と同じ Unicode コードポイントを使うため、基数と部分文字列が同じならハッシュ値も一致します。ハッシュ値は衝突することがあります。``search_substring`` は実際の文字も比較しますが、``get_hash`` と ``search_hash`` では文字列の一致は保証されません。

```python
DynamicRollingHashMersenneMod(string: str, base: int = 911382323)
```

文字を変更できるように、ハッシュ値を保持するセグメント木を構築します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `string` | `str` | 初期文字列。 |
| `base` | `int` | ハッシュの基数は ``[1, mod)`` の範囲内です。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | 基数が ``[1, mod)`` の範囲外の場合。 |

**構築時間** — O(n)、ここで n は文字列の長さです。

**構築時の空間計算量** — O(n).

| 属性 | 説明 |
| --- | --- |
| `mod (int)` | メルセンヌ素数の法（2^61 - 1） |
| `mask30 (int)` | 30 ビット用ビットマスク |
| `mask31 (int)` | 31 ビットのビットマスク |
| `str (str)` | 更新前の元の入力文字列 |
| `n (int)` | 入力文字列の長さ |
| `base (int)` | ハッシュ計算の基数 |
| `pow (list[int])` | p を法とする基数の累乗 |
| `segtree (SegmentTree)` | ハッシュ値を維持するためのセグメント木 |

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

drh = DynamicRollingHashMersenneMod("abcabc")
drh.search_substring("abc")  # Find first occurrence of "abc"  => 0
drh.set_char(0, 'x')  # Change first character to 'x'
drh.search_substring("abc")  # Now first "abc" starts at index 3  => 3
```

**空間計算量** — コンストラクタの入力サイズまたは設定された容量に対して O(n)

### `DynamicRollingHashMersenneMod` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set_char`](#dynamicrollinghashmersennemodset_char) | 添字 i の文字を c に設定します。 | O(log n) |
| [`get_reverse_hash`](#dynamicrollinghashmersennemodget_reverse_hash) | 現在のスライス [l, r) を逆順でハッシュします。 | O(log(n + 1)) |
| [`get_hash`](#dynamicrollinghashmersennemodget_hash) | 部分文字列 [l,r) のハッシュ値を取得します。 | O(log n) |
| [`search_substring`](#dynamicrollinghashmersennemodsearch_substring) | 現在の文字列から部分文字列を厳密に検索し、ハッシュ衝突による誤一致を除外します。 | O(m + w * log(n + 1) + c * m) となります。ここで m はパターンの長さ、w = max(0, r - l - m + 1)、c は返却前にチェックしたハッシュ候補の数です。 |
| [`search_hash`](#dynamicrollinghashmersennemodsearch_hash) | 文字の等価性をチェックせずにハッシュ値で検索します。 | O(1 + max(0, r - l - substring_length + 1) * log(n + 1)) |
| [`mul`](#dynamicrollinghashmersennemodmul) | 任意の整数を 2**61 - 1 を法として乗算します。 | 被演算数が 1 ワードに収まる場合は O(1)。それより大きい整数の入力を法で縮約するコストは、そのビット長に依存します。 |
| [`concat`](#dynamicrollinghashmersennemodconcat) | 同じ基数で計算した 2 つのハッシュ値から、対応する文字列を左、右の順に連結したときのハッシュ値を求めます。 | O(1) |
| [`is_palindrome`](#dynamicrollinghashmersennemodis_palindrome) | [l, r) の範囲における順方向と逆方向のハッシュ値を比較します。 | 静的ハッシュでは O(1)、動的ハッシュでは O(log(n + 1))。 |
| [`lcp`](#dynamicrollinghashmersennemodlcp) | 位置 `i` と `j` から始まる文字列の最長共通接頭辞の長さをハッシュで求めます。`limit` を指定すると、その長さで打ち切ります。 | 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n) |
| [`lcs`](#dynamicrollinghashmersennemodlcs) | self[:i] と other[:j] の共通接尾辞の長さをハッシュで求め、limit を上限とします。 | 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n) |

### `DynamicRollingHashMersenneMod.set_char`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L453)

```python
set_char(i: int, c: str) -> None
```

添字 i の文字を c に設定します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `i` | `int` | 修正する添字、範囲は [0, n) です。 |
| `c` | `str` | 正確に 1 文字を含む文字列。 |

**戻り値** — None。文字とそのハッシュを更新します。

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | i が範囲外の値であるか、c が 1 文字でない場合。 |

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

drh = DynamicRollingHashMersenneMod("abcabc")
drh.set_char(0, 'x')
drh.search_substring("xbc")  # => 0
```

**時間計算量** — O(log n)

**空間計算量** — O(1) の補助記憶領域

### `DynamicRollingHashMersenneMod.get_reverse_hash`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L485)

```python
get_reverse_hash(l: int, r: int) -> int
```

現在のスライス [l, r) を逆順でハッシュします。

**時間計算量** — O(log(n + 1))

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

rh = DynamicRollingHashMersenneMod('abcd')
rh.set_char(2, 'b')
rh.get_reverse_hash(1, 3) == rh.get_hash(1, 3)  # => True
```

### `DynamicRollingHashMersenneMod.get_hash`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L500)

```python
get_hash(l: int, r: int) -> int
```

部分文字列 [l,r) のハッシュ値を取得します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 左境界（含む） |
| `r` | `int` | 右端（含まない）。 |

**戻り値** — int: 部分文字列 [l,r) のハッシュ値

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

drh = DynamicRollingHashMersenneMod("abcabc")
h1 = drh.get_hash(0, 3)  # hash of "abc"
h2 = drh.get_hash(3, 6)  # hash of "abc"
h1 == h2  # => True
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が偽である場合。 |

**時間計算量** — O(log n)

**空間計算量** — O(1) の補助記憶領域

### `DynamicRollingHashMersenneMod.search_substring`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L530)

```python
search_substring(substring: str, l: int = 0, r: int | None = None) -> int
```

現在の文字列から部分文字列を厳密に検索し、ハッシュ衝突による誤一致を除外します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `substring` | `str` | 検索する部分文字列 |
| `l` | `int` | 検索範囲の左境界。既定値は 0。 |
| `r` | `int \| None` | 検索範囲の右境界。既定値は None。 |

**戻り値**

int: [l, r) に完全に収まる最初の出現位置。見つからない場合は -1。空の部分文字列は l で一致します。

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

drh = DynamicRollingHashMersenneMod("abcabc")
drh.search_substring("abc")  # => 0
drh.set_char(0, 'x')
drh.search_substring("abc")  # => 3
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | ``0 <= l <= r <= n`` が成立しない場合。 |

**時間計算量**

O(m + w * log(n + 1) + c * m) となります。ここで m はパターンの長さ、w = max(0, r - l - m + 1)、c は返却前にチェックしたハッシュ候補の数です。

**空間計算量** — O(1) の補助記憶領域

### `DynamicRollingHashMersenneMod.search_hash`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L579)

```python
search_hash(substring_length: int, substring_hash: int, l: int = 0, r: int | None = None) -> int
```

文字の等価性をチェックせずにハッシュ値で検索します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `substring_length` | `int` | 部分文字列の非負の長さ |
| `substring_hash` | `int` | 部分文字列のハッシュ値 |
| `l` | `int` | 検索範囲の左境界。既定値は 0。 |
| `r` | `int \| None` | 検索範囲の右境界。既定値は None。 |

**戻り値** — int: 指定されたハッシュ値を持つ部分文字列が範囲 [l,r) 内で最初に出現する位置の添字、または見つからなかった場合は -1

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

drh = DynamicRollingHashMersenneMod("abcabc")
h = drh.get_hash(0, 3)  # hash of "abc"
drh.search_hash(3, h, 1)  # find "abc" by hash starting from index 1  => 3
```

| 例外 | 説明 |
| --- | --- |
| `AssertionError` | 長さが負の値であるか、または ``0 <= l <= r <= n`` が成立しない場合。 |

**時間計算量** — O(1 + max(0, r - l - substring_length + 1) * log(n + 1))

**空間計算量** — O(1) の補助記憶領域

### `DynamicRollingHashMersenneMod.mul`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L128)

```python
DynamicRollingHashMersenneMod.mul(x: int, y: int) -> int
```

任意の整数を 2**61 - 1 を法として乗算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 最初の整数（負の値になる可能性あり）。 |
| `y` | `int` | 2 番目の整数（負の値になる可能性があります）。 |

**戻り値** — [0, mod) における x * y の正準剰余。

**時間計算量**

被演算数が 1 ワードに収まる場合は O(1)。それより大きい整数の入力を法で縮約するコストは、そのビット長に依存します。

**使用例**

```python
from cplib.string import RollingHashMersenneMod

RollingHashMersenneMod.mul(-1, -2)  # => 2
```

### `DynamicRollingHashMersenneMod.concat`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L148)

```python
concat(left: int, right: int, left_length: int) -> int
```

同じ基数で計算した 2 つのハッシュ値から、対応する文字列を左、右の順に連結したときのハッシュ値を求めます。

left_length は 0 から事前に計算された容量 n の範囲内である必要があります。

**時間計算量** — O(1)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod('abc')
rh.concat(rh.get_hash(0, 1), rh.get_hash(1, 3), 1) == rh.get_hash(0, 3)  # => True
```

### `DynamicRollingHashMersenneMod.is_palindrome`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L26)

```python
is_palindrome(l: int, r: int) -> bool
```

[l, r) の範囲における前方ハッシュと後方ハッシュを比較します。衝突が発生する可能性があります。

**時間計算量** — 静的ハッシュでは O(1)、動的ハッシュでは O(log(n + 1))。

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

rh = DynamicRollingHashMersenneMod('abc')
rh.set_char(2, 'a')
rh.is_palindrome(0, 3)  # => True
```

### `DynamicRollingHashMersenneMod.lcp`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L63)

```python
lcp(i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int
```

位置 `i` と `j` から始まる文字列の最長共通接頭辞の長さをハッシュで求めます。`limit` を指定すると、その長さで打ち切ります。

位置 j は other（既定では self）における位置です。基数は一致している必要があります。ハッシュ衝突により結果が過大になることがあります。厳密な静的クエリには SuffixArray を使ってください。

**時間計算量** — 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod('banana')
rh.lcp(1, 3)  # => 3
rh.lcp(1, 0, RollingHashMersenneMod('ananas'), limit=4)  # => 4
```

### `DynamicRollingHashMersenneMod.lcs`

[DynamicRollingHashMersenneMod のメソッド](#dynamicrollinghashmersennemod-メソッド) · [ソース](../hashing.py#L81)

```python
lcs(i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int
```

self[:i] と other[:j] の共通接尾辞の長さをハッシュで求め、limit を上限とします。

どちらも比較する範囲に含めない右端の位置を指定します。other の既定値は self です。基数は一致する必要があります。ハッシュが衝突すると、実際より長く一致したと判定することがあります。

**時間計算量** — 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

RollingHashMersenneMod('banana').lcs(4, 6)  # => 3
```

## `find_2d_pattern`

[ソース](../hashing.py#L618) · [AOJ · ALDS1_14_C](../../../test/aoj/ALDS1_14_C.test.py)

2D 文字パターンが現れるすべての左上位置を求めます。

```python
find_2d_pattern(
    grid: Sequence[str],
    pattern: Sequence[str],
    row_base: int = 972663749,
    col_base: int = 911382323,
) -> list[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `grid` | `Sequence[str]` | 矩形テキストグリッド。 |
| `pattern` | `Sequence[str]` | 長方形パターングリッド。 |
| `row_base` | `int` | 縦方向のローリングハッシュの基数。範囲は [1, mod) です。 |
| `col_base` | `int` | 水平方向のローリングハッシュの基数。範囲は [1, mod) です。 |

**戻り値**

行優先順でソートされた、完全一致する ``(row, column)`` 位置の一覧。水平方向のハッシュ候補はパターン行文字列と照合され、垂直方向の候補はその行 ID 列と照合されます。空のグリッドや幅 0 のパターンの場合は空のリスト [] が返されます。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``grid`` または ``pattern`` が矩形でない場合、あるいはいずれかの基数が [1, mod) の範囲外にある場合。 |

**時間計算量**

O(HW + RC + K_h * C + K_v * R)。H * W はグリッドの大きさ、R * C はパターンの大きさ、K_h と K_v はそれぞれ横方向と縦方向で照合するハッシュ候補数です。

**空間計算量** — O(HW)

**使用例**

```python
from cplib.string import find_2d_pattern

find_2d_pattern(['ababc', 'cdcdc'], ['ab', 'cd'])  # => [(0, 0), (0, 2)]
```

## `EditableRollingHash`

[メソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L702)

暗黙的 Treap を使い、編集可能な文字列の順方向と逆方向のハッシュを管理します。

固定長のローリングハッシュと同じハッシュ値、concat、lcp、lcs、is_palindrome を利用できます。比較の際にはハッシュ衝突の可能性があります。長さと添字は常に現在の文字列に対するものです。

```python
EditableRollingHash(string: str = '', base: int = 911382323)
```

**時間計算量** — 構築に O(n)、編集と区間ハッシュの取得にそれぞれ期待 O(log n)。

**空間計算量** — O(これまでの最大長)

**使用例**

```python
from cplib.string import EditableRollingHash

rh = EditableRollingHash('abc')
rh.reverse(1, 3)
rh.insert(1, 'b')
str(rh)  # => 'abcb'
rh.is_palindrome(1, 4)  # => True
```

### `EditableRollingHash` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`insert`](#editablerollinghashinsert) | 位置 i の前に 1 文字挿入します。i == len(self) も指定できます。 | 期待償却 O(log(n + 2)) |
| [`erase`](#editablerollinghasherase) | 位置 i の文字を削除します。 | 期待 O(log(n + 1)) |
| [`set_char`](#editablerollinghashset_char) | 位置 i の 1 文字を置き換えます。 | 期待 O(log(n + 1)) |
| [`reverse`](#editablerollinghashreverse) | [l, r) をその場で反転します。 | 期待 O(log(n + 1)) |
| [`move`](#editablerollinghashmove) | [l, r) の部分をカットし、短縮された文字列の dest の前に挿入します。 | 期待 O(log(n + 1)) |
| [`get_hash`](#editablerollinghashget_hash) | 現在のスライス [l, r) のハッシュ値を計算します。 | 期待 O(log(n + 1)) |
| [`get_reverse_hash`](#editablerollinghashget_reverse_hash) | 現在のスライス [l, r) を右から左へハッシュします。 | 期待 O(log(n + 1)) |
| [`mul`](#editablerollinghashmul) | 任意の整数を 2**61 - 1 を法として乗算します。 | 被演算数が 1 ワードに収まる場合は O(1)。それより大きい整数の入力を法で縮約するコストは、そのビット長に依存します。 |
| [`concat`](#editablerollinghashconcat) | 同じ基数で計算した 2 つのハッシュ値から、対応する文字列を左、右の順に連結したときのハッシュ値を求めます。 | O(1) |
| [`is_palindrome`](#editablerollinghashis_palindrome) | [l, r) の範囲における順方向と逆方向のハッシュ値を比較します。 | 静的ハッシュでは O(1)、動的ハッシュでは O(log(n + 1))。 |
| [`lcp`](#editablerollinghashlcp) | 位置 `i` と `j` から始まる文字列の最長共通接頭辞の長さをハッシュで求めます。`limit` を指定すると、その長さで打ち切ります。 | 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n) |
| [`lcs`](#editablerollinghashlcs) | self[:i] と other[:j] の共通接尾辞の長さをハッシュで求め、limit を上限とします。 | 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n) |
| [`__len__`](#editablerollinghash__len__) | — | — |
| [`__str__`](#editablerollinghash__str__) | — | — |

### `EditableRollingHash.insert`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L748)

```python
insert(i: int, c: str) -> None
```

位置 i の前に 1 文字挿入します。i == len(self) も指定できます。

**時間計算量** — 期待償却 O(log(n + 2))

**使用例**

```python
from cplib.string import EditableRollingHash

rh = EditableRollingHash('ab')
rh.insert(1, 'x')
str(rh)  # => 'axb'
```

### `EditableRollingHash.erase`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L769)

```python
erase(i: int) -> None
```

位置 i の文字を削除します。

**時間計算量** — 期待 O(log(n + 1))

**使用例**

```python
from cplib.string import EditableRollingHash

rh = EditableRollingHash('abc')
rh.erase(1)
str(rh)  # => 'ac'
```

### `EditableRollingHash.set_char`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L784)

```python
set_char(i: int, c: str) -> None
```

位置 i の 1 文字を置き換えます。

**時間計算量** — 期待 O(log(n + 1))

**使用例**

```python
from cplib.string import EditableRollingHash

rh = EditableRollingHash('abc')
rh.set_char(2, 'a')
str(rh)  # => 'aba'
```

### `EditableRollingHash.reverse`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L801)

```python
reverse(l: int, r: int) -> None
```

[l, r) をその場で反転します。

**時間計算量** — 期待 O(log(n + 1))

**使用例**

```python
from cplib.string import EditableRollingHash

rh = EditableRollingHash('abc')
rh.reverse(0, 2)
str(rh)  # => 'bac'
```

### `EditableRollingHash.move`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L815)

```python
move(l: int, r: int, dest: int) -> None
```

[l, r) の部分をカットし、短縮された文字列の dest の前に挿入します。

**時間計算量** — 期待 O(log(n + 1))

**使用例**

```python
from cplib.string import EditableRollingHash

rh = EditableRollingHash('abcdef')
rh.move(1, 3, 4)
str(rh)  # => 'adefbc'
```

### `EditableRollingHash.get_hash`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L837)

```python
get_hash(l: int, r: int) -> int
```

現在のスライス [l, r) のハッシュ値を計算します。

**時間計算量** — 期待 O(log(n + 1))

**使用例**

```python
from cplib.string import EditableRollingHash

EditableRollingHash('abc').get_hash(1, 2) == ord('b')  # => True
```

### `EditableRollingHash.get_reverse_hash`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L849)

```python
get_reverse_hash(l: int, r: int) -> int
```

現在のスライス [l, r) を右から左へハッシュします。

**時間計算量** — 期待 O(log(n + 1))

**使用例**

```python
from cplib.string import EditableRollingHash

rh = EditableRollingHash('abba')
rh.get_reverse_hash(0, 2) == rh.get_hash(2, 4)  # => True
```

### `EditableRollingHash.mul`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L128)

```python
EditableRollingHash.mul(x: int, y: int) -> int
```

任意の整数を 2**61 - 1 を法として乗算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `x` | `int` | 最初の整数（負の値になる可能性あり）。 |
| `y` | `int` | 2 番目の整数（負の値になる可能性があります）。 |

**戻り値** — [0, mod) における x * y の正準剰余。

**時間計算量**

被演算数が 1 ワードに収まる場合は O(1)。それより大きい整数の入力を法で縮約するコストは、そのビット長に依存します。

**使用例**

```python
from cplib.string import RollingHashMersenneMod

RollingHashMersenneMod.mul(-1, -2)  # => 2
```

### `EditableRollingHash.concat`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L148)

```python
concat(left: int, right: int, left_length: int) -> int
```

同じ基数で計算した 2 つのハッシュ値から、対応する文字列を左、右の順に連結したときのハッシュ値を求めます。

left_length は 0 から事前に計算された容量 n の範囲内である必要があります。

**時間計算量** — O(1)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod('abc')
rh.concat(rh.get_hash(0, 1), rh.get_hash(1, 3), 1) == rh.get_hash(0, 3)  # => True
```

### `EditableRollingHash.is_palindrome`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L26)

```python
is_palindrome(l: int, r: int) -> bool
```

[l, r) の範囲における前方ハッシュと後方ハッシュを比較します。衝突が発生する可能性があります。

**時間計算量** — 静的ハッシュでは O(1)、動的ハッシュでは O(log(n + 1))。

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

rh = DynamicRollingHashMersenneMod('abc')
rh.set_char(2, 'a')
rh.is_palindrome(0, 3)  # => True
```

### `EditableRollingHash.lcp`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L63)

```python
lcp(i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int
```

位置 `i` と `j` から始まる文字列の最長共通接頭辞の長さをハッシュで求めます。`limit` を指定すると、その長さで打ち切ります。

位置 j は other（既定では self）における位置です。基数は一致している必要があります。ハッシュ衝突により結果が過大になることがあります。厳密な静的クエリには SuffixArray を使ってください。

**時間計算量** — 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod('banana')
rh.lcp(1, 3)  # => 3
rh.lcp(1, 0, RollingHashMersenneMod('ananas'), limit=4)  # => 4
```

### `EditableRollingHash.lcs`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L81)

```python
lcs(i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int
```

self[:i] と other[:j] の共通接尾辞の長さをハッシュで求め、limit を上限とします。

どちらも比較する範囲に含めない右端の位置を指定します。other の既定値は self です。基数は一致する必要があります。ハッシュが衝突すると、実際より長く一致したと判定することがあります。

**時間計算量** — 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

RollingHashMersenneMod('banana').lcs(4, 6)  # => 3
```

### `EditableRollingHash.__len__`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L742)

```python
__len__() -> int
```

### `EditableRollingHash.__str__`

[EditableRollingHash のメソッド](#editablerollinghash-メソッド) · [ソース](../hashing.py#L745)

```python
__str__() -> str
```

## `RollingHashBinaryField64`

[メソッド](#rollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L863)

文字列や整数列を対象とする GF(2^64) 上の双方向多項式ハッシュです。

文字列には Unicode コードポイント、整数には下位 64 ビットを使います。先頭の要素の指数は 0 です。長さと基数が等しければ、要素ごとの XOR について H(a XOR b) = H(a) XOR H(b) が成立します。0 を追加しても値が変わらない場合があるため、長さも比較してください。ハッシュは衝突する可能性があります。既定の基数はプロセスごとに 1 回ランダムに選び、動的版と共有します。基数を明示すると結果を再現できます。

```python
RollingHashBinaryField64(values: str | Sequence[int], base: int | None = None)
```

**時間計算量** — 構築に O(n)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import RollingHashBinaryField64

a = RollingHashBinaryField64([3, 5])
b = RollingHashBinaryField64([2, 6])
(a.get_hash(0, 2) ^ b.get_hash(0, 2)) == RollingHashBinaryField64([1, 3]).get_hash(0, 2)  # => True
RollingHashBinaryField64('banana').lcp(1, 3)  # => 3
```

### `RollingHashBinaryField64` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`get_hash`](#rollinghashbinaryfield64get_hash) | 区間 [l, r) の順方向のハッシュを返します。 | O(1) |
| [`get_reverse_hash`](#rollinghashbinaryfield64get_reverse_hash) | 区間 [l, r) を右から左に読んだハッシュを返します。 | O(1) |
| [`concat`](#rollinghashbinaryfield64concat) | この基数を使ったハッシュ 2 つを連結します。左の列の長さを [0, n] の範囲で指定します。 | O(1) |
| [`is_palindrome`](#rollinghashbinaryfield64is_palindrome) | [l, r) の範囲における順方向と逆方向のハッシュ値を比較します。 | 静的ハッシュでは O(1)、動的ハッシュでは O(log(n + 1))。 |
| [`lcp`](#rollinghashbinaryfield64lcp) | 位置 `i` と `j` から始まる文字列の最長共通接頭辞の長さをハッシュで求めます。`limit` を指定すると、その長さで打ち切ります。 | 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n) |
| [`lcs`](#rollinghashbinaryfield64lcs) | self[:i] と other[:j] の共通接尾辞の長さをハッシュで求め、limit を上限とします。 | 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n) |

### `RollingHashBinaryField64.get_hash`

[RollingHashBinaryField64 のメソッド](#rollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L922)

```python
get_hash(l: int, r: int) -> int
```

区間 [l, r) の順方向のハッシュを返します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.string import RollingHashBinaryField64

RollingHashBinaryField64([4, 5, 6], base=2).get_hash(0, 2)  # => 14
```

### `RollingHashBinaryField64.get_reverse_hash`

[RollingHashBinaryField64 のメソッド](#rollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L935)

```python
get_reverse_hash(l: int, r: int) -> int
```

区間 [l, r) を右から左に読んだハッシュを返します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.string import RollingHashBinaryField64

RollingHashBinaryField64('abc').get_reverse_hash(0, 2) == RollingHashBinaryField64('ba').get_hash(0, 2)  # => True
```

### `RollingHashBinaryField64.concat`

[RollingHashBinaryField64 のメソッド](#rollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L948)

```python
concat(left: int, right: int, left_length: int) -> int
```

この基数を使ったハッシュ 2 つを連結します。左の列の長さを [0, n] の範囲で指定します。

**時間計算量** — O(1)

**使用例**

```python
from cplib.string import RollingHashBinaryField64

h = RollingHashBinaryField64('abc')
h.concat(h.get_hash(0, 1), h.get_hash(1, 3), 1) == h.get_hash(0, 3)  # => True
```

### `RollingHashBinaryField64.is_palindrome`

[RollingHashBinaryField64 のメソッド](#rollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L26)

```python
is_palindrome(l: int, r: int) -> bool
```

[l, r) の範囲における前方ハッシュと後方ハッシュを比較します。衝突が発生する可能性があります。

**時間計算量** — 静的ハッシュでは O(1)、動的ハッシュでは O(log(n + 1))。

**使用例**

```python
from cplib.string import DynamicRollingHashMersenneMod

rh = DynamicRollingHashMersenneMod('abc')
rh.set_char(2, 'a')
rh.is_palindrome(0, 3)  # => True
```

### `RollingHashBinaryField64.lcp`

[RollingHashBinaryField64 のメソッド](#rollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L63)

```python
lcp(i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int
```

位置 `i` と `j` から始まる文字列の最長共通接頭辞の長さをハッシュで求めます。`limit` を指定すると、その長さで打ち切ります。

位置 j は other（既定では self）における位置です。基数は一致している必要があります。ハッシュ衝突により結果が過大になることがあります。厳密な静的クエリには SuffixArray を使ってください。

**時間計算量** — 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

rh = RollingHashMersenneMod('banana')
rh.lcp(1, 3)  # => 3
rh.lcp(1, 0, RollingHashMersenneMod('ananas'), limit=4)  # => 4
```

### `RollingHashBinaryField64.lcs`

[RollingHashBinaryField64 のメソッド](#rollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L81)

```python
lcs(i: int, j: int, other: _SubstringHash | None = None, limit: int | None = None) -> int
```

self[:i] と other[:j] の共通接尾辞の長さをハッシュで求め、limit を上限とします。

どちらも比較する範囲に含めない右端の位置を指定します。other の既定値は self です。基数は一致する必要があります。ハッシュが衝突すると、実際より長く一致したと判定することがあります。

**時間計算量** — 最大サイズを n として、静的ハッシュでは O(log n)、更新可能なハッシュでは O(log^2 n)

**使用例**

```python
from cplib.string import RollingHashMersenneMod

RollingHashMersenneMod('banana').lcs(4, 6)  # => 3
```

## `DynamicRollingHashBinaryField64`

[メソッド](#dynamicrollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L964)

一点代入と区間 XOR 更新ができる GF(2^64) 上の双方向ハッシュです。

RollingHashBinaryField64 と比較するときは同じ基数を使用してください。ハッシュは衝突する可能性があります。

```python
DynamicRollingHashBinaryField64(values: str | Sequence[int], base: int | None = None)
```

**時間計算量**

構築に O(n)、各クエリと更新に O(log(n+1))。最長共通接頭辞と最長共通接尾辞の長さの取得は O(log²(n+1))。

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import DynamicRollingHashBinaryField64

h = DynamicRollingHashBinaryField64([1, 2, 3])
h.range_xor(1, 3, 2)
h.is_palindrome(0, 3)  # => True
```

### `DynamicRollingHashBinaryField64` メソッド

[`RollingHashBinaryField64`](#rollinghashbinaryfield64) のメソッドを継承します。

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`set`](#dynamicrollinghashbinaryfield64set) | 位置 i に整数 1 個または 1 文字を代入します。 | O(log(n+1)) |
| [`range_xor`](#dynamicrollinghashbinaryfield64range_xor) | 区間 [l, r) の各要素と mask の下位 64 ビットとの XOR を取り、各要素を更新します。 | O(log(n+1)) |
| [`get_hash`](#dynamicrollinghashbinaryfield64get_hash) | 区間 [l, r) の順方向のハッシュを返します。 | O(log(n+1)) |
| [`get_reverse_hash`](#dynamicrollinghashbinaryfield64get_reverse_hash) | 区間 [l, r) を右から左に読んだハッシュを返します。 | O(log(n+1)) |

### `DynamicRollingHashBinaryField64.set`

[DynamicRollingHashBinaryField64 のメソッド](#dynamicrollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L1007)

```python
set(i: int, value: int | str) -> None
```

位置 i に整数 1 個または 1 文字を代入します。

**時間計算量** — O(log(n+1))

**使用例**

```python
from cplib.string import DynamicRollingHashBinaryField64

h = DynamicRollingHashBinaryField64('abc')
h.set(2, 'a')
h.is_palindrome(0, 3)  # => True
```

### `DynamicRollingHashBinaryField64.range_xor`

[DynamicRollingHashBinaryField64 のメソッド](#dynamicrollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L1023)

```python
range_xor(l: int, r: int, mask: int) -> None
```

区間 [l, r) の各要素と mask の下位 64 ビットとの XOR を取り、各要素を更新します。

**時間計算量** — O(log(n+1))

**使用例**

```python
from cplib.string import DynamicRollingHashBinaryField64

h = DynamicRollingHashBinaryField64([3, 7])
h.range_xor(0, 1, 4)
h.get_hash(0, 1)  # => 7
```

### `DynamicRollingHashBinaryField64.get_hash`

[DynamicRollingHashBinaryField64 のメソッド](#dynamicrollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L1038)

```python
get_hash(l: int, r: int) -> int
```

区間 [l, r) の順方向のハッシュを返します。

**時間計算量** — O(log(n+1))

**使用例**

```python
from cplib.string import DynamicRollingHashBinaryField64

DynamicRollingHashBinaryField64('abc').get_hash(1, 2)  # => 98
```

### `DynamicRollingHashBinaryField64.get_reverse_hash`

[DynamicRollingHashBinaryField64 のメソッド](#dynamicrollinghashbinaryfield64-メソッド) · [ソース](../hashing.py#L1051)

```python
get_reverse_hash(l: int, r: int) -> int
```

区間 [l, r) を右から左に読んだハッシュを返します。

**時間計算量** — O(log(n+1))

**使用例**

```python
from cplib.string import DynamicRollingHashBinaryField64

DynamicRollingHashBinaryField64([4, 5], base=2).get_reverse_hash(0, 2)  # => 13
```
