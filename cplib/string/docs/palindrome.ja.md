<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.palindrome

[English](palindrome.md)

[パッケージガイド](../README.ja.md) · [ソース](../palindrome.py)

[`manacher`](#manacher) · [`PalindromeQuery`](#palindromequery) · [`PalindromicTree`](#palindromictree) · [`count_distinct_palindromes`](#count_distinct_palindromes) · [`palindrome_partition_lengths`](#palindrome_partition_lengths) · [`palindrome_partition`](#palindrome_partition)

## `manacher`

[ソース](../palindrome.py#L12) · [Library Checker · enumerate_palindromes](../../../test/library_checker/enumerate_palindromes.test.py)

Manacher 法で、各中心に対する最長回文の長さを求めます。

回文部分文字列を線形時間で調べ、入力長を ``N`` として長さ ``2N - 1`` の配列を返します。偶数添字は文字を中心とする回文、奇数添字は文字の間を中心とする回文に対応します。

```python
manacher(input_string: str) -> list[int]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `str` | 入力文字列。 |

**戻り値**

``res[i]`` が位置 ``i / 2`` を中心とする最長回文の長さを表す配列。偶数添字は奇数長、奇数添字は偶数長の回文に対応します。

**注意点**

センティネル値を使用し、事前に計算済みの情報を活用して中心点周辺を探索する手法で、線形時間計算量を実現します。

**使用例**

```python
from cplib.string import manacher

# res[0] = 1: 'a' centered at position 0
# res[2] = 3: 'aba' centered at position 1
# res[6] = 7: 'abacaba' centered at position 3
manacher('abacaba')  # => [1, 0, 3, 0, 1, 0, 7, 0, 1, 0, 3, 0, 1]
```

**時間計算量** — O(n)

**空間計算量** — 新たに確保する出力または補助領域のサイズに対して O(n)

## `PalindromeQuery`

[メソッド](#palindromequery-メソッド) · [ソース](../palindrome.py#L69)

Manacher 法を使い、固定した文字列の任意の部分文字列が回文かどうかを判定します。

```python
PalindromeQuery(string: str)
```

**時間計算量** — O(n) の構築時間、クエリ 1 件あたり O(1) の処理時間

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import PalindromeQuery

query = PalindromeQuery('abba')
query.is_palindrome(0, 4)  # => True
```

### `PalindromeQuery` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`is_palindrome`](#palindromequeryis_palindrome) | 区間 [l, r) が回文かどうかを厳密に判定します。 | O(1) |

### `PalindromeQuery.is_palindrome`

[PalindromeQuery のメソッド](#palindromequery-メソッド) · [ソース](../palindrome.py#L88)

```python
is_palindrome(l: int, r: int) -> bool
```

区間 [l, r) が回文かどうかを厳密に判定します。空区間も回文とします。

**時間計算量** — O(1)

**使用例**

```python
from cplib.string import PalindromeQuery

query = PalindromeQuery('abac')
query.is_palindrome(0, 3), query.is_palindrome(1, 4)  # => (True, False)
```

## `PalindromicTree`

[メソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L104)

異なる回文部分文字列のための回文木構造。

この実装では 2 つの根を保持します。

- ノード ``0`` で長さ ``-1``
- 長さ ``0`` のノード ``1``

他のノードはそれぞれ異なる回文を表しています。

```python
PalindromicTree(string: str = '')
```

回文木を初期化し、必要に応じて初期文字列を追加します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `string` | `str` | 挿入する初期文字列。 |

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``string`` が文字列でない場合。 |

**構築時間**

- 償却 ``O(len(string))``

**初期化の例**

```python
from cplib.string import PalindromicTree

tree = PalindromicTree("aaa")
tree.count_distinct_palindromes()  # => 3
```

| 属性 | 説明 |
| --- | --- |
| `next` | 追加する文字ごとの遷移先。 |
| `link` | 各ノードの接尾辞リンク。 |
| `diff` | 接尾辞リンクに沿った長さの減少量。2 つの根ではともに 0。 |
| `series_link` | diff が異なる最初の接尾辞側の祖先。これらのリンクをたどることで、回文接尾辞の長さを等差数列ごとにまとめます。 |
| `length` | 各ノードの回文の長さ。 |
| `occurrence_count` | 文字を末尾に追加するたびに最長の回文接尾辞を調べ、各ノードが選ばれた回数を保持します。 |
| `first_pos` | 各回文の最初の出現位置の終点。 |
| `parent` | 回文木でこのノードを生成した親ノード。 |
| `last` | 現在の文字列の最長回文接尾辞のノード。 |

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.string import PalindromicTree

tree = PalindromicTree("ababa")
tree.count_distinct_palindromes()  # => 5
tree.palindrome(tree.transition(2, "b"))  # => 'bab'
```

### `PalindromicTree` メソッド

| メンバー | 概要 | 時間計算量 |
| --- | --- | --- |
| [`string`](#palindromictreestring) | 処理済みの文字列を返します。 | ``O(n)`` |
| [`extend`](#palindromictreeextend) | 末尾に 1 文字追加し、最長の回文接尾辞を表すノードを返します。 | ``O(1)`` 償却時間 |
| [`add`](#palindromictreeadd) | `extend` のエイリアスです。 | 償却 O(1) 時間 |
| [`transition`](#palindromictreetransition) | ノードから出る遷移を 1 回たどります。 | ``O(1)`` 平均 |
| [`palindrome`](#palindromictreepalindrome) | 1 つのノードで表される回文を再構成します。 | ``O(length[node])`` |
| [`longest_suffix_node`](#palindromictreelongest_suffix_node) | 現在の最長回文接尾辞のノードを返します。 | ``O(1)`` |
| [`longest_suffix_palindrome`](#palindromictreelongest_suffix_palindrome) | 現在の最長回文接尾辞を返します。 | ``O(length[last])`` |
| [`count_distinct_palindromes`](#palindromictreecount_distinct_palindromes) | 異なる回文部分文字列の数を返します。 | ``O(1)`` |
| [`build_occurrence_counts`](#palindromictreebuild_occurrence_counts) | すべての回文ノードについて、その出現回数の合計を計算します。 | ``O(\|nodes\|)`` |
| [`__len__`](#palindromictree__len__) | 2 つの根を含む状態の総数を返します。 | ``O(1)`` |

### `PalindromicTree.string`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L182)

```python
string: str
```

処理済みの文字列を返します。

**戻り値** — 処理済み文字列。

**時間計算量**

- ``O(n)``

**使用例**

```python
from cplib.string import PalindromicTree

PalindromicTree('aba').string  # => 'aba'
```

### `PalindromicTree.extend`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L228)

```python
extend(char: str) -> int
```

末尾に 1 文字追加し、最長の回文接尾辞を表すノードを返します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `char` | `str` | 追加する文字。 |

**戻り値**

挿入後の最長回文接尾辞を表すノードの添字。

**時間計算量**

- ``O(1)`` 償却時間

**使用例**

```python
from cplib.string import PalindromicTree

tree = PalindromicTree()
node = tree.extend("a")
tree.palindrome(node)  # => 'a'
```

### `PalindromicTree.add`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L280)

```python
add(char: str) -> int
```

`extend` のエイリアスです。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `char` | `str` | 追加する文字。 |

**戻り値** — 最長回文接尾辞を表すノードの添字。

**時間計算量** — 償却 O(1) 時間

**使用例**

```python
from cplib.string import PalindromicTree

tree = PalindromicTree('a')
tree.palindrome(tree.add('a'))  # => 'aa'
```

### `PalindromicTree.transition`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L300)

```python
transition(node: int, char: str) -> int
```

ノードから出る遷移を 1 回たどります。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `node` | `int` | 遷移元のノード。 |
| `char` | `str` | 遷移文字。 |

**戻り値** — 遷移先ノード、または遷移が存在しない場合は ``-1``。

**時間計算量**

- ``O(1)`` 平均

**使用例**

```python
from cplib.string import PalindromicTree

tree = PalindromicTree('aba')
tree.palindrome(tree.transition(0, 'b'))  # => 'b'
```

### `PalindromicTree.palindrome`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L323)

```python
palindrome(node: int) -> str
```

1 つのノードで表される回文を再構成します。

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `node` | `int` | ノードの添字。 |

**戻り値** — 指定したノードが表す回文。根の場合は ``""`` を返します。

**時間計算量**

- ``O(length[node])``

**使用例**

```python
from cplib.string import PalindromicTree

tree = PalindromicTree('abba')
tree.palindrome(tree.last)  # => 'abba'
```

### `PalindromicTree.longest_suffix_node`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L348)

```python
longest_suffix_node() -> int
```

現在の最長回文接尾辞のノードを返します。

**戻り値** — 現在の最長回文接尾辞を表すノードの添字。

**時間計算量**

- ``O(1)``

**使用例**

```python
from cplib.string import PalindromicTree

tree = PalindromicTree('abcc')
tree.length[tree.longest_suffix_node()]  # => 2
```

### `PalindromicTree.longest_suffix_palindrome`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L365)

```python
longest_suffix_palindrome() -> str
```

現在の最長回文接尾辞を返します。

**戻り値** — 処理済み文字列の接尾辞でもある最長の回文。

**時間計算量**

- ``O(length[last])``

**使用例**

```python
from cplib.string import PalindromicTree

PalindromicTree('caba').longest_suffix_palindrome()  # => 'aba'
```

### `PalindromicTree.count_distinct_palindromes`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L381)

```python
count_distinct_palindromes() -> int
```

異なる回文部分文字列の数を返します。

**戻り値** — これまでに発見された異なる回文の総数。

**時間計算量**

- ``O(1)``

**使用例**

```python
from cplib.string import PalindromicTree

PalindromicTree('aba').count_distinct_palindromes()  # => 3
```

### `PalindromicTree.build_occurrence_counts`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L397)

```python
build_occurrence_counts() -> list[int]
```

すべての回文ノードについて、その出現回数の合計を計算します。

``occurrence_count`` は、末尾に文字を追加したときに各ノードが最長の回文接尾辞として現れた回数を保持します。このメソッドは接尾辞リンクに沿って回数を加算し、文字列全体における各回文の出現回数を返します。

**戻り値** — 各ノードの添字に対応する総出現回数。

**時間計算量**

- ``O(|nodes|)``

**空間計算量**

- ``O(|nodes|)``

**使用例**

```python
from cplib.string import PalindromicTree

tree = PalindromicTree("aaa")
counts = tree.build_occurrence_counts()
counts[2]  # => 3
```

### `PalindromicTree.__len__`

[PalindromicTree のメソッド](#palindromictree-メソッド) · [ソース](../palindrome.py#L198)

```python
__len__() -> int
```

2 つの根を含む状態の総数を返します。

**戻り値** — 状態の数。

**時間計算量**

- ``O(1)``

**空間計算量**

- ``O(1)``

## `count_distinct_palindromes`

[ソース](../palindrome.py#L428)

文字列に含まれる異なる回文部分文字列の個数を求めます。

```python
count_distinct_palindromes(input_string: str) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `str` | 入力文字列。 |

**戻り値** — 異なる回文部分文字列の数。

**時間計算量**

- 償却 ``O(len(input_string))``

**空間計算量**

- ``O(len(input_string))``

**使用例**

```python
from cplib.string import count_distinct_palindromes

count_distinct_palindromes('abab')  # a, b, aba, bab  => 4
```

## `palindrome_partition_lengths`

[ソース](../palindrome.py#L479)

各接頭辞 s[:i] を回文に分割するときの最小個数を返します。

添字 0 の値は 0 です。系列リンクを使うと、接頭辞ごとに調べるグループ数は O(log n) 個です。

```python
palindrome_partition_lengths(s: str) -> list[int]
```

**時間計算量** — 期待 O(n log(n + 1))

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import palindrome_partition_lengths

palindrome_partition_lengths('aab')  # => [0, 1, 1, 2]
```

## `palindrome_partition`

[ソース](../palindrome.py#L497)

s をできるだけ少ない個数の空でない回文に分割し、各回文の位置を半開区間で返します。

```python
palindrome_partition(s: str) -> list[tuple[int, int]]
```

**時間計算量** — 期待 O(n log(n + 1))

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import palindrome_partition

palindrome_partition('aab')  # => [(0, 2), (2, 3)]
```
