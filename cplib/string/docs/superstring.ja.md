<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.superstring

[English](superstring.md)

[パッケージガイド](../README.ja.md) · [ソース](../superstring.py)

[`maximal_strings`](#maximal_strings) · [`shortest_common_superstring`](#shortest_common_superstring)

## `maximal_strings`

[ソース](../superstring.py#L9)

入力順に従って、重複する文字列と別の文字列に含まれる文字列を削除します。

残る文字列ごとに最初の 1 個を保持します。空文字列は、入力に含まれる異なる文字列が空文字列だけの場合に限り残ります。

```python
maximal_strings(strings: Sequence[str]) -> list[str]
```

**時間計算量** — 異なる n 個の文字列に対して O(n²) 回の部分文字列判定

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import maximal_strings

maximal_strings(['ab', 'b', 'ca', 'ab', ''])  # => ['ab', 'ca']
```

## `shortest_common_superstring`

[ソース](../superstring.py#L29)

すべての入力を部分文字列として含む最短の文字列を 1 つ返します。

小さな集合を対象とします。maximal_strings が冗長な単語を除いた後、残りの単語数を n、その総長を L とします。部分集合 DP は重なりの長さだけを保存し、その合計を最大化する順序を復元します。

```python
shortest_common_superstring(strings: Sequence[str]) -> str
```

**時間計算量** — 包含関係にある文字列を削除した後の時間計算量は O(nL + n² 2^n) となります。

**空間計算量** — O(L + n 2^n)

**使用例**

```python
from cplib.string import shortest_common_superstring

shortest_common_superstring(['ab', 'bc', 'cd', 'b'])  # => 'abcd'
shortest_common_superstring([])  # => ''
```
