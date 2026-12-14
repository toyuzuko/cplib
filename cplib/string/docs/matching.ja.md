<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.matching

[English](matching.md)

[パッケージガイド](../README.ja.md) · [ソース](../matching.py)

[`z_algorithm`](#z_algorithm) · [`prefix_match_lengths`](#prefix_match_lengths) · [`overlap_length`](#overlap_length) · [`knuth_morris_pratt`](#knuth_morris_pratt) · [`hamming_distances`](#hamming_distances) · [`wildcard_pattern_matching`](#wildcard_pattern_matching) · [`bitap`](#bitap)

## `z_algorithm`

[ソース](../matching.py#L16) · [Library Checker · zalgorithm](../../../test/library_checker/zalgorithm.test.py)

Z-アルゴリズムを使用して Z 配列を計算します。

Z[i] は、s[i] から始まる部分文字列のうち、s の接頭辞でもあるものの最大長です。

```python
z_algorithm(input_string: Sequence[object]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `Sequence[object]` | O(1) 時間での添字指定と等価比較が可能な文字列または列。 |

**戻り値**

Z 配列。Z[i] は位置 i から始まる部分文字列のうち、入力文字列の接頭辞と一致するものの最大長です。

**注意点**

Z[0] には文字列全体の長さが設定されます。Z-アルゴリズムを使用し、左右のポインタを用いて線形時間で処理を行います。

**使用例**

```python
from cplib.string import z_algorithm

# Z[0] = 7 (entire string)
# Z[1] = 0 ('bacaba' has no common prefix with 'abacaba')
# Z[2] = 1 ('acaba' shares 'a' with 'abacaba')
# Z[4] = 3 ('aba' matches the prefix 'aba')
z_algorithm('abacaba')  # => [7, 0, 1, 0, 3, 0, 1]
```

**時間計算量** — O(n)

**空間計算量** — 新たに確保する出力または補助領域のサイズに対して O(n)

## `prefix_match_lengths`

[ソース](../matching.py#L81)

テキストの各位置を終点として、一致するパターンの最長接頭辞の長さを返します。

要素 i は、text[i+1-k:i+1] == pattern[:k] を満たす最大の k です。パターン全体の一致も含みます。空のパターンの場合は len(text) 個の 0 を返します。

```python
prefix_match_lengths(text: Sequence[object], pattern: Sequence[object]) -> list[int]
```

**時間計算量** — O(n + m)

**空間計算量** — O(n + m)

**使用例**

```python
from cplib.string import prefix_match_lengths

prefix_match_lengths('ababac', 'aba')  # => [1, 2, 3, 2, 3, 0]
```

## `overlap_length`

[ソース](../matching.py#L100)

右文字列の接頭辞に一致する左文字列の最長接尾辞長を返します。

全体の重なりも許されます。left の末尾 len(right) 要素だけを走査すれば十分です。

```python
overlap_length(left: Sequence[object], right: Sequence[object]) -> int
```

**時間計算量** — O(len(right))

**空間計算量** — O(len(right))

**使用例**

```python
from cplib.string import overlap_length

overlap_length('banana', 'nanas')  # => 4
overlap_length('abc', 'abc')  # => 3
```

## `knuth_morris_pratt`

[ソース](../matching.py#L124) · [AOJ · ALDS1_14_A](../../../test/aoj/ALDS1_14_A.test.py) · [AOJ · ALDS1_14_B.kmp](../../../test/aoj/ALDS1_14_B.kmp.test.py)

KMP アルゴリズムを使用して、テキスト内のパターンのすべての出現箇所を検索します。

```python
knuth_morris_pratt(text: Sequence[object], pattern: Sequence[object]) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `text` | `Sequence[object]` | 検索対象のテキスト。 |
| `pattern` | `Sequence[object]` | 検索するパターン。 |

**戻り値**

テキスト中のすべての一致箇所の開始添字のリスト。空のパターンは 0 から len(text) までのすべての位置に一致します。

**注意点**

失敗関数（接頭辞関数）を使って文字の再検査を避けます。失敗関数 pi[i] は、pattern[0..i] の接尾辞でもある最長の真の接頭辞の長さです。

**使用例**

```python
from cplib.string import knuth_morris_pratt

# Pattern 'aba' occurs at positions 0 and 4
knuth_morris_pratt('abacaba', 'aba')  # => [0, 4]

knuth_morris_pratt('aabaacaadaabaaba', 'aaba')  # => [0, 9, 12]
```

**時間計算量** — O(n + m)、ここで n は ``len(text)``、m は ``len(pattern)`` です。

**空間計算量** — O(m + k)、ここで k は報告された一致の数です。

## `hamming_distances`

[ソース](../matching.py#L162)

パターン全体を重ねられる各位置で、すべての文字を通常の文字として扱い、不一致の数を求めます。

両方に現れる文字の種類ごとに、位置をずらしながら内積を計算します。文字種が少ない場合に適しています。パターンが空なら n + 1 個の 0 を返します。m > n の場合や、パターンが空でなく n + m - 1 > 2**23 となる場合は ValueError が発生します。

```python
hamming_distances(text: str, pattern: str) -> list[int]
```

**時間計算量** — 共通する文字の種類数を sigma として O(n + sigma * n log(n + 1))。

**空間計算量** — O(n + 1)

**使用例**

```python
from cplib.string import hamming_distances

hamming_distances('ababc', 'abc')  # => [1, 3, 0]
```

## `wildcard_pattern_matching`

[ソース](../matching.py#L197) · [Library Checker · wildcard_pattern_matching](../../../test/library_checker/wildcard_pattern_matching.test.py)

ワイルドカード対応のパターンマッチングで、テキスト内のすべての一致位置を検索します。

テキストかパターンのどちらかにある '*' を任意の 1 文字に一致するワイルドカードとして扱います。NTT による厳密な畳み込みで、全位置の一致をまとめて判定します。

```python
wildcard_pattern_matching(text: str, pattern: str) -> list[bool]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `text` | `str` | 検索対象のテキスト文字列（ワイルドカードの使用が可能） |
| `pattern` | `str` | 検索するパターン文字列（ワイルドカードを含む可能性があります） |

**戻り値**

list[bool]: 長さが (n - m + 1) の真偽値配列で、result[i] はパターンが位置 i から始まるテキストと一致する場合に True となります。空のパターンはすべての n + 1 の位置と一致します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | パターン長がテキスト長を超える場合、または必要な NTT 長が 2**23 を超える場合。 |

**注意点**

- '*' は任意の 1 文字に一致するワイルドカード文字です。
- テキストとパターンの両方にワイルドカードを含めることが可能です。
- 文字 ID の各桁を二乗差の和で比較します。各和は法より真に小さいため、この判定は厳密です。

**使用例**

```python
from cplib.string import wildcard_pattern_matching

wildcard_pattern_matching("abacaba", "aba")  # => [True, False, False, False, True]

wildcard_pattern_matching("ab*cab*", "a*a")  # => [True, False, True, False, True]
```

**空間計算量** — 新たに確保する出力または補助領域のサイズに対して O(n)

**時間計算量** — 固定されたユニコード文字セットの場合、O(n log(n + 1)) となります。

## `bitap`

[ソース](../matching.py#L274) · [AOJ · ALDS1_14_A.bitap](../../../test/aoj/ALDS1_14_A.bitap.test.py)

長さを固定し、置換を最大 k 回許して一致箇所をすべて探します。一致箇所同士が重なっていても構いません。

1 文字のワイルドカードを指定すると、テキストとパターンのどちら側にあっても任意の 1 文字に一致します。それ以外の文字はそのまま照合します。空のパターンは n+1 個のすべての境界に一致します。挿入と削除は許しません。

```python
bitap(
    text: str,
    pattern: str,
    max_mismatches: int = 0,
    *,
    wildcard: str | None = None,
) -> list[int]
```

**時間計算量** — m > 0 の場合、O((n * (k + 1) + m) * ceil(m / w)) ワード演算

**空間計算量** — O((sigma + k) * ceil(m / w)) ワードに加えて出力分の領域

**使用例**

```python
from cplib.string import bitap

bitap('abaaca', 'aba', 1)  # => [0, 3]
bitap('abacaba', 'a?a', wildcard='?')  # => [0, 2, 4]
```
