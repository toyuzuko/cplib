<!-- 自動生成。訳文は scripts/ja/ の JSON で編集してください。 -->

# cplib.string.period

[English](period.md)

[パッケージガイド](../README.ja.md) · [ソース](../period.py)

[`periods`](#periods) · [`minimum_period`](#minimum_period) · [`duval`](#duval) · [`lyndon_factorization`](#lyndon_factorization) · [`minimum_representation`](#minimum_representation) · [`cyclic_shift_order`](#cyclic_shift_order) · [`cyclic_shift_ranks`](#cyclic_shift_ranks) · [`enumerate_runs`](#enumerate_runs)

## `periods`

[ソース](../period.py#L28)

len(s) までのすべての正の周期を、増加順に返します。

周期 p は s[p:] == s[:-p] を満たします。整数回の繰り返しだけを残すには len(s) % p == 0 で絞り込みます。空の列に対しては [] を返します。

```python
periods(s: Sequence[object]) -> list[int]
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import periods

periods('ababa')  # => [2, 4, 5]
```

## `minimum_period`

[ソース](../period.py#L53)

最短周期を返します。空の列の場合は 0 を返します。

exact=True を指定すると、文字列全体が周期の整数回の繰り返しであることを要求します。

```python
minimum_period(s: Sequence[object], *, exact: bool = False) -> int
```

**時間計算量** — O(n)

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import minimum_period

minimum_period('ababa'), minimum_period('ababa', exact=True)  # => (2, 5)
minimum_period([2, 3, 2, 3], exact=True)  # => 2
```

## `duval`

[ソース](../period.py#L83) · [Library Checker · lyndon_factorization](../../../test/library_checker/lyndon_factorization.test.py)

文字列の Lyndon 分解を計算します。

文字列全体を分割する Lyndon 語を辞書順で非増加となる順に返します。各因子は半開区間 ``[l, r)`` で表します。

```python
duval(input_string: str) -> list[tuple[int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `str` | 分解する入力文字列。 |

**戻り値**

因子の区間 ``(l, r)`` のリスト。空文字列なら ``[]`` を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``input_string`` が文字列でない場合。 |

**時間計算量**

- ``O(n)``

**空間計算量**

- ``O(k)``。``k`` は因子の数です。

**使用例**

```python
from cplib.string import duval

duval("banana")  # => [(0, 1), (1, 3), (3, 5), (5, 6)]
```

## `lyndon_factorization`

[ソース](../period.py#L131)

Lyndon 分解の各因子を部分文字列として返します。

```python
lyndon_factorization(input_string: str) -> list[str]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `str` | 分解する入力文字列。 |

**戻り値**

文字列として表した Lyndon 分解の因子のリスト。空文字列の場合は ``[]`` を返します。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``input_string`` が文字列でない場合。 |

**時間計算量**

- ``O(n)``

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.string import lyndon_factorization

lyndon_factorization("banana")  # => ['b', 'an', 'an', 'a']
```

## `minimum_representation`

[ソース](../period.py#L161)

辞書順最小の巡回シフトの開始位置を返します。

辞書順最小の巡回シフトが複数ある場合は、その開始位置のうち最小の添字を返します。空文字列の場合は ``0`` を返します。

```python
minimum_representation(input_string: str) -> int
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `str` | 入力文字列。 |

**戻り値** — 辞書順最小の巡回シフトの開始添字。

| 例外 | 説明 |
| --- | --- |
| `ValueError` | ``input_string`` が文字列でない場合。 |

**時間計算量**

- ``O(n)``

**空間計算量**

- ``O(n)``

**使用例**

```python
from cplib.string import minimum_representation

minimum_representation("bbaaccaadd")  # => 2
```

## `cyclic_shift_order`

[ソース](../period.py#L217)

開始位置 i を s[i:] + s[:i] の辞書順に並べます。同じ文字列になる場合は i が小さいものを先にします。

```python
cyclic_shift_order(s: str) -> list[int]
```

**時間計算量** — 異なる文字数を sigma として O(n + sigma log sigma)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import cyclic_shift_order

cyclic_shift_order('baba')  # => [1, 3, 0, 2]
```

## `cyclic_shift_ranks`

[ソース](../period.py#L239)

巡回シフトの辞書順の順位を 0 始まりで、同順位の後に番号を飛ばさず返します。同じ文字列には同じ順位を付けます。

```python
cyclic_shift_ranks(s: str) -> list[int]
```

**時間計算量** — 異なる文字数を sigma として O(n + sigma log sigma)。

**空間計算量** — O(n)

**使用例**

```python
from cplib.string import cyclic_shift_ranks

cyclic_shift_ranks('baba')  # => [1, 0, 1, 0]
```

## `enumerate_runs`

[ソース](../period.py#L259) · [Library Checker · runenumerate](../../../test/library_checker/runenumerate.test.py)

文字列中のすべての極大な反復（ラン）を列挙します。

ランは、最小周期が p で長さが 2*p 以上の区間です。長さは p の倍数でなくてもよく、たとえば「ababa」は周期 2 のランです。同じ周期 p を保ったまま、左にも右にも 1 文字延ばせません。

```python
enumerate_runs(input_string: str) -> list[tuple[int, int, int]]
```

| 引数 | 型 | 説明 |
| --- | --- | --- |
| `input_string` | `str` | 分析対象の入力文字列 |

**戻り値**

list[tuple[int, int, int]]: (period, start, end) のタプルのリスト。各要素は次のとおりです。
    - period はランの周期長です。
    - start: 極大なランの開始位置（0 始まり）
    - end は極大なランの右端（含まない）です。

**注意点**

- 接尾辞配列と LCP クエリを利用して、効率的にランを検出します。
- 位置 i で周期 p のランとは、s[i:i+p] = s[i+p:i+2p] を意味する
- 各ランの候補を両方向に最大限拡張します。
- すでに調べた構成を集合に記録し、同じランの重複を防ぎます。
- 文字列中の極大なランは高々 O(n) 個であるという性質に基づきます。

**使用例**

```python
from cplib.string import enumerate_runs

# "abababab" has period 2 from position 0 to 8
enumerate_runs("abababab")  # => [(2, 0, 8)]

enumerate_runs("aabaaab")  # => [(1, 0, 2), (1, 3, 6)]

enumerate_runs("abcabcabc")  # => [(3, 0, 9)]
```

**空間計算量** — O(n log n)。接尾辞配列の LCP スパーステーブルを含みます。

**時間計算量** — O(n log n)。接尾辞配列の構築と LCP 事前計算を含む。
