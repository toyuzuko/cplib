<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.suffixautomaton

[English](suffixautomaton.md)

[パッケージガイド](../README.ja.md) · [ソース](../suffixautomaton.py)

[`SuffixAutomaton`](#suffixautomaton) · [`count_distinct_substrings`](#count_distinct_substrings) · [`CompactSuffixAutomaton`](#compactsuffixautomaton)

## `SuffixAutomaton`

[メソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L10)

単一の文字列に対する接尾辞オートマトンのクラスです。部分文字列クエリ、異なる部分文字列の個数や最長共通部分文字列の計算などを効率よく行えます。

```python
SuffixAutomaton(string: str = '')
```

文字列から SuffixAutomaton を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `string` | `str` | 接尾辞オートマトンを構築する入力文字列 |

**構築時間**

- 償却 O(len(string))

**初期化の例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton("aba")
len(sam)  # => 4
```

| 属性 | 説明 |
| --- | --- |
| `next (list[dict[str, int]])` | 各オートマトン状態に対応する遷移表 |
| `link (list[int])` | 各状態の接尾辞リンク |
| `length (list[int])` | 各状態が表す最大の長さ |
| `occurrence_count (list[int])` | 接尾辞リンクに沿って伝播する前の、オンラインで数えた終端の回数。全出現回数を得るには build_occurrence_counts() を使います。 |
| `last (int)` | 現在の終端状態の添字 |

**空間計算量**

- O(n)

**使用例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton("banana")
sam.contains("ana")  # => True
sam.count_distinct_substrings()  # => 15
```

### `SuffixAutomaton` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`extend`](#suffixautomatonextend) | オートマトンに 1 文字追加して拡張します。 | 償却 O(1) 時間 |
| [`transition`](#suffixautomatontransition) | 指定した状態から 1 文字読んだときの遷移先を返します。 | O(1) 平均 |
| [`contains`](#suffixautomatoncontains) | 構築された文字列に部分文字列が存在するかどうかを確認します。 | 平均 O(len(substring)) |
| [`count_distinct_substrings`](#suffixautomatoncount_distinct_substrings) | 異なる部分文字列の数を数えます。 | O(1) |
| [`build_occurrence_counts`](#suffixautomatonbuild_occurrence_counts) | 各状態について、その状態が表す部分文字列の終了位置の個数を返します。 | O(n) |
| [`count_occurrences`](#suffixautomatoncount_occurrences) | 重なり合う一致も数えます。 | 変更後のテキストごとに O(n) の索引構築を行った後、O(len(pattern) + 1) |
| [`occurrences`](#suffixautomatonoccurrences) | 一致箇所の開始位置を昇順に返します。整列を無効にした場合は、深さ優先探索順で返します。 | 変更後のテキストごとに O(n) の索引構築を行った後、k 件の一致に対して O(m + k log(k + 1))。ordered=False の場合は O(m + k)。 |
| [`frequency_histogram`](#suffixautomatonfrequency_histogram) | ちょうど k 回出現する異なる空でない部分文字列の数を、添字 k に格納します。 | O(n) |
| [`longest_common_substring`](#suffixautomatonlongest_common_substring) | 別の文字列と共通する最長の部分文字列を求めます。 | 平均 O(len(other)) |
| [`first_pos`](#suffixautomatonfirst_pos) | 状態が表す部分文字列の終了位置を 1 つ返します。 | O(1) |
| [`__len__`](#suffixautomaton__len__) | オートマトン内の状態の数を返します。 | O(1) |

### `SuffixAutomaton.extend`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L78)

```python
extend(char: str) -> int
```

オートマトンに 1 文字追加して拡張します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `char` | `str` | 正確に 1 文字を含む文字列。 |

**戻り値** — int: 新しい終端状態の添字

| 例外 | 説明 |
| --- | --- |
| `ValueError` | char が正確に 1 文字を含まない場合。 |

**時間計算量**

- 償却 O(1) 時間

**使用例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton()
sam.extend("a")  # => 1
```

### `SuffixAutomaton.transition`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L139)

```python
transition(state: int, char: str) -> int
```

指定した状態から 1 文字読んだときの遷移先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 遷移元の状態 |
| `char` | `str` | 遷移文字 |

**戻り値** — int: 遷移先の状態、または遷移が存在しない場合は-1

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 状態が割り当てられた状態範囲外の場合。 |
| `ValueError` | char が正確に 1 文字を含まない場合。 |

**時間計算量**

- O(1) 平均

**使用例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton("ab")
sam.transition(0, "a")  # => 1
```

### `SuffixAutomaton.contains`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L168)

```python
contains(substring: str) -> bool
```

構築された文字列に部分文字列が存在するかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `substring` | `str` | クエリ部分文字列 |

**戻り値** — bool: 部分文字列が存在する場合は True、それ以外は False

**時間計算量**

- 平均 O(len(substring))

**使用例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton("banana")
sam.contains("nan")  # => True
```

### `SuffixAutomaton.count_distinct_substrings`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L188)

```python
count_distinct_substrings() -> int
```

異なる部分文字列の数を数えます。

**戻り値** — int: 異なる部分文字列の数

**時間計算量**

- O(1)

**使用例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton("aba")
sam.count_distinct_substrings()  # => 5
```

### `SuffixAutomaton.build_occurrence_counts`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L236)

```python
build_occurrence_counts() -> list[int]
```

各状態の終了位置の個数を返します。根に対応する状態では n です。

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton("aaa")
sam.build_occurrence_counts()  # => [3, 3, 2, 1]
```

### `SuffixAutomaton.count_occurrences`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L261)

```python
count_occurrences(pattern: str) -> int
```

重なりを含めて一致回数を数えます。空のパターンは n+1 回一致します。

**時間計算量** — 変更後のテキストごとに O(n) の索引構築を行った後、O(len(pattern) + 1)

**使用例**

```python
from cplib.string import SuffixAutomaton

SuffixAutomaton('banana').count_occurrences('ana')  # => 2
```

### `SuffixAutomaton.occurrences`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L279)

```python
occurrences(pattern: str, *, ordered: bool = True) -> list[int]
```

一致箇所の開始位置を昇順に返します。整列を無効にした場合は、深さ優先探索順で返します。

**時間計算量**

変更後のテキストごとに O(n) の索引構築を行った後、k 件の一致に対して O(m + k log(k + 1))。ordered=False の場合は O(m + k)。

**使用例**

```python
from cplib.string import SuffixAutomaton

SuffixAutomaton('banana').occurrences('ana')  # => [1, 3]
```

### `SuffixAutomaton.frequency_histogram`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L301)

```python
frequency_histogram() -> list[int]
```

ちょうど k 回出現する異なる空でない部分文字列の数を、添字 k に格納します。

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import SuffixAutomaton

SuffixAutomaton('aba').frequency_histogram()  # => [0, 4, 1, 0]
```

### `SuffixAutomaton.longest_common_substring`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L320)

```python
longest_common_substring(other: str) -> tuple[str, int, int, int, int]
```

別の文字列と共通する最長の部分文字列を求めます。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `other` | `str` | 比較対象の文字列 |

**戻り値**

tuple[str, int, int, int, int] 型のタプルで、次の値を含みます。
    - 最長共通部分文字列
    - ソース文字列の開始位置
    - ソース文字列内の終了位置
    - 他の文字列の開始位置
    - 他の文字列における終了位置

**時間計算量**

- 平均 O(len(other))

**使用例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton("banana")
sam.longest_common_substring("ananas")  # => ('anana', 1, 6, 0, 5)
```

### `SuffixAutomaton.first_pos`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L373)

```python
first_pos(state: int) -> int
```

状態が表す部分文字列の終了位置を 1 つ返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 対象の状態 |

**戻り値** — int: 元の文字列における終了位置の 1 つ。根の場合は -1。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 状態が割り当てられた状態範囲外の場合。 |

**時間計算量**

- O(1)

**使用例**

```python
from cplib.string import SuffixAutomaton

sam = SuffixAutomaton("banana")
sam.first_pos(sam.transition(0, "b"))  # => 0
```

### `SuffixAutomaton.__len__`

[SuffixAutomaton のメソッド](#suffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L66)

```python
__len__() -> int
```

オートマトン内の状態の数を返します。

**戻り値** — int: 状態の数

**時間計算量**

- O(1)

## `count_distinct_substrings`

[ソース](../suffixautomaton.py#L399)

与えられた文字列内の異なる部分文字列の数を計算します。

```python
count_distinct_substrings(input_string: str) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `str` | 入力文字列 |

**戻り値** — int: 異なる部分文字列の数

**時間計算量**

- 償却 O(len(input_string))

**空間計算量**

- O(len(input_string))

**使用例**

```python
from cplib.string import count_distinct_substrings

count_distinct_substrings("banana")  # => 15
```

## `CompactSuffixAutomaton`

[メソッド](#compactsuffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L422)

部分文字列の検索に使える省メモリな接尾辞オートマトン。

遷移は連結配列に格納します。状態ごとに辞書を持たないため、元の文字列が大きく、主に ``contains`` で包含判定を行う場合に適しています。

```python
CompactSuffixAutomaton(string: str = '')
```

オートマトンを初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `string` | `str` | 構築に使用する入力文字列。 |

**構築時間**

遷移を探すときに走査する最大出次数を ``A`` として、最悪 O(len(string) * A)。

**空間計算量** — O(状態数 + 遷移数)。

**使用例**

```python
from cplib.string import CompactSuffixAutomaton

CompactSuffixAutomaton('abracadabra').contains('cad')  # => True
```

### `CompactSuffixAutomaton` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`transition`](#compactsuffixautomatontransition) | 指定した状態から 1 文字読んだときの遷移先を返します。 | O(``state`` の出次数)。 |
| [`extend`](#compactsuffixautomatonextend) | オートマトンに 1 文字追加して拡張します。 | 文字種が少ない典型的な場合に償却 O(A)。``A`` は走査する最大出次数です。 |
| [`contains`](#compactsuffixautomatoncontains) | 構築された文字列に部分文字列が存在するかどうかを確認します。 | O(len(substring) * A)。``A`` は走査する最大出次数です。 |
| [`__len__`](#compactsuffixautomaton__len__) | 状態の数を返します。 | O(1) |

### `CompactSuffixAutomaton.transition`

[CompactSuffixAutomaton のメソッド](#compactsuffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L503)

```python
transition(state: int, char: str | int) -> int
```

指定した状態から 1 文字読んだときの遷移先を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `state` | `int` | 遷移元の状態。 |
| `char` | `str \| int` | 1 文字、またはその Unicode コードポイントを表す [0, 0x10ffff] の整数。 |

**戻り値** — 遷移先の状態、または遷移が存在しない場合は ``-1``。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | 状態が割り当てられた状態範囲外の場合。 |
| `ValueError` | char が単一の文字または有効なコードポイントでない場合。 |

**時間計算量** — O(``state`` の出次数)。

**使用例**

```python
from cplib.string import CompactSuffixAutomaton

CompactSuffixAutomaton('abc').transition(0, 'd')  # => -1
```

### `CompactSuffixAutomaton.extend`

[CompactSuffixAutomaton のメソッド](#compactsuffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L535)

```python
extend(char: str | int) -> int
```

オートマトンに 1 文字追加して拡張します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `char` | `str \| int` | 1 文字、またはその Unicode コードポイントを表す [0, 0x10ffff] の整数。 |

**戻り値** — 新しい終端状態の添字。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | char が単一の文字または有効なコードポイントでない場合。 |

**時間計算量**

文字種が少ない典型的な場合に償却 O(A)。``A`` は走査する最大出次数です。

**使用例**

```python
from cplib.string import CompactSuffixAutomaton

sam = CompactSuffixAutomaton()
sam.extend(ord('a'))  # => 1
```

### `CompactSuffixAutomaton.contains`

[CompactSuffixAutomaton のメソッド](#compactsuffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L589)

```python
contains(substring: str) -> bool
```

構築された文字列に部分文字列が存在するかどうかを確認します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `substring` | `str` | クエリの部分文字列。 |

**戻り値** — ``substring`` が出現する場合は True、それ以外の場合は False を返します。

**時間計算量** — O(len(substring) * A)。``A`` は走査する最大出次数です。

**使用例**

```python
from cplib.string import CompactSuffixAutomaton

CompactSuffixAutomaton('banana').contains('naa')  # => False
```

### `CompactSuffixAutomaton.__len__`

[CompactSuffixAutomaton のメソッド](#compactsuffixautomaton-メソッド) · [ソース](../suffixautomaton.py#L464)

```python
__len__() -> int
```

状態の数を返します。

**戻り値** — 状態の数。

**時間計算量** — O(1)
