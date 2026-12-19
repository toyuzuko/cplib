<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.automaton

[English](automaton.md)

[パッケージガイド](../README.ja.md) · [ソース](../automaton.py)

[`prefix_function`](#prefix_function) · [`AhoCorasick`](#ahocorasick) · [`KMPAutomaton`](#kmpautomaton) · [`SubsequenceAutomaton`](#subsequenceautomaton)

## `prefix_function`

[ソース](../automaton.py#L11)

空でない各接頭辞について、それ自身を除き、接頭辞と接尾辞が一致する最大の長さを返します。

pi[i] は、pattern[:i+1] の接尾辞でもある最長の真の接頭辞の長さです。等値比較とランダムアクセスだけが必要です。

```python
prefix_function(pattern: Sequence[object]) -> list[int]
```

**時間計算量** — O(m)

**空間計算量** — O(m)

**使用例**

```python
from cplib.string import prefix_function

prefix_function('ababaca')  # => [0, 0, 1, 2, 3, 0, 1]
prefix_function([4, 4, 4])  # => [0, 1, 2]
```

## `AhoCorasick`

[メソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L40)

小文字の ASCII 文字を対象とした複数パターン検索用の Aho-Corasick オートマトン。

登録したパターンをトライに格納し、``build`` で失敗リンクを追加します。``search`` は一致したパターンとその開始位置の組を順に返します。パターンと検索対象の文字列には、英小文字 ``'a'`` から ``'z'`` だけを使えます。

挿入したパターンの総長を ``L``、トライのノード数を ``V``、パターン数を ``P`` とし、``A = 26`` とします。構築後の trie[v][i] は文字 i（0 が 'a'）による遷移先です。各状態に一致情報をコピーせずに出力リンクをたどるには match_ids(v) を使います。

```python
AhoCorasick()
```

空のオートマトンを初期化します。

**構築時間** — ``O(A)``.

**構築時の空間計算量** — ``O(A)``.

**空間計算量** — ``O(L + V * A + P)``.

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
_ = ac.insert('he')
_ = ac.insert('she')
ac.build()
list(ac.search('ushers'))  # => [('she', 1), ('he', 2)]
```

### `AhoCorasick` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`insert`](#ahocorasickinsert) | トライ構造に小文字の ASCII パターンを挿入します。 | ``O(len(word))``. |
| [`build`](#ahocorasickbuild) | 遷移表を完成させ、失敗リンクと出力リンクを一度だけ構築します。 | O(V * A) |
| [`output`](#ahocorasickoutput) | 互換性のための出力表を返します。失敗リンク経由で一致するパターンの ID は必要になったときにまとめます。 | — |
| [`transition`](#ahocorasicktransition) | 小文字の ASCII 文字を 1 文字読み進めます。空文字列に対応する初期状態は 0 です。 | 構築後は O(1)。必要なら自動的に構築します。 |
| [`has_match`](#ahocorasickhas_match) | この状態で終わるパターンが存在するかどうかを判定します（接尾辞マッチングを含む）。 | 自動ビルド後 O(1) |
| [`match_ids`](#ahocorasickmatch_ids) | この状態で終わるパターンの ID を、長い順に生成します。同じ長さの場合は挿入順です。 | 自動構築後は O(1 + matches)。 |
| [`count_occurrences`](#ahocorasickcount_occurrences) | 一致箇所を列挙せず、挿入した ID ごとに重なりを含む出現回数を数えます。 | 自動構築後は O(len(text) + V + P)。 |
| [`search_ids`](#ahocorasicksearch_ids) | ``text`` 内のすべての一致したパターン ID を返します。 | 構築後の時間計算量は ``O(len(text) + R)`` となります。最初の検索処理では、必要に応じて失敗リンクも構築されます。 |
| [`search`](#ahocorasicksearch) | ``text`` 内の挿入されたパターンのすべての出現箇所を出力します。 | ``O(len(text) + R + M)``. |

### `AhoCorasick.insert`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L100)

```python
insert(word: str) -> int
```

トライ構造に小文字の ASCII パターンを挿入します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `word` | `str` | 挿入するパターン。空のパターンはテキストの先頭と末尾を含むすべての位置に一致します。 |

**戻り値**

``word`` の末尾に対応するトライのノード。search_ids で使うパターン ID はノード番号とは別に、挿入順に 0 から割り当てます。同じパターンを複数回挿入しても、それぞれ異なる ID が付きます。

| 例外 | 説明 |
| --- | --- |
| `RuntimeError` | build がすでに呼び出されている場合。 |
| `ValueError` | 単語に「a」から「z」までの範囲外の文字が含まれている場合。 |

**時間計算量** — ``O(len(word))``.

**空間計算量**

追加するトライのノードに最悪時 ``O(len(word) * A)``、パターンのバイト列の保存に ``O(len(word))`` の領域を使います。

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
ac.insert('he') == ac.insert('he')  # => True
```

### `AhoCorasick.build`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L152)

```python
build() -> None
```

遷移表を完成させ、失敗リンクと出力リンクを一度だけ構築します。

**時間計算量** — O(V * A)

**空間計算量** — O(V)

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
v = ac.insert('aa')
ac.build()
ac.trie[v][0] == v  # => True
```

### `AhoCorasick.output`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L190)

```python
output: list[array[int]]
```

互換性のための出力表を返します。失敗リンク経由で一致するパターンの ID は必要になったときにまとめます。

構築前は、そのノードで直接終わるパターンの ID だけを含みます。構築後の最初のアクセスには O(V + Z) の時間と領域が必要です。Z は全状態の一致数の合計です。個々の状態には match_ids を使ってください。

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
a, ba = ac.insert('a'), ac.insert('ba')
ac.build()
list(ac.output[ba])  # => [1, 0]
```

### `AhoCorasick.transition`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L213)

```python
transition(state: int, char: str) -> int
```

小文字の ASCII 文字を 1 文字読み進めます。空文字列に対応する初期状態は 0 です。

**時間計算量** — 構築後は O(1)。必要なら自動的に構築します。

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
v = ac.insert('ab')
ac.transition(v, 'a') == ac.transition(0, 'a')  # => True
```

### `AhoCorasick.has_match`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L233)

```python
has_match(state: int) -> bool
```

この状態で終わるパターンが存在するかどうかを判定します（接尾辞マッチングを含む）。

**時間計算量** — 自動ビルド後 O(1)

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
_ = ac.insert('a')
ac.has_match(ac.transition(0, 'a'))  # => True
```

### `AhoCorasick.match_ids`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L251)

```python
match_ids(state: int) -> Iterator[int]
```

この状態で終わるパターンの ID を、長い順に生成します。同じ長さの場合は挿入順です。

**時間計算量** — 自動構築後は O(1 + matches)。

**空間計算量** — O(1)

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
a, ba = ac.insert('a'), ac.insert('ba')
list(ac.match_ids(ba))  # => [1, 0]
```

### `AhoCorasick.count_occurrences`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L286)

```python
count_occurrences(text: str) -> list[int]
```

一致箇所を列挙せず、挿入した ID ごとに重なりを含む出現回数を数えます。

空のパターンは len(text) + 1 個のすべての境界に一致します。呼び出しごとに別のテキストを検索できます。

**時間計算量** — 自動構築後は O(len(text) + V + P)。

**空間計算量** — O(V + P)

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
_ = [ac.insert(w) for w in ('aa', 'a', 'aa', '')]
ac.count_occurrences('aaa')  # => [2, 3, 2, 4]
```

### `AhoCorasick.search_ids`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L329)

```python
search_ids(text: str) -> Iterator[tuple[int, int]]
```

``text`` 内のすべての一致したパターン ID を返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `text` | `str` | スキャン対象の小文字 ASCII テキスト。 |

**生成する値**

各マッチに対応する ``(pattern_id, start_index)`` の組。

``R`` を報告された一致の数とします。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | テキストに「a」から「z」までの範囲外の文字が含まれている場合。 |

**時間計算量**

構築後の時間計算量は ``O(len(text) + R)`` となります。最初の検索処理では、必要に応じて失敗リンクも構築されます。

**空間計算量** — 生成される出力を除いて ``O(1)``。

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
_ = ac.insert('aa')
list(ac.search_ids('aaa'))  # => [(0, 0), (0, 1)]
```

### `AhoCorasick.search`

[AhoCorasick のメソッド](#ahocorasick-メソッド) · [ソース](../automaton.py#L361)

```python
search(text: str) -> Iterator[tuple[str, int]]
```

``text`` 内の挿入されたパターンのすべての出現箇所を出力します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `text` | `str` | スキャン対象の小文字 ASCII テキスト。 |

**生成する値**

各マッチに対応する ``(pattern, start_index)`` の組。

``R`` は出力する一致箇所の個数、``M`` は出力時にデコードするパターン文字列の長さの合計です。

**時間計算量** — ``O(len(text) + R + M)``.

**空間計算量** — 復元した文字列を 1 つ生成するごとに ``O(max matched pattern length)``。

**使用例**

```python
from cplib.string import AhoCorasick

ac = AhoCorasick()
_ = ac.insert('ab')
list(ac.search('bab'))  # => [('ab', 1)]
```

## `KMPAutomaton`

[メソッド](#kmpautomaton-メソッド) · [ソース](../automaton.py#L390) · [AOJ · ALDS1_14_B.automaton](../../../test/aoj/ALDS1_14_B.automaton.test.py)

1 回の遷移を定数時間で処理し、重なりも含めて単一パターンの出現を検出します。

状態 i は、一致する最長の接頭辞の長さが i であることを示します。初期状態は 0 です。状態 len(pattern) に達するとパターンに一致します。空のパターンはすべての境界に一致します。next[c][i] はパターン内の文字 c による遷移先を保持し、それ以外の文字では状態が 0 に戻ります。

```python
KMPAutomaton(pattern: str)
```

**時間計算量** — 文字数を m、異なる文字数を sigma として O(m * (sigma + 1))。

**空間計算量** — O(m * (sigma + 1))

**使用例**

```pycon
>>> from cplib.string import KMPAutomaton
>>> ac = KMPAutomaton('aba')
>>> state = 0
>>> for c in 'ababa':
...     state = ac.transition(state, c)
...     print(state)
1
2
3
2
3
```

### `KMPAutomaton` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`transition`](#kmpautomatontransition) | 1 文字を消費し、最終状態からの遷移も許可します。 | 期待 O(1) |

### `KMPAutomaton.transition`

[KMPAutomaton のメソッド](#kmpautomaton-メソッド) · [ソース](../automaton.py#L431)

```python
transition(state: int, char: str) -> int
```

1 文字を消費し、最終状態からの遷移も許可します。

**時間計算量** — 期待 O(1)

**使用例**

```python
from cplib.string import KMPAutomaton

KMPAutomaton('aaa').transition(3, 'a')  # => 3
```

## `SubsequenceAutomaton`

[メソッド](#subsequenceautomaton-メソッド) · [ソース](../automaton.py#L449)

文字種が少ない固定文字列を、部分列クエリのために索引付けします。

状態 i は未使用の先頭位置です。next[c][i] は位置 i 以降で最初に現れる c の次の位置で、見つからない場合は -1 です。テキスト中の文字にだけ列を持ちます。0 から n までの全状態が受理状態です。

```python
SubsequenceAutomaton(text: str)
```

**時間計算量** — テキスト中の異なる文字数を sigma として O(n * (sigma + 1))。

**空間計算量**

遷移表に `O(n * sigma + 1)` 個の要素を使います。個数をキャッシュする場合は、さらに O(n) 個の整数を保持します。上限を設けなければ、整数 1 個につき最大 O(n) ビットが必要です。

**使用例**

```python
from cplib.string import SubsequenceAutomaton

ac = SubsequenceAutomaton('banana')
ac.contains('bnn'), ac.contains('nab')  # => (True, False)
```

### `SubsequenceAutomaton` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`transition`](#subsequenceautomatontransition) | 現在の位置以降で指定した文字が最初に現れる位置を使い、遷移先の状態を返します。その文字がなければ `-1` を返します。 | 期待 O(1) |
| [`contains`](#subsequenceautomatoncontains) | `pattern` が `text[l:r]` の部分列かどうかを判定します。 | 期待 O(len(pattern) + 1) |
| [`count_distinct_subsequences`](#subsequenceautomatoncount_distinct_subsequences) | 空でない部分列を重複なく数えます。`limit` で個数に上限を設定できます。 | キャッシュに結果がない場合は O(n) 回の算術演算。 |
| [`kth_subsequence`](#subsequenceautomatonkth_subsequence) | 空でない相異なる部分列のうち、辞書順で k 番目のものを選びます。順位は 0 始まりです。 | O(n + sigma * 出力長) の算術演算 |
| [`subsequence_rank`](#subsequenceautomatonsubsequence_rank) | 重複を除いた部分列の中での `word` の辞書順の順位（0 始まり）を返します。`word` が空の場合や部分列でない場合は `-1` を返します。 | O(n) 回の整数演算による前処理後、`O(sigma * len(word))`。 |

### `SubsequenceAutomaton.transition`

[SubsequenceAutomaton のメソッド](#subsequenceautomaton-メソッド) · [ソース](../automaton.py#L484)

```python
transition(state: int, char: str) -> int
```

現在の位置以降で指定した文字が最初に現れる位置を使い、遷移先の状態を返します。その文字がなければ `-1` を返します。

**時間計算量** — 期待 O(1)

**使用例**

```python
from cplib.string import SubsequenceAutomaton

ac = SubsequenceAutomaton('banana')
ac.transition(2, 'a'), ac.transition(6, 'a')  # => (4, -1)
```

### `SubsequenceAutomaton.contains`

[SubsequenceAutomaton のメソッド](#subsequenceautomaton-メソッド) · [ソース](../automaton.py#L502)

```python
contains(pattern: str, l: int = 0, r: int | None = None) -> bool
```

`pattern` が `text[l:r]` の部分列かどうかを判定します。

**時間計算量** — 期待 O(len(pattern) + 1)

**使用例**

```python
from cplib.string import SubsequenceAutomaton

ac = SubsequenceAutomaton('banana')
ac.contains('aa', 1, 4), ac.contains('aa', 2, 4)  # => (True, False)
```

### `SubsequenceAutomaton.count_distinct_subsequences`

[SubsequenceAutomaton のメソッド](#subsequenceautomaton-メソッド) · [ソース](../automaton.py#L544)

```python
count_distinct_subsequences(limit: int | None = None) -> int
```

空でない部分列を重複なく数えます。`limit` で個数に上限を設定できます。

正確な個数はそれぞれ O(n) ビットを必要とする場合があります。長い文字列には上限を指定してください。

**時間計算量** — キャッシュに結果がない場合は O(n) 回の算術演算。

**使用例**

```python
from cplib.string import SubsequenceAutomaton

SubsequenceAutomaton('aba').count_distinct_subsequences()  # => 6
```

### `SubsequenceAutomaton.kth_subsequence`

[SubsequenceAutomaton のメソッド](#subsequenceautomaton-メソッド) · [ソース](../automaton.py#L561)

```python
kth_subsequence(k: int) -> str
```

空でない相異なる部分列のうち、辞書順で k 番目のものを選びます。順位は 0 始まりです。

個数は `k+1` で打ち切ります。順位が範囲外の場合は `IndexError` が発生します。

**時間計算量** — O(n + sigma * 出力長) の算術演算

**使用例**

```python
from cplib.string import SubsequenceAutomaton

ac = SubsequenceAutomaton('aba')
[ac.kth_subsequence(k) for k in range(6)]  # => ['a', 'aa', 'ab', 'aba', 'b', 'ba']
```

### `SubsequenceAutomaton.subsequence_rank`

[SubsequenceAutomaton のメソッド](#subsequenceautomaton-メソッド) · [ソース](../automaton.py#L594)

```python
subsequence_rank(word: str, limit: int | None = None) -> int
```

重複を除いた部分列の中での `word` の辞書順の順位（0 始まり）を返します。`word` が空の場合や部分列でない場合は `-1` を返します。

長いテキストでは limit を指定して、戻り値とキャッシュされた個数の両方に上限を設けます。

**時間計算量** — O(n) 回の整数演算による前処理後、`O(sigma * len(word))`。

**使用例**

```python
from cplib.string import SubsequenceAutomaton

SubsequenceAutomaton('aba').subsequence_rank('ba')  # => 5
SubsequenceAutomaton('aba').subsequence_rank('ba', limit=4)  # => 4
```
