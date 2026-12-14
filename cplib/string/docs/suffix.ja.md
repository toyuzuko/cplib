<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.suffix

[English](suffix.md)

[パッケージガイド](../README.ja.md) · [ソース](../suffix.py)

[`SuffixArray`](#suffixarray) · [`LCPIntervalTree`](#lcpintervaltree) · [`count_distinct_substrings_by_sa`](#count_distinct_substrings_by_sa) · [`longest_common_substring`](#longest_common_substring) · [`GeneralizedSuffixArray`](#generalizedsuffixarray)

## `SuffixArray`

[メソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L182) · [Library Checker · number_of_substrings.interval_tree](../../../test/library_checker/number_of_substrings.interval_tree.test.py) · [Library Checker · suffixarray](../../../test/library_checker/suffixarray.test.py)

SA-IS アルゴリズムを採用した接尾辞配列クラス。最長共通接頭辞の計算を含む効率的な文字列処理機能を提供します。

```python
SuffixArray(string: str)
```

文字列を使用して SuffixArray を初期化します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `string` | `str` | 接尾辞配列を構築する入力文字列 |

**構築時間**

各文字が 1 バイトに収まる場合は O(n)、それ以外は異なる文字数を sigma として O(n + sigma log sigma)。

| 属性 | 説明 |
| --- | --- |
| `n (int)` | 入力文字列の長さ |
| `str (list[int])` | 整数配列に変換した入力文字列 |
| `arr (list[int])` | 接尾辞配列 |
| `lcp (list[int])` | LCP（最長共通接頭辞）配列 |
| `rnk (list[int])` | 順位配列（接尾辞配列の逆順列）。 |
| `rmq (SparseTable)` | LCP 配列用の範囲最小値クエリ構造 |

**使用例**

```python
from cplib.string import SuffixArray

sa = SuffixArray("banana")
sa.arr  # Suffix array  => [5, 3, 1, 0, 4, 2]
sa.lcp  # LCP array  => [1, 3, 0, 0, 2]
```

**空間計算量**

構築後は O(n) の領域を使い、LCP クエリでスパーステーブルを構築した後は O(n log n) の領域を使います。

### `SuffixArray` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`build_sa`](#suffixarraybuild_sa) | SA-IS アルゴリズムを使用して接尾辞配列を構築します。 | 各文字が 1 バイトに収まる場合は O(n)、それ以外は O(n + sigma log sigma)。 |
| [`build_lcp`](#suffixarraybuild_lcp) | LCP（最長共通接頭辞）配列と順位配列を構築します。 | O(n) |
| [`get_lcp`](#suffixarrayget_lcp) | 位置 l と r から始まる接尾辞の最長共通接頭辞の長さを取得します。 | 初回は O(n log n)、以降は O(1)。 |
| [`equal_range`](#suffixarrayequal_range) | パターンで始まる接尾辞の順位の半開区間を返します。 | O((len(pattern) + 1) log(n + 1)) |
| [`compare_substrings`](#suffixarraycompare_substrings) | 2 つの半開区間を比較し、辞書順で -1、0、または 1 を返します。 | 最初の O(n log n) LCP 事前計算後の O(1) |
| [`lcp_sums`](#suffixarraylcp_sums) | 接尾辞自身を含むすべての接尾辞との LCP を合計します。 | RMQ テーブルを構築せずに O(n) の時間計算量 |
| [`count_distinct_substrings`](#suffixarraycount_distinct_substrings) | 空でない相異なる部分文字列の個数を数えます。 | 順位の取得と順位からの選択で共有する前処理に初回 O(n)、以降は O(1)。 |
| [`kth_substring_range`](#suffixarraykth_substring_range) | 辞書順で k 番目の異なる空でない部分文字列の出現区間を半開区間で 1 つ返します。 | 初回に O(n) の前処理を行い、以降は O(log(n + 1))。 |
| [`kth_substring`](#suffixarraykth_substring) | 辞書順で 0 始まりの k 番目の異なる空でない部分文字列を選びます。 | 初回に O(n) の前処理を行い、以降は O(log(n + 1) + 出力長)。 |
| [`substring_rank`](#suffixarraysubstring_rank) | 異なる部分文字列の辞書順での 0 始まりの順位を返します。存在しない場合や空の場合は -1 を返します。 | 必要になった時点で O(n) の前処理を行い、以降は O((len(pattern) + 1) log(n + 1))。 |
| [`longest_repeated_substring`](#suffixarraylongest_repeated_substring) | 重なりを許し、少なくとも k 回出現する最長の部分文字列を返します。 | O(n) |

### `SuffixArray.build_sa`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L231)

```python
build_sa() -> list[int]
```

SA-IS アルゴリズムを用いて接尾辞配列を構築します。実装には以下 3 つの手法が含まれています：
- sa_naive: 小規模な文字列向けの O(n^2 log n) アルゴリズム実装
- `sa_doubling` は中程度の長さの文字列向けで、時間計算量は `O(n (log n)^2)` です。
- `sa_is` は長い文字列向けで、時間計算量は `O(n)` です。

**戻り値** — list[int]: 文字列の接尾辞配列

**注意点**

この手法では、文字列の長さに応じて最適なアルゴリズムを自動的に選択します：
- n < 10: sa_naive
- n < 100: sa_doubling
- n >= 100: sa_is

**時間計算量** — 各文字が 1 バイトに収まる場合は O(n)、それ以外は O(n + sigma log sigma)。

**使用例**

```python
from cplib.string import SuffixArray

SuffixArray('aba').build_sa()  # => [2, 0, 1]
```

### `SuffixArray.build_lcp`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L257)

```python
build_lcp() -> tuple[list[int], list[int]]
```

Kasai のアルゴリズムを使い、最長共通接頭辞（LCP）配列と順位配列を O(n) 時間で構築します。

**戻り値**

tuple[list[int], list[int]]: 以下の要素を含むタプル:
    - LCP 配列: lcp[i] は、位置 arr[i] と arr[i+1] から始まる接尾辞の最長共通接頭辞の長さです。
    - 順位配列。接尾辞配列の逆順列で、`rnk[arr[i]] = i` を満たします。

**使用例**

```python
from cplib.string import SuffixArray

sa = SuffixArray("banana")
sa.lcp  # LCP array  => [1, 3, 0, 0, 2]
sa.rnk  # Rank array  => [3, 2, 5, 1, 4, 0]
```

**時間計算量** — O(n)

### `SuffixArray.get_lcp`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L280)

```python
get_lcp(l: int, r: int) -> int
```

位置 l と r から始まる接尾辞の最長共通接頭辞の長さを取得します。LCP 配列に対して範囲最小値クエリを使用し、O(1) 時間で結果を計算します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `l` | `int` | 1 つ目の接尾辞の開始位置。[0, n] の範囲で指定します。 |
| `r` | `int` | 2 つ目の接尾辞の開始位置。[0, n] の範囲で指定します。 |

**戻り値** — int: 最長共通接頭辞の長さ。位置 n は空の接尾辞を表す。

| 例外 | 説明 |
| --- | --- |
| `IndexError` | いずれかの位置が範囲 [0, n] の外にある場合。 |

**使用例**

```python
from cplib.string import SuffixArray

sa = SuffixArray("banana")
sa.get_lcp(1, 3)  # Length of LCP of "anana" and "ana"  => 3
```

**時間計算量** — 初回は O(n log n)、以降は O(1)。

### `SuffixArray.equal_range`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L313)

```python
equal_range(pattern: str) -> tuple[int, int]
```

パターンで始まる接尾辞の順位の半開区間を返します。

(l, r) を返したとき、arr[l:r] に一致箇所の開始位置が接尾辞順に並びます。空のパターンは格納された n 個の接尾辞にすべて一致します。位置 n の空の接尾辞は対象外です。LCP スパーステーブルは不要です。

**時間計算量** — O((len(pattern) + 1) log(n + 1))

**空間計算量** — O(len(pattern)) の一時的な空間

**使用例**

```python
from cplib.string import SuffixArray

sa = SuffixArray('banana')
l, r = sa.equal_range('ana')
sa.arr[l:r]  # => [3, 1]
```

### `SuffixArray.compare_substrings`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L340)

```python
compare_substrings(l1: int, r1: int, l2: int, r2: int) -> int
```

2 つの半開区間を比較し、辞書順で -1、0、または 1 を返します。

空のスライスは許可されています。無効な範囲を指定すると IndexError が発生します。

**時間計算量** — 最初の O(n log n) LCP 事前計算後の O(1)

**使用例**

```python
from cplib.string import SuffixArray

sa = SuffixArray('banana')
sa.compare_substrings(1, 4, 3, 6)  # => 0
sa.compare_substrings(1, 3, 3, 6)  # => -1
```

### `SuffixArray.lcp_sums`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L362)

```python
lcp_sums(weights: Sequence[int] | None = None) -> list[int]
```

接尾辞自身を含むすべての接尾辞との LCP を合計します。

要素 i は sum(weights[j] * get_lcp(i, j) for j in range(n)) です。重みの既定値は 1 で、テキスト位置を添字とします。

**時間計算量** — RMQ テーブルを構築せずに O(n) の時間計算量

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import SuffixArray

SuffixArray('aaa').lcp_sums()  # => [6, 5, 3]
SuffixArray('aaa').lcp_sums([1, 0, 0])  # => [3, 2, 1]
```

### `SuffixArray.count_distinct_substrings`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L405)

```python
count_distinct_substrings() -> int
```

空でない相異なる部分文字列の個数を数えます。

**時間計算量** — 順位の取得と順位からの選択で共有する前処理に初回 O(n)、以降は O(1)。

**使用例**

```python
from cplib.string import SuffixArray

SuffixArray('aba').count_distinct_substrings()  # => 5
```

### `SuffixArray.kth_substring_range`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L417)

```python
kth_substring_range(k: int) -> tuple[int, int]
```

辞書順で k 番目の異なる空でない部分文字列の出現区間を半開区間で 1 つ返します。

順位は辞書順で 0 始まりです。範囲外の順位を指定すると `IndexError` が発生します。出現位置が複数ある場合は、その位置から始まる接尾辞が辞書順で最小になるものを返します。

**時間計算量** — 初回に O(n) の前処理を行い、以降は O(log(n + 1))。

**使用例**

```python
from cplib.string import SuffixArray

SuffixArray('banana').kth_substring_range(2)  # => (3, 6)
```

### `SuffixArray.kth_substring`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L437)

```python
kth_substring(k: int) -> str
```

辞書順で 0 始まりの k 番目の異なる空でない部分文字列を選びます。

**時間計算量** — 初回に O(n) の前処理を行い、以降は O(log(n + 1) + 出力長)。

**使用例**

```python
from cplib.string import SuffixArray

sa = SuffixArray('aba')
[sa.kth_substring(i) for i in range(sa.count_distinct_substrings())]  # => ['a', 'ab', 'aba', 'b', 'ba']
```

### `SuffixArray.substring_rank`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L451)

```python
substring_rank(pattern: str) -> int
```

異なる部分文字列の辞書順での 0 始まりの順位を返します。存在しない場合や空の場合は -1 を返します。

**時間計算量** — 必要になった時点で O(n) の前処理を行い、以降は O((len(pattern) + 1) log(n + 1))。

**使用例**

```python
from cplib.string import SuffixArray

SuffixArray('banana').substring_rank('ana')  # => 2
```

### `SuffixArray.longest_repeated_substring`

[SuffixArray のメソッド](#suffixarray-メソッド) · [ソース](../suffix.py#L467)

```python
longest_repeated_substring(k: int = 2) -> str
```

重なりを許し、少なくとも k 回出現する最長の部分文字列を返します。

最長の候補が複数ある場合は辞書順最小のものを返します。条件を満たす空でない部分文字列がなければ '' を返します。k が正でなければ ValueError が発生します。

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import SuffixArray

SuffixArray('banana').longest_repeated_substring()  # => 'ana'
SuffixArray('aaaa').longest_repeated_substring(3)  # => 'aa'
```

## `LCPIntervalTree`

[メソッド](#lcpintervaltree-メソッド) · [ソース](../suffix.py#L498) · [Library Checker · number_of_substrings.interval_tree](../../../test/library_checker/number_of_substrings.interval_tree.test.py)

既存の接尾辞配列から圧縮接尾辞木を構築します。

ノード 0 が根で、親は -1 です。各ノード v では、sa.arr[left[v]:right[v]] の各接尾辞が長さ depth[v] の接頭辞を共有します。子は接尾辞順に並び、必要になったときだけ生成されます。leaf[i] はテキスト位置 i の葉です。接尾辞が親の位置で終わる場合、その葉は親と同じ深さです。ボトムアップの DP には帰りがけ順の postorder を使います。空の接尾辞や番兵は追加しません。

```python
LCPIntervalTree(sa: SuffixArray)
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import LCPIntervalTree, SuffixArray

tree = LCPIntervalTree(SuffixArray('banana'))
v = tree.parent[tree.leaf[3]]  # 'ana' is a prefix of 'anana'
tree.depth[v], tree.left[v], tree.right[v]  # => (3, 1, 3)
sum(tree.depth[v] - tree.depth[tree.parent[v]] for v in tree.postorder if v)  # => 15
```

### `LCPIntervalTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`children`](#lcpintervaltreechildren) | 最初のアクセス時に構築される子リストを接尾辞順に返します。 | 最初のアクセス時は O(n)、その後は O(1) |
| [`__len__`](#lcpintervaltree__len__) | — | — |

### `LCPIntervalTree.children`

[LCPIntervalTree のメソッド](#lcpintervaltree-メソッド) · [ソース](../suffix.py#L564)

```python
children: list[list[int]]
```

最初のアクセス時に構築される子リストを接尾辞順に返します。

**時間計算量** — 最初のアクセス時は O(n)、その後は O(1)

**使用例**

```python
from cplib.string import LCPIntervalTree, SuffixArray

tree = LCPIntervalTree(SuffixArray('ba'))
tree.children[0] == [tree.leaf[1], tree.leaf[0]]  # => True
```

### `LCPIntervalTree.__len__`

[LCPIntervalTree のメソッド](#lcpintervaltree-メソッド) · [ソース](../suffix.py#L560)

```python
__len__() -> int
```

## `count_distinct_substrings_by_sa`

[ソース](../suffix.py#L584) · [Library Checker · number_of_substrings](../../../test/library_checker/number_of_substrings.test.py)

接尾辞配列を使用して、指定された文字列内の異なる部分文字列の数を計算します。

```python
count_distinct_substrings_by_sa(input_string: str) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `str` | 入力文字列 |

**戻り値** — int: 異なる部分文字列の数

**使用例**

```python
from cplib.string import count_distinct_substrings_by_sa

count_distinct_substrings_by_sa("banana")  # => 15
```

**時間計算量**

各文字が 1 バイトに収まる場合は O(n)、それ以外は異なる文字数を sigma として O(n + sigma log sigma)。

**空間計算量** — O(n)

## `longest_common_substring`

[ソース](../suffix.py#L612) · [Library Checker · longest_common_substring](../../../test/library_checker/longest_common_substring.test.py)

2 つの文字列間で最長共通部分文字列を求めます。

接尾辞配列と LCP（最長共通接頭辞）配列を用いて、2 つの入力文字列に共通する最長の部分文字列を特定します。アルゴリズムでは、2 つの文字列を区切り文字で連結し、接尾辞配列を利用して効率的に最長一致部分を検出します。

```python
longest_common_substring(
    input_string_0: str,
    input_string_1: str,
) -> tuple[str, int, int, int, int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string_0` | `str` | 比較する最初の文字列 |
| `input_string_1` | `str` | 比較する 2 番目の文字列 |

**戻り値**

以下の要素を含むタプル：
    - 最長共通部分文字列（存在しない場合は空文字列）
    - input_string_0 における開始位置（共通部分文字列がない場合は 0）。
    - input_string_0 における終了位置（共通部分文字列がない場合は 0）。
    - input_string_1 における開始位置（共通部分文字列がない場合は 0）。
    - input_string_1 における終了位置（共通部分文字列がない場合は 0）。

**使用例**

```python
from cplib.string import longest_common_substring

longest_common_substring("banana", "ananas")  # => ('anana', 1, 6, 0, 5)

longest_common_substring("abcdef", "xyz")  # => ('', 0, 0, 0, 0)

longest_common_substring("programming", "grammars")  # => ('gramm', 3, 8, 0, 5)
```

**注意点**

- 入力に現れない文字を区切りに使います。すべての Unicode コードポイントが入力に現れる場合は、接尾辞オートマトンを使います。
- 最長共通部分文字列が複数存在する場合、最初に見つかったものを返します。
- 返される位置は 0 から始まる添字で、Python のスライス規約に従っています。つまり、substring = string[start:end] という形式です。

**時間計算量**

入力文字列の長さを n、m、文字種の数を sigma として O(n + m + sigma log sigma)。各文字のコードポイントが 1 バイトの範囲に収まる場合は O(n + m)。

**空間計算量** — O(n + m)

## `GeneralizedSuffixArray`

[メソッド](#generalizedsuffixarray-メソッド) · [ソース](../suffix.py#L693) · [Library Checker · longest_common_substring.generalized](../../../test/library_checker/longest_common_substring.generalized.test.py)

複数の Unicode 文字列の非空接尾辞を索引化します。

arr は (文書番号, オフセット) の組を格納し、同じ接尾辞は文書番号順に並びます。lcp は隣接する接尾辞の最長共通接頭辞の長さを格納します。rnk[d][i] は strings[d][i:] の順位です。空の文書も ID を保持し、接尾辞は追加しません。

```python
GeneralizedSuffixArray(strings: Sequence[str])
```

**時間計算量**

区切りを含む総文字数を N、区切りを含む記号の種類数を sigma として O(N + sigma log sigma)。

**空間計算量** — O(N)

**使用例**

```python
from cplib.string import GeneralizedSuffixArray

index = GeneralizedSuffixArray(['ab', 'b'])
index.arr, index.lcp  # => ([(0, 0), (0, 1), (1, 0)], [0, 1])
```

### `GeneralizedSuffixArray` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`equal_range`](#generalizedsuffixarrayequal_range) | パターンで始まる接尾辞の順位区間を返します。 | O((len(pattern) + 1) log(N + 1)) |
| [`longest_common_substring`](#generalizedsuffixarraylongest_common_substring) | 少なくとも k 個の異なる文書に存在する最長の部分文字列を求めます。 | O(N) |

### `GeneralizedSuffixArray.equal_range`

[GeneralizedSuffixArray のメソッド](#generalizedsuffixarray-メソッド) · [ソース](../suffix.py#L732)

```python
equal_range(pattern: str) -> tuple[int, int]
```

パターンで始まる接尾辞の順位区間を返します。

**時間計算量** — O((len(pattern) + 1) log(N + 1))

**使用例**

```python
from cplib.string import GeneralizedSuffixArray

index = GeneralizedSuffixArray(['cab', 'ab'])
l, r = index.equal_range('ab')
index.arr[l:r]  # => [(0, 1), (1, 0)]
```

### `GeneralizedSuffixArray.longest_common_substring`

[GeneralizedSuffixArray のメソッド](#generalizedsuffixarray-メソッド) · [ソース](../suffix.py#L753)

```python
longest_common_substring(k: int | None = None) -> str
```

少なくとも k 個の異なる文書に存在する最長の部分文字列を求めます。

既定ではすべての文書に共通する部分文字列を求めます。一致しない場合や文書の集合が空の場合は空文字列 ('') を返します。最長の候補が複数ある場合は辞書順最小のものを選びます。

**時間計算量** — O(N)

**空間計算量** — O(N)

**使用例**

```python
from cplib.string import GeneralizedSuffixArray

index = GeneralizedSuffixArray(['banana', 'band', 'ananas'])
index.longest_common_substring(), index.longest_common_substring(2)  # => ('an', 'anana')
```
