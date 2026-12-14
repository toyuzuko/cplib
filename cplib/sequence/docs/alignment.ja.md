<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.sequence.alignment

[English](alignment.md)

[パッケージガイド](../README.ja.md) · [ソース](../alignment.py)

[`edit_distance`](#edit_distance) · [`lcs_length`](#lcs_length) · [`lcs`](#lcs) · [`bit_lcs_length`](#bit_lcs_length)

## `edit_distance`

[ソース](../alignment.py#L8) · [AOJ · DPL_1_E](../../../test/aoj/DPL_1_E.test.py)

2 つの列間の重み付き編集距離を計算します。

```python
edit_distance(
    s: Sequence[object],
    t: Sequence[object],
    insert_cost: int = 1,
    delete_cost: int = 1,
    replace_cost: int = 1,
) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `s` | `Sequence[object]` | 変換元の列。 |
| `t` | `Sequence[object]` | 変換先の列。 |
| `insert_cost` | `int` | ``s`` に 1 つの要素を挿入するコスト。 |
| `delete_cost` | `int` | ``s`` から 1 つの要素を削除するコスト。 |
| `replace_cost` | `int` | 1 つの要素を置き換える際のコスト。 |

**戻り値** — ``s`` を ``t`` に変換するための最小の総編集コスト。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | いずれかの操作コストが負の場合。 |

**時間計算量** — ``n = len(s)``、``m = len(t)`` として O(nm)。

**空間計算量** — O(m)

**使用例**

```python
from cplib.sequence import edit_distance

edit_distance('kitten', 'sitting')  # => 3
edit_distance('abc', 'ab', delete_cost=4)  # => 4
```

## `lcs_length`

[ソース](../alignment.py#L72) · [AOJ · ALDS1_10_C](../../../test/aoj/ALDS1_10_C.test.py)

要素の等値比較だけで最長共通部分列の長さを求めます。

```python
lcs_length(s: Sequence[object], t: Sequence[object]) -> int
```

**時間計算量** — O(nm)

**空間計算量** — O(min(n, m))

**使用例**

```python
from cplib.sequence import lcs_length

lcs_length('abcde', 'ace')  # => 3
```

## `lcs`

[ソース](../alignment.py#L92) · [AOJ · ALDS1_10_C.restore](../../../test/aoj/ALDS1_10_C.restore.test.py)

Hirschberg のアルゴリズムを使用して、最長共通部分列を 1 つリストとして返します。

要素どうしが等しいかを判定できれば十分です。結果の部分列はどちらの入力でも連続している必要はありません。

```python
lcs(s: Sequence[T], t: Sequence[T]) -> list[T]
```

**時間計算量** — O(nm)

**空間計算量** — O(min(n, m))

**使用例**

```python
from cplib.sequence import lcs

lcs('abcde', 'ace')  # => ['a', 'c', 'e']
lcs([1, 2, 3], [2, 4, 3])  # => [2, 3]
```

## `bit_lcs_length`

[ソース](../alignment.py#L136) · [AOJ · ALDS1_10_C.bitset](../../../test/aoj/ALDS1_10_C.bitset.test.py)

ハッシュ可能な要素に対して整数ビットセットを使用して最長共通部分列の長さを返します。

要素の種類が少ない場合に適しています。長さを n >= m、短い方の列の値の種類数を d、1 ワードのビット数を w とすると、各マスクには ceil(m / w) ワードが必要です。

```python
bit_lcs_length(s: Sequence[Hashable], t: Sequence[Hashable]) -> int
```

**時間計算量** — ワード演算の回数は期待 O(n ceil(m / w)) です。

**空間計算量** — O(d ceil(m / w)) ワード。

**使用例**

```python
from cplib.sequence import bit_lcs_length

bit_lcs_length('banana', 'ana')  # => 3
```
